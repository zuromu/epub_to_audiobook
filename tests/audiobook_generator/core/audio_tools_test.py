import subprocess
import unittest
import wave
from unittest.mock import patch

from audiobook_generator.core import audio_tools


class TestProbeSupported(unittest.TestCase):
    def test_probes_a_generated_wav_with_the_real_query(self):
        probed = {}

        def probe(path, timeout):
            with wave.open(path) as wav:
                probed["channels"] = wav.getnchannels()
            probed["timeout"] = timeout
            return {}

        with patch(
            "audiobook_generator.core.audio_io.probe_audio_stream", side_effect=probe
        ):
            self.assertTrue(audio_tools.probe_supported())
        self.assertEqual(probed["channels"], 1)
        self.assertLessEqual(probed["timeout"], 10)

    @patch(
        "audiobook_generator.core.audio_io.probe_audio_stream",
        side_effect=subprocess.CalledProcessError(
            1, "ffprobe", stderr="No match for section 'packet_side_data'"
        ),
    )
    def test_old_ffprobe_is_not_supported(self, probe):
        self.assertFalse(audio_tools.probe_supported())

    @patch(
        "audiobook_generator.core.audio_io.probe_audio_stream",
        side_effect=FileNotFoundError("ffprobe"),
    )
    def test_missing_ffprobe_is_not_supported(self, probe):
        self.assertFalse(audio_tools.probe_supported())
