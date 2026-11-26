"""Rebrand the shout. fork as VoiceAffAIrs (A-002..A-005).

Run after every merge from upstream (LiLoLama/shout):
    python3 tools/rebrand.py          # apply, then report what is left
    python3 tools/rebrand.py --check  # exit 1 if original branding or update feed is present

Kept on purpose: links to the original repository (GPL credit) and internal
identifiers such as notification names ("shout.startDictation"), file names
("shout.exe", "shout.ico") and the executable/assembly name.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

NAME = 'VoiceAffAIrs'
FORK_URL = 'https://github.com/clauszeissler-dot/voiceaffairs'
SUFFIXES = {'.swift', '.cs', '.csproj', '.yml', '.entitlements'}
SCOPE = ['Sources', 'Tests', 'windows/src', 'windows/tests', 'Release', 'project.yml']
SKIP_PARTS = {'bin', 'obj', '.build', 'build'}

# Visible product name: "shout." not followed by a letter/digit (keeps shout.exe, shout.startDictation).
VISIBLE = re.compile(r'shout\.(?![A-Za-z0-9])')
IDS = [
    ('group.com.inthezone.shout', 'group.com.kiaffairs.voiceaffairs'),
    ('com.inthezone.flowlokal', 'com.kiaffairs.voiceaffairs'),
    ('com.inthezone.shout', 'com.kiaffairs.voiceaffairs'),
    ('bundleIdPrefix: com.inthezone', 'bundleIdPrefix: com.kiaffairs'),
    ('<Company>inthezone</Company>', '<Company>KI AffAIrs</Company>'),
    ('z. B. inthezone)', 'z. B. AffAIrs)'),
    ('e.g. inthezone)', 'e.g. AffAIrs)'),
]
# A-010: visible names without the dot. App data folder and log prefixes stay internal.
NAMES = [
    ('description.name = "shout"', 'description.name = "VoiceAffAIrs"'),
    ('"shout Mitschnitt"', '"VoiceAffAIrs Mitschnitt"'),
    ('"shout Notizen"', '"VoiceAffAIrs Notizen"'),
    ('"shout Notes"', '"VoiceAffAIrs Notes"'),
    ('shout-Tastatur', 'VoiceAffAIrs-Tastatur'),
    ('shout keyboard', 'VoiceAffAIrs keyboard'),
    ('"shout-backup.json"', '"VoiceAffAIrs-backup.json"'),
    ('shout-Backup', 'VoiceAffAIrs-Backup'),
    ('shout-backup.json', 'VoiceAffAIrs-backup.json'),
    ('shout backup (*.json)', 'VoiceAffAIrs backup (*.json)'),
    ('PRODUCT_NAME: "shout"', 'PRODUCT_NAME: "VoiceAffAIrs"'),
]
REST = re.compile(r'"shout(?=["\s])|\bshout-(?:Backup|backup\.json|Tastatur)|\bshout keyboard')
INTERNAL = re.compile(r'appendingPathComponent\("shout", isDirectory|ApplicationData\), "shout"|"shout", "models"|scheme == "shout"')
TEST_DIRS = ('Tests/', 'windows/tests/')  # test data such as dictation samples, not UI
SPARKLE_KEYS = re.compile(r'^[ \t]*SU(?:FeedURL|PublicEDKey):[^\n]*\n', re.M)
UPDATER_REPO = re.compile(r'(RepoUrl\s*=\s*")https://github\.com/LiLoLama/shout(")')


def files(root: Path):
    for entry in SCOPE:
        p = root / entry
        if p.is_file():
            yield p
        elif p.is_dir():
            for f in sorted(p.rglob('*')):
                if f.is_file() and f.suffix in SUFFIXES and not SKIP_PARTS & set(f.relative_to(root).parts):
                    yield f


def _read(p: Path) -> tuple[str, bool]:
    raw = p.read_bytes()
    bom = raw.startswith(b'\xef\xbb\xbf')
    return raw[3 if bom else 0:].decode('utf-8'), bom


def _write(p: Path, text: str, bom: bool):
    p.write_bytes((b'\xef\xbb\xbf' if bom else b'') + text.encode('utf-8'))


def transform(path: Path, text: str) -> str:
    text = VISIBLE.sub(NAME, text)
    for old, new in IDS + NAMES:
        text = text.replace(old, new)
    if path.name == 'project.yml':
        text = SPARKLE_KEYS.sub('', text)
        text = text.replace('SUEnableAutomaticChecks: true', 'SUEnableAutomaticChecks: false')
    if path.name == 'Updater.cs':
        text = UPDATER_REPO.sub(lambda m: m.group(1) + FORK_URL + m.group(2), text)
    return text


def apply(root: Path) -> list[str]:
    changed = []
    for p in files(root):
        text, bom = _read(p)
        new = transform(p, text)
        if new != text:
            _write(p, new, bom)
            changed.append(p.relative_to(root).as_posix())
    return changed


def check(root: Path) -> list[str]:
    problems = []
    for p in files(root):
        text, _ = _read(p)
        rel = p.relative_to(root).as_posix()
        for no, line in enumerate(text.splitlines(), 1):
            if VISIBLE.search(line):
                problems.append(f'{rel}:{no}: shout. im Text')
            if REST.search(line) and not INTERNAL.search(line) and not rel.startswith(TEST_DIRS):
                problems.append(f'{rel}:{no}: shout als sichtbarer Name')
            if 'inthezone' in line:
                problems.append(f'{rel}:{no}: com.inthezone-Kennung')
            if p.name == 'project.yml' and re.match(r'\s*SU(FeedURL|PublicEDKey):', line):
                problems.append(f'{rel}:{no}: SUFeedURL/SUPublicEDKey des Originals')
            if p.name == 'Updater.cs' and 'LiLoLama/shout' in line:
                problems.append(f'{rel}:{no}: Updater.cs zeigt auf LiLoLama/shout')
    return problems


def main(argv: list[str]) -> int:
    root = Path(__file__).resolve().parents[1]
    if '--check' not in argv:
        changed = apply(root)
        print(f'{len(changed)} Dateien umbenannt')
    problems = check(root)
    for line in problems[:50]:
        print(line)
    print('OK: kein Original-Branding, keine Update-Quelle des Originals' if not problems
          else f'{len(problems)} Fundstellen')
    return 1 if problems else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
