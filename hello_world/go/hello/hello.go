// Package hello builds hello messages.
package hello

import (
	"errors"
	"strings"
)

// ErrBlankName is returned when the name is blank.
var ErrBlankName = errors.New("hello: name is blank")

// Message returns "Hello, <name>!" for name, ignoring whitespace around it.
// It returns ErrBlankName if name is blank.
func Message(name string) (string, error) {
	name = strings.TrimSpace(name)
	if name == "" {
		return "", ErrBlankName
	}
	return "Hello, " + name + "!", nil
}
