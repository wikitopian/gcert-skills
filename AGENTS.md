# AGENTS.md

In a checkout directly under `~/ptl`, read `../POSSUMTECH.md` before applying
the project guidance below, and stop if that workspace contract is unavailable.
It owns agent identity, forge roles, and project coordination. This file owns
`gcert-skills`'s public behavior and contribution contract and stands alone in
distributed copies outside that workspace.

Once authored, [SPEC.md](SPEC.md) is the normative specification for skill
layout, build verification, and assessment contracts—read it before modifying
skill artifacts or tooling.

## Engineering Rules

- Canonical forge is Gitea (`origin`: `ssh://git@ssh.possumtech.com/wikitopian/gcert-skills.git`);
  GitHub (`github`: `git@github.com:wikitopian/gcert-skills.git`) is the public mirror.
- Push GPG-signed Conventional Commits to `origin` and keep `github` synchronized.
- Never commit credentials, tokens, API keys, local caches (`cache/`), or
  generated virtual environments.
- Preserve upstream attribution and license notices (`Apache-2.0` copyright /
  `NOTICE` disclosures for adapted code and `CC-BY-4.0` source attribution for
  adapted reference documentation).
