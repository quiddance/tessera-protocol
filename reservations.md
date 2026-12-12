# Pairing reservations, development draft, 12 December 2026

The original draft below records the reservation-only baseline. The [13 December enrollment experiment](enrollment.md) supersedes its preview limitations for explicitly enabled test builds. The production review gate remains in place.

Basis: Quiddance Identity Platform §§6, 7, 11, 12, 14 and 25, protocol b3ff0f7, SDK 8a3edfd and server 1a04a06. The optional pairing-preview build exercises the initial states only. Default servers return 404. The [review gate](extensions.md) applies even to preview builds. There is no approval, credential, enrollment or collection-key path. A signature here proves control of a proposed signing key only. A relay or link holder can reserve a slot first and deny service.

## Inputs

Use V1 bounds, deterministic CBOR, literal origin, key validation and strict unpadded base64url. A generates a fresh nonzero random 32-byte session identifier and an expiry at most 120 seconds ahead (whole Unix seconds). Track both the local monotonic lifetime and wall expiry. Do not extend either on retry. Each retry sends identical payloads with new HTTP credentials where required. Private inputs stay in volatile memory. On restart discard local state and start with a fresh session. An orphaned reservation may block a replacement until expiry.

A desktop invitation carries only the version, origin, session and expiry. The Aven adapter spells it aven://pair/v1#base64url(origin).base64url(session).decimalExpiry. Other products can use their own explicit scheme with the same fields. Reject ambiguous encodings, zero session, invalid provider, invalid path, query, trailing data and links longer than 512 bytes. Never use an invitation for provider discovery.

A native scanner consumes at most 512 bytes of raw canonical CBOR [1,suite,P,"pair-qr",session,expiry,Adevice,Asign,Akem,secret]. Use an independent nonzero 32-byte random secret. Keep the scan in memory and bind the initiating device and keys for later verification. Never serialize this payload as a link. Do not submit the scan, secret, identity anchor, code or verifier to a relay. No desktop code entry or display until PAKE qualification.

## Relay

Use POST with V1 transport requirements. Start, poll and cancel use the signed HTTP format and a session for the same current initiating administrator. Bind to the exact signed membership head. Their JSON body is {session,expires,head}. Joining uses {offer} where offer is the base64url encoding of canonical [bstr(body),bstr(signature)]. The joining installation must be empty. Generate fresh device keys and sign the bytes of [1,suite,P,"pair-join",session,expiry,Bdevice,Bsign,Bkem] with Bsign's private key. This message has its own domain and conveys no membership rights.

* /v1/pair-start creates one live slot per initiating device. Identical retries succeed without extending it. A cancelled session cannot reopen.
* /v1/pair-join verifies the proof and atomically accepts a single candidate. Only an identical retry may succeed. No service session is required or returned.
* /v1/pair-poll returns the exact pending offer or null only to A. Verify the signature locally, bind to the exact invitation and reject reuse of device or key identifiers. A changed or disappearing observed candidate fails the local attempt.
* /v1/pair-cancel clears the offer and leaves a tombstone until expiry. Allow repeated cancel. Stop the local attempt even on network failure. Any membership transition invalidates previous slots through the device projection. Outstanding signed messages are bound to the previous head.

All replies are {session,expires,offer} with offer explicitly null except a populated poll. Enforce exact echo, no unknown fields. Owner checks derive the principal and device from the authenticated request. Never expose them in the response. Cap start and join at 120 requests each per minute per deployment, poll and cancel at 600 each. Expired slots immediately refuse requests, even before cleanup. Retain only a digest of the session as lookup key, owner, deadline, cancellation flag and the public signed offer until the sweep. The offer contains the session ID. Protect the database and exclude request and response content from logs.

## Local states and tests

Created → Waiting after start acknowledgement → Requested after validation. A join acknowledgement means Requested on B. Drop secrets on cancellation, failure or expiry. Offline retries may retain the exact attempt until its original deadline. Never derive trust from the relay. The transition into actual authentication is blocked pending review. Simulate simultaneous joins, response loss, wrong owner, stale state, cancellation, expiry, takeover, denial of membership, malformed records and substitution. The new routes must be absent in normal builds. No automatic polling or background registration.
