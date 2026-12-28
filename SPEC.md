# gcert-skills Specification (`SPEC.md`)

## 1. Purpose and Product Boundary

`gcert-skills` builds and publishes two zero-RAG, runtime- and application-agnostic **Deep Skills** for Google Cloud professional certification preparation:

- **`gcert-pca`** (`skill://gcert-pca/`): **Google Cloud Professional Cloud Architect**
- **`gcert-agentic`** (`skill://gcert-agentic/`): **Google Cloud Professional Agentic Architect**

### Non-Goals and Invariants

1. **Zero runtime coupling**: Skill files must never reference specific consumer applications, household personas, private host paths, or proprietary MCP mutation tools. Any agent runtime capable of reading `SKILL.md` directories (Plurnk, MCP `SkillsExtension` hosts, CLI coding agents, or custom study apps) can mount and query these skills directly.
2. **Zero external vector database**: Retrieval relies strictly on a deterministic **four-tier progressive disclosure spine**, JSONPath queries over `catalog.json`, full-text / Markdown AST search across normalized GitHub-Flavored Markdown (GFM), and **dual zero-scan visual metadata** (`<!-- image-meta -->` comments paired 1:1 with RIFF/WEBP `EXIF` headers).
3. **Zero NDA, braindump, or proprietary courseware content**: No leaked exam items, community "dump" questions, proprietary Google Skills / Qwiklabs lab instructions, or unlicensed marketing/portal pages may ever enter the repository or build cache.

---

## 2. Four-Tier Progressive Disclosure Spine

Each skill under `skills/<skill>/` (`gcert-pca`, `gcert-agentic`) costs roughly 25 tokens at Turn 0 (YAML `name` and `description` frontmatter) and exposes four deterministic navigation tiers:

```text
skills/<skill>/
├── SKILL.md                           # Tier 1: Playbook, blueprint weights, query recipes & drill rubric
├── catalog.json                       # Tier 2: Machine-readable manifest (JSONPath queryable)
├── taxonomy.md                        # Tier 2: Visual Mermaid architecture & service-selection decision trees
├── sections/
│   └── <nn-slug>/
│       └── index.md                   # Tier 3: Domain objectives, decision matrices & distractor clinics
├── case-studies/                      # Tier 3 (gcert-pca): Clean-room enterprise scenario teardowns
│   └── <slug>/
│       └── index.md
├── labs/                              # Tier 3 (gcert-agentic): Clean-room Apache-2.0 hands-on lab challenges
│   └── <slug>/
│       └── index.md
├── reference/
│   └── <domain>/
│       └── <topic>.md                 # Tier 4: Canonical adapted CC-BY-4.0 / Apache-2.0 or clean-room chapters
├── images/
│   └── <slug>.webp                    # Tier 4: Crisp VP8X WebP architecture diagrams with embedded TIFF/EXIF
└── decks/
    ├── diagnostic/
    │   └── <slug>.md                  # Tier 4: Portable declarative GFM diagnostic placement decks
    ├── clinics/
    │   └── <slug>.md                  # Tier 4: Domain & split-screen case-study scenario drill decks
    └── mocks/
        └── <slug>.md                  # Tier 4: Full-length 50-question proctored-scale benchmark decks
```

### Structural Invariants

- **Single `SKILL.md` rule**: Each `skills/<skill>/` subtree contains **exact-count `1`** `SKILL.md` file at `skills/<skill>/SKILL.md` with YAML frontmatter `name: <skill>` (`^[a-z0-9](?:[a-z0-9-]*[a-z0-9])?$`, `<= 64` chars) and `description` (`1..1024` chars).
- **Inward containment**: No file or symlink inside `skills/<skill>/` may resolve outside `skills/<skill>/` (`SkillSource.assertInward`).
- **Zero orphan artifacts**: Every Markdown file (excluding `SKILL.md` and `taxonomy.md`), every `.webp` image under `images/`, and every assessment deck under `decks/` must be indexed in `catalog.json`, and every path listed in `catalog.json` must exist on disk.

---

## 3. Dual-License & Fail-Closed Provenance Contract

`gcert-skills` is a **publicly redistributed** open-source repository dual-licensed under **Apache-2.0** ([LICENSE-CODE](LICENSE-CODE)) for code, tooling, and lab harnesses and **CC-BY-4.0** ([LICENSE-PROSE](LICENSE-PROSE)) for prose, diagrams, adapted reference documentation, and assessment decks.

Every artifact in `skills/**` originates from one of three strictly audited provenance classes enforced by `tools/license_gate.py`:

