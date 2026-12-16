//go:build windows

package main

import (
	"os/exec"
	"syscall"
)

// hideWindow keeps Python from opening a console window over the app being dictated into.
func hideWindow(cmd *exec.Cmd) {
	const createNoWindow = 0x08000000
	cmd.SysProcAttr = &syscall.SysProcAttr{HideWindow: true, CreationFlags: createNoWindow}
}
