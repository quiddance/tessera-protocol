<p align="center">
  <a href="https://quid.dance/projects/tessera-protocol/"><img src=".github/logo.svg" alt="Tessera Protocol logo" width="112" height="112"></a>
</p>

<h1 align="center">Tessera Protocol</h1>

<p align="center">
  <strong>The wire format for Tessera accounts and devices</strong>
</p>

<p align="center">
  <a href="https://github.com/quiddance/tessera-protocol/actions/workflows/conformance.yml"><img src="https://github.com/quiddance/tessera-protocol/actions/workflows/conformance.yml/badge.svg?branch=main" alt="Protocol vectors CI"></a>
  <a href="openapi.json"><img src="https://img.shields.io/badge/OpenAPI-3.1-baa4ff" alt="OpenAPI 3.1"></a>
  <a href="v1.md"><img src="https://img.shields.io/badge/status-draft%201-ffb477" alt="Draft 1"></a>
</p>

<p align="center">
  <a href="https://quid.dance/docs/tessera-protocol/">Documentation</a> &nbsp;·&nbsp;
  <a href="v1.md">Specification</a> &nbsp;·&nbsp;
  <a href="flows.md">Flows</a> &nbsp;·&nbsp;
  <a href="#check-an-implementation">Fixtures</a> &nbsp;·&nbsp;
  <a href="https://github.com/quiddance/tessera">Rust SDK</a>
</p>

---

Tessera Protocol describes how a client registers an account with a provider, authorizes devices and recovers access. It defines the messages each side exchanges and the history a returning client checks before it resumes a session. You can implement the wire format without the Quiddance client or server source.

> [!IMPORTANT]
> Draft 1, 12 December 2026. The protocol is under review. It has no security or production clearance.

## Follow a registration

Start with the [sequence diagrams](flows.md). Follow a new installation through registration, then see how it reconnects with the checkpoint it saved locally. The [version 1 specification](v1.md) defines the records and the rules for accepting them.

| To understand | Read |
| --- | --- |
| How clients, providers and devices fit together | [Architecture and decisions](architecture.md) |
| Which HTTP requests and responses to implement | [OpenAPI](openapi.json) |
| How to encode the message fields | [CDDL schemas](messages.cddl) |
| How a returning client reads changes in pages | [Lifecycle extension](lifecycle.md) |
| What the design assumes and what remains open | [Threat model](threats.md) and [review plan](plan.md) |

The lifecycle extension replaces the original 256-record limit for paged clients. Calls that request the entire history still have that limit.

## Check an implementation

Compare your output with the [version 1 fixtures](fixtures/v1.json). The [Python script](conformance.py) independently reproduces the synthetic values and checks them against the files in this repository.

Run the same check as CI from the repository root with [uv](https://docs.astral.sh/uv/) and Python 3.13 or newer.

```sh
uv run --locked --script conformance.py
```

The command also checks the [enrollment fixtures](fixtures/enrollment.json). Passing these checks establishes agreement on the examples only.

## Experimental enrollment

The [reservation flow](reservations.md) and [authenticated enrollment experiment](enrollment.md) describe the opt-in pairing preview. See [extensions](extensions.md) for proposed changes beyond that profile.

## Reporting concerns

Contact the Quiddance organization maintainers through an established private channel. Use synthetic fixtures only. Never include keys, recovery kits, tokens or user records in a report.

A verified public security contact is still required before release.
