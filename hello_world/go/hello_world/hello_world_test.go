package main

import (
	"errors"
	"os"
	"os/exec"
	"strings"
	"testing"

	"github.com/bazelbuild/rules_go/go/runfiles"
)

// result is what one run of the hello_world program printed and returned.
type result struct {
	stdout, stderr string
	code           int
}

// runHelloWorld runs the hello_world program built by Bazel.
func runHelloWorld(t *testing.T, args ...string) result {
	t.Helper()
	path, err := runfiles.Rlocation(os.Getenv("HELLO_WORLD"))
	if err != nil {
		t.Fatalf("runfiles.Rlocation(%q) returned error %v", os.Getenv("HELLO_WORLD"), err)
	}
	cmd := exec.Command(path, args...)
	var stdout, stderr strings.Builder
	cmd.Stdout = &stdout
	cmd.Stderr = &stderr
	err = cmd.Run()
	var exitErr *exec.ExitError
	if errors.As(err, &exitErr) {
		return result{stdout.String(), stderr.String(), exitErr.ExitCode()}
	}
	if err != nil {
		t.Fatalf("running %s %q returned error %v", path, args, err)
	}
	return result{stdout.String(), stderr.String(), 0}
}

func TestHelloWorldPrintsMessageForName(t *testing.T) {
	got := runHelloWorld(t, "Ada")
	if want := "Hello, Ada!\n"; got.stdout != want || got.code != 0 {
		t.Errorf("hello_world Ada = (%q, exit %d), want (%q, exit 0); stderr:\n%s", got.stdout, got.code, want, got.stderr)
	}
}

func TestHelloWorldExitsWithErrorForBlankName(t *testing.T) {
	if got := runHelloWorld(t, " "); got.code != 1 {
		t.Errorf("hello_world %q exit code = %d, want 1; stderr:\n%s", " ", got.code, got.stderr)
	}
}

func TestHelloWorldExitsWithUsageErrorWithoutName(t *testing.T) {
	if got := runHelloWorld(t); got.code != 2 {
		t.Errorf("hello_world with no arguments exit code = %d, want 2; stderr:\n%s", got.code, got.stderr)
	}
}
