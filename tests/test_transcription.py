"""Run the hook the way Handy does: transcript on stdin, pasted text on stdout.

Run from the repo root: python3 -I -m unittest discover -s tests
HANDY_HOOK names another hook script to test.
"""
import os
import subprocess
import sys
import tempfile
import unittest

HOOK = os.environ.get("HANDY_HOOK") or os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "..", "transcription.py"
)

RULES = """\
# comment line
cdn.pos.co => cdn.posit.co
Seoul => Sol
pause it connect => Posit Connect
connect => CONNECT
a => b
b => c
"""


def run(text, rules=RULES):
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "replacements.txt")
        with open(path, "w", encoding="utf-8") as f:
            f.write(rules)
        env = dict(os.environ, HANDY_HOOK_DRY_RUN="1", HANDY_HOOK_REPLACEMENTS=path)
        done = subprocess.run(
            [sys.executable, "-I", HOOK], input=text, capture_output=True, text=True, env=env, timeout=10, check=True
        )
    return done.stdout, "[enter]" in done.stderr


class PressEnter(unittest.TestCase):
    def check(self, spoken, pasted, enter):
        self.assertEqual(run(spoken), (pasted, enter), spoken)

    def test_command_presses_enter(self):
        for spoken, pasted in [
            ("Testing press Enter", "Testing"),
            ("Testing. Press Enter", "Testing."),
            ("Testing, press enter.", "Testing"),
            ("Send it and press enter", "Send it"),
            ("Ask Seoul, then press enter", "Ask Sol"),
            ("press enter", ""),
            ("press enter ", ""),
        ]:
            self.check(spoken, pasted, True)

    def test_phrase_in_a_sentence_stays_text(self):
        for spoken in [
            "Do not press enter.",
            "Don't press enter",
            "Never press enter",
            "How to press enter",
            'Quote "not press enter',
            "Press enter to continue",
            'He said "OK. Press enter."',
            "re-press enter",
            "express enter",
        ]:
            self.check(spoken, spoken, False)


class Replacements(unittest.TestCase):
    def test_rules_apply(self):
        for spoken, pasted in [
            ("Ask Seoul about cdn.pos.co", "Ask Sol about cdn.posit.co"),
            ("ask SEOUL", "ask Sol"),
            ("Pause it   connect today", "Posit Connect today"),
            ("connect it", "CONNECT it"),
            ("a", "b"),
        ]:
            self.assertEqual(run(spoken), (pasted, False), spoken)

    def test_whole_words_only(self):
        for spoken in ["Seoul-based", "Seoulful", "www.Seoul.com", "disconnect"]:
            self.assertEqual(run(spoken), (spoken, False), spoken)

    def test_trailing_space_kept(self):
        self.assertEqual(run("Seoul "), ("Sol ", False))

    def test_missing_or_empty_dictionary_changes_nothing(self):
        self.assertEqual(run("Seoul press enter", rules=""), ("Seoul", True))


if __name__ == "__main__":
    unittest.main()
