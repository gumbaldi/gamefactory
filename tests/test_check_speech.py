"""The comparison of a recording with its text, without a recognizer."""
import importlib.util
from pathlib import Path
import unittest

spec = importlib.util.spec_from_file_location(
    "check_speech", Path(__file__).parents[1] / "skills/game-voice-production/scripts/check_speech.py")
check = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check)

try:
    import numpy
except ImportError:
    numpy = None


def heard(text, **unsure):
    return [{"word": word, "probability": unsure.get(word.strip(".,"), 0.9)} for word in text.split()]


class CompareTests(unittest.TestCase):
    def test_same_words_pass_in_any_dress(self):
        self.assertEqual(check.compare("„Lauf“, Müller – JETZT!", heard("lauf Müller jetzt")), [])
        self.assertEqual(check.compare("Lead-pipe here", heard("leadpipe here")), [])

    def test_names_each_difference(self):
        self.assertEqual(check.compare("The road is clear", heard("The road clear")), ["missing: is"])
        self.assertEqual(check.compare("The road", heard("The the road")), ["added: the"])
        self.assertEqual(check.compare("Meet Heather", heard("Meet Header")), ["expected: heather, heard: header"])
        self.assertEqual(check.compare("The gate", heard("The gate.", gate=0.3)), ["unsure: gate (0.30)"])
        self.assertEqual(check.compare("Run now", []), ["missing: run now"])

    @unittest.skipIf(numpy is None, "numpy is not installed")
    def test_cut_edges(self):
        tone = numpy.sin(numpy.arange(16000) / 5)
        quiet = numpy.zeros(1600)
        self.assertEqual(check.edges(numpy.concatenate([quiet, tone, quiet])), [])
        self.assertEqual(check.edges(numpy.concatenate([quiet, tone])), ["end may be cut off"])
        self.assertEqual(check.edges(numpy.concatenate([tone, quiet])), ["start may be cut off"])
        self.assertEqual(check.edges(numpy.zeros(16000)), [])
        self.assertEqual(check.edges(tone[:100]), ["very short"])


if __name__ == "__main__":
    unittest.main()
