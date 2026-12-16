# handy-hooks

A transcription hook for [Handy](https://github.com/cjpais/Handy), the local push-to-talk dictation app. It adds two things Handy does not have:

- **A replacement dictionary.** You list the words the speech model gets wrong, and the hook pastes the spelling you want. Rules work with every model, including streaming models that ignore Handy's Custom Words.
- **A spoken "press enter".** End a dictation with "press enter", and Handy pastes the rest of the text and then presses Enter. This submits a chat box or a terminal command without your hands.

The hook runs in about 10 to 20 ms. It reads no audio and sends nothing over the network.

## Requirements

- Handy with transcription hook support. Version 0.10.3 is tested.
- Python 3.
- Linux with [ydotool](https://github.com/ReimuNotMoe/ydotool) and its daemon running, for "press enter". Replacements work without it.

Tested on Ubuntu 26.04 with KDE Plasma on Wayland, Parakeet Unified English, and the Shift+Insert paste method. "Press enter" uses no KDE feature. ydotool works under any Linux desktop, on Wayland or X11.

On macOS the dictionary works but is untested. "Press enter" removes the words and presses no key. On Windows, Handy runs the hook only as an executable file, so this Python script does not run there.

## Install

Handy runs `hooks/transcription` from its data folder on every transcript. On Linux the folder is `~/.local/share/com.pais.handy`. Link the hook there, and put your dictionary beside the link:

```bash
hooks=~/.local/share/com.pais.handy/hooks
mkdir -p "$hooks"
ln -s "$PWD/transcription" "$hooks/transcription"
cp replacements.example.txt "$hooks/replacements.txt"
```

The hook reads `replacements.txt` from the folder that holds the link. The dictionary can also be a link to a file you keep in your own dotfiles. Handy uses the hook from the next dictation. A restart is not necessary.

To remove the hook, delete the link. Handy then pastes transcripts unchanged.

## The dictionary

One rule a line, in the form `heard => written`:

```text
Seoul => Sol
pause it connect => Posit Connect
```

- The left side matches whole words and ignores case. "Seoul-based" and "www.Seoul.com" stay unchanged.
- Spaces on the left match any run of spaces.
- The right side is pasted exactly as written.
- Longer phrases apply before shorter ones. Each rule applies once, so no rule rewrites the output of another.
- Lines that start with `#` are comments. Edits apply on the next dictation.

To find a rule, dictate the word, then read what Handy pasted. Handy's history in its main window shows each transcript before the hook changes it.

## Press enter

The hook acts on "press enter" only at the end of a dictation. The words "press enter" are removed, and Enter is pressed 0.7 s later, after Handy pastes the text.

| You say | Handy pastes |
|---|---|
| Testing press enter | `Testing`, then Enter |
| Testing. Press enter. | `Testing.`, then Enter |
| Ask Sol, then press enter | `Ask Sol`, then Enter |
| Do not press enter. | `Do not press enter.` |
| How to press enter | `How to press enter` |
| Press enter to continue | `Press enter to continue` |

The phrase stays text when "not", "don't", "never" or "to" comes just before it. It also stays text inside quotes.

If Enter arrives before the text, your paste is slower than 0.7 s. Increase `ENTER_DELAY_SECONDS` in `transcription`. A failed Enter is logged in `~/.local/state/handy-hook.log`.

## Try it without dictating

```bash
echo 'ask Seoul, press enter' | HANDY_HOOK_DRY_RUN=1 HANDY_HOOK_REPLACEMENTS=replacements.example.txt ./transcription
```

This prints `ask Sol` and then `[enter]` in place of the key press.

## Tests

```bash
python3 -I -m unittest discover -s tests
```
