"""A-033/A-034: Tests für den Vorschaltdienst am Mini-PC (reine Logik, ohne Modelle)."""
import io
import unittest
import wave

import va_proxy


def wav_bytes(seconds, rate=16000):
    buf = io.BytesIO()
    with wave.open(buf, 'wb') as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(b'\x00\x00' * int(seconds * rate))
    return buf.getvalue()


def multipart(fields, file_bytes, boundary='shout-x'):
    body = b''
    for k, v in fields.items():
        body += f'--{boundary}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode()
    body += (f'--{boundary}\r\nContent-Disposition: form-data; name="file"; filename="audio.wav"\r\n'
             'Content-Type: audio/wav\r\n\r\n').encode() + file_bytes + f'\r\n--{boundary}--\r\n'.encode()
    return f'multipart/form-data; boundary={boundary}', body


class WegwahlTests(unittest.TestCase):
    def test_kurzes_diktat_geht_direkt(self):
        self.assertEqual(va_proxy.route(12.0, None), 'direkt')

    def test_langes_stueck_ohne_sprache_bekommt_abschnitte(self):
        self.assertEqual(va_proxy.route(600.0, None), 'abschnitte')

    def test_feste_sprache_wird_respektiert(self):
        self.assertEqual(va_proxy.route(600.0, 'de'), 'direkt')

    def test_sprache_auto_zaehlt_als_ohne_sprache(self):
        self.assertEqual(va_proxy.route(600.0, 'auto'), 'abschnitte')


class MultipartTests(unittest.TestCase):
    def test_liest_felder_und_datei(self):
        audio = wav_bytes(1.0)
        ctype, body = multipart({'model': 'm', 'language': 'de', 'response_format': 'verbose_json'}, audio)
        fields, data = va_proxy.parse_multipart(ctype, body)
        self.assertEqual(fields, {'model': 'm', 'language': 'de', 'response_format': 'verbose_json'})
        self.assertEqual(data, audio)

    def test_ohne_datei_abgelehnt(self):
        ctype = 'multipart/form-data; boundary=b'
        body = b'--b\r\nContent-Disposition: form-data; name="model"\r\n\r\nm\r\n--b--\r\n'
        with self.assertRaises(ValueError):
            va_proxy.parse_multipart(ctype, body)

    def test_falscher_inhaltstyp_abgelehnt(self):
        with self.assertRaises(ValueError):
            va_proxy.parse_multipart('application/json', b'{}')


class DauerTests(unittest.TestCase):
    def test_dauer_aus_wav(self):
        self.assertAlmostEqual(va_proxy.wav_seconds(wav_bytes(2.5)), 2.5, places=3)

    def test_kein_wav_abgelehnt(self):
        with self.assertRaises(ValueError):
            va_proxy.wav_seconds(b'kein wav')


class ZusammenfuehrenTests(unittest.TestCase):
    def test_zeitmarken_werden_auf_das_fenster_verschoben(self):
        teile = [
            (0.0, {'language': 'de', 'segments': [{'start': 0.0, 'end': 2.0, 'text': ' Hallo'}]}),
            (120.5, {'language': 'en', 'segments': [{'start': 1.0, 'end': 3.0, 'text': ' Hello'},
                                                    {'start': 3.0, 'end': 4.0, 'text': ' [Music]'}]}),
        ]
        out = va_proxy.merge(teile, duration=200.0)
        self.assertEqual(out['segments'], [
            {'id': 0, 'start': 0.0, 'end': 2.0, 'text': 'Hallo'},
            {'id': 1, 'start': 121.5, 'end': 123.5, 'text': 'Hello'},
        ])
        self.assertEqual(out['text'], 'Hallo Hello')
        self.assertEqual(out['duration'], 200.0)
        self.assertEqual(out['language'], 'de')

    def test_leer_bleibt_leer(self):
        out = va_proxy.merge([], duration=5.0)
        self.assertEqual(out['segments'], [])
        self.assertEqual(out['text'], '')


if __name__ == '__main__':
    unittest.main()
