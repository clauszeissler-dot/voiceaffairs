"""A-033: Qwen3-ASR-1.7B (qwen-asr, eigene venv, CPU) für eine Liste von Tonstücken.

Aufruf: venv-qwen\\Scripts\\python va_qwen.py <manifest.json> <ergebnis.json>
manifest: [{"path": "<wav>", "lang": "German"|"English"|null}]
Ergebnis: [{"text": ..., "language": ...}] in gleicher Reihenfolge.
"""
import json
import os
import sys
from pathlib import Path

MODEL_DIR = Path(os.environ.get('QWEN_MODEL_DIR', r'C:\MiniPC-Tools\models\qwen3-asr-1.7b'))


def main(manifest, result, batch=8):
    import torch
    from qwen_asr import Qwen3ASRModel
    torch.set_num_threads(16)
    model = Qwen3ASRModel.from_pretrained(str(MODEL_DIR), dtype=torch.float32, device_map='cpu', max_new_tokens=512)
    items = json.loads(Path(manifest).read_text(encoding='utf-8'))
    out = []
    for i in range(0, len(items), batch):
        part = items[i:i + batch]
        res = model.transcribe(audio=[p['path'] for p in part], language=[p['lang'] for p in part])
        out += [{'text': str(r.text).strip(), 'language': r.language} for r in res]
    Path(result).write_text(json.dumps(out, ensure_ascii=False), encoding='utf-8')


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
