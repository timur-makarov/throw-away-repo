// Package notes holds the notes of one running service.
package notes

import (
	"errors"
	"fmt"
	"strings"
	"sync"
)

// ErrNoTitle is what Add answers for an empty title.
var ErrNoTitle = errors.New("a note needs a title")

// Note is one note; IDs start at 1 and follow the order of adding.
type Note struct {
	ID    int    `json:"id"`
	Title string `json:"title"`
	Done  bool   `json:"done"`
}

// Store keeps notes in memory and may be used from many goroutines.
type Store struct {
	mu    sync.Mutex
	items []Note
}

// Add keeps a new note and returns it.
func (s *Store) Add(title string) (Note, error) {
	title = strings.TrimSpace(title)
	if title == "" {
		return Note{}, ErrNoTitle
	}
	s.mu.Lock()
	defer s.mu.Unlock()
	note := Note{ID: len(s.items) + 1, Title: title}
	s.items = append(s.items, note)
	return note, nil
}

// All returns a copy of every note, oldest first.
func (s *Store) All() []Note {
	s.mu.Lock()
	defer s.mu.Unlock()
	return append([]Note{}, s.items...)
}

// Finish marks a note done and reports whether there is one with that ID.
func (s *Store) Finish(id int) bool {
	s.mu.Lock()
	defer s.mu.Unlock()
	if id < 1 || id > len(s.items) {
		return false
	}
	s.items[id-1].Done = true
	return true
}

// Rename gives note id a new title and reports whether there is a note with that ID.
func (s *Store) Rename(id int, title string) (bool, error) {
	title = strings.TrimSpace(title)
	if title == "" {
		return false, ErrNoTitle
	}
	s.mu.Lock()
	defer s.mu.Unlock()
	if id < 1 || id > len(s.items) {
		return false, nil
	}
	s.items[id-1].Title = title
	return true, nil
}

// RenameAll renames each note named in titles, and stops at the first title that is refused.
func (s *Store) RenameAll(titles map[int]string) error {
	for id, title := range titles {
		if _, err := s.Rename(id, title); err != nil {
			return fmt.Errorf("note %d: %w", id, err)
		}
	}
	return nil
}
