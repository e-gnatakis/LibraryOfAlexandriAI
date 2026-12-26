# Safe local Explorer and query launcher

One loopback-only process serves the human Explorer and the existing
[dynamic read-only query API](../local-query-api/README.md). It serves
**only** the exact 125 files explicitly listed in the
[reviewed asset manifest](asset-manifest.json), approximately 1 MB:
page scripts/styles/HTML, selected registry data, brand mark, and the
specific archived evidence/data and documentation needed by the reviewed
views. The manifest was frozen before implementation at
[597171e](https://github.com/e-gnatakis/LibraryOfAlexandriAI/commit/597171e3c2ba84ff9513cd3df4fa477682f2b043)
with original SHA-256 `13c0df7b32b9ac87baecd68582a3f698e2ba461781293ca6c1e7b7072e083305`.
Independent inspection identified six omitted domain SVGs. They were
explicitly added with exact pins; the corrected manifest SHA-256 is
`1796eb67c0ccdd587187764d5be1d774b10c01c325ff06c103c41a58574d422d`.
The subsequent search-explainability update changes only the exact
`web/app.js`, `web/index.html`, and `web/styles.css` asset byte pins;
current manifest SHA-256
`a1c6d8a58012686a6760761d2a8ec7f66b77b76ae4147cce29b9af11229fe13b`.
All declared HTML stylesheet/script/image dependencies are now audited,
and browser CI requires six actual loaded gallery images.

## Cold checkout

From a trusted matching checkout, use Python 3.11 or later:

```sh
python -m venv .venv
# macOS/Linux:
. .venv/bin/activate
# Windows PowerShell instead: .venv\Scripts\Activate.ps1
python -m pip install -r requirements-ci.txt
python -B scripts/safe_explorer.py --check
python -B scripts/safe_explorer.py --port 8767
```

Open [the Explorer](http://127.0.0.1:8767/web/) or query a claim from a
second terminal using the same port:

```sh
curl 'http://127.0.0.1:8767/query/v0.1/impact?kind=entity&value=artifact-exp019-replay'
python -B scripts/local_query_api.py verify --port 8767 '/query/v0.1/impact?kind=entity&value=artifact-exp019-replay'
```

The dependency setup uses the existing pinned jsonschema requirement;
transitive package versions are not a full cross-platform lock.
Installation may need package access once; the local service itself
uses only local reviewed sources. A fresh Python 3.12 isolated
environment was actually created and installed, then all 121 in the original browser launcher profile
asset checks, five local query parity cases, six intake tests,
three review tests and six HTTP tests executed. The existing actual
formal box CVR replay also passed in that environment with the separately
pinned AXIOM checkout. The browser CI exercises the same launcher from
its own fresh environment; this is not a full screen-reader audit.

## Exact permitted routes and limitations

Only `/web/` is an explicit alias for the pinned index; repository
root, `.git`, untracked files, arbitrary scripts, directory listings,
encoded traversal and non-allowlisted paths are denied. Exact
query parameters used by individual HTML pages are allowed for browser
navigation; they do not choose filesystem paths. Every permitted
file is checked at startup and again before serving. Changed, missing
or symlinked assets fail closed. HTML, scripts and styles are checked
against the reviewed manifest; JSON and documents have explicit media
types, no sniffing and a local-only content security policy. No files
are written or scripts dynamically executed on the server.

Some optional local document links in the historical views are not in
this allowlist. Such links will return unavailable; inspect the
trusted checkout or follow the explicit external source/repository
link yourself. No broad repository root or directory is exposed to fix
missing links. The launcher does not request external source URLs.

The service inherits the strict raw HTTP framing, numeric loopback
Host/Origin checks, socket inactivity timeout, request limits and
query bounds from the existing query server. It is not a public service,
does not provide identity authentication, TLS or production hardening,
and requires a trusted local machine. A local file digest is not
scientific, legal or canonical approval.
