# Authenticated enrollment experiment, 13 December 2026

This document extends [reservations](reservations.md) in explicitly enabled local preview builds. Production enrollment remains disabled pending review. These experiments use the P-256 candidate assessed in [the interoperability lab](research/spake2/README.md). This is a recorded change from the earlier edwards25519 proposal for this preview only. There is one profile, with no negotiation or fallback. Keep preview histories separate. Earlier verifiers reject an enroll record.

## Authentication

Use [RFC 9382](https://www.rfc-editor.org/rfc/rfc9382.html) balanced SPAKE2 with P-256, SHA-256, HKDF and HMAC. The initiator is A and the applicant is B. Use uncompressed 65-byte points, prefixed with 04, and empty optional AAD. The profile identifier is Tessera-pair-1/SPAKE2-P256-SHA256-HKDF-HMAC. The preview implementation pins the three Pakery crates to 0.6.2. Their assessment and full profile interoperability remain open.

After accepting the signed offer, A generates a fresh uniform eight-digit ASCII code, including leading zeroes, by rejection sampling. For QR use the 32-byte secret already pinned to A by the local scanner. Never send either value to the server. A and B each consume one reservation. A desktop confirmation mismatch can start another exchange within that reservation. All other failures require a new invitation. Polling never restarts an exchange. The original 120-second deadline applies throughout.

Let E be canonical CBOR, H be SHA-256, P be the exact configured origin and suite be QUiDDANCE-V1. The context C is E([1,suite,P,profile,mode,session,expires,Adevice,Asign,Akem,Bdevice,Bsign,Bkem,4]) with mode "desktop" or "qr". On desktop retries append the positive round number as a fifteenth unsigned array element before deriving any keys. Use E(["A",bstr(C)]) and E(["B",bstr(C)]) for the two identities. Derive 64 bytes via HKDF-SHA256 with salt H(C), input the raw secret or ASCII digits and info QUiDDANCE-V1/pair/w. Interpret as a big-endian integer modulo the P-256 subgroup order and reject zero. Encode w as 32 bytes big-endian.

## Exchange and approval

POST /v1/pair-owner requires a signed request by the initiating administrator. POST /v1/pair-guest carries public or authenticated protocol messages. Both take JSON fields session, expires, step, payload, record and an optional unsigned byte round (default zero, omitted on the first exchange). Use unpadded base64url for bytes. Send an empty payload to poll and null for record except when writing step 5. Responses use the reservation receipt with offer holding the frame or null. A successful final write instead acknowledges the signed record. The owner writes odd steps and reads even steps. The applicant does the reverse. Each frame is single assignment within its round. No overwrite, skipping or deadline extension.

1. A sends hello consisting of Adevice, Asign, Akem and the A share concatenated in order. QR joiners check the scanned peer exactly.
2. B sends reply consisting of the B share followed by the 32-byte B confirmation.
3. A verifies the B confirmation and sends its 32-byte confirmation.
4. B verifies A. Both use D = H(H(C) || hello || reply). Derive K from the SPAKE2 session key with HKDF-SHA256, salt D and info QUiDDANCE-V1/pair/receipt. B sends HKDF-SHA256 of K with salt D and info QUiDDANCE-V1/pair/ready. Both outputs are 32 bytes. A checks this proof before requesting explicit local approval for B's exact identifier and service permission 4.
5. Only after approval A signs the standard membership event with operation enroll, actor A, B's fresh target and keys, rights 4 and unchanged recovery fields. Send that record and an encrypted copy of its exact signed bytes using XChaCha20-Poly1305 under K with D as AAD. Prefix the ciphertext and tag with a random 24-byte nonce. The server matches the actor and offer, verifies the signed event at the current head and atomically commits membership with a short-lived encrypted delivery. Ordinary mutation routes refuse enroll. The delivery survives slot invalidation only until expiry.

### Desktop corrections

Only a well-formed reply whose confirmation fails at A can trigger another desktop round. Preserve the signed offer, both device identities, original session, expiry and eight digits. Keep the digits in memory on A only while awaiting a match. Destroy the failed exchange state on both sides. A waits at least two seconds from the previous hello acknowledgement before sending a fresh step 1 with the next round number. Both peers generate fresh SPAKE2 shares for every round.

Under the slot lock the relay accepts this signed transition only from the initiating administrator after steps 1 and 2, with the same identity prefix, a different share and at least two seconds since the previous hello. Replace the old frames atomically. A step 3 poll for the immediately preceding round returns the single byte 0x00 in the receipt offer. This is a retry signal only. A successful confirmation is 32 bytes. Reject other stale and skipped rounds. Bind final delivery to the successful round.

On receiving that signal B obtains the next hello, checks the same peer and prompts for corrected digits. Never resubmit automatically. A successful match closes corrections before explicit approval. Expiry, cancellation, an invalid point, a failed QR exchange or a declined approval ends the attempt. Each correction permits another online guess within the original deadline. This change requires review before production use.

### Receipt verification

B decrypts the event, pins the genesis identifier, verifies paged history, A's keys and authority immediately before the transition, exact signed inclusion and B's keys and rights before saving. Reopen with a fresh device proof. No collection keys are transferred. Recovery still replaces all devices. After an interrupted final write refresh the administrator view and revoke any unused enrollment. A lost applicant session may require a new pairing. Cancellation cannot undo an already committed record.

Run the independent fixture generator with `uv run --locked --script conformance.py`. The additional [fixture](fixtures/enrollment.json) checks the initial desktop code 00012345, its first retry, QR input, role identities, scalar derivation and a signed enrollment. It does not cover the entire PAKE exchange. Keep all identifiers, messages, codes, QR contents, keys and raw requests out of logs.

## Optional private device descriptions, 13 December 2026

This extension is confined to the opt-in experiment. Both endpoints select it explicitly before the exchange. Steps 1–3, context, permissions, expiration, approval target and signed membership bytes are unchanged. Implementations expecting this extension reject the original frames and vice versa. The same desktop correction rules apply before step 3. Terminal failures require a fresh attempt.

Each sender confirms a display name, model and platform locally. Encode the tuple as deterministic CBOR [1, name, model, platform] and append zero bytes to exactly 256 bytes. Each field is nonempty UTF-8, limited to 96, 80 and 24 bytes respectively. Reject leading or trailing Unicode whitespace, control characters, U+061C, U+200E–200F, U+2028–202E and U+2066–2069. Verify canonical encoding and all padding. These strings are self-reported. Never use them in place of the device identifier, keys, role or permission checks.

4. B verifies A as above. Derive a 32-byte key with HKDF-SHA256 using K as input, D as salt and the ASCII info string `QUiDDANCE-V1/pair/applicant-info/v1`. Under this key seal the original 32-byte ready proof followed by B’s padded description. Use XChaCha20-Poly1305, D as AAD, a fresh random 24-byte nonce prefix and a 16-byte tag. The result is exactly 328 bytes. A authenticates and decodes the frame and checks the entire original proof before showing the description alongside the exact applicant ID. Require approval of that ID for Services only.
5. Once approved, A appends A’s padded description to the exact signed record inside the original encrypted delivery under K. The public signed record is unchanged. B authenticates the delivery, separates the final 256 bytes and performs the original inclusion, authority, key and replay checks on the remaining record before caching the peer description.

The relay accepts either the original 32-byte fourth frame or the extended 328-byte frame and requires a fifth frame exactly 40 or 296 bytes longer than the public record respectively, with a 2088-byte upper limit. It can distinguish the two modes but receives neither description in plaintext. There are no new cloud fields. Keep peer descriptions in encrypted local storage keyed by active device IDs and remove them on membership removal. Clear the cache on recovery or closure. No third-device sharing, continuity guarantee or new trust in peer-supplied text follows. Independent review and interoperability testing of the extension remain open.
