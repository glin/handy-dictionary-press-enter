# Agent guide

This repo holds a transcription hook for the Handy dictation app. The hook applies the user's replacement dictionary and acts on a spoken "press enter". [README.md](README.md) describes the behavior.

The user's dictionary is personal. Never commit it to this repo.

## Install for the user

1. Confirm that Handy is installed and has started once. `./dictation check` reports a missing data folder.
2. Ask the user where to keep the dictionary. A file in their own dotfiles repo keeps it under version control. The default is a plain file in Handy's hooks folder.
3. From the repo root, install the hook and the dictionary into Handy's hooks folder, as the README's install section for the user's platform shows. A new dictionary starts from `replacements.example.txt`, which holds no active rules. If either file already exists there, show it to the user and ask before you replace it.
4. On Linux, set up ydotool for "press enter", as the README's ydotool section shows. That step needs sudo, so give the user the commands.
5. Run `./dictation check`, or `py dictation check` on Windows. Fix each line that reads `missing`, then run it again.
6. Ask the user to permit one line in their global agent instructions, so a later session finds this guide. Replace the placeholder with the absolute path of this repo. The file is `~/.claude/CLAUDE.md` for Claude Code and `~/.codex/AGENTS.md` for Codex:

   ```text
   - Dictation: to fix a word the dictation gets wrong, follow "Update the dictionary" in <this repo's path>/AGENTS.md.
   ```

## Update the dictionary

1. Run `./dictation check`. It prints the dictionary file and the git repo that holds it, if any.
2. Run `./dictation history` to see what Handy heard. Find the wrong form there. When the user gives only the right spelling, ask them to dictate it once, then read the history again.
3. Add one `heard => written` line to the dictionary for each wrong form. Put the whole wrong phrase on the left. A left side that is a common word, such as "pause", changes ordinary speech.
4. Run `./dictation test` on the wrong form, and on one ordinary sentence that must stay unchanged.
5. If the dictionary is in a git repo, commit the change there.

## Change the hook

Run the tests before you commit:

```bash
python3 -I -m unittest discover -s tests
GOOS=windows go -C windows vet ./...
```

On Windows, the user's hooks folder holds a copy of `transcription.py`. After a change, tell the user to copy it again.

A change to "press enter" behavior also changes the table in the README.
