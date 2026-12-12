// Standalone public-fixture exchange. Do not use as application code.
package main

import (
	"bufio"
	"crypto/sha256"
	"encoding/hex"
	"fmt"
	spa "github.com/backkem/spake2-go"
	"os"
	"os/exec"
)

func check(e error) {
	if e != nil {
		panic(e)
	}
}
func must(b []byte, e error) []byte { check(e); return b }
func exercise(role, mode string) bool {
	cmd := exec.Command("./target/debug/rfc9382-check", role)
	cmd.Stderr = os.Stderr
	w, e := cmd.StdinPipe()
	check(e)
	r, e := cmd.StdoutPipe()
	check(e)
	scan := bufio.NewScanner(r)
	check(cmd.Start())
	defer func() { w.Close(); check(cmd.Wait()) }()
	send := func(b []byte) { _, e := fmt.Fprintln(w, hex.EncodeToString(b)); check(e) }
	line := func() string {
		if !scan.Scan() {
			panic("peer closed")
		}
		return scan.Text()
	}
	recv := func() []byte { return must(hex.DecodeString(line())) }
	o := spa.DefaultOptions()
	o.IdentityA = []byte("A\x00fixture-1")
	o.IdentityB = []byte("B\x00fixture-1")
	if mode == "aad" {
		o.AAD = []byte("synthetic context")
	}
	// Match this Go peer's fixed test-input mapping only. No proposed production password encoding.
	input := []byte("00012345")
	digest := sha256.Sum256(input)
	send(digest[:])
	send(o.IdentityA)
	send(o.IdentityB)
	send(o.AAD)
	if mode == "identity" {
		o.IdentityB = []byte("B\x00fixture-2")
	}
	if mode == "input" {
		input = []byte("00012346")
	}
	var peer *spa.SPAKE2
	if role == "A" {
		peer = spa.NewServer(input, o)
		send(must(peer.Exchange(recv())))
		ca := recv()
		if mode == "tag" {
			ca[0] ^= 1
		}
		cb, err := peer.Confirm(ca)
		if err == spa.ErrInvalidConfirmation {
			// Ensure Rust exits without comparing any secret on failed confirmation.
			send(nil)
			if line() != "declined" {
				panic("missing rejection")
			}
			return false
		}
		check(err)
		send(cb)
	} else {
		peer = spa.NewClient(input, o)
		send(must(peer.Start()))
		ca := must(peer.Finish(recv()))
		if mode == "tag" {
			ca[0] ^= 1
		}
		send(ca)
		v := line()
		if v == "declined" {
			return false
		}
		check(peer.Verify(must(hex.DecodeString(v))))
	}
	send(must(peer.SharedKey()))
	return line() == "confirmed"
}
func main() {
	for _, mode := range []string{"identities-only", "aad", "input", "identity", "tag"} {
		for _, role := range []string{"A", "B"} {
			count := 0
			for i := 0; i < 10; i++ {
				if exercise(role, mode) {
					count++
				}
			}
			fmt.Printf("%s Rust=%s confirmed=%d/10\n", mode, role, count)
			// Reproduce the observations for these specific pinned versions.
			// Identical nonempty AAD should work between conformant peers.
			if (mode == "identities-only" && count != 10) || (mode != "identities-only" && count != 0) {
				panic("unexpected outcome")
			}
		}
	}
}
