"""A-017: compare VoiceAffAIrs transcripts with existing course transcripts. Local, numbers only.

Usage: python3 tools/asr_compare.py <auswahl.json> <Recordings folder>
auswahl.json: list of [video, reference.txt, kind, seconds]; clip i is "TEST i.m4a" with sidecar "TEST i.json".
"""
import json
import re
import sys
from pathlib import Path

PHRASES = (r'untertitel\w*\s+(des|im auftrag|von|der)\b', r'amara\.org', r'vielen dank f(ü|ue)rs? zuschauen', r'\*\s*musik\s*\*')
MARKS = re.compile(r'\[\d+:\d+(:\d+)?\]|\b(sprecher\s*\d+|them|you)\s*:', re.I)


def words(text):
    text = MARKS.sub(' ', text).lower()
    return re.findall(r'[a-zäöüß0-9]+', text)


def compare(reference, hypothesis):
    ref, hyp = words(reference), words(hypothesis)
    prev = [(j, 0, j, 0) for j in range(len(hyp) + 1)]  # cost, substitutions, insertions, deletions
    for i, r in enumerate(ref, 1):
        cur = [(i, 0, 0, i)]
        for j, h in enumerate(hyp, 1):
            if r == h:
                cur.append(prev[j - 1])
                continue
            s, ins, dele = prev[j - 1], cur[j - 1], prev[j]
            best = min(s[0], ins[0], dele[0])
            if s[0] == best:
                cur.append((best + 1, s[1] + 1, s[2], s[3]))
            elif ins[0] == best:
                cur.append((best + 1, ins[1], ins[2] + 1, ins[3]))
            else:
                cur.append((best + 1, dele[1], dele[2], dele[3] + 1))
        prev = cur
    cost, sub, ins, dele = prev[-1]
    return {'woerter_referenz': len(ref), 'woerter_app': len(hyp), 'wortfehlerrate': round(100 * cost / max(len(ref), 1), 1),
            'ersetzt': sub, 'eingefuegt': ins, 'fehlend': dele,
            'floskeln': sum(len(re.findall(p, hypothesis, re.I)) for p in PHRASES)}


def hypothesis(stored):
    segments = [str(s.get('text', '')).strip() for s in stored.get('segments') or []]
    return ' '.join(t for t in segments if t) or stored.get('rawText', '')


def main(selection, folder):
    rows = []
    for i, (video, reference, kind, seconds) in enumerate(json.loads(Path(selection).read_text()), 1):
        sidecar = Path(folder) / f'TEST {i}.json'
        if not sidecar.exists():
            print(json.dumps({'clip': i, 'fehlt': True}))
            continue
        stored = json.loads(sidecar.read_text())
        ref = (Path('/Users/kiaffairs/Desktop/Schulungen') / reference).read_text(errors='ignore')
        row = {'clip': i, 'referenz': kind, 'dauer_soll_s': round(seconds), 'dauer_app_s': round(stored.get('duration', 0)),
               **compare(ref, hypothesis(stored))}
        rows.append(row)
        print(json.dumps(row))
    if rows:
        total = sum(r['woerter_referenz'] for r in rows)
        errors = sum(r['ersetzt'] + r['eingefuegt'] + r['fehlend'] for r in rows)
        print(json.dumps({'gesamt_wortfehlerrate': round(100 * errors / total, 1), 'floskeln': sum(r['floskeln'] for r in rows), 'clips': len(rows)}))


if __name__ == '__main__':
    main(*sys.argv[1:3])
