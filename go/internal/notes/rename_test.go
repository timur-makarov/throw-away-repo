package notes

import (
	"errors"
	"testing"
)

func TestRenameTrimsTheTitle(t *testing.T) {
	var store Store
	if _, err := store.Add("write the report"); err != nil {
		t.Fatal(err)
	}
	if ok, err := store.Rename(1, "  send the report "); !ok || err != nil {
		t.Fatalf("got %v, %v", ok, err)
	}
	if got := store.All()[0].Title; got != "send the report" {
		t.Fatalf("got %q", got)
	}
}

func TestRenameRefusesAnEmptyTitle(t *testing.T) {
	var store Store
	if _, err := store.Add("write the report"); err != nil {
		t.Fatal(err)
	}
	if _, err := store.Rename(1, "   "); !errors.Is(err, ErrNoTitle) {
		t.Fatalf("got %v", err)
	}
}

func TestRenameOfNoSuchNote(t *testing.T) {
	var store Store
	if ok, err := store.Rename(3, "send it"); ok || err != nil {
		t.Fatalf("got %v, %v", ok, err)
	}
}

func TestRenameAll(t *testing.T) {
	var store Store
	if _, err := store.Add("write the report"); err != nil {
		t.Fatal(err)
	}
	if err := store.RenameAll(map[int]string{1: "send the report"}); err != nil {
		t.Fatal(err)
	}
	if got := store.All()[0].Title; got != "send the report" {
		t.Fatalf("got %q", got)
	}
}
