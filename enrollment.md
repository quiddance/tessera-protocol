# Authenticated enrollment experiment, 13 December 2026

This document extends [reservations](reservations.md) in explicitly enabled local preview builds. Production enrollment remains disabled pending review. These experiments use the P-256 candidate assessed in [the interoperability lab](research/spake2/README.md). This is a recorded change from the earlier edwards25519 proposal for this preview only. There is one profile, with no negotiation or fallback. Keep preview histories separate. Earlier verifiers reject an enroll record.

## Authentication

Use [RFC 9382](https://www.rfc-editor.org/rfc/rfc9382.html) balanced SPAKE2 with P-256, SHA-256, HKDF and HMAC. The initiator is A and the applicant is B. Use uncompressed 65-byte points, prefixed with 04, and empty optional AAD. The profile identifier is Tessera-pair-1/SPAKE2-P256-SHA256-HKDF-HMAC. The preview implementation pins the three Pakery crates to 0.6.2. Their assessment and full profile interoperability remain open.

After accepting the signed offer, A generates a fresh uniform eight-digit ASCII code, including leading zeroes, by rejection sampling. For QR use the 32-byte secret already pinned to A by the local scanner. Never send either value to the server. Use a fresh attempt after any failed exchange. A and B each consume one local attempt. Polling never restarts an exchange. The original 120-second deadline applies throughout.

Let E be canonical CBOR, H be SHA-256, P be the exact configured origin and suite be QUiDDANCE-V1. The context C is E([1,suite,P,profile,mode,session,expires,Adevice,Asign,Akem,Bdevice,Bsign,Bkem,4]) with mode "desktop" or "qr". Use E(["A",bstr(C)]) and E(["B",bstr(C)]) for the two identities. Derive 64 bytes via HKDF-SHA256 with salt H(C), input the raw secret or ASCII digits and info QUiDDANCE-V1/pair/w. Interpret as a big-endian integer modulo the P-256 subgroup order and reject zero. Encode w as 32 bytes big-endian.

## Exchange and approval

POST /v1/pair-owner requires a signed request by the initiating administrator. POST /v1/pair-guest carries public or authenticated protocol messages. Both take JSON fields session, expires, step, payload, record. Use unpadded base64url for bytes. Send an empty payload to poll and null for record except when writing step 5. Responses use the reservation receipt with offer holding the frame or null. A successful final write instead acknowledges the signed record. The owner writes odd steps and reads even steps. The applicant does the reverse. Each frame is single assignment. No overwrite, skipping or deadline extension.

1. A sends hello consisting of Adevice, Asign, Akem and the A share concatenated in order. QR joiners check the scanned peer exactly.
2. B sends reply consisting of the B share followed by the 32-byte B confirmation.
3. A verifies the B confirmation and sends its 32-byte confirmation.
4. B verifies A. Both use D = H(H(C) || hello || reply). Derive K from the SPAKE2 session key with HKDF-SHA256, salt D and info QUiDDANCE-V1/pair/receipt. B sends HKDF-SHA256 of K with salt D and info QUiDDANCE-V1/pair/ready. Both outputs are 32 bytes. A checks this proof before requesting explicit local approval for B's exact identifier and service permission 4.
5. Only after approval A signs the standard membership event with operation enroll, actor A, B's fresh target and keys, rights 4 and unchanged recovery fields. Send that record and an encrypted copy of its exact signed bytes using XChaCha20-Poly1305 under K with D as AAD. Prefix the ciphertext and tag with a random 24-byte nonce. The server matches the actor and offer, verifies the signed event at the current head and atomically commits membership with a short-lived encrypted delivery. Ordinary mutation routes refuse enroll. The delivery survives slot invalidation only until expiry.

B decrypts the event, pins the genesis identifier, verifies paged history, A's keys and authority immediately before the transition, exact signed inclusion and B's keys and rights before saving. Reopen with a fresh device proof. No collection keys are transferred. Recovery still replaces all devices. After an interrupted final write refresh the administrator view and revoke any unused enrollment. A lost applicant session may require a new pairing. Cancellation cannot undo an already committed record.

Run the independent fixture generator with `uv run --locked --script conformance.py`. The additional [fixture](fixtures/enrollment.json) checks both input encodings including 00012345, role identities, scalar derivation and a signed enrollment. It does not cover the entire PAKE exchange. Keep all identifiers, messages, codes, QR contents, keys and raw requests out of logs.