| Provenance Class | Admitted Origins | Mandatory Gate & Attribution Requirements |
| :--- | :--- | :--- |
| **`cc-by-4.0-docs`** | Technical documentation pages on `https://docs.cloud.google.com/**` (or `https://cloud.google.com/**` redirects landing on `docs.cloud.google.com`) | **Fail-closed HTML check**: Fetched HTML must contain Google's explicit Creative Commons Attribution 4.0 grant (*"Except as otherwise noted, the content of this page is licensed under the Creative Commons Attribution 4.0 License, and code samples are licensed under the Apache 2.0 License"*). Every adapted `.md` file must end with a standardized `## Attribution & Provenance` footer naming Google LLC, canonical source URL, `CC-BY-4.0` / `Apache-2.0` links, and a summary of adaptations. |
| **`oss-git`** | Pinned open-source GitHub repositories (`google/adk-docs`, `google/adk-python`, `GoogleCloudPlatform/agent-starter-pack`, `GoogleCloudPlatform/generative-ai`, `a2aproject/A2A`, `modelcontextprotocol/modelcontextprotocol`) | **Immutable SHA pin**: Must be declared in `sources.lock.json` with a full 40-character hexadecimal commit SHA (branch/tag names alone are rejected), verified permissive SPDX identifier (`Apache-2.0`, `MIT`, `CC-BY-4.0`, or compound equivalents), upstream copyright holder, and preserved `LICENSE` / `NOTICE` attribution in `THIRD_PARTY_NOTICES.md` and adapted chapter footers. |
| **`clean-room`** | First-party prose, decision matrices, distractor clinics, SVG-derived `.webp` diagrams, hands-on lab challenges, and assessment decks authored for `gcert-skills` | Copyright `Matthew Parrott / PossumTech Laboratories, LLC`, published under `CC-BY-4.0` (prose/diagrams/decks) and `Apache-2.0` (code/labs) with zero verbatim text copied from non-CC sources. |

### Mechanically Blocked Sources

`tools/license_gate.py` unconditionally rejects URLs matching any of the following:

- Certification marketing and exam-guide landing pages lacking a CC-BY-4.0 footer (`cloud.google.com/learn/**`).
- Standalone non-CC PDFs hosted on `services.google.com/**` (including verbatim PCA case-study PDFs).
- Product docs lacking a CC-BY-4.0 grant (`antigravity.google/**`).
- Gated lab platforms (`skills.google/**`, `cloudskillsboost.google/**`, `qwiklabs.com/**`).
- Exam-dump / braindump domains (`examtopics`, `spoto`, `pass4sure`, `dumps`, `certlibrary`, `vce`, etc.).

`THIRD_PARTY_NOTICES.md` is generated deterministically from `sources.lock.json` (`python3 -m tools.license_gate --write-notices`) and verified for zero drift during `npm test`.

---

## 4. Dual Zero-Scan Visual Metadata (`<!-- image-meta -->` + EXIF WebP)

Every figure under `skills/<skill>/images/<slug>.webp` must be inspectable by text-only agents and `ImageHandler.facts()` without decoding raster pixels or invoking multimodal vision calls.

### 4.1 RIFF/WEBP Container & TIFF/EXIF Tags

All figures are encoded as WebP (`RIFF....WEBP` with `VP8X` extended header + `EXIF` chunk) carrying:

| TIFF / EXIF Tag | Hex ID | IFD | Required Value |
| :--- | :--- | :--- | :--- |
| `DocumentName` | `0x010D` | `IFD0` | `<skill>/images/<slug>.webp` (ASCII) |
| `ImageDescription` | `0x010E` | `IFD0` | Concise human-readable title, caption, and callout labels (`<= 900` ASCII chars) |
| `Artist` | `0x013B` | `IFD0` | Upstream or first-party author (`PossumTech Laboratories, LLC` or `Google LLC (adapted under CC-BY-4.0)`) |
| `Copyright` | `0x8298` | `IFD0` | Explicit copyright and license string (e.g., `CC-BY-4.0 — Matthew Parrott / PossumTech Laboratories, LLC`) |
| `UserComment` | `0x9286` | `ExifIFD` (`0x8769`) | `"ASCII\x00\x00\x00"` + compact UTF-8 JSON matching the `image-meta` object |

### 4.2 Inline Markdown Pairing (`sections/`, `case-studies/`, `labs/`, `reference/`)

Within non-deck reference and index documents:

