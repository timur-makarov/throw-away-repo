package notes

import "testing"

func TestCount(t *testing.T) {
	var store Store
	if _, err := store.Add("write the report"); err != nil {
		t.Fatal(err)
	}
	if got := store.Count(); got != 1 {
		t.Fatalf("got %d", got)
	}
}
