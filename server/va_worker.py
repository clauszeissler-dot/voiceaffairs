"""A-033: VoiceAffAIrs-Verarbeiter für den Mini-PC (Machbarkeitsstufe).

Mitschnitt rein, Transkript in Originalsprache und deutsches Protokoll raus, im selben
JSON-Format wie die Mac-App (StoredTranscript). Läuft nur lokal: whisper-server bindet
an 127.0.0.1, Ollama ebenso. Nur Standardbibliothek.

Aufruf (am Mini-PC):
  python va_worker.py --ausgabe <ordner> <datei> [<datei> …]
"""
import argparse
import json
import re
import subprocess
import sys
import tempfile
import time
import urllib.request
import uuid
import wave
from pathlib import Path

TOOLS = Path(r'C:\MiniPC-Tools')
WHISPER_SERVER = TOOLS / r'whisper.cpp\build\bin\Release\whisper-server.exe'
WHISPER_MODEL = TOOLS / r'models\ggml-large-v3-turbo-q5_0.bin'
OLLAMA = 'http://127.0.0.1:11434'
RATE = 16000

# Identisch mit Formatter.minutesSectionPrompt / minutesSummaryPrompt der App (A-029).
SECTION_PROMPT = """Du machst aus einem automatisch erstellten Transkript ein lesbares Protokoll. Du bekommst einen Abschnitt des Transkripts.

Regeln:{terms}
- Antworte immer auf Deutsch, auch wenn der Abschnitt englisch oder gemischt ist. Wörtliche Zitate und Eigennamen bleiben im Original.
- Erfinde nichts dazu. Was nicht im Abschnitt steht, kommt nicht ins Protokoll.
- Entferne Füllwörter, Wiederholungen, Versprecher und Erkennungsfehler-Reste.
- Fasse zusammengehörende Sätze zu Absätzen zusammen und formuliere sie flüssig.
- Kürze Geplauder ohne Inhalt weg.

Antworte GENAU in diesem Format:
TITEL: <kurze Überschrift für diesen Abschnitt, höchstens sieben Wörter>
PUNKTE:
- <die wichtigsten Aussagen, Entscheidungen oder Aufgaben, ein bis vier Stichpunkte>
TEXT:
<der aufbereitete Abschnitt in Absätzen>"""

SUMMARY_PROMPT = """Du fasst ein Besprechungs- oder Gesprächsprotokoll zusammen. Du bekommst die Themen und Kernpunkte, nicht den Volltext.
Regeln:
- Antworte immer auf Deutsch, auch wenn die Eingabe englisch oder gemischt ist.
- Drei bis fünf Sätze Fließtext, keine Aufzählung, keine Überschrift.
- Nur zusammenfassen, was dasteht. Nichts hinzuerfinden, nicht bewerten.
Gib AUSSCHLIESSLICH die Zusammenfassung aus."""


# ---------------------------------------------------------------- reine Logik

def parse_silences(log):
    starts = [float(x) for x in re.findall(r'silence_start: ([0-9.]+)', log)]
    ends = [float(x) for x in re.findall(r'silence_end: ([0-9.]+)', log)]
    return list(zip(starts, ends))


def plan_chunks(duration, silences, max_len=28.0, min_len=5.0):
    """Stücke von höchstens max_len Sekunden, geschnitten möglichst mitten in einer Stille."""
    mids = sorted((s + e) / 2 for s, e in silences)
    plan, pos = [], 0.0
    while duration - pos > max_len:
        candidates = [m for m in mids if pos + min_len < m <= pos + max_len]
        cut = round(candidates[-1] if candidates else pos + max_len, 3)
        plan.append((pos, cut))
        pos = cut
    plan.append((pos, duration))
    return plan


CODES = {'german': 'de', 'english': 'en', 'de': 'de', 'en': 'en'}


