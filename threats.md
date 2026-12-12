# Threat model, draft 1

Trust the unlocked endpoint, native credential adapter, OS entropy, verified library build, configured origin and TLS trust roots. Trust the service for operational authorization, payment and availability only. C confidentiality, I integrity, A authenticity, Z authorization, U availability, M metadata. Tests below are release requirements, not results.

|Boundary and attacker capability|Asset and guarantee|Control and required test|Residual|
|---|---|---|---|
|Database reader or writer|C A device secrets and membership|Store public records and hashes. Inject forged member and replay signed history|Identifiers, timing and relationships visible. Deletion or old snapshot possible|
|Backend controls replies and forks|I A checkpoints|Verify genesis and every signer, compare local prefix. Present stale and divergent chains|Isolated devices and fresh recovery may see valid stale views. No availability guarantee|
|Proxy rewrites requests or network intercepts token|A C API|TLS 1.3 and strict signed targets. Change host, route, digest and clock. Reuse token without key|Trusted ingress sees metadata and can deny service|
|Session theft, replay or revoked device reconnect|Z sessions|Fresh challenge, scoped tokens, current membership, atomic nonce insert. Race identical calls and revoke|Prior downloads remain|
|Relay steals link, changes joining key or guesses online/offline|A C enrollment|Gate PAKE. Test substituted keys, reordered, dropped, replayed and duplicated messages, wrong confirmations and fresh local budget|Denial and one online guess per approved attempt|
|Intercepted QR or fraudulent approval|Z membership|Native-only secret and explicit origin approval. Replay after expiry or revocation|User can approve wrong peer|
|Stolen locked or compromised unlocked client|C Z device custody|Protected keys. Test missing credentials, cancellation and revocation|Unlocked code can sign or copy data|
|Stolen, lost or rolled-back kit|A U recovery|Current generation and signed takeover. Try old kit, remove every route and recover from old snapshot|Loss can be permanent. Possession grants takeover|
|Competing administrators|I membership|Serialize head changes and reject stale intents. Race rotation and revocation|Valid signer can act first|
|Untrusted client or reverse engineered build|Z grants|No embedded authority. Change client limits and assert server denial|Abuse within quotas|
|Provider confusion|C A credentials|Namespace by pinned origin. Swap endpoints, kits, storage and signatures|Compromised selected provider can withhold service|
|Fraudulent subscription, redirect or portal customer|Z payments|Derive owner from principal. Attempt foreign reference and bogus plan|Stripe sees payer information|
|Forged, duplicate or reordered payment events|I grants|Raw HMAC, tolerance, durable deduplication and authoritative refetch. Simulate restart and refund|Bounded stale projections|
|Anonymous flood|U database and CPU|Rate, size, connection and lifetime limits. Load-test contention and cleanup|Distributed exhaustion still possible|
|Dependency compromise|C I keys|Locked dependencies, review advisories and independent vectors. Test modified fixtures|Build host remains trusted|
|Logging, crashes, marketing scripts|C M secrets|No payload logging. Check malformed inputs and rendered return pages for leakage|OS dumps and backups need separate controls|
|Malicious WASM delivery|C guest content|Separate rights. Attempt personal operations with guest authorization|Web code can exfiltrate visible content|
