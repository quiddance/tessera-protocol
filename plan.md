# Implementation order and gates

0. Commit research, protocol, threat model and decisions before security code.
1. Build a shared validator, challenge proof, client key custody, registration and device sessions. Exercise PostgreSQL on disposable data and compare independent vectors.
2. Add takeover, rotation, checkpoint recovery and management. Keep add-device disabled until the PAKE gate in extensions.md clears. Test interruption and replay.
3. Implement billing separately with Stripe sandbox only. Pin 2026-11-18.endive, derive customer server-side, verify exact body, reconcile authoritative state and deny stale grants. Primary references checked 2026-12-12 at https://docs.stripe.com/api/versioning, https://docs.stripe.com/api/checkout/sessions/create, https://docs.stripe.com/api/customer_portal/sessions/create, https://docs.stripe.com/api/idempotent_requests and https://docs.stripe.com/webhooks.
4. Compose optional native providers. Verify standalone and managed builds separately. No real profiles or secrets. No changes to release pipelines without qualification.
5. Maintain future contracts in extensions.md. No sync, group or inference engine.
6. Run negative, property, interoperability, concurrency, fuzz, platform, payment, recovery and operational tests. Record executed scope, dependency and license findings. Require independent cryptographic and production security assessment, provider review, restoration drill and platform evidence before enabling production. No live billing or cloud deployment.
