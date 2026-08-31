# Repository instructions

This is the PUBLIC site repository. Private reports belong in danehans/jayden-hansen-reports. Never import that repository during build, copy private reports here, or put sensitive information into a public draft, issue, PR, commit message, or asset.

Use Hugo and GitHub Pages. Do not replace the stack or add another hosting service. Markdown is the content source of truth. Use only user-verified athlete information and public, approved media. Never infer a player's identity from a clip tag alone. Label evidence, inference, and recommendation separately. Preserve correction and review-scope notices.

Owner-approved exception (August 30, 2026): link to the separate, authenticated
Cloudflare private reports portal. This public repository still uses GitHub
Pages only and must never contain portal credentials, code or private reports.

Run `make build` before publishing. All non-draft pages need explicit public approval metadata. A successful automated check is not approval. Keep generated content out of Git. Do not enable buildDrafts for production. Never fetch private sources in a public GitHub Action.

Git conventions:

1. Remove the `codex/` prefix from remote branch names.
2. DCO-sign commits; wrap commit messages and keep them concise.
3. Keep PR titles/descriptions concise; never include `codex` in them.
4. If fixing an issue, include a separate `Fixes: #NUMBER` line.
5. Use a repository PR template when present.
6. Check repository visibility before pushing. Private: push to origin. Public: push to danehans. Stop if the required remote is absent.
7. The GitHub CLI is available at `/opt/homebrew/bin/gh`.
