package main

import (
	"bytes"
	ed "github.com/CzarJoti/gospake2"
	spa "github.com/backkem/spake2-go"
	"testing"
)

// Public integer one. Check the byte order of the type serialized by
// generateSecrets in gospake2 v0.1.6 without generating a secret.
func TestScalarByteOrder(t *testing.T) {
	var one [64]byte
	one[0] = 1
	s, err := ed.DEFAULT_SUITE.Group.NewScalar().SetUniformBytes(one[:])
	if err != nil {
		t.Fatal(err)
	}
	var big [32]byte
	big[31] = 1
	if !bytes.Equal(s.Bytes(), one[:32]) || bytes.Equal(s.Bytes(), big[:]) {
		t.Fatal("scalar format changed, revisit report")
	}
	t.Log("default scalar exposes little-endian bytes, distinct from the RFC transcript field")
}

// Section 3.3 lists six transcript fields. AAD belongs to the key schedule.
func TestTranscriptBoundary(t *testing.T) {
	transcript := func(aad []byte) []byte {
		return spa.NewTranscript([]byte("a"), []byte("b"), []byte{1}, []byte{2}, []byte{3}, []byte{4}, aad).Bytes()
	}
	if bytes.Equal(transcript(nil), transcript([]byte("extra"))) {
		t.Fatal("AAD behavior changed, revisit report")
	}
	t.Log("Go v0.0.1 changes the transcript when AAD is present")
}
