package api

import (
	"errors"
	"io"
	"log"
	"net/http"
	"net/http/httptest"
	"os"
	"strings"
	"testing"

	"example.com/notes/internal/notes"
)

// call drives the API over a real socket and returns the status and the body.
func call(t *testing.T, method, url, body string) (int, string) {
	t.Helper()
	request, err := http.NewRequest(method, url, strings.NewReader(body))
	if err != nil {
		t.Fatal(err)
	}
	response, err := http.DefaultClient.Do(request)
	if err != nil {
		t.Fatal(err)
	}
	defer func() { _ = response.Body.Close() }()
	text, err := io.ReadAll(response.Body)
	if err != nil {
		t.Fatal(err)
	}
	return response.StatusCode, strings.TrimSpace(string(text))
}

func TestTheAPIOverASocket(t *testing.T) {
	server := httptest.NewServer(Handler(&notes.Store{}))
	defer server.Close()

	cases := []struct {
		method, path, body string
		status             int
		want               string
	}{
		{"POST", "/notes", `{"title":"write the report"}`, 201, `{"id":1,"title":"write the report","done":false}`},
		{"POST", "/notes", `{}`, 400, `{"error":"a note needs a title"}`},
		{"POST", "/notes", `not json`, 400, `{"error":"the body is not JSON"}`},
		{"POST", "/notes/1/done", ``, 200, `{"done":true}`},
		{"POST", "/notes/7/done", ``, 404, `{"done":false}`},
		{"GET", "/notes", ``, 200, `[{"id":1,"title":"write the report","done":true}]`},
	}
	for _, c := range cases {
		status, got := call(t, c.method, server.URL+c.path, c.body)
		if status != c.status || got != c.want {
			t.Errorf("%s %s %s: got %d %s, want %d %s", c.method, c.path, c.body, status, got, c.status, c.want)
		}
	}
	if status, _ := call(t, "GET", server.URL+"/nowhere", ""); status != 404 {
		t.Errorf("GET /nowhere: got %d, want 404", status)
	}
}

func TestTheFaultSwitchedOnEmptiesTheList(t *testing.T) {
	store := &notes.Store{}
	if _, err := store.Add("write the report"); err != nil {
		t.Fatal(err)
	}
	server := httptest.NewServer(Handler(store))
	defer server.Close()
	t.Setenv("NOTES_FAULT", "1")
	if status, got := call(t, "GET", server.URL+"/notes", ""); status != 200 || got != "[]" {
		t.Fatalf("got %d %s, want 200 []", status, got)
	}
}

// closed is a response whose body can't be written, as when the client went away.
type closed struct{ httptest.ResponseRecorder }

func (*closed) Write([]byte) (int, error) { return 0, errors.New("the client went away") }

func TestAnAnswerThatCannotBeSentIsLogged(t *testing.T) {
	var logged strings.Builder
	log.SetOutput(&logged)
	defer log.SetOutput(os.Stderr)
	answer(&closed{*httptest.NewRecorder()}, http.StatusOK, []notes.Note{})
	if !strings.Contains(logged.String(), "answering 200: the client went away") {
		t.Fatalf("logged %q", logged.String())
	}
}
