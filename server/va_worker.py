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
SHERPA_BIN = TOOLS / r'stt\parakeet\sherpa-onnx-v2.0.3-win-x64-shared-MT-Release-no-tts\bin\sherpa-onnx-offline.exe'
PARAKEET = TOOLS / r'stt\parakeet\sherpa-onnx-nemo-parakeet-tdt-0.6b-v3-int8'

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


def chunks_in_groups(groups, silences, max_len=28.0):
    """Stücke bis max_len innerhalb jeder Sprachgruppe, an Stille geschnitten; jedes trägt die Gruppensprache."""
    out = []
    for g0, g1, code in groups:
        inner = [(s - g0, e - g0) for s, e in silences if g0 < (s + e) / 2 < g1]
        out += [(round(g0 + s, 3), round(g0 + e, 3), code) for s, e in plan_chunks(g1 - g0, inner, max_len=max_len)]
    return out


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


LLAMA_SERVER = Path.home() / r'AppData\Local\Programs\Ollama\lib\ollama\llama-server.exe'
LLAMA_GPU = ['-ngl', '99']
VOXTRAL = TOOLS / r'models\voxtral\Voxtral-Mini-3B-2507-Q4_K_M.gguf'
VOXTRAL_PROJ = TOOLS / r'models\voxtral\mmproj-Voxtral-Mini-3B-2507-Q8_0.gguf'
VOXTRAL_PROMPT = ('Was wird in dieser Aufnahme gesagt? Gib nur den gesprochenen Text wörtlich in der '
                  'Originalsprache wieder. Nicht übersetzen, nicht zusammenfassen, nichts ergänzen.')


def voxtral_payload(b64):
    return {'messages': [{'role': 'user', 'content': [
        {'type': 'input_audio', 'input_audio': {'data': b64, 'format': 'wav'}},
        {'type': 'text', 'text': VOXTRAL_PROMPT}]}], 'temperature': 0}


def voxtral_text(answer):
    return answer.strip().strip('"„“').strip()


def asr_payload(b64, prompt=None):
    """Spracherkennung über llama-server: der Ton, bei Bedarf gefolgt von einer Anweisung (z. B. Gemma)."""
    content = [{'type': 'input_audio', 'input_audio': {'data': b64, 'format': 'wav'}}]
    if prompt:
        content.append({'type': 'text', 'text': prompt})
    return {'messages': [{'role': 'user', 'content': content}], 'temperature': 0}


def qwen_reasoning_language(reasoning):
    """Qwen3-ASR schreibt die erkannte Sprache als 'language German' in den Denkblock."""
    m = re.search(r'language\s+([A-Za-z]+)', reasoning or '')
    return qwen_code(m.group(1)) if m else '?'


LLAMA_CPP_SERVER = TOOLS / r'llama.cpp-b12816\bin\llama-server.exe'
QWEN_GGUF = TOOLS / r'models\qwen3-asr-gguf\Qwen3-ASR-1.7B-BF16.gguf'
QWEN_PROJ = TOOLS / r'models\qwen3-asr-gguf\mmproj-Qwen3-ASR-1.7B-BF16.gguf'


