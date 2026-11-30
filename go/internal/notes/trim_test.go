package notes

import (
	"errors"
	"testing"
)

func TestTitleSpacesAreDropped(t *testing.T) {
	var store Store
	note, err := store.Add("  write the report ")
	if err != nil || note.Title != "write the report" {
		t.Fatalf("got %q, %v", note.Title, err)
	}
	if _, err := store.Add("   "); !errors.Is(err, ErrNoTitle) {
		t.Fatalf("a title of only spaces gave %v", err)
	}
}