def group_by_language(plan, langs, allowed=('de', 'en'), max_len=600.0, default='de'):
    """Fasst aufeinanderfolgende Stücke gleicher Sprache zu Abschnitten zusammen.
    Stücke mit einer nicht erlaubten Sprache übernehmen die Sprache des Vorgängers,
    sonst des Nachfolgers, sonst `default`."""
    codes = [CODES.get(l) if CODES.get(l) in allowed else None for l in langs]
    for i, c in enumerate(codes):
        if c is None:
            prev = next((codes[j] for j in range(i - 1, -1, -1) if codes[j]), None)
            nxt = next((codes[j] for j in range(i + 1, len(codes)) if codes[j]), None)
            codes[i] = prev or nxt or default
    groups = []
    for (start, end), code in zip(plan, codes):
        if groups and groups[-1][2] == code and end - groups[-1][0] <= max_len:
            groups[-1] = (groups[-1][0], end, code)
        else:
            groups.append((start, end, code))
    return groups


def context_prompt(segments, max_chars=200):
    """Schluss des bisher erkannten Textes als Zusammenhang für das nächste Stück,
    an einer Wortgrenze abgeschnitten."""
    text = ' '.join(str(s.get('text', '')).strip() for s in segments).strip()
    if len(text) <= max_chars:
        return text
    tail = text[-max_chars:]
    if text[-max_chars - 1] == ' ':
        return tail          # Ausschnitt beginnt genau an einer Wortgrenze
    return tail.split(' ', 1)[1] if ' ' in tail else tail


def text_chunks(text, target=3000, minimum=2000):
    """Teilt an Satzgrenzen in Stücke um die Ziellänge (wie TextChunker der App, vereinfacht)."""
    sentences = [s for s in re.split(r'(?<=[.!?])\s+', text.strip()) if s]
    parts, cur = [], ''
    for s in sentences:
        if cur and len(cur) + 1 + len(s) > target and len(cur) >= min(minimum, target):
            parts.append(cur)
            cur = s
        else:
            cur = f'{cur} {s}' if cur else s
    if cur:
        parts.append(cur)
    return parts


def parse_section(answer):
    title, points, body, mode = None, [], [], None
    for line in answer.splitlines():
        low = line.strip().lower()
        if low.startswith('titel:'):
            title, mode = line.split(':', 1)[1].strip(), None
        elif low.startswith('punkte:'):
            mode = 'p'
        elif low.startswith('text:'):
            mode = 't'
            rest = line.split(':', 1)[1].strip()
            if rest:
                body.append(rest)
        elif mode == 'p' and line.strip().startswith(('-', '•', '*')):
            points.append(line.strip().lstrip('-•* ').strip())
        elif mode == 't':
            body.append(line)
    return title, points, '\n'.join(body).strip()


# ---------------------------------------------------------------- Werkzeuge

def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')


def decode(src, wav):
    r = run(['ffmpeg', '-hide_banner', '-nostdin', '-y', '-i', str(src), '-ac', '1', '-ar', str(RATE), '-c:a', 'pcm_s16le', str(wav)])
    if r.returncode != 0:
        raise RuntimeError('ffmpeg: Umwandlung fehlgeschlagen')


def silences(wav):
    r = run(['ffmpeg', '-hide_banner', '-nostdin', '-i', str(wav), '-af', 'silencedetect=noise=-35dB:d=0.3', '-f', 'null', '-'])
    return parse_silences(r.stderr)


def wav_slice(wav, start, end):
    with wave.open(str(wav), 'rb') as w:
        w.setpos(int(start * RATE))
        frames = w.readframes(int((end - start) * RATE))
    buf = tempfile.SpooledTemporaryFile()
    with wave.open(buf, 'wb') as o:
        o.setnchannels(1)
        o.setsampwidth(2)
        o.setframerate(RATE)
        o.writeframes(frames)
    buf.seek(0)
    return buf.read()


def post_multipart(url, fields, file_bytes, timeout=600):
    boundary = uuid.uuid4().hex
    body = b''
    for k, v in fields.items():
        body += f'--{boundary}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode()
    body += (f'--{boundary}\r\nContent-Disposition: form-data; name="file"; filename="c.wav"\r\n'
             'Content-Type: audio/wav\r\n\r\n').encode() + file_bytes + f'\r\n--{boundary}--\r\n'.encode()
    req = urllib.request.Request(url, data=body, headers={'Content-Type': f'multipart/form-data; boundary={boundary}'})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode('utf-8'))


