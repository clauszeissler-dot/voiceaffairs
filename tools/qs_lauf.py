"""A-030: QS-Lauf. Schickt vorhandene Aufnahmen durch den App-Ablauf (Prüfmodus) und
wertet aus: Zeiten je Stufe, Abweichung zum Vorlauf, zu Wispr, Sprachanteil. Nur Zahlen.

Aufruf: python3 tools/qs_lauf.py <pruefsatz.json> <ausgabeordner> [--nur-auswerten] [-schluessel wert …]
Einstellungen wie `-fileTranscriptionLanguage dictation` gehen als Argument-Domäne an die App
(nur für diesen Lauf, nicht gespeichert).
pruefsatz.json: [{"datei": "<m4a>", "vorlauf": "<json>", "wispr": "<refined.ndjson>"|null}]
"""
import json
import re
import statistics
import difflib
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


def fenster_abgleich(ref, app, versatz, laenge=FENSTER):
    """Gleicht den ganzen Text auf einmal ab und verteilt die Fehler danach auf Fenster
    der Referenzzeit. So verschieben Segmente an Fenstergrenzen nichts.
    Fehler = ersetzt + fehlend + eingefügt (wie Wortfehlerrate)."""
    r_tok = [(t, w) for t, x in ref for w in words(x)]
    a_tok = [w for _, _, x in app for w in words(x)]
    idx = lambda i: int((r_tok[min(i, len(r_tok) - 1)][0] - versatz) // laenge) if r_tok else 0
    fenster = {}
    def f(i):
        return fenster.setdefault(idx(i), {'woerter': 0, 'fehler': 0, 'fehlend': 0, 'ref': [], 'app': []})
    for i, (_, w) in enumerate(r_tok):
        f(i)['woerter'] += 1
        f(i)['ref'].append(w)
    sm = difflib.SequenceMatcher(a=[w for _, w in r_tok], b=a_tok, autojunk=False)
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        ziel = f(i1 if i1 < len(r_tok) else len(r_tok) - 1)
        ziel['app'].extend(a_tok[j1:j2])
        if tag == 'equal':
            continue
        n_ref, n_app = i2 - i1, j2 - j1
        ziel['fehler'] += max(n_ref, n_app)
        ziel['fehlend'] += max(0, n_ref - n_app)
    out = []
    for k in sorted(fenster):
        v = fenster[k]
        out.append({'ab_min': round(k * laenge / 60, 1), 'woerter': v['woerter'], 'fehler': v['fehler'],
                    'fehlend': v['fehlend'], 'abweichung_%': round(100 * v['fehler'] / max(v['woerter'], 1), 1),
                    'en_wispr_%': englischanteil(' '.join(v['ref'])), 'en_app_%': englischanteil(' '.join(v['app']))})
    return out


def laufvergleich(vorlauf, neu):
    r = compare(text(vorlauf), text(neu))
    return {'abweichung_zum_vorlauf_%': r['wortfehlerrate'], 'rohtext_identisch': vorlauf.get('rawText') == neu.get('rawText')}


def feine_segmente(app, max_s=30.0, woerter=12):
    """Teilt Segmente über max_s Sekunden anteilig nach Wortposition (für den Versatz-Abgleich)."""
    out = []
    for start, end, text in app:
        ws = text.split()
        if end - start <= max_s or len(ws) <= woerter:
            out.append((start, end, text))
            continue
        n = len(ws)
        for i in range(0, n, woerter):
            j = min(n, i + woerter)
            out.append((start + (end - start) * i / n, start + (end - start) * j / n, ' '.join(ws[i:j])))
    return out


def wispr_vergleich(ref_path, stored):
    ref, app = wispr_zeilen(ref_path), feine_segmente(segmente(stored))
    off, treffer = versatz(ref, app)
    if off is None:
        return {'wispr_versatz_s': None}
    end = max(e for _, e, _ in app)
    ref = [(t, x) for t, x in ref if off <= t <= off + end]
    rows = fenster_abgleich(ref, app, off)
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


def main(pruefsatz, ausgabe, nur_auswerten=False, app_args=()):
    satz = json.loads(Path(pruefsatz).read_text())
    ausgabe = Path(ausgabe)
    ausgabe.mkdir(parents=True, exist_ok=True)
    if not nur_auswerten:
        if not APP:
            sys.exit('Release-Build fehlt (xcodebuild -configuration Release)')
        binary = APP[-1] / 'Contents/MacOS/VoiceAffAIrs'
        subprocess.run([str(binary), '--qs-lauf', str(ausgabe), *[e['datei'] for e in satz], *app_args], check=True)
    ergebnisse = [auswerten(e, ausgabe) for e in satz]
    lauf = ausgabe / 'lauf.json'
    gesamt = {'lauf': json.loads(lauf.read_text()) if lauf.exists() else None, 'app_args': list(app_args), 'dateien': ergebnisse}
    (ausgabe / 'auswertung.json').write_text(json.dumps(gesamt, ensure_ascii=False, indent=1))
    for r in ergebnisse:
        kurz = {k: v for k, v in r.items() if k != 'fenster'}
        print(json.dumps(kurz, ensure_ascii=False))


if __name__ == '__main__':
    rest = sys.argv[3:]
    main(sys.argv[1], sys.argv[2], '--nur-auswerten' in rest, [a for a in rest if a != '--nur-auswerten'])
