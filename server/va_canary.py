"""A-033: Canary-1b-v2 (onnx-asr, eigene venv) für eine Liste von Tonstücken.

Aufruf: venv-canary\\Scripts\\python va_canary.py <manifest.json> <ergebnis.json>
manifest: [{"path": "<wav>", "lang": "de"|"en"}] – Ergebnis: Liste der Texte in gleicher Reihenfolge.
"""
import json
import sys
from pathlib import Path

MODEL_DIR = Path(r'C:\MiniPC-Tools\models\canary-1b-v2')


def main(manifest, result):
    import onnx_asr
    model = onnx_asr.load_model('nemo-canary-1b-v2', MODEL_DIR, quantization='int8')
    items = json.loads(Path(manifest).read_text(encoding='utf-8'))
    texts = [str(model.recognize(i['path'], language=i['lang'], target_language=i['lang'], pnc=True)).strip() for i in items]
    Path(result).write_text(json.dumps(texts, ensure_ascii=False), encoding='utf-8')


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
