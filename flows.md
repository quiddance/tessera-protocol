# Conformance profile, draft 1

The [lifecycle extension](lifecycle.md) supersedes the original 256-record limit for paged clients. Full-history calls retain that bound.


Use messages.cddl together with v1.md. Text fields match literally. Reject invalid, duplicate or missing required JSON fields. Content is always application/json. Unauthenticated bootstrap requests use a fresh proof over the challenge and operation. The issuer binds sessions to the current revision. Send no credentials to any other authority. Verify hostname and TLS. Serve only configured literal routes. This draft uses out-of-band discovery and deployment pinning. Never infer a provider from a kit.

~~~mermaid
sequenceDiagram
  actor User
  participant Client
  participant Provider
  User->>Client: Choose service and offline kit location
  Client->>Client: Verify file and save encrypted pending device
  Client->>Provider: POST challenge
  Provider-->>Client: Fresh random challenge
  Client->>Provider: POST register with signed record and proof
  Provider->>Provider: Validate, consume, serialize and issue
  Provider-->>Client: Chain and device-bound session
  Client->>Client: Replay chain and pin verified head
  Client->>Provider: On reconnect, challenge and resolve from local cursor
  Provider-->>Client: Signed suffix, if any
  Client->>Client: Verify every page with the local checkpoint
  Client->>Provider: Fresh challenge and resolve at the verified tip
  Provider-->>Client: Empty page and new device-bound session
~~~

~~~mermaid
sequenceDiagram
  participant New
  participant Provider
  New->>New: Check kit, derive authorities
  New->>Provider: Fresh challenge then resolve as recovery authority per page
  Provider-->>New: Public records, no session
  New->>New: Verify anchor, generation, permissions and signatures
  New->>New: Persist fresh device and signed takeover
  New->>Provider: New challenge then takeover proof
  Provider->>Provider: Replace device set and invalidate sessions atomically
  Provider-->>New: Exact accepted record
  New->>Provider: Resolve from previous tip with new device proof
  Provider-->>New: Signed suffix
  New->>New: Verify exact takeover inclusion
  New->>Provider: Resolve at verified tip with fresh proof
  Provider-->>New: Empty page and device-bound session
  New->>New: Verify, checkpoint and offer kit rotation
~~~

Local lifecycle is empty → prepared in memory → pending persisted → connected. A saved device opens locked. On interruption, attempt a fresh session at the signed intended head. For genesis, retry registration with the same record. For ordinary changes resubmit only when a fresh proof authenticates the prior head. For outstanding recovery require the same kit again if the new head is absent. On verified competing intent, pin the successor and report conflict. If takeover lost, require explicit recovery again. On conflicting evidence about a pinned prefix, retain the pin and fail closed. Never send the recovery file. Rotation exports a distinct file before committing any change. Keep the previous file until the new head is verified.

Endpoint limits per minute per deployment are 240 challenges, 30 registrations, 120 each for history, recover, takeover and session, 600 each for resolve, commit, membership and change. 401 means refused, 404 unavailable, 413 too large, 429 throttled and 503 temporarily unavailable. Never retry invalid data. Back off on service failure and wait for the next minute on throttling. Sign again on every retry. Commitment is established only by the verified history. Membership changes require a live admin session whose device matches the actor. Recovery transitions use the recovery endpoint exclusively. Only resolve can page through signed history.

Run `uv run --locked --script conformance.py` to compare independent encodings. The fixture's test secrets are synthetic. Its kit and recipient encryption keys test separate properties, so the kit does not recover the fixture genesis. All invalid entries must fail. No developer needs private binaries to reproduce these bytes.
