# gcert-skills

Zero-RAG, runtime- and application-agnostic **Deep Skills** for Google Cloud professional architecture certification preparation:

| Skill | Credential Target | Domain Sections | Case Studies / Hands-On Labs | Reference Chapters | EXIF WebP Diagrams | Assessment Decks (`Cards`) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **[`gcert-pca`](skills/gcert-pca/SKILL.md)** (`skill://gcert-pca/`) | Google Cloud Professional Cloud Architect | `6` | `4` clean-room case teardowns | `23` (`CC-BY-4.0`) | `14` | `12` (`152` cards incl. 50-Q mock) |
| **[`gcert-agentic`](skills/gcert-agentic/SKILL.md)** (`skill://gcert-agentic/`) | Google Cloud Professional Agentic Architect | `5` | `12` `Apache-2.0` hands-on labs | `24` (`Apache-2.0` / `CC-BY-4.0` / clean-room) | `14` | `7` (`114` cards incl. 50-Q mock) |

---

## Why Deep Skills Instead of Chunked Vector RAG

Chunking architectural manuals and protocol specifications into arbitrary embedding windows severs prerequisites, orphans diagrams from their callout labels, and turns study agents into trivia generators. Each skill in `gcert-skills` costs roughly **25 tokens at Turn 0** (`name` + `description` YAML frontmatter) and exposes a deterministic **four-tier progressive disclosure spine** ([SPEC.md](SPEC.md)):

```mermaid
flowchart LR
    T1["Tier 1: SKILL.md (Blueprint weights & scenario rubric)"] --> T2["Tier 2: catalog.json + taxonomy.md (JSONPath manifest & Mermaid decision trees)"]
    T2 --> T3["Tier 3: sections/, case-studies/ & labs/ (Constraint triggers, distractor traps & hands-on labs)"]
    T3 --> T4["Tier 4: reference/, images/*.webp & decks/ (Verified corpus, EXIF topologies & 50-Q benchmark mocks)"]
```

- **Dual Zero-Scan Visual Metadata**: Every `.webp` topology under `skills/*/images/` embeds standard TIFF/EXIF headers (`DocumentName`, `ImageDescription`, `Artist`, `Copyright`, and Exif SubIFD `UserComment` UTF-8 JSON) and pairs 1:1 with `<!-- image-meta: {...} -->` comments in Markdown so agents search diagram callout labels at plain-text cost without decoding pixels.
- **Portable Declarative Assessment Decks**: Diagnostic placement tests, split-screen case-study clinics, domain adversarial clinics, and full 50-question proctored-scale benchmark mocks (`skills/*/decks/**/*.md`) use clean GFM (`---` dividers, `- [x]` / `- [ ]` task lists with `>` per-choice engineering rationales, `<input>`, and `<textarea>`) readable in any Markdown viewer or deterministic deck engine.
- **Fail-Closed Provenance Gate**: [`tools/license_gate.py`](tools/license_gate.py) mechanically verifies `CC-BY-4.0` license grants on `docs.cloud.google.com` pages and immutable 40-character Git commit SHAs in [`sources.lock.json`](sources.lock.json), rejecting non-CC landing pages, standalone PDFs, gated labs, and exam dumps.

---

## Mounting with Plurnk or Any `SKILL.md` Agent Runtime

```sh
# Attach directly from GitHub or a local checkout in Plurnk:
plurnk skills add gcert-pca https://github.com/wikitopian/gcert-skills.git
plurnk skills add gcert-agentic https://github.com/wikitopian/gcert-skills.git
```

Or expose `skills/gcert-pca` and `skills/gcert-agentic` under `.agents/skills/` in any `SKILL.md`-compatible agent runtime or MCP `SkillsExtension` host.

---

## Rebuilding & Verification

```sh
uv venv .venv
uv pip install --python .venv/bin/python beautifulsoup4 markdownify pillow pymupdf
npm test
```

`npm test` runs the Python fail-closed provenance and EXIF-WebP unit suite, the Node assessment deck linter and negative-corruption test suite, [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md) lockfile drift verification, and full corpus validation across all `97` Markdown files, `28` EXIF `.webp` figures, `19` decks (`266` cards), and `541` relative links.

---

## License

Dual-licensed under:

- **Code, scripts, verification tooling, and hands-on lab harnesses:** [Apache License 2.0](LICENSE-CODE)
- **Skill prose, decision matrices, diagrams, adapted reference chapters, and assessment decks:** [Creative Commons Attribution 4.0 International (`CC-BY-4.0`)](LICENSE-PROSE)

See [LICENSE](LICENSE) and [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) for full dual-license terms and upstream attribution disclosures.

## Disclaimer

`gcert-skills` is an independent open-source study and architecture reference project and is not affiliated with, endorsed by, or sponsored by Google LLC. Google Cloud, Vertex AI, Gemini, BigQuery, Cloud Spanner, Agent Development Kit, Model Armor, Kubernetes, and related marks are trademarks of Google LLC. No proprietary exam items, Qwiklabs lab instructions, or NDA-restricted materials are included.