def recognize_qwen_gpu(wav, duration, max_len=28.0, port=8096, model=None, mmproj=None, prompt=None, extra=()):
    """Audiomodell über llama-server (Standard Qwen3-ASR-1.7B): ein Stück je Anfrage, Sprache aus dem Denkblock."""
    import base64
    plan = [(s, e) for s, e in plan_chunks(duration, silences(wav), max_len=max_len) if e - s >= 0.3]
    url = f'http://127.0.0.1:{port}'
    proc = subprocess.Popen([str(LLAMA_CPP_SERVER), '-m', str(model or QWEN_GGUF), '--mmproj', str(mmproj or QWEN_PROJ),
                             '--host', '127.0.0.1', '--port', str(port), *LLAMA_GPU, '-c', '8192', '-np', '1', *extra],
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        for _ in range(180):
            try:
                if json.loads(urllib.request.urlopen(url + '/health', timeout=2).read()).get('status') == 'ok':
                    break
            except Exception:
                if proc.poll() is not None:
                    raise RuntimeError('llama-server beendet sich beim Start')
                time.sleep(1)
        out, langs = [], {}
        for s, e in plan:
            body = json.dumps(asr_payload(base64.b64encode(wav_slice(wav, s, e)).decode(), prompt)).encode()
            req = urllib.request.Request(url + '/v1/chat/completions', data=body, headers={'Content-Type': 'application/json'})
            with urllib.request.urlopen(req, timeout=600) as r:
                msg = json.loads(r.read())['choices'][0]['message']
            code = qwen_reasoning_language(msg.get('reasoning_content'))
            langs[code] = langs.get(code, 0) + 1
            text = str(msg.get('content') or '').strip()
            if text:
                out.append({'start': round(s, 2), 'end': round(e, 2), 'text': text})
        return out, langs, None
    finally:
        proc.terminate()


def mtmd_text(output):
    """Ausgabe von llama-mtmd-cli: Qwen3-ASR schreibt 'language X<asr_text>Text', andere nur Text."""
    lines = [l for l in (output or '').splitlines()
             if not l.startswith(('Transcribing ', 'run_audio_stream:'))]   # Statuszeilen des Streaming-Pfads
    out = '\n'.join(lines).strip()
    if '<asr_text>' in out:
        head, _, text = out.partition('<asr_text>')
        return qwen_reasoning_language(head), text.strip()
    return '?', out


MTMD_CLI = TOOLS / r'llama.cpp-b12816\bin\llama-mtmd-cli.exe'
MTMD = {'model': None, 'mmproj': None, 'prompt': ' '}


def recognize_mtmd(wav, duration, max_len=60.0):
    """Audiomodell über llama-mtmd-cli (Vulkan), ein Aufruf je Stück (llama-server stürzt dort ab)."""
    plan = [(s, e) for s, e in plan_chunks(duration, silences(wav), max_len=max_len) if e - s >= 0.3]
    out, langs = [], {}
    with tempfile.TemporaryDirectory() as tmp:
        f = Path(tmp) / 'c.wav'
        for s, e in plan:
            f.write_bytes(wav_slice(wav, s, e))
            r = run([str(MTMD_CLI), '-m', str(MTMD['model']), '--mmproj', str(MTMD['mmproj']), '--audio', str(f),
                     '-p', MTMD['prompt'], '-ngl', '99', '--temp', '0', '-n', '1024'])
            if r.returncode != 0:
                raise RuntimeError(f'llama-mtmd-cli fehlgeschlagen (Rückgabecode {r.returncode})')
            code, text = mtmd_text(r.stdout)
            langs[code] = langs.get(code, 0) + 1
            if text:
                out.append({'start': round(s, 2), 'end': round(e, 2), 'text': text})
    return out, langs, None


def recognize_voxtral(wav, duration, max_len=120.0, port=8097):
    import base64
    plan = [(s, e) for s, e in plan_chunks(duration, silences(wav), max_len=max_len) if e - s >= 0.3]
    url = f'http://127.0.0.1:{port}'
    proc = subprocess.Popen([str(LLAMA_SERVER), '-m', str(VOXTRAL), '--mmproj', str(VOXTRAL_PROJ), '--host', '127.0.0.1',
                             '--port', str(port), *LLAMA_GPU, '-c', '16384'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        for _ in range(120):
            try:
                if json.loads(urllib.request.urlopen(url + '/health', timeout=2).read()).get('status') == 'ok':
                    break
            except Exception:
                time.sleep(1)
        out = []
        for s, e in plan:
            body = json.dumps(voxtral_payload(base64.b64encode(wav_slice(wav, s, e)).decode())).encode()
            req = urllib.request.Request(url + '/v1/chat/completions', data=body, headers={'Content-Type': 'application/json'})
            with urllib.request.urlopen(req, timeout=600) as r:
                text = voxtral_text(json.loads(r.read())['choices'][0]['message']['content'])
            if text:
                out.append({'start': round(s, 2), 'end': round(e, 2), 'text': text})
        return out, {'voxtral': len(plan)}, None
    finally:
        proc.terminate()


CANARY_PY = TOOLS / r'voiceaffairs-qs\venv-canary\Scripts\python.exe'


def recognize_canary(server, wav, duration, language, max_len=28.0):
    """Canary-1b-v2: Sprache je Stück aus Whisper (Durchgang 1) oder fest vorgegeben."""
    plan = [(s, e) for s, e in plan_chunks(duration, silences(wav), max_len=max_len) if e - s >= 0.3]
    langs = []
    for s, e in plan:
        if language in ('de', 'en'):
            langs.append(language)
        else:
            r = server.transcribe(wav_slice(wav, s, e), 'auto')
            langs.append(CODES.get(r.get('language'), None))
    codes = [g for g in langs]
    for i, c in enumerate(codes):   # fremde Sprache: Nachbar übernehmen, sonst Deutsch
        if c is None:
            codes[i] = next((codes[j] for j in range(i - 1, -1, -1) if codes[j]), None) or \
                       next((codes[j] for j in range(i + 1, len(codes)) if codes[j]), None) or 'de'
    with tempfile.TemporaryDirectory() as tmp:
        items = []
        for i, ((s, e), c) in enumerate(zip(plan, codes)):
            f = Path(tmp) / f'{i:05d}.wav'
            f.write_bytes(wav_slice(wav, s, e))
            items.append({'path': str(f), 'lang': c})
        (Path(tmp) / 'm.json').write_text(json.dumps(items), encoding='utf-8')
        r = run([str(CANARY_PY), str(Path(__file__).with_name('va_canary.py')), str(Path(tmp) / 'm.json'), str(Path(tmp) / 'r.json')])
        if r.returncode != 0:
            raise RuntimeError('Canary fehlgeschlagen: ' + r.stderr[-300:])
        texts = json.loads((Path(tmp) / 'r.json').read_text(encoding='utf-8'))
    counts = {c: codes.count(c) for c in set(codes)}
    return [{'start': round(s, 2), 'end': round(e, 2), 'text': t} for (s, e), t in zip(plan, texts) if t], counts, None


def parse_sherpa(output, expected):
    """JSON-Zeilen von sherpa-onnx-offline in Eingabereihenfolge."""
    texts = [json.loads(l)['text'].strip() for l in output.splitlines() if l.startswith('{') and '"text"' in l]
    if len(texts) != expected:
        raise RuntimeError(f'sherpa-onnx lieferte {len(texts)} statt {expected} Ergebnisse')
    return texts


def nemo_segments(result, offset, max_words=25, gap=0.8):
    """JSON von nemo-speech (NVIDIA NeMo-Speech.cpp) in Abschnitte: Schnitt bei Pause,
    Sprecherwechsel oder max_words Wörtern. Ohne Wortzeiten ein Abschnitt über das Stück."""
    words = [w for w in result.get('words') or [] if str(w.get('word', '')).strip()]
    full = str(result.get('text', '')).split()
    if full and len(words) < 0.9 * len(full):   # Wortzuordnung unvollständig: ganzer Text statt Lücken
        words = []
    if not words:
        text = str(result.get('text', '')).strip()
        if not text:
            return []
        return [{'start': round(offset, 2), 'end': round(offset + float(result.get('duration', 0)), 2), 'text': text}]
    out, cur = [], []

    def flush():
        if cur:
            seg = {'start': round(offset + float(cur[0]['start']), 2), 'end': round(offset + float(cur[-1]['end']), 2),
                   'text': ' '.join(str(w['word']).strip() for w in cur)}
            if cur[0].get('speaker') is not None:
                seg['speaker'] = cur[0]['speaker']
            out.append(seg)
            cur.clear()
    for w in words:
        if cur and (float(w['start']) - float(cur[-1]['end']) > gap or len(cur) >= max_words
                    or w.get('speaker') != cur[-1].get('speaker')):
            flush()
        cur.append(w)
    flush()
    return out


CLEANUP_PROMPT = """Du korrigierst ein automatisch erstelltes Transkript Zeile für Zeile.
Jede Zeile beginnt mit Nummer und senkrechtem Strich, z. B. "3| text".

Regeln:{terms}
- Korrigiere NUR offensichtliche Erkennungsfehler: falsch verstandene Wörter, Rechtschreibung, Groß-/Kleinschreibung, Satzzeichen.
- Behalte den Wortlaut, die Sprache jeder Zeile (Deutsch bleibt Deutsch, Englisch bleibt Englisch) und die Reihenfolge.
- Nichts umformulieren, nichts zusammenfassen, nichts ergänzen, nichts übersetzen, keine Zeilen zusammenlegen oder teilen.
- Ist eine Zeile richtig, gib sie unverändert zurück.

Antworte AUSSCHLIESSLICH mit genau denselben Zeilennummern im selben Format."""


def cleanup_input(segments):
    return '\n'.join(f'{i}| {s["text"]}' for i, s in enumerate(segments, 1))


def _overlap(a, b):
    wa, wb = re.findall(r'\w+', a.lower()), re.findall(r'\w+', b.lower())
    if not wa:
        return 1.0
    sb = set(wb)
    return sum(w in sb for w in wa) / len(wa)


def apply_cleanup(segments, answer, min_overlap=0.5):
    """Übernimmt korrigierte Zeilen nur, wenn alle Nummern genau einmal da sind; eine
    Zeile, die zu mehr als der Hälfte aus neuen Wörtern besteht, bleibt im Original."""
    lines = {}
    for line in answer.splitlines():
        m = re.match(r'\s*(\d+)\s*\|\s?(.*)$', line)
        if m:
            lines[int(m.group(1))] = m.group(2).strip()
    if sorted(lines) != list(range(1, len(segments) + 1)):
        return segments
    out = []
    for i, seg in enumerate(segments, 1):
        new = lines[i]
        ok = new and _overlap(seg['text'], new) >= min_overlap and _overlap(new, seg['text']) >= min_overlap
        out.append({**seg, 'text': new} if ok else seg)
    return out


def cleanup(model, segments, terms=None, group=20):
    hint = f'\n- Eigennamen/Fachbegriffe EXAKT so schreiben: {terms}.' if terms else ''
    out = []
    for i in range(0, len(segments), group):
        part = segments[i:i + group]
        out += apply_cleanup(part, ollama_chat(model, CLEANUP_PROMPT.format(terms=hint), cleanup_input(part), temperature=0.0))
    return out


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
PARAKEET_LEN = 28.0


def recognize_parakeet(wav, duration, max_len=28.0):
    """Parakeet v3 (sherpa-onnx, CPU): ein Aufruf für alle Stücke, Sprache erkennt das Modell selbst."""
    plan = [(s, e) for s, e in plan_chunks(duration, silences(wav), max_len=max_len) if e - s >= 0.3]
    with tempfile.TemporaryDirectory() as tmp:
        files = []
        for i, (s, e) in enumerate(plan):
            f = Path(tmp) / f'{i:05d}.wav'
            f.write_bytes(wav_slice(wav, s, e))
            files.append(str(f))
        m = PARAKEET
        texts = []
        for i in range(0, len(files), 8):   # in Gruppen: ein großer Stapel liefert nichts zurück
            batch = files[i:i + 8]
            r = run([str(SHERPA_BIN), f'--tokens={m}\\tokens.txt', f'--encoder={m}\\encoder.int8.onnx',
                     f'--decoder={m}\\decoder.int8.onnx', f'--joiner={m}\\joiner.int8.onnx', '--num-threads=16', *batch])
            try:
                texts += parse_sherpa(r.stdout + r.stderr, len(batch))
            except RuntimeError as e:
                raise RuntimeError(f'{e} (Rückgabecode {r.returncode})') from None
    return [{'start': round(s, 2), 'end': round(e, 2), 'text': t} for (s, e), t in zip(plan, texts) if t], {'parakeet': len(plan)}, None


NEMO_BIN = TOOLS / r'nemo-speech-0.3.0\vulkan\nemo-speech-0.3.0-windows-x86_64-vulkan\bin\nemo-speech.exe'
NEMO = {'model': None, 'language': None, 'instruction': None, 'device': 'vulkan', 'diarize': False, 'options': []}


def recognize_nemo(wav, duration, max_len, groups=None):
    """NVIDIA NeMo-Speech.cpp (Nemotron 3.5 Transcribe oder ASR Streaming): Stücke bis max_len,
    an Stille geschnitten, ein Aufruf je Sprache, Wortzeiten aus dem JSON. Mit `groups`
    (aus whisper_groups) bekommt jedes Stück die Sprache seiner Gruppe als Hinweis."""
    if groups:
        plan = [p for p in chunks_in_groups(groups, silences(wav), max_len=max_len) if p[1] - p[0] >= 0.3]
    else:
        plan = [(s, e, NEMO['language']) for s, e in plan_chunks(duration, silences(wav), max_len=max_len,
                                                                 min_len=min(5.0, max_len / 2)) if e - s >= 0.3]
    segments, langs = [None] * len(plan), {}
    with tempfile.TemporaryDirectory() as tmp:
        for code in sorted({c or '' for _, _, c in plan}):
            src, dst = Path(tmp) / f'in-{code or "x"}', Path(tmp) / f'out-{code or "x"}'
            src.mkdir()
            idx = [i for i, p in enumerate(plan) if (p[2] or '') == code]
            for i in idx:
                (src / f'{i:05d}.wav').write_bytes(wav_slice(wav, plan[i][0], plan[i][1]))
            cmd = [str(NEMO_BIN), 'transcribe', str(src), '--model', str(NEMO['model']), '--backend', NEMO['device'],
                   '-f', 'json', '--word-times', '--output-dir', str(dst), '--force',
                   '--no-batching']   # Stapelbetrieb stürzt bei gemischten Längen ab (GGML_ASSERT ne1 == ne11)
            if code:
                cmd += ['-l', code]
            if NEMO['instruction']:
                cmd += ['--instruction', NEMO['instruction'].replace('{sprache}', {'de': 'German', 'en': 'English'}.get(code, 'as spoken'))]
            if NEMO['diarize']:
                cmd.append('--diarize')
            for opt in NEMO['options']:   # z. B. streaming.rnnt_right_context=-1 → --asr.streaming.rnnt_right_context -1
                key, _, value = opt.partition('=')
                cmd += [f'--asr.{key}', value]
            r = run(cmd)
            if r.returncode != 0:
                raise RuntimeError(f'nemo-speech fehlgeschlagen (Rückgabecode {r.returncode}): ' + r.stderr[-300:])
            for i in idx:
                f = dst / f'{i:05d}.json'
                if not f.exists():
                    raise RuntimeError(f'nemo-speech: Ergebnis für Stück {i} fehlt')
                res = json.loads(f.read_text(encoding='utf-8'))
                langs[code or '?'] = langs.get(code or '?', 0) + 1
                segments[i] = nemo_segments(res, plan[i][0])
    return [x for seg in segments for x in seg], langs, None


QWEN_PY = TOOLS / r'voiceaffairs-qs\venv-qwen\Scripts\python.exe'
QWEN_NAMES = {'de': 'German', 'en': 'English'}


def qwen_code(name):
    return {v.lower(): k for k, v in QWEN_NAMES.items()}.get(str(name).lower(), '?') if name else '?'


def qwen_language(code):
    return QWEN_NAMES.get(code)


def recognize_qwen(wav, duration, language, max_len=28.0, groups=None):
    """Qwen3-ASR-1.7B (CPU, eigene venv): Stücke bis max_len, Sprache je Stück vom Modell
    oder mit `groups` fest aus der Sprachgruppe."""
    if groups:
        plan3 = [p for p in chunks_in_groups(groups, silences(wav), max_len=max_len) if p[1] - p[0] >= 0.3]
    else:
        plan3 = [(s, e, language) for s, e in plan_chunks(duration, silences(wav), max_len=max_len) if e - s >= 0.3]
    plan = [(s, e) for s, e, _ in plan3]
    with tempfile.TemporaryDirectory() as tmp:
        items = []
        for i, (s, e) in enumerate(plan):
            f = Path(tmp) / f'{i:05d}.wav'
            f.write_bytes(wav_slice(wav, s, e))
            items.append({'path': str(f), 'lang': qwen_language(plan3[i][2])})
        (Path(tmp) / 'm.json').write_text(json.dumps(items), encoding='utf-8')
        r = run([str(QWEN_PY), str(Path(__file__).with_name('va_qwen.py')), str(Path(tmp) / 'm.json'), str(Path(tmp) / 'r.json')])
        if r.returncode != 0:
            raise RuntimeError('Qwen3-ASR fehlgeschlagen: ' + r.stderr[-300:])
        res = json.loads((Path(tmp) / 'r.json').read_text(encoding='utf-8'))
    langs = {}
    for x in res:
        c = qwen_code(x.get('language'))
        langs[c] = langs.get(c, 0) + 1
    return [{'start': round(s, 2), 'end': round(e, 2), 'text': x['text']} for (s, e), x in zip(plan, res) if x['text']], langs, None


def whisper_groups(server, wav, duration):
    """Nur Spracherkennung: Whisper je Stück bis 28 s, dann Abschnitte gleicher Sprache (bis 600 s)."""
    plan, per_chunk = [], []
    for start, end in plan_chunks(duration, silences(wav)):
        if end - start < 0.3:
            continue
        r = server.transcribe(wav_slice(wav, start, end), 'auto')
        plan.append((start, end))
        per_chunk.append(r.get('language') or r.get('detected_language') or '?')
    return group_by_language(plan, per_chunk)


CANARY180 = TOOLS / r'stt\canary180\sherpa-onnx-nemo-canary-180m-flash-en-es-de-fr'


def recognize_canary180(wav, duration, language, max_len=28.0, groups=None):
    """Canary-180m-flash (sherpa-onnx, CPU): Sprache fest oder aus den Whisper-Gruppen, Gruppen zu 8 Dateien."""
    if groups:
        plan = [p for p in chunks_in_groups(groups, silences(wav), max_len=max_len) if p[1] - p[0] >= 0.3]
    else:
        plan = [(s, e, language if language in ('de', 'en') else 'de')
                for s, e in plan_chunks(duration, silences(wav), max_len=max_len) if e - s >= 0.3]
    texts, m = [''] * len(plan), CANARY180
    with tempfile.TemporaryDirectory() as tmp:
        for code in sorted({c for _, _, c in plan}):
            idx = [i for i, p in enumerate(plan) if p[2] == code]
            files = []
            for i in idx:
                f = Path(tmp) / f'{i:05d}.wav'
                f.write_bytes(wav_slice(wav, plan[i][0], plan[i][1]))
                files.append(str(f))
            for j in range(0, len(files), 8):
                batch = files[j:j + 8]
                r = run([str(SHERPA_BIN), f'--tokens={m}\\tokens.txt', f'--canary-encoder={m}\\encoder.onnx',
                         f'--canary-decoder={m}\\decoder.onnx', f'--canary-src-lang={code}', f'--canary-tgt-lang={code}',
                         '--canary-use-pnc=true', '--num-threads=16', *batch])
                try:
                    for i, t in zip(idx[j:j + 8], parse_sherpa(r.stdout + r.stderr, len(batch))):
                        texts[i] = t
                except RuntimeError as e:
                    raise RuntimeError(f'{e} (Rückgabecode {r.returncode})') from None
    counts = {c: sum(1 for p in plan if p[2] == c) for c in {p[2] for p in plan}}
    return [{'start': round(s, 2), 'end': round(e, 2), 'text': t} for (s, e, _), t in zip(plan, texts) if t], counts, None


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


GROUP_SERVER = None


def groups_for(wav, duration):
    """Sprachgruppen aus Whisper, wenn --sprachgruppen gesetzt ist; Whisper wird danach beendet (GPU frei)."""
    if not GROUP_SERVER:
        return None
    srv = WhisperServer(GROUP_SERVER['port'], model=GROUP_SERVER['model'])
    try:
        return whisper_groups(srv, wav, duration)
    finally:
        srv.close()


def process(path, out_dir, server, model, language, grouped=False, context=False):
    t0 = time.monotonic()
    with tempfile.TemporaryDirectory() as tmp:
        wav = Path(tmp) / 'a.wav'
        decode(path, wav)
        with wave.open(str(wav), 'rb') as w:
            duration = w.getnframes() / RATE
        if isinstance(server, tuple) and server[0] == 'canary':
            segments, langs, second_pass = recognize_canary(server[1], wav, duration, language)
        elif server == 'canary180':
            segments, langs, second_pass = recognize_canary180(wav, duration, language, PARAKEET_LEN, groups_for(wav, duration))
        elif server == 'mtmd':
            segments, langs, second_pass = recognize_mtmd(wav, duration, PARAKEET_LEN)
        elif server == 'llama':
            segments, langs, second_pass = recognize_qwen_gpu(wav, duration, PARAKEET_LEN, model=MTMD['model'],
                                                              mmproj=MTMD['mmproj'], prompt=MTMD['prompt'].strip() or None,
                                                              extra=('--jinja', '--reasoning-budget', '0'))
        elif server == 'qwen-gpu':
            segments, langs, second_pass = recognize_qwen_gpu(wav, duration, PARAKEET_LEN)
        elif server == 'qwen':
            segments, langs, second_pass = recognize_qwen(wav, duration, language, PARAKEET_LEN, groups_for(wav, duration))
        elif server == 'nemo':
            segments, langs, second_pass = recognize_nemo(wav, duration, PARAKEET_LEN, groups_for(wav, duration))
        elif server == 'voxtral':
            segments, langs, second_pass = recognize_voxtral(wav, duration, PARAKEET_LEN)
        elif server is None:
            segments, langs, second_pass = recognize_parakeet(wav, duration, PARAKEET_LEN)
        else:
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
    ap.add_argument('--motor', choices=['whisper', 'parakeet', 'voxtral', 'canary', 'nemo', 'qwen', 'qwen-gpu', 'mtmd', 'llama', 'canary180'], default='whisper')
    ap.add_argument('--nemo-modell', help='GGUF für --motor nemo (Transcribe: Decoder, Encoder liegt daneben)')
    ap.add_argument('--nemo-sprache', default=None, help='z. B. de-DE oder auto; ohne Angabe erkennt das Modell selbst')
    ap.add_argument('--nemo-anweisung', default=None, help='eigene Anweisung (nur Transcribe)')
    ap.add_argument('--nemo-geraet', default='vulkan', choices=['vulkan', 'cpu'])
    ap.add_argument('--nemo-sprecher', action='store_true', help='Sprecher kennzeichnen (--diarize)')
    ap.add_argument('--nemo-option', action='append', default=[], help='ASR-Einstellung SCHLUESSEL=WERT, mehrfach')
    ap.add_argument('--nur-bereinigen', action='store_true', help='Dateien sind fertige JSON-Transkripte; nur Bereinigungslauf')
    ap.add_argument('--stueck-s', type=float, default=28.0, help='Höchstlänge der Stücke (Parakeet)')
    ap.add_argument('--llama-server', default=None, help='anderer llama-server für voxtral/qwen-gpu')
    ap.add_argument('--mtmd-modell')
    ap.add_argument('--mtmd-mmproj')
    ap.add_argument('--mtmd-prompt', default=' ')
    ap.add_argument('--sprachgruppen', action='store_true', help='Sprache je Abschnitt aus Whisper (nemo/qwen)')
    ap.add_argument('--llama-cpu', action='store_true', help='llama-server ganz auf der CPU')
    ap.add_argument('dateien', nargs='+')
    a = ap.parse_args()
    out = Path(a.ausgabe)
    out.mkdir(parents=True, exist_ok=True)
    global PARAKEET_LEN, LLAMA_SERVER, LLAMA_CPP_SERVER, LLAMA_GPU
    PARAKEET_LEN = a.stueck_s
    if a.llama_server:
        LLAMA_SERVER = LLAMA_CPP_SERVER = Path(a.llama_server)
    global GROUP_SERVER
    if a.sprachgruppen:
        GROUP_SERVER = {'port': a.port, 'model': a.whisper_modell}
    if a.llama_cpu:
        LLAMA_GPU = ['-ngl', '0', '--no-mmproj-offload']
    if a.nur_bereinigen:
        for f in a.dateien:
            stored = json.loads(Path(f).read_text(encoding='utf-8'))
            t = time.monotonic()
            stored['segments'] = cleanup(a.modell, stored['segments'])
            stored['rawText'] = ' '.join(x['text'] for x in stored['segments'])
            stored.setdefault('timings', {})['cleanup'] = time.monotonic() - t
            (out / Path(f).name).write_text(json.dumps(stored, ensure_ascii=False, indent=1), encoding='utf-8')
            print(json.dumps({'datei': Path(f).stem, 'bereinigung_s': round(time.monotonic() - t)}), flush=True)
        return
    if a.motor == 'nemo':
        NEMO.update(model=a.nemo_modell, language=a.nemo_sprache, instruction=a.nemo_anweisung,
                    device=a.nemo_geraet, diarize=a.nemo_sprecher, options=a.nemo_option)
        for f in a.dateien:
            process(f, out, 'nemo', None if a.ohne_protokoll else a.modell, a.sprache)
        return
    if a.motor in ('mtmd', 'llama'):
        MTMD.update(model=a.mtmd_modell, mmproj=a.mtmd_mmproj, prompt=a.mtmd_prompt)
    if a.motor in ('qwen', 'qwen-gpu', 'mtmd', 'llama', 'canary180'):
        for f in a.dateien:
            process(f, out, a.motor, None if a.ohne_protokoll else a.modell, a.sprache)
        return
    if a.motor in ('parakeet', 'voxtral'):
        for f in a.dateien:
            process(f, out, None if a.motor == 'parakeet' else 'voxtral', None if a.ohne_protokoll else a.modell, a.sprache)
        return
    if a.motor == 'canary':
        srv = None if a.sprache in ('de', 'en') else WhisperServer(a.port, model=a.whisper_modell)
        try:
            for f in a.dateien:
                process(f, out, ('canary', srv), None if a.ohne_protokoll else a.modell, a.sprache)
        finally:
            if srv:
                srv.close()
        return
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
