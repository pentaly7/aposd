// Package blobstore keeps opaque byte blobs on local disk under string keys.
//
// Callers see only keys and streams. How blobs are laid out on disk (sharded
// directories, temporary files, checksums) is private to this package and may
// change without affecting callers.
package blobstore

import (
	"crypto/sha256"
	"encoding/hex"
	"errors"
	"io"
	"io/fs"
	"os"
	"path/filepath"
)

// Store is a directory of blobs. The zero value is not usable; create one with
// Open. A Store is safe for concurrent use: concurrent Puts to the same key
// leave exactly one complete blob, never a mix.
type Store struct {
	root string
}

// Open returns a Store rooted at dir, creating dir if it does not exist.
func Open(dir string) (*Store, error) {
	if err := os.MkdirAll(dir, 0o755); err != nil {
		return nil, err
	}
	return &Store{root: dir}, nil
}

// Put stores everything read from r under key, replacing any existing blob.
// Readers of key see either the old blob or the new one, never a partial
// write. If reading r fails, the existing blob (if any) is left unchanged and
// the read error is returned.
func (s *Store) Put(key string, r io.Reader) error {
	final := s.pathFor(key)
	if err := os.MkdirAll(filepath.Dir(final), 0o755); err != nil {
		return err
	}
	// Write to a temporary file in the same directory and rename it into
	// place: rename is atomic on one filesystem, which is what gives readers
	// the old-or-new guarantee above.
	tmp, err := os.CreateTemp(filepath.Dir(final), ".put-*")
	if err != nil {
		return err
	}
	defer os.Remove(tmp.Name()) // no-op after a successful rename

	if _, err := io.Copy(tmp, r); err != nil {
		tmp.Close()
		return err
	}
	// Sync before rename so a crash cannot leave a renamed but empty file.
	if err := tmp.Sync(); err != nil {
		tmp.Close()
		return err
	}
	if err := tmp.Close(); err != nil {
		return err
	}
	return os.Rename(tmp.Name(), final)
}

// Get returns a reader for the blob stored under key. The caller must close
// it. ok is false if no blob is stored under key; that is not an error.
func (s *Store) Get(key string) (blob io.ReadCloser, ok bool, err error) {
	f, err := os.Open(s.pathFor(key))
	if errors.Is(err, fs.ErrNotExist) {
		return nil, false, nil
	}
	if err != nil {
		return nil, false, err
	}
	return f, true, nil
}

// Delete removes the blob stored under key. Deleting a key that has no blob
// succeeds: afterwards the key has no blob either way.
func (s *Store) Delete(key string) error {
	err := os.Remove(s.pathFor(key))
	if errors.Is(err, fs.ErrNotExist) {
		return nil
	}
	return err
}

// pathFor maps a key to its file. Keys are hashed so that any string is a
// valid key (no path traversal, no forbidden characters) and spread over 256
// subdirectories so no single directory grows too large.
func (s *Store) pathFor(key string) string {
	sum := sha256.Sum256([]byte(key))
	name := hex.EncodeToString(sum[:])
	return filepath.Join(s.root, name[:2], name)
}