1. Images use **relative paths** (e.g., `![VPC Service Controls perimeter bridge](../../images/vpc-sc-perimeter.webp "...")`) so GitHub and Gitea web viewers render every diagram natively.
2. Every Markdown image link (`![alt](href "title")`) must be immediately followed by a paired `<!-- image-meta: {...} -->` HTML comment on the next line containing valid JSON with at least:
   - `"file"`: exact relative path matching `href` (ending in `.webp`)
   - `"skill"`: `"gcert-pca"` or `"gcert-agentic"`
   - `"section"`: enclosing section or topic title
   - `"width"`: positive integer matching the WebP header width
   - `"height"`: positive integer matching the WebP header height
   - `"caption"`: non-empty caption string
   - `"labels"`: non-empty string array of architectural callouts/nodes depicted in the diagram
   - `"license"`: `"CC-BY-4.0"`

---

## 5. Portable Declarative Assessment Deck Grammar (`decks/**/*.md`)

Pre-built diagnostic tests, domain/case-study clinics, and full 50-question mock exams under `skills/<skill>/decks/**/*.md` use a clean, self-contained GFM subset that is simultaneously human-readable in any Markdown viewer, usable orally by any CLI/chat agent, and directly compilable by deterministic deck engines:

1. **Card Delimiter**: Standalone horizontal rules (`---`) outside fenced code blocks (` ``` ` / `~~~`) separate sequential cards.
   - Maximum cards per deck: **`64`** (accommodating 2–4 reference reading cards + 50–60 exam questions).
   - Maximum deck length: **`256,000` characters**.
2. **Card Heading**: Every card begins with a level-2 or level-3 ATX heading (`## ...` or `### ...`) naming the scenario or card number.
3. **At Most One Widget Per Card**:
   - **Reading Card (`reading`)**: Pure GFM prose, tables, `[!NOTE]`/`[!IMPORTANT]` alerts, KaTeX math (`$...$` / `$$...$$`), ` ```mermaid ` diagrams, and canonical **`skill://<skill>/images/<slug>.webp`** figure URIs (no choices, `<input>`, or `<textarea>`). Question cards following a `reading` card inherit it as their split-screen reference passage.
   - **Choice Card (`choices`)**: GFM task-list options (`- [x]` correct, `- [ ]` distractor), with at least one `[x]` option and at least one `[ ]` distractor (`1` `[x]` = single-select; `2+` `[x]` = multi-select *"Choose two"*).
     - Benchmark and clinic choice items include indented or immediately following `> ...` blockquote rationales underneath options explaining why the correct architecture satisfies every constraint and which specific constraint each distractor violates.
   - **Exact-Input Card (`exact_input`)**: Single `<input value="accepted1|accepted2" placeholder="...">` tag for deterministic CLI flag, IAM role, ADK class/callback, or numerical SLO/CIDR checks.
   - **Open-Response Card (`open_input`)**: Single `<textarea placeholder="..."></textarea>` tag for Principal-Architect trade-off defenses evaluated by a coaching agent.

---

## 6. Verification Contract (`npm test`)

`npm test` (`npm run verify`) is the single authoritative quality gate and executes three deterministic suites:

1. **Python Pipeline & Fail-Closed License Gate Suite (`npm run verify:py`)**:
   - Verifies `license_gate.py` accepts valid `docs.cloud.google.com` CC-BY-4.0 HTML and pinned OSS Git commits while rejecting non-CC Google pages, standalone `services.google.com` PDFs, `antigravity.google` docs, gated lab domains, braindump URLs, and unpinned refs.
   - Verifies `html_to_gfm.py`, `diagram_svg.py`, and `exif_webp.py` produce clean GFM with provenance footers and valid VP8X + EXIF `.webp` assets.
2. **Node Tooling & Deck Linter Suite (`npm run verify:node`)**:
   - Exercises `deck-linter.mjs` and `verify-skills.mjs` against positive and negative skill fixtures (broken links, outward symlinks, missing EXIF/image-meta, missing provenance footers, malformed decks) and verifies compatibility with `@plurnk/plurnk-mimetypes-image` `ImageHandler.facts()`.
3. **Live Repository & Corpus Integrity Gate (`npm run verify:skills`)**:
   - Verifies `THIRD_PARTY_NOTICES.md` matches `sources.lock.json` byte-for-byte.
   - Validates every published skill listed in `sources.lock.json` (`publishedSkills`) against §2–§5, including Plurnk `SkillDirectory.load`, `SkillSource.open`, `SkillSource.assertInward`, `TextMarkdown.deepJson`, and `ImageHandler.facts`.