class WhisperServer:
    def __init__(self, port, gpu=True, model=WHISPER_MODEL, beam=None, max_context=None):
        self.url = f'http://127.0.0.1:{port}'
        cmd = [str(WHISPER_SERVER), '-m', str(model), '--host', '127.0.0.1', '--port', str(port), '-l', 'auto', '-t', '8' if gpu else '16']
        if not gpu:
            cmd.append('-ng')
        if beam:
            cmd += ['-bs', str(beam)]
        if max_context is not None:
            cmd += ['-mc', str(max_context)]
        self.proc = subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        for _ in range(120):
            try:
                urllib.request.urlopen(self.url + '/', timeout=2)
                return
            except Exception:
                if self.proc.poll() is not None:
                    raise RuntimeError('whisper-server beendet sich beim Start')
                time.sleep(0.5)
        raise RuntimeError('whisper-server antwortet nicht')

    def transcribe(self, wav_bytes, language='auto', prompt=''):
        fields = {'response_format': 'verbose_json', 'language': language, 'temperature': '0.0'}
        if prompt:
            fields['prompt'] = prompt
        return post_multipart(self.url + '/inference', fields, wav_bytes)

    def close(self):
        self.proc.terminate()
        try:
            self.proc.wait(10)
        except subprocess.TimeoutExpired:
            self.proc.kill()


def ollama_chat(model, system, user, temperature=0.3):
    payload = {'model': model, 'stream': False, 'think': False, 'options': {'temperature': temperature},
               'messages': [{'role': 'system', 'content': system}, {'role': 'user', 'content': user}]}
    req = urllib.request.Request(OLLAMA + '/api/chat', data=json.dumps(payload).encode(),
                                 headers={'Content-Type': 'application/json'})
    with urllib.request.urlopen(req, timeout=900) as r:
        return json.loads(r.read().decode('utf-8'))['message']['content']


# ---------------------------------------------------------------- Ablauf

def _segments(r, offset):
    out = []
    for s in r.get('segments') or []:
        text = str(s.get('text', '')).strip()
        if not text or text.startswith('[') and text.endswith(']'):
            continue
        s0 = float(s.get('start', s.get('t0', 0)))
        s1 = float(s.get('end', s.get('t1', s0)))
        out.append({'start': round(offset + s0, 2), 'end': round(offset + s1, 2), 'text': text})
    return out


WHOLE = False


def recognize(server, wav, duration, language, grouped=False, context=False):
    """Stufe 1: Stücke bis 28 s, Sprache je Stück. Mit `grouped` Stufe 2: Abschnitte
    gleicher Sprache am Stück mit fester Sprache neu erkennen (Zusammenhang bleibt)."""
    segments, langs, plan, per_chunk = [], {}, [], []
    if WHOLE:
        r = server.transcribe(wav_slice(wav, 0, duration), language)
        return _segments(r, 0), {r.get('language', '?'): 1}, None
    for start, end in plan_chunks(duration, silences(wav)):
        if end - start < 0.3:
            continue
        r = server.transcribe(wav_slice(wav, start, end), language,
                              context_prompt(segments[-12:]) if context else '')
        lang = r.get('language') or r.get('detected_language') or '?'
        langs[lang] = langs.get(lang, 0) + 1
        plan.append((start, end))
        per_chunk.append(lang)
        segments.extend(_segments(r, start))
    if not grouped:
        return segments, langs, None
    t = time.monotonic()
    second = []
    for start, end, code in group_by_language(plan, per_chunk):
        second.extend(_segments(server.transcribe(wav_slice(wav, start, end), code), start))
    return second, langs, time.monotonic() - t


