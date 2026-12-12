#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
if [[ ! -f rfc9382.txt ]]; then
  curl -fsSL https://www.rfc-editor.org/rfc/rfc9382.txt -o rfc9382.txt
fi
cargo build --locked --quiet
python3 extract.py | target/debug/rfc9382-check vectors
go mod download
go mod verify
go test -count=1 github.com/backkem/spake2-go github.com/CzarJoti/gospake2
go test -count=1 -v .
go run interop.go
if [[ "${1:-}" == --targets ]]; then
  for arch in aarch64-pc-windows-msvc x86_64-pc-windows-msvc x86_64-unknown-linux-gnu aarch64-unknown-linux-gnu aarch64-apple-ios aarch64-apple-ios-sim aarch64-linux-android; do
    echo "$arch"
    cargo check --locked --quiet --target "$arch"
  done
fi
