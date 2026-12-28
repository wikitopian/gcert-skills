# gcert-skills

Zero-RAG, app-agnostic Deep Skills for Google Cloud architecture certification preparation:

- **`gcert-pca`** (`skill://gcert-pca/`): Google Cloud Professional Cloud Architect
- **`gcert-agentic`** (`skill://gcert-agentic/`): Google Cloud Professional Agentic Architect

Each skill uses a four-tier progressive disclosure spine ([SPEC.md](SPEC.md)), dual zero-scan visual metadata (`<!-- image-meta -->` paired 1:1 with RIFF/WEBP `EXIF` headers), fail-closed `CC-BY-4.0` / `Apache-2.0` upstream provenance gating ([sources.lock.json](sources.lock.json), [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)), and portable declarative Markdown assessment decks.

## Verification

```sh
uv venv .venv
uv pip install --python .venv/bin/python -r pyproject.toml
npm test
```

## License

Dual-licensed under:

- **Code, scripts, verification tooling, and lab harnesses:** [Apache License 2.0](LICENSE-CODE)
- **Skill prose, decision matrices, diagrams, reference chapters, and assessment decks:** [Creative Commons Attribution 4.0 International (`CC-BY-4.0`)](LICENSE-PROSE)

See [LICENSE](LICENSE) and [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) for full dual-license and upstream attribution details.

## Disclaimer

`gcert-skills` is an independent open-source study and architecture reference project and is not affiliated with, endorsed by, or sponsored by Google LLC. Google Cloud, Vertex AI, Gemini, BigQuery, Kubernetes, and related marks are trademarks of Google LLC.
