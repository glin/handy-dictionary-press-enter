# handy-dictionary-press-enter

A transcription hook for [Handy](https://github.com/cjpais/Handy), the local push-to-talk dictation app. It adds two things Handy does not have:

- **A replacement dictionary.** You list the words the speech model gets wrong, and the hook pastes the spelling you want. Rules work with every model, including streaming models that ignore Handy's Custom Words.
- **A spoken "press enter".** End a dictation with "press enter", and Handy pastes the rest of the text and then presses Enter. This submits a chat box or a terminal command without your hands.

The hook runs in about 10 to 20 ms. It reads no audio and sends nothing over the network.

## Platforms

| | Linux | macOS | Windows |
|---|---|---|---|
| Dictionary | Tested | Untested | Untested |
| Press enter | Tested, through ydotool | Untested, through System Events | Untested, through the Windows keyboard API |
| Install | Link the script | Link the script | Build the launcher, copy the files |

Linux is tested on Ubuntu 26.04 with KDE Plasma on Wayland, Parakeet Unified English, and the Shift+Insert paste method. ydotool works under any Linux desktop, on Wayland or X11.

Every platform needs Handy with transcription hook support, which version 0.10.3 has, and Python 3.

## Install with an agent

Clone this repo, open an agent session in it, and ask:

```text
Install handy-dictionary-press-enter for me by following AGENTS.md.
```

The agent installs the hook, sets up your dictionary, runs the check, and offers to add one line to your global agent instructions. After that, any agent session can fix a word for you. Tell it the word, such as "dictation keeps writing Seoul for Sol".

## Install on Linux or macOS

Handy runs `hooks/transcription` from its data folder on every transcript. The data folder is `~/.local/share/com.pais.handy` on Linux and `~/Library/Application Support/com.pais.handy` on macOS. From the repo root, link the hook there and start an empty dictionary beside the link:

```bash
hooks=~/.local/share/com.pais.handy/hooks   # macOS: ~/Library/Application\ Support/com.pais.handy/hooks
mkdir -p "$hooks"
ln -s "$PWD/transcription.py" "$hooks/transcription"
cp replacements.example.txt "$hooks/replacements.txt"
```

The hook reads `replacements.txt` from the folder that holds the link. To keep the dictionary under version control, make it a link to a file in your own dotfiles repo in place of the copy:

```bash
ln -s ~/dotfiles/handy/replacements.txt "$hooks/replacements.txt"
```

Handy uses the hook from the next dictation. A restart is not necessary. To remove the hook, delete the link.

### ydotool on Ubuntu

"Press enter" on Linux sends the key through ydotool, which needs write access to `/dev/uinput`. A udev rule gives that access to the user at the desktop. These steps are tested on Ubuntu 26.04:

```bash
sudo apt install ydotool
echo 'KERNEL=="uinput", TAG+="uaccess"' | sudo tee /etc/udev/rules.d/70-ydotool.rules
sudo udevadm control --reload
sudo udevadm trigger --subsystem-match=misc
systemctl --user enable --now ydotool
```

## Install on Windows

Handy on Windows runs only an executable at `hooks\transcription`. The launcher in `windows/` is that executable. It runs `transcription.py` from its own folder with the Python launcher `py`.

Build the launcher with [Go](https://go.dev/dl/). A build on Linux or macOS works too, with `GOOS=windows GOARCH=amd64` set. From the repo root, in PowerShell:

```powershell
go -C windows build -trimpath -ldflags="-H=windowsgui -s -w" -o ..\transcription.exe .
$hooks = "$env:APPDATA\com.pais.handy\hooks"
New-Item -ItemType Directory -Force $hooks | Out-Null
Copy-Item transcription.exe "$hooks\transcription"
Copy-Item transcription.exe "$hooks\transcription.exe"
Copy-Item transcription.py "$hooks\transcription.py"
Copy-Item replacements.example.txt "$hooks\replacements.txt"
```

After you update this repo, copy `transcription.py` again. `dictation check` reports a copy that differs.

## Check the install

```bash
./dictation check
```

On Windows, run `py dictation check`.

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

To find a rule, dictate the word, then see what Handy heard:

```bash
./dictation history
./dictation test "pause it connect is down"
```

`history` lists the latest transcripts as Handy heard them, and what the hook pastes for each with today's dictionary. `test` shows what the hook pastes for any text, with `[enter]` for a key press.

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

If Enter arrives before the text, your paste is slower than 0.7 s. Increase `ENTER_DELAY_SECONDS` in `transcription.py`. On Linux, a failed Enter is logged in `~/.local/state/handy-hook.log`.

## Tests

```bash
python3 -I -m unittest discover -s tests
```

The tests run the script on every platform. They do not press keys or start Handy.
