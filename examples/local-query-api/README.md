# Local read-only query HTTP API v0.1

The Library's prior claim and workflow APIs generate static files.
This separate **loopback-only query API** runs the existing validated
query functions on demand, without serving an arbitrary filesystem,
fetching remote sources, writing data, executing AXIOM, or accepting
credentials. It does not replace the historical claim exports v0.1–0.3,
workflow archive or evidence packets.

## Run locally

From the repository root with existing CI dependencies installed:

```sh
python scripts/local_query_api.py serve --port 8767
```

The bind address is fixed to `127.0.0.1`; there is no public-host option.
Queries use GET and exact routes under `/query/v0.1/`:

| Route | Parameters |
| --- | --- |
| `capabilities` | none |
| `claim` | exact `id`; no replay option |
| `graph` | exact `start`, `end`; optional repeated unique `predicate`, `max_hops` 1–6, `max_paths` 1–50, `max_expansions` 1–5000 |
| `impact` | exact `kind`, `value`; optional `hops` 0–4, `max_expansions` 1–500 |
| `comparison` | two or three distinct exact repeated `claim` values; optional `hops` 1–4, `max_paths` 1–10, `max_expansions` 1–500 |
| `license` | optional literal `query` filter |

For example:

```sh
curl 'http://127.0.0.1:8767/query/v0.1/impact?kind=entity&value=artifact-exp019-replay'
curl 'http://127.0.0.1:8767/query/v0.1/comparison?claim=claim-exp019-qmaps&claim=claim-exp019-correlations'
curl 'http://127.0.0.1:8767/query/v0.1/license?query=NOASSERTION'
```

The response body is the existing CLI's exact deterministic JSON,
not a new scientific verdict or a changed record format. The five
[frozen actual CLI response digests and query targets](frozen-targets.json)
were recorded before HTTP implementation in
[5a6f077](https://github.com/e-gnatakis/LibraryOfAlexandriAI/commit/5a6f077b3d042c134fe4a6cdbf8ad53ad04c2adf).
Live socket tests exercise all five and compare exact response bytes to
the current trusted local CLI.

## Independently check a response

From a separately trusted matching Library checkout:

```sh
python scripts/local_query_api.py verify --port 8767 '/query/v0.1/impact?kind=entity&value=artifact-exp019-replay'
```

The client uses only explicit loopback HTTP, no proxy/redirect handling,
validates raw HTTP/1.1 response line and exact ASCII header framing
with the same line/count/aggregate limits. Malformed or folded
headers, duplicate critical fields, transfer/content encoding and extra
bytes beyond the declared response length fail closed even when the
expected JSON body itself matches. Connection-close framing, media
type, length, digest header and exact response bytes are checked
against the client’s own local recomputation. A repinned altered result fails.
The server digest header is an integrity hint, not source authentication.
Historical static clients remain unchanged.

## Boundary and limits

A single-process local server with bounded queue and five-second
socket inactivity timeout, 4096-character request target, 16 parsed
query fields, explicit per-query bounds and 2 MiB response cap. Before
query dispatch, raw HTTP/1.1 request line and headers are validated for
exact ASCII framing, an 8 KiB line limit, 16 KiB aggregate header limit
and at most 32 header fields. Folded, malformed, control-character or
whitespace-before-colon header lines fail closed instead of hiding
subsequent Host, Origin or framing fields.
HTTP/1.1 exact numeric loopback Host matching the actual port is
required; foreign Origin, request bodies, transfer encoding, duplicate
parameters except explicitly repeated selectors, and unknown routes
are rejected. No cross-origin response permission is added. No request
headers or query content are logged by the service.

There is no auth, TLS, public binding, rate-limiting service or production
hardening claim; it is intended only for a trusted local machine.
Software running locally can access it. Socket timeout is inactivity,
not an absolute elapsed-request deadline, so this is not a public
denial-of-service protection. No scientific truth, permission to reuse,
canonical admission, or backend execution is implied by retrieval.
