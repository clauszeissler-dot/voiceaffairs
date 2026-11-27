"""A-030: QS-Lauf. Schickt vorhandene Aufnahmen durch den App-Ablauf (Prüfmodus) und
wertet aus: Zeiten je Stufe, Abweichung zum Vorlauf, zu Wispr, Sprachanteil. Nur Zahlen.

Aufruf: python3 tools/qs_lauf.py <pruefsatz.json> <ausgabeordner> [--nur-auswerten]
pruefsatz.json: [{"datei": "<m4a>", "vorlauf": "<json>", "wispr": "<refined.ndjson>"|null}]
"""
import json
import re
import statistics
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from asr_compare import compare, words, PHRASES  # noqa: E402

APP = sorted(Path.home().glob('Library/Developer/Xcode/DerivedData/FlowLokal-*/Build/Products/Release/VoiceAffAIrs.app'))
EN = set('the and you to is that we it of in this for have what are can they with i so my but not be'.split())
DE = set('der die das und ich ist nicht wir sie es zu den mit ein auch auf für dass so'.split())
FENSTER = 300


def englischanteil(text):
    ws = re.findall(r"[a-zäöüß']+", text.lower())
    e, d = sum(w in EN for w in ws), sum(w in DE for w in ws)
    return round(100 * e / (e + d)) if e + d else 0


def segmente(stored):
    return [(float(s.get('start', 0)), float(s.get('end', 0)), str(s.get('text', ''))) for s in stored.get('segments') or []]


def text(stored):
    return ' '.join(t for _, _, t in segmente(stored))


def wispr_zeilen(path):
    out = []
    for line in open(path, encoding='utf-8'):
        d = json.loads(line)
        if 'text' in d and 'timestamp' in d:
            p = [int(x) for x in d['timestamp'].split(':')]
            out.append((p[0] * 60 + p[1] if len(p) == 2 else p[0] * 3600 + p[1] * 60 + p[2], d['text']))
    return out


def versatz(ref, app):
    """Median aus (Referenzzeit - App-Zeit) über Segmente mit >= 6 Wörtern und >= 60 % Überdeckung."""
    sets = [(t, set(words(x))) for t, x in ref]
    offsets = []
    for start, _, t in app:
        ws = set(words(t))
        if len(ws) < 6:
            continue
        best = max(sets, key=lambda s: len(ws & s[1]) / len(ws))
        if len(ws & best[1]) / len(ws) >= 0.6:
            offsets.append(best[0] - start)
    return (statistics.median(offsets), len(offsets)) if offsets else (None, 0)


def laufvergleich(vorlauf, neu):
    r = compare(text(vorlauf), text(neu))
    return {'abweichung_zum_vorlauf_%': r['wortfehlerrate'], 'rohtext_identisch': vorlauf.get('rawText') == neu.get('rawText')}


def wispr_vergleich(ref_path, stored):
    ref, app = wispr_zeilen(ref_path), segmente(stored)
    off, treffer = versatz(ref, app)
    if off is None:
        return {'wispr_versatz_s': None}
    end = max(e for _, e, _ in app)
    rows, t = [], max(0, off)
    while t < min(ref[-1][0], off + end):
        r_txt = ' '.join(x for ts, x in ref if t <= ts < t + FENSTER)
        a_txt = ' '.join(x for s, _, x in app if t <= s + off < t + FENSTER)
        c = compare(r_txt, a_txt)
        rows.append({'ab_min': round((t - off) / 60, 1), 'abweichung_%': c['wortfehlerrate'], 'fehlend': c['fehlend'],
                     'en_wispr_%': englischanteil(r_txt), 'en_app_%': englischanteil(a_txt), 'woerter': c['woerter_referenz']})
        t += FENSTER
    de = [r for r in rows if r['en_wispr_%'] < 25]
    en = [r for r in rows if r['en_wispr_%'] >= 75]
    gew = lambda rs: round(sum(r['abweichung_%'] * r['woerter'] for r in rs) / max(sum(r['woerter'] for r in rs), 1), 1)
    return {'wispr_versatz_s': round(off, 1), 'wispr_treffer': treffer, 'abweichung_deutsch_%': gew(de),
            'abweichung_englisch_%': gew(en), 'abweichung_gesamt_%': gew(rows),
            'englischanteil_app_in_englisch_%': round(statistics.mean([r['en_app_%'] for r in en])) if en else None,
            'fenster': rows}


def auswerten(eintrag, ausgabe):
    name = Path(eintrag['datei']).stem
    neu = json.loads((ausgabe / f'{name}.json').read_text())
    r = {'datei': name, 'zeiten': neu.get('timings'), 'floskeln': sum(len(re.findall(p, text(neu), re.I)) for p in PHRASES),
         'woerter': len(words(text(neu))), 'zusammenfassung_zeichen': len(neu.get('formattedText') or '')}
    if eintrag.get('vorlauf') and Path(eintrag['vorlauf']).exists():
        r.update(laufvergleich(json.loads(Path(eintrag['vorlauf']).read_text()), neu))
    if eintrag.get('wispr'):
        r.update(wispr_vergleich(eintrag['wispr'], neu))
    return r


def main(pruefsatz, ausgabe, nur_auswerten=False):
    satz = json.loads(Path(pruefsatz).read_text())
    ausgabe = Path(ausgabe)
    ausgabe.mkdir(parents=True, exist_ok=True)
    if not nur_auswerten:
        if not APP:
            sys.exit('Release-Build fehlt (xcodebuild -configuration Release)')
        binary = APP[-1] / 'Contents/MacOS/VoiceAffAIrs'
        subprocess.run([str(binary), '--qs-lauf', str(ausgabe), *[e['datei'] for e in satz]], check=True)
    ergebnisse = [auswerten(e, ausgabe) for e in satz]
    lauf = ausgabe / 'lauf.json'
    gesamt = {'lauf': json.loads(lauf.read_text()) if lauf.exists() else None, 'dateien': ergebnisse}
    (ausgabe / 'auswertung.json').write_text(json.dumps(gesamt, ensure_ascii=False, indent=1))
    for r in ergebnisse:
        kurz = {k: v for k, v in r.items() if k != 'fenster'}
        print(json.dumps(kurz, ensure_ascii=False))


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2], '--nur-auswerten' in sys.argv)
