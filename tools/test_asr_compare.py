"""A-017: word error rate against course transcripts; output carries numbers only."""
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import asr_compare as asr  # noqa: E402


class CompareTests(unittest.TestCase):
    def test_normalisation_ignores_case_punctuation_and_speaker_marks(self):
        self.assertEqual(asr.words('[0:30] Sprecher 1: Hallo, Welt!  Them: Gut.'), ['hallo', 'welt', 'gut'])

    def test_word_error_counts_substitution_insertion_deletion(self):
        r = asr.compare('eins zwei drei vier', 'eins zwo drei vier fünf')
        self.assertEqual((r['ersetzt'], r['eingefuegt'], r['fehlend']), (1, 1, 0))
        self.assertEqual(r['wortfehlerrate'], 50.0)
        self.assertEqual(asr.compare('a b c d', 'a b')['fehlend'], 2)

    def test_known_whisper_phrases_are_counted(self):
        r = asr.compare('guten tag', 'Untertitelung des ZDF, 2020 guten tag * Musik * Vielen Dank fürs Zuschauen')
        self.assertEqual(r['floskeln'], 3)

    def test_result_never_contains_text(self):
        r = asr.compare('geheimwort eins', 'geheimwort zwei')
        self.assertNotIn('geheimwort', json.dumps(r))

    def test_segments_win_over_formatted_text(self):
        stored = {'segments': [{'text': ' Hallo'}, {'text': ' Welt'}], 'rawText': 'anders', 'duration': 3.0}
        self.assertEqual(asr.hypothesis(stored), 'Hallo Welt')
        self.assertEqual(asr.hypothesis({'segments': [], 'rawText': 'nur roh'}), 'nur roh')


if __name__ == '__main__':
    unittest.main()
