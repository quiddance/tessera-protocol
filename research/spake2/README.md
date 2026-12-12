# SPAKE2 qualification for Tessera

12 December 2026 · Research only · Quiddance Identity Platform §§6, 7.2 and 11

**Keep enrollment disabled. Prioritize a review of Pakery 0.6.2 with the RFC 9382 P-256, SHA-256, HKDF and HMAC suite.** This is a candidate for assessment. No production library, group or password mapping has been selected. No product dependency, approval flow or server capability changed.

The brief requires balanced SPAKE2 and prefers edwards25519. P-256 is also [listed in RFC 9382 §6](https://www.rfc-editor.org/rfc/rfc9382.html#section-6). It has published test cases and an independently implemented peer that could exchange messages in this investigation. Adopting it would change the candidate group in [the pairing proposal](../../extensions.md) and requires review and an explicit recorded decision. Keep one suite for both devices and no runtime fallback. The [reservation draft](../../reservations.md) still stops at a public proposal.

## Checks actually executed

The lab uses public vectors and synthetic data. The Rust and Go processes exchange shares and confirmation tags over local pipes. It compares their output keys only after both confirmations pass. No cloud account, server, device key or live pairing code is involved.

| Check | Result |
|---|---|
| [RFC 9382 Appendix B](https://www.rfc-editor.org/rfc/rfc9382.html#appendix-B) on Rust | All four P-256 cases matched both public shares, both confirmation tags and both copies of Ke. The input is the RFC text, pinned by SHA-256. |
| Go module tests | backkem/spake2-go v0.0.1 passed its four RFC cases and its local tests. CzarJoti/gospake2 v0.1.6 passed its own positive and negative tests. |
| Rust against Go P-256, same binary identities, empty optional AAD | 20/20 confirmed and agreed on Ke, 10 with Rust in each role. |
| Same identities and same nonempty optional AAD on both peers | 0/20 confirmed. This is an interoperability failure. |
| Different synthetic input, changed identity, altered first confirmation | 0/60 confirmed, 20 trials per mismatch. These are expected rejections. |
| Go serialization checks | Observed the extra AAD field in the P-256 Go transcript and little-endian scalar bytes in the Go edwards25519 default group. |
| Portability | The isolated Rust driver passed cargo check for both x64 and ARM64 Windows MSVC and Linux GNU, ARM64 iOS device and simulator, and ARM64 Android on the macOS host. Execution took place only on Apple Silicon macOS. |
| Dependency hygiene | Locked Rust test graph scanned with the local RustSec database at 9af89d8dc, 1,641 advisories and 46 packages, no matches. Go module verification, go vet and strict Rust Clippy passed. No independent audit was performed. |

The RFC vectors supply the scalars directly. For the interoperation experiment the Rust side takes the same synthetic SHA-256-derived input used by the Go default. This is a test adapter only. Neither experiment qualifies the proposed eight-digit or QR mapping, or tests the full Tessera context. The driver uses a test-only deterministic constructor for RFC cases and fresh library-generated ephemeral shares for interoperation. Do not include the driver or its dependency features in a product.

## Why the cases differ

1. [RFC 9382 §3.3](https://www.rfc-editor.org/rfc/rfc9382.html#section-3.3) defines a transcript with two identities, two shares, the common group element and a fixed-width big-endian scalar. The field lengths are little-endian. [Section 4](https://www.rfc-editor.org/rfc/rfc9382.html#section-4) includes optional AAD in confirmation key derivation. [The Go v0.0.1 transcript](https://github.com/backkem/spake2-go/blob/v0.0.1/transcript.go#L39-L72) appends nonempty AAD to the transcript as well. [Pakery's key schedule](https://github.com/djx-y-z/pakery/blob/6abbf8235e40d7bce975a44aaf423d0e3c436df6/pakery-spake2/src/transcript.rs) uses AAD in confirmation key derivation. The Go implementation is useful as a limited test peer. Do not use its extra encoding as a protocol requirement.
2. [CzarJoti/gospake2 v0.1.6](https://github.com/CzarJoti/gospake2/blob/v0.1.6/protocol.go#L92-L108) serializes the scalar with w.Bytes(). Its [default scalar](https://github.com/CzarJoti/gospake2/blob/v0.1.6/internal/ed25519/ed25519.go) provides [little-endian bytes](https://github.com/FiloSottile/edwards25519/blob/v1.1.0/scalar.go#L206-L213). A public integer-one check confirmed the difference. This is a source and serialization finding. No second edwards25519 peer was qualified. Reducing input bytes to a scalar and serializing that scalar into the transcript are separate operations. The proposal must specify both.
3. A matching pair of implementations can share a deviation. Local round trips and the official P-256 vectors cover different evidence. The [RFC Editor errata list](https://www.rfc-editor.org/errata.json) had no RFC 9382 entries at the check date.

## Selection record

| Candidate | Evidence and disposition |
|---|---|
| [Pakery balanced SPAKE2](https://docs.rs/crate/pakery-spake2/latest) | The [P-256 suite](https://github.com/djx-y-z/pakery/blob/6abbf8235e40d7bce975a44aaf423d0e3c436df6/pakery-crypto/src/suites.rs) is distinct from the Ristretto example. The three Pakery crates tested are 0.6.2, released 26 October 2026, MIT or Apache-2.0. [Upstream](https://github.com/djx-y-z/pakery#security) disclaims independent audit. Best review candidate. |
| [RustCrypto spake2](https://docs.rs/crate/spake2/0.5.0-pre.0) | Checked 0.4.0 and 0.5.0-pre.0. The Python-compatible exchange uses a role prefix and a distinct derivation. It does not supply the required RFC exchange with mutual confirmation out of the box. Upstream disclaims independent audit. |
| [Go P-256](https://pkg.go.dev/github.com/backkem/spake2-go) and [C++ P-256](https://github.com/backkem/spake2_cpp) | Both projects warn about absent formal security review. Go v0.0.1 is the tested comparison peer. C++ was evaluated from documentation only. |
| [Go edwards25519](https://github.com/CzarJoti/gospake2) | The transcript scalar encoding above disqualifies the current default. The default password mapping also differs from the proposed one. |
| [BoringSSL](https://boringssl.googlesource.com/boringssl/+/refs/heads/main/include/openssl/curve25519.h) and [compatible C ports](https://github.com/MuntashirAkon/spake2-c) | The public API references an earlier draft. BoringSSL compatibility does not establish final RFC interoperability. |
| [Kerberos SPAKE](https://www.rfc-editor.org/rfc/rfc9588.html) and [SPAKE2+](https://www.rfc-editor.org/rfc/rfc9383.html) | Different protocols. Neither meets the balanced RFC 9382 requirement. |

This survey covers public releases, repositories, standards and published review statements. No sufficiently reviewed implementation for the proposed profile was identified. Unpublished assessments may exist.

## Narrowest next review

* Request any existing independent assessment from Pakery covering the exact P-256 code, dependency revisions and mutual confirmation. If unavailable, scope an external review to that implementation and the Tessera integration. No maintainer or reviewer was contacted.
* Write one candidate profile for review. Define the input bytes and scalar mapping separately for fixed-width desktop codes and high-entropy QR material. Specify scalar encoding, point validation, expiry, role identities, canonical context, optional AAD, and the order of both confirmation messages. Keep provider, version, purpose, session, both roles, both sets of keys and permissions authenticated. Never discard context to make a test pass.
* Require independent vectors for the actual mappings and full context, including leading zeros, QR input, both messages and both confirmations. If AAD is used, require a peer that implements §4 correctly. For edwards25519, require a separate conformant implementation and independently generated vectors because Appendix B covers P-256 only.
* Review the Rust boundary that prevents use of the derived key before mutual confirmation. Review entropy failure, single-use attempts, cancellation, expiry, restart, revocation, explicit initiating-device approval and exact signed membership inclusion. Complete native runtime testing on each target before release.

## Reproduction

Run `bash check.sh` in this directory with Cargo, Go, Python 3 and curl. The first run needs network access to download the pinned dependencies and public RFC. Use `bash check.sh --targets` to include compile checks if the seven Rust targets are installed. The report used Rust 1.96.0 and Go 1.26.3. All outputs are local. The checks for known differences are regression observations for these exact versions, not requirements for a conforming library.