def minutes(model, raw, terms=None):
    hint = f'\n- Eigennamen/Fachbegriffe EXAKT so schreiben: {terms}.' if terms else ''
    sections = []
    for part in text_chunks(raw):
        title, points, body = parse_section(ollama_chat(model, SECTION_PROMPT.format(terms=hint), part))
        sections.append((title, points, body or part))
    overview = '\n'.join(f'- {t}' for t, _, _ in sections if t) + '\n' + '\n'.join(f'- {p}' for _, ps, _ in sections for p in ps)
    summary = ollama_chat(model, SUMMARY_PROMPT, overview).strip() if len(overview) > 20 else ''
    out = []
    if summary:
        out.append('# Zusammenfassung\n\n' + summary)
    pts = [p for _, ps, _ in sections for p in ps]
    if pts:
        out.append('# Kernpunkte\n\n' + '\n'.join(f'- {p}' for p in pts))
    out.append('# Protokoll\n\n' + '\n\n'.join((f'## {t}\n\n' if t else '') + b for t, _, b in sections))
    return '\n\n'.join(out)


def process(path, out_dir, server, model, language, grouped=False, context=False):
    t0 = time.monotonic()
    with tempfile.TemporaryDirectory() as tmp:
        wav = Path(tmp) / 'a.wav'
        decode(path, wav)
        with wave.open(str(wav), 'rb') as w:
            duration = w.getnframes() / RATE
        segments, langs, second_pass = recognize(server, wav, duration, language, grouped, context)
    t1 = time.monotonic()
    raw = ' '.join(s['text'] for s in segments)
    formatted = minutes(model, raw) if raw and model else ''
    t2 = time.monotonic()
    stored = {'rawText': raw, 'formattedText': formatted, 'segments': segments, 'duration': duration,
              'timings': {'audio': duration, 'recognition': t1 - t0, 'speakers': None, 'summary': t2 - t1, 'total': t2 - t0},
              'languages': langs, 'second_pass_s': second_pass}
    (out_dir / (Path(path).stem + '.json')).write_text(json.dumps(stored, ensure_ascii=False, indent=1), encoding='utf-8')
    print(json.dumps({'datei': Path(path).stem, 'audio_s': round(duration), 'erkennung_s': round(t1 - t0),
                      'zweiter_lauf_s': None if second_pass is None else round(second_pass),
                      'zusammenfassung_s': round(t2 - t1), 'segmente': len(segments), 'sprachen': langs}), flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--ausgabe', required=True)
    ap.add_argument('--port', type=int, default=8099)
    ap.add_argument('--modell', default='qwen3.5:35b-a3b')
    ap.add_argument('--sprache', default='auto')
    ap.add_argument('--cpu', action='store_true')
    ap.add_argument('--gruppen', action='store_true', help='zweiter Lauf je Sprachabschnitt')
    ap.add_argument('--whisper-modell', default=str(WHISPER_MODEL))
    ap.add_argument('--ohne-protokoll', action='store_true')
    ap.add_argument('--zusammenhang', action='store_true', help='Schluss des vorigen Textes als Prompt')
    ap.add_argument('--beam', type=int, default=None, help='Beam-Suche (Standard: gierig)')
    ap.add_argument('--max-kontext', type=int, default=None, help='-mc für whisper-server (0 = ohne Text-Zusammenhang)')
    ap.add_argument('--am-stueck', action='store_true', help='ganze Datei in einem Aufruf mit fester Sprache')
    ap.add_argument('dateien', nargs='+')
    a = ap.parse_args()
    out = Path(a.ausgabe)
    out.mkdir(parents=True, exist_ok=True)
    t = time.monotonic()
    server = WhisperServer(a.port, gpu=not a.cpu, model=a.whisper_modell, beam=a.beam, max_context=a.max_kontext)
    global WHOLE
    WHOLE = a.am_stueck
    print(json.dumps({'whisper_laden_s': round(time.monotonic() - t, 1)}), flush=True)
    try:
        for f in a.dateien:
            process(f, out, server, None if a.ohne_protokoll else a.modell, a.sprache, a.gruppen, a.zusammenhang)
    finally:
        server.close()


if __name__ == '__main__':
    sys.exit(main())
