"""A-002..A-005: rebranding shout. -> VoiceAffAIrs, repeatable after every upstream merge."""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rebrand  # noqa: E402

PROJECT_YML = '''name: FlowLokal
options:
  bundleIdPrefix: com.inthezone
targets:
  FlowLokal:
    info:
      properties:
        CFBundleDisplayName: "shout."
        NSMicrophoneUsageDescription: "shout. nimmt dein Mikrofon auf."
        # Sparkle Auto-Update
        SUFeedURL: "https://raw.githubusercontent.com/LiLoLama/shout/main/appcast.xml"
        SUPublicEDKey: "K4fmCpqGG4t4iy6K9FkJqr0xLJddTyWtUBiKWWoxmMI="
        SUEnableAutomaticChecks: true
    settings:
      base:
        PRODUCT_BUNDLE_IDENTIFIER: com.inthezone.flowlokal
  ShoutMobile:
    settings:
      base:
        PRODUCT_BUNDLE_IDENTIFIER: com.inthezone.shout.ios
'''
SWIFT = '''let a = Loc.t("Über shout. …")
private static let githubURL = "https://github.com/LiLoLama/shout"
static let id = "group.com.inthezone.shout"
static let defaultService = "com.inthezone.flowlokal.provider"
let n = Notification.Name("shout.startDictation")
let h = Loc.t("Neuer Begriff (z. B. inthezone)")
'''
UPDATER_CS = '''private const string RepoUrl = "https://github.com/LiLoLama/shout";
State.UpToDate => Loc.T("shout. ist aktuell."),
'''


def make_tree():
    root = Path(tempfile.mkdtemp())
    (root / 'project.yml').write_text(PROJECT_YML, encoding='utf-8')
    (root / 'Sources' / 'FlowLokal').mkdir(parents=True)
    (root / 'Sources' / 'FlowLokal' / 'About.swift').write_text(SWIFT, encoding='utf-8')
    core = root / 'windows' / 'src' / 'Shout' / 'Core'
    core.mkdir(parents=True)
    (core / 'Updater.cs').write_text(UPDATER_CS, encoding='utf-8')
    (root / 'Release').mkdir()
    (root / 'Release' / 'shout-ios.entitlements').write_text('<string>group.com.inthezone.shout</string>', encoding='utf-8')
    return root


class RebrandTests(unittest.TestCase):
    def setUp(self):
        self.root = make_tree()

    def read(self, rel):
        return (self.root / rel).read_text(encoding='utf-8')

    def test_check_reports_original_branding_before_rebrand(self):
        problems = rebrand.check(self.root)
        self.assertTrue(any('SUFeedURL' in p for p in problems))
        self.assertTrue(any('LiLoLama/shout' in p and 'Updater.cs' in p for p in problems))
        self.assertTrue(any('com.inthezone' in p for p in problems))
        self.assertTrue(any('shout.' in p for p in problems))

    def test_mac_update_feed_of_the_original_is_removed(self):
        rebrand.apply(self.root)
        yml = self.read('project.yml')
        self.assertNotIn('SUFeedURL', yml)
        self.assertNotIn('SUPublicEDKey', yml)
        self.assertIn('SUEnableAutomaticChecks: false', yml)

    def test_windows_updater_points_to_the_fork(self):
        rebrand.apply(self.root)
        cs = self.read('windows/src/Shout/Core/Updater.cs')
        self.assertNotIn('LiLoLama', cs)
        self.assertIn('https://github.com/clauszeissler-dot/voiceaffairs', cs)

    def test_visible_name_and_ids_are_rebranded(self):
        rebrand.apply(self.root)
        swift = self.read('Sources/FlowLokal/About.swift')
        yml = self.read('project.yml')
        self.assertIn('Loc.t("Über VoiceAffAIrs …")', swift)
        self.assertIn('CFBundleDisplayName: "VoiceAffAIrs"', yml)
        self.assertIn('PRODUCT_BUNDLE_IDENTIFIER: com.kiaffairs.voiceaffairs\n', yml)
        self.assertIn('com.kiaffairs.voiceaffairs.ios', yml)
        self.assertIn('group.com.kiaffairs.voiceaffairs', swift)
        self.assertIn('com.kiaffairs.voiceaffairs.provider', swift)
        self.assertIn('group.com.kiaffairs.voiceaffairs', self.read('Release/shout-ios.entitlements'))
        self.assertIn('(z. B. AffAIrs)', swift)
        self.assertNotIn('inthezone', yml + swift)

    def test_credit_link_to_the_original_and_identifiers_stay(self):
        rebrand.apply(self.root)
        swift = self.read('Sources/FlowLokal/About.swift')
        self.assertIn('https://github.com/LiLoLama/shout"', swift)   # GPL credit stays visible
        self.assertIn('"shout.startDictation"', swift)              # internal identifier, not UI text

    def test_apply_is_idempotent_and_check_is_clean_afterwards(self):
        rebrand.apply(self.root)
        first = {p: p.read_bytes() for p in self.root.rglob('*') if p.is_file()}
        rebrand.apply(self.root)
        second = {p: p.read_bytes() for p in self.root.rglob('*') if p.is_file()}
        self.assertEqual(first, second)
        self.assertEqual(rebrand.check(self.root), [])


if __name__ == '__main__':
    unittest.main()
