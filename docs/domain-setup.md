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

The production Hugo base URL is already https://sonof.daneyon.com/. Before DNS is connected, the Actions run and artifact can verify the build, but the custom domain is not expected to work.

With a custom Actions deployment, a CNAME file in the build is not needed; the custom domain is configured through Pages settings. Keep the domain verification TXT record. If removing the site later, update/remove the pointing DNS record too.

References: [GitHub custom domains](https://docs.github.com/en/pages/configuring-a-custom-domain-for-your-github-pages-site/managing-a-custom-domain-for-your-github-pages-site), [Hugo on Pages](https://gohugo.io/host-and-deploy/host-on-github-pages/).
