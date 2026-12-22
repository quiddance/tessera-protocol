# Experimental collection grants

This opt-in extension to the Tessera V1 draft was exercised locally on
15 December 2026. The reference implementation is Tessera e631394 with
working changes in wire/src/collections.rs and src/client/collections.rs.
No production endpoint or compatibility guarantee is implied.

Use signed POST /v1/sync-keys at the session origin. The JSON operation
is either fetch with a positive profile number, or publish with a
distribution containing a manifest and a sealed replacement checkpoint.
Authenticate each retry with a fresh request nonce. Independently verify
current service rights, subscription where applicable and device access.
A provider makes its own access decision for its own service.

The manifest author has administrator and service rights. The deterministic
CBOR header covers version, suite, origin, purpose, identity, profile,
schema, epoch, membership revision and head, author, predecessor digest,
frontier, old and new checkpoint digests and key commitment. Epoch one
requires an empty log and zero predecessor. The signature covers the
header and the complete ordered recipient list (1–32 current devices).
Each device receives an HPKE envelope bound to the header, recipient and
write permission. Verify the signature, recipient, context and opened key
commitment before accepting any replacement. No plaintext key goes to the
relay. The recipient list, permissions and ciphertext lengths are visible.

Rotate with a fresh key. Require current write authorization for the
author and compare the entire current prefix under lock. Atomically
install the successor and its grants. Permit an identical publication
retry. Reject stale membership and stale epochs. A survivor checks the
predecessor and logical edits against its local history and atomically
reseals its pending work. A removed device may retain prior downloads.

The preview assumes scripted approval and a current, complete author
replica. It does not specify multi-epoch catch-up, large replacements,
recovery enrollment or rollback detection after loss of all local state.
