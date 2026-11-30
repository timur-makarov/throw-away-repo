package notes

import (
	"testing"

	"github.com/google/go-cmp/cmp"
)

func TestRenameKeepsTheOtherNotes(t *testing.T) {
	var store Store
	for _, title := range []string{"write the report", "send it"} {
		if _, err := store.Add(title); err != nil {
			t.Fatal(err)
		}
	}
	if ok, err := store.Rename(2, "send the report"); !ok || err != nil {
		t.Fatalf("got %v, %v", ok, err)
	}
	want := []Note{{ID: 1, Title: "write the report"}, {ID: 2, Title: "send the report"}}
	if diff := cmp.Diff(want, store.All()); diff != "" {
		t.Fatalf("the notes differ (-want +got):\n%s", diff)
	}
}
