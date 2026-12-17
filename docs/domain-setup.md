# Jayden Hansen’s public website

[www.jayden-hansen.com](https://www.jayden-hansen.com/) is the primary address for
the GitHub Pages site in `danehans/jayden-hansen`. The Pages publishing source
is GitHub Actions. Keep HTTPS enforcement enabled.

## Squarespace DNS for jayden-hansen.com

Keep the GitHub Pages ownership TXT record at `_github-pages-challenge-danehans`.
The domain is verified under the GitHub account `danehans`. The GitHub Pages
preset in Squarespace supplies the following web records.

| Type | Host | Target |
| --- | --- | --- |
| CNAME | www | danehans.github.io |
| A | @ | 185.199.108.153, 185.199.109.153, 185.199.110.153, 185.199.111.153 |
| AAAA | @ | 2606:50c0:8000::153, 2606:50c0:8001::153, 2606:50c0:8002::153, 2606:50c0:8003::153 |

Each IP address has its own record. GitHub Pages redirects the bare domain
to `www.jayden-hansen.com`. The workflow supplies the Pages base URL to Hugo
and the generated-link checker. Local builds default to the same HTTPS URL.

## Legacy links

In Squarespace’s Website settings for `daneyon.com`, forward only the `sonof`
subdomain to `https://www.jayden-hansen.com` with a permanent redirect (301)
and **Maintain paths**. For example, `https://sonof.daneyon.com/film/` should
land on `https://www.jayden-hansen.com/film/`. Squarespace forwarding does
not preserve query parameters.

The résumé uses a separate `resume` CNAME and the `danehans/danehans.github.io`
repository. The private reports portal uses its own authenticated Cloudflare
Worker. Neither is part of this redirect.

## Verification

Run `make build`. Check HTTPS for the primary site and both redirects, including
a deep link such as `/recruiting/`. Confirm the canonical and social preview
URLs point to the primary site.

See [GitHub Pages custom domains](https://docs.github.com/en/pages/configuring-a-custom-domain-for-your-github-pages-site/managing-a-custom-domain-for-your-github-pages-site)
and [Squarespace forwarding](https://support.squarespace.com/hc/en-us/articles/214767107-Forward-a-domain-to-another-URL).
