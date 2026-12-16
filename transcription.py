#!/usr/bin/python3 -I
"""Handy transcription hook: fix words from replacements.txt and act on a spoken "press enter".

Handy writes the transcript to stdin and pastes what this prints. Handy runs the file
hooks/transcription in its data folder. On Linux and macOS that file is a link to this
script. On Windows it is a copy of the launcher in windows/, which runs this script.

Rules come from replacements.txt in the folder Handy runs the hook from, so a link to this
file reads the dictionary beside the link. HANDY_HOOK_REPLACEMENTS names another file.

A transcript that ends in "press enter" loses those words. After Handy pastes the rest,
a background process presses Enter: ydotool on Linux, System Events on macOS, and the
Windows keyboard API on Windows. The phrase stays text when "not", "don't", "never"
or "to" comes just before it, so "Do not press enter." is pasted as written. A command
inside closing quotes also stays text.

Set HANDY_HOOK_DRY_RUN=1 to print "[enter]" instead of pressing Enter.
"""
import os
import re
import subprocess
import sys

REPLACEMENTS = os.environ.get("HANDY_HOOK_REPLACEMENTS") or os.path.join(
    os.path.dirname(os.path.abspath(sys.argv[0])), "replacements.txt"
)
ENTER_LOG = os.path.expanduser("~/.local/state/handy-hook.log")

# Handy pastes about 0.1 s after this hook returns.
# Enter waits long enough to land after the paste.
ENTER_DELAY_SECONDS = 0.7
ENTER_KEYCODE = 28  # KEY_ENTER in linux/input-event-codes.h

PRESS_ENTER = re.compile(r"(?<![\w'’-])press\s+enter[\s.!?]*$", re.IGNORECASE)
# "and" or "then" joins the command to the text before it, and goes with the command.
JOINER = re.compile(r"(?<![\w'’-])(?:and|then)\b,?\s*$", re.IGNORECASE)
# A command right after one of these words is part of the sentence.
STAYS_TEXT = {"not", "don't", "don’t", "dont", "never", "to"}


def load_rules(path):
    """Return one pattern for all rules and the written text for each of its groups."""
    rules = {}
    try:
        with open(path, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith("#") or "=>" not in line:
                    continue
                heard, written = (part.strip() for part in line.split("=>", 1))
                if heard:
                    rules[" ".join(heard.lower().split())] = written
    except FileNotFoundError:
        return None, {}
    if not rules:
        return None, {}
    # Longest first, so a phrase wins over a word inside it. One pass, so no rule rewrites
    # another rule's output. A hyphen, or a dot followed by a word character, continues a
    # word or hostname. Each rule has its own group, so a match always finds its text.
    ordered = sorted(rules, key=len, reverse=True)
    alternatives = "|".join(
        f"(?P<r{i}>" + r"\s+".join(map(re.escape, heard.split())) + ")" for i, heard in enumerate(ordered)
    )
    pattern = re.compile(
        r"(?<![\w-])(?<![\w-]\.)(?:" + alternatives + r")(?![\w-])(?!\.\w)", re.IGNORECASE
    )
    return pattern, {f"r{i}": rules[heard] for i, heard in enumerate(ordered)}


def find_command(body):
    """Return the text left after a final "press enter" command, or None for no command."""
    match = PRESS_ENTER.search(body)
    if not match:
        return None
    before = body[: match.start()]
    joiner = JOINER.search(before)
    if joiner:
        before = before[: joiner.start()]
    before = before.rstrip()
    words = before.split()
    if not joiner and words and words[-1].lstrip("\"'“‘(").lower() in STAYS_TEXT:
        return None
    # A sentence end before the command stays. A comma, semicolon or colon goes.
    return before.rstrip(",;:").rstrip()


def apply_rules(text, pattern, rules):
    if pattern is None:
        return text
    return pattern.sub(lambda m: rules[m.lastgroup], text)


def enter_command():
    """Return a command that waits for the paste, then presses Enter."""
    if sys.platform == "darwin":
        return [
            "/usr/bin/osascript",
            "-e", f"delay {ENTER_DELAY_SECONDS}",
            "-e", 'tell application "System Events" to key code 36',
        ]
    if sys.platform == "win32":
        return [
            sys.executable, "-I", "-c",
            f"import ctypes, time; time.sleep({ENTER_DELAY_SECONDS}); "
            "user32 = ctypes.windll.user32; "
            "user32.keybd_event(0x0D, 0, 0, 0); user32.keybd_event(0x0D, 0, 2, 0)",
        ]
    script = (
        f"sleep {ENTER_DELAY_SECONDS}; "
        f"/usr/bin/ydotool key {ENTER_KEYCODE}:1 {ENTER_KEYCODE}:0 && exit; "
        'status=$?; mkdir -p "$(dirname "$1")" && '
        'echo "$(date -Is) ydotool could not press Enter (exit $status)" >> "$1"'
    )
    return ["/bin/sh", "-c", script, "sh", ENTER_LOG]


def press_enter_later():
    if os.environ.get("HANDY_HOOK_DRY_RUN"):
        print("[enter]", file=sys.stderr)
        return
    # The key press outlives this hook. It holds none of Handy's pipes, so Handy pastes
    # without waiting for it.
    if sys.platform == "win32":
        detach = {"creationflags": subprocess.CREATE_NO_WINDOW | subprocess.CREATE_NEW_PROCESS_GROUP}
    else:
        detach = {"start_new_session": True}
    subprocess.Popen(
        enter_command(),
        stdin=subprocess.DEVNULL,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        **detach,
    )


def main():
    text = sys.stdin.read()
    trailing = text[len(text.rstrip()):]
    body = text.rstrip()
    command = find_command(body)
    if command is not None:
        body = command
    pattern, rules = load_rules(REPLACEMENTS)
    body = apply_rules(body, pattern, rules)
    # Keep Handy's trailing space only when text remains to paste.
    sys.stdout.write(body + (trailing if body else ""))
    sys.stdout.flush()
    if command is not None:
        press_enter_later()


if __name__ == "__main__":
    main()
