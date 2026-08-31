# sonof.daneyon.com — GitHub Pages setup

1. Verify ownership of the domain in GitHub account Settings → Pages. GitHub provides the exact TXT record; use that value rather than inventing one. Verification reduces takeover risk.
2. In repository Settings → Pages, use **GitHub Actions** as the publishing source.
3. Add **sonof.daneyon.com** as the custom domain before pointing the subdomain to GitHub.
4. At the DNS provider for daneyon.com, create:

   | Type | Host/name | Value |
   |---|---|---|
   | CNAME | sonof | danehans.github.io |

   Do not include a repository path or URL scheme. Do not change the apex domain's records or add a wildcard.
5. Wait for the Pages DNS check and certificate issuance, then enable **Enforce HTTPS**. DNS and certificate availability can take time.
6. Verify the home page, profile, film room, reports, RSS, and asset URLs at https://sonof.daneyon.com/.

The production Hugo base URL defaults to https://sonof.daneyon.com/. The Actions
workflow reads the actual Pages base URL and supplies it to both Hugo and the
generated-link checker. This supports a project path as well as the custom-domain root.

## Relationship to the résumé site

`danehans/danehans.github.io` remains the user-site repository for
`resume.daneyon.com`. This project repository has its **own** Pages custom domain,
`sonof.daneyon.com`; no content needs to move into the résumé repository.
Both DNS CNAME records can point to `danehans.github.io`. GitHub routes requests
using the requested hostname and each repository's Pages domain setting.

Without a project-specific custom domain, the project inherits the user site's
domain and would appear at `resume.daneyon.com/jayden-hansen/`. Setting this
repository's custom domain overrides that inheritance. Do not change the résumé
repository or point DNS at `danehans.github.com` (the Pages target ends in `.io`).

With a custom Actions deployment, a CNAME file in the build is not needed; the custom domain is configured through Pages settings. Keep the domain verification TXT record. If removing the site later, update/remove the pointing DNS record too.

References: [GitHub custom domains](https://docs.github.com/en/pages/configuring-a-custom-domain-for-your-github-pages-site/managing-a-custom-domain-for-your-github-pages-site), [Hugo on Pages](https://gohugo.io/host-and-deploy/host-on-github-pages/).
