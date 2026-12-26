# Limited licensing scope (phase 1)

**Licensor of the covered original material:** Efstathios Ignatakis.

This notice defines an explicit, limited public license grant effective when this notice is merged into the repository's `main` branch. It identifies exactly the approved original material in the reviewed source revision `6be0332c9fb3af119d8de13a5d18310c10562a5e`. Recording these license terms in a draft branch does not expand the grant. It is not a repository-wide software license, public release, or statement that every repository file is open source.

The licensor makes the original material identified in the following table available under its specified license, subject to that license's terms. The Git blob IDs identify the reviewed bytes. Only the original portions for which the licensor has authority to grant rights are included. For the two documentation files, original prose is under [CC BY 4.0](LICENSES/CC-BY-4.0.txt); original executable code or command snippets in those same files are under [Apache-2.0](LICENSES/Apache-2.0.txt). This does not relicense third-party material, quoted content, external references, or factual data.

| Exact path | Reviewed Git blob SHA-1 | License for original material |
| --- | --- | --- |
| `scripts/validate_registry.py` | `fc0aaf576b1ce2c8b1076835899c6ee9e5ac4794` | Apache-2.0 |
| `scripts/detect_duplicates.py` | `65adb127e11a980bd0c26ac50edbbf791cf010d0` | Apache-2.0 |
| `scripts/search_registry.py` | `c38cec050035cf4658f4282aaefbc0f9f00a4400` | Apache-2.0 |
| `scripts/query_graph.py` | `85615c196eb1fc6fc77793c901955505f85ef64f` | Apache-2.0 |
| `scripts/inspect_evidence.py` | `e6ea3d62359043f8dbcf1b42ab7fb444771451d0` | Apache-2.0 |
| `scripts/source_impact.py` | `ceca227175bf5399b15c154f37798713e2a79c80` | Apache-2.0 |
| `registry/schema.json` | `cf1f02b730e71284e8a50651aff00d2ce20e5899` | Apache-2.0 |
| `registry/candidate-intake.schema.json` | `2af1d2847ebb4e533ac7298badf10b4daa227bd6` | Apache-2.0 |
| `registry/manual-bibliographic-note-0.2.schema.json` | `111d8859b05a0882d1217f9a64c45709ea9431eb` | Apache-2.0 |
| `registry/scoped-review-packet.schema.json` | `5eaf916342a9c84795b044d204325667b9b951ca` | Apache-2.0 |
| `CONTRIBUTING.md` | `d73b33b514a5dd84a9df8bd58605a80a04a5b2dd` | CC-BY-4.0 (original prose); Apache-2.0 (original executable snippets) |
| `registry/schema.md` | `4afb30cd81052bdd3d990e0b219b99bb30047b5e` | CC-BY-4.0 (original prose); Apache-2.0 (original executable snippets) |

The table contains exactly 12 paths: 10 software/schema files and 2 documentation files. For reuse, preserve the applicable license text and attribution to Efstathios Ignatakis, complying with the respective license terms. The license text copies are the original publisher texts; they are not additional project works covered by the table.

## Exclusions and default

No new license is granted to any unlisted path, later changed version, or material beyond the original portions expressly identified above. Unlisted material remains subject to its own existing terms and rights. In particular:

- External source data, papers, figures, excerpts, raw or derived datasets and archived research outcomes are not newly licensed, including `data/`, `examples/`, and `experiments/` materials.
- The research catalogue and evidence records, including unlisted files in `registry/` and `web/`, are excluded, as are the imported AXIOM verification-record schema and generated outputs. Listing works, titles, data or URLs in a catalogue does not authorize redistribution.
- The ProofXiv and Matrix Multiplication Catalog AlphaTensor fixtures in `experiments/fixtures/`, and derived coefficient and proof artifacts, are excluded; their separate redistribution terms remain under review.
- Third-party dependencies and materials retain their own applicable terms and notices. Scientific facts, third-party rights, private data, citations, and content used under an exception are not newly licensed.
- Brand assets, project name, visual identity, logo and trademark rights are excluded. No endorsement or trademark permission is conveyed.
- The root README and this scope notice describe the limited grant; neither broadens it.

## Unmodified license texts

- [Apache License 2.0](LICENSES/Apache-2.0.txt): [official ASF plaintext](https://www.apache.org/licenses/LICENSE-2.0.txt), publisher repository [pinned source](https://github.com/apache/www-site/blob/cd666053897765bd3fd27f440618f54d2309fac0/content/licenses/LICENSE-2.0.txt), Git blob `d645695673349e3947e8e5ae42332d0ac3164cd7`, SHA-256 `cfc7749b96f63bd31c3c42b5c471bf756814053e847c10f3eb003417bc523d30`.
- [CC BY 4.0 International](LICENSES/CC-BY-4.0.txt): [official Creative Commons plaintext legal code](https://creativecommons.org/licenses/by/4.0/legalcode.txt), publisher repository [pinned source](https://github.com/creativecommons/cc-legal-tools-data/blob/07c5be40c481b193df1211c98dc417a640a4a2e8/docs/licenses/by/4.0/legalcode.txt), Git blob `da6ab6cc8f333d7e89a99812866df8f24374d47c`, SHA-256 `9ba9550ad48438d0836ddab3da480b3b69ffa0aac7b7878b5a0039e7ab429411`.

Historical records of earlier licensing status remain dated historical observations. Changes to the scope require a separately reviewed explicit decision; do not infer new coverage from historical or future repository visibility.
