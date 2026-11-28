"""A-033/A-034: Vorschaltdienst am Mini-PC vor whisper-server (OpenAI-kompatibel).

- Kurze Stücke (Diktat) oder Anfragen mit fester Sprache gehen unverändert an die Diktat-Instanz.
- Lange Stücke ohne feste Sprache (Mitschnitt-Fenster der App) bekommen Variante F:
  Sprache je Stück bis 28 s erkennen, dann jeden Abschnitt gleicher Sprache am Stück mit fester Sprache
  erkennen. Das läuft auf einer eigenen Instanz, damit ein Diktat nie hinter einem Mitschnitt wartet.

Bindet nur 127.0.0.1; erreichbar ist er ausschließlich über `tailscale serve`. Protokolliert nur Weg,
Dauer und Status, nie Text oder Ton. Temporäre Tondateien werden nach jeder Anfrage gelöscht.
"""
import argparse
import io
import json
import sys
import tempfile
import time
import urllib.error
import urllib.request
import wave
from email.parser import BytesParser
from email.policy import HTTP
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import va_worker as w

PATH = '/v1/audio/transcriptions'
SHORT_LIMIT = 60.0            # Sekunden; darunter immer direkt (Diktat)
MAX_BODY = 64 * 1024 * 1024   # 600 s Ton als 16-kHz-WAV sind ~19 MB
DIRECT = 'http://127.0.0.1:8178'
LONG = 'http://127.0.0.1:8179'


# ---------------------------------------------------------------- reine Logik

def route(duration, language):
    if language and language != 'auto':
        return 'direkt'
    return 'direkt' if duration <= SHORT_LIMIT else 'abschnitte'


def parse_multipart(ctype, body):
    if not ctype or not ctype.lower().startswith('multipart/form-data'):
        raise ValueError('multipart/form-data erwartet')
    msg = BytesParser(policy=HTTP).parsebytes(
        b'Content-Type: ' + ctype.encode('latin-1') + b'\r\n\r\n' + body)
    if not msg.is_multipart():
        raise ValueError('kein Multipart-Rumpf')
    fields, data = {}, None
    for part in msg.iter_parts():
        name = part.get_param('name', header='content-disposition')
        if not name:
            continue
        payload = part.get_payload(decode=True) or b''
        if name == 'file':
            data = payload
        else:
            fields[name] = payload.decode('utf-8', 'replace')
    if data is None:
        raise ValueError('Datei fehlt')
    return fields, data


def wav_seconds(data):
    try:
        with wave.open(io.BytesIO(data), 'rb') as f:
            return f.getnframes() / f.getframerate()
    except (wave.Error, EOFError) as e:
        raise ValueError('kein WAV') from e


def merge(parts, duration):
    """parts: [(Versatz in s, verbose_json-Antwort)] → eine verbose_json-Antwort für das ganze Fenster."""
    segments, first_lang = [], None
    for offset, r in parts:
        first_lang = first_lang or r.get('language')
        for s in w._segments(r, offset):
            segments.append({'id': len(segments), **s})
    return {'task': 'transcribe', 'language': first_lang or 'unknown', 'duration': duration,
            'text': ' '.join(s['text'] for s in segments), 'segments': segments}


# ---------------------------------------------------------------- Ablauf

def ask(base, wav_bytes, language):
    return w.post_multipart(base + PATH, {'response_format': 'verbose_json', 'language': language,
                                          'temperature': '0.0'}, wav_bytes)


def sections(base, data, duration):
    """Variante F für ein Fenster. Gibt (Antwort, Anzahl Abschnitte) zurück."""
    with tempfile.TemporaryDirectory() as tmp:
        wav = Path(tmp) / 'a.wav'
        wav.write_bytes(data)
        plan, langs = [], []
        for start, end in w.plan_chunks(duration, w.silences(wav)):
            if end - start < 0.3:
                continue
            r = ask(base, w.wav_slice(wav, start, end), 'auto')
            plan.append((start, end))
            langs.append(r.get('language') or '?')
        groups = w.group_by_language(plan, langs) if plan else []
        parts = [(g0, ask(base, w.wav_slice(wav, g0, g1), code)) for g0, g1, code in groups]
    return merge(parts, duration), len(groups)


def forward(base, ctype, body):
    req = urllib.request.Request(base + PATH, data=body, headers={'Content-Type': ctype})
    with urllib.request.urlopen(req, timeout=600) as r:
        return r.status, r.read()


def log(**kv):
    print(json.dumps({'zeit': time.strftime('%Y-%m-%dT%H:%M:%S'), **kv}), flush=True)


class Handler(BaseHTTPRequestHandler):
    server_version = 'va-proxy'
    sys_version = ''

    def log_message(self, *args):  # Standardprotokoll enthält Pfade/Adressen; eigenes, sparsames Protokoll
        pass

    def reply(self, status, body, ctype='application/json'):
        self.send_response(status)
        self.send_header('Content-Type', ctype)
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def error(self, status, message):
        self.reply(status, json.dumps({'error': {'message': message}}).encode())

    def do_GET(self):
        if self.path == '/':
            return self.reply(200, b'{"status":"ok"}')
        self.error(404, 'nicht gefunden')

    def do_POST(self):
        t0 = time.monotonic()
        if self.path.split('?')[0] != PATH:
            return self.error(404, 'nicht gefunden')
        try:
            length = int(self.headers.get('Content-Length') or 0)
        except ValueError:
            length = 0
        if length <= 0 or length > MAX_BODY:
            return self.error(413 if length > MAX_BODY else 411, 'Länge fehlt oder zu groß')
        body = self.rfile.read(length)
        ctype = self.headers.get('Content-Type', '')
        try:
            fields, data = parse_multipart(ctype, body)
            duration = wav_seconds(data)
        except ValueError as e:
            log(weg='abgelehnt', grund=str(e))
            return self.error(400, str(e))
        way = route(duration, fields.get('language'))
        try:
            if way == 'direkt':
                status, out = forward(DIRECT, ctype, body)
                n = None
            else:
                result, n = sections(LONG, data, duration)
                if fields.get('response_format', 'json') == 'verbose_json':
                    out = json.dumps(result, ensure_ascii=False).encode('utf-8')
                else:
                    out = json.dumps({'text': result['text']}, ensure_ascii=False).encode('utf-8')
                status = 200
        except (urllib.error.URLError, OSError, RuntimeError, ValueError) as e:
            log(weg=way, ton_s=round(duration, 1), status=502, fehler=type(e).__name__)
            return self.error(502, 'Erkennung fehlgeschlagen')
        log(weg=way, ton_s=round(duration, 1), abschnitte=n, status=status, dauer_s=round(time.monotonic() - t0, 2))
        self.reply(status, out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--port', type=int, default=8180)
    args = ap.parse_args()
    srv = ThreadingHTTPServer(('127.0.0.1', args.port), Handler)
    log(start=args.port)
    srv.serve_forever()


if __name__ == '__main__':
    sys.exit(main())
