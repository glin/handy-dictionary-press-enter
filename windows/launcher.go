// Command transcription runs transcription.py from its own folder with Python 3.
//
// Handy on Windows runs only an executable at hooks\transcription, so this launcher
// stands in for the script there. It passes stdin, stdout, stderr and the exit code through.
package main

import (
	"errors"
	"os"
	"os/exec"
	"path/filepath"
)

func main() {
	self, err := os.Executable()
	if err != nil {
		fail(err.Error())
	}
	script := filepath.Join(filepath.Dir(self), "transcription.py")
	cmd := python(script)
	if cmd == nil {
		fail("Python 3 was not found. Install it from python.org.")
	}
	cmd.Stdin, cmd.Stdout, cmd.Stderr = os.Stdin, os.Stdout, os.Stderr
	hideWindow(cmd)
	err = cmd.Run()
	var exit *exec.ExitError
	if errors.As(err, &exit) {
		os.Exit(exit.ExitCode())
	}
	if err != nil {
		fail(err.Error())
	}
}

// python returns a command that runs script with the first Python 3 it finds.
// The py launcher comes first, because python.exe can be a Microsoft Store placeholder.
func python(script string) *exec.Cmd {
	for _, c := range [][]string{{"py", "-3"}, {"python3"}, {"python"}} {
		if path, err := exec.LookPath(c[0]); err == nil {
			return exec.Command(path, append(c[1:], "-I", script)...)
		}
	}
	return nil
}

func fail(message string) {
	os.Stderr.WriteString(message + "\n")
	os.Exit(1)
}
