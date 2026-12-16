package hello

import (
	"errors"
	"testing"
)

func TestMessageIncludesName(t *testing.T) {
	got, err := Message("Ada")
	if err != nil {
		t.Fatalf("Message(%q) returned error %v, want nil", "Ada", err)
	}
	if want := "Hello, Ada!"; got != want {
		t.Errorf("Message(%q) = %q, want %q", "Ada", got, want)
	}
}

func TestMessageTrimsSurroundingWhitespace(t *testing.T) {
	got, err := Message("  Ada  ")
	if err != nil {
		t.Fatalf("Message(%q) returned error %v, want nil", "  Ada  ", err)
	}
	if want := "Hello, Ada!"; got != want {
		t.Errorf("Message(%q) = %q, want %q", "  Ada  ", got, want)
	}
}

func TestMessageRejectsBlankName(t *testing.T) {
	if _, err := Message("   "); !errors.Is(err, ErrBlankName) {
		t.Errorf("Message(%q) error = %v, want %v", "   ", err, ErrBlankName)
	}
}
