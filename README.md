# Jayden Hansen · Tesoro QB #17

Public recruiting and development website. Built from Markdown with Hugo, published by GitHub Actions to GitHub Pages.

- [www.jayden-hansen.com](https://www.jayden-hansen.com/) is the primary domain.
- [sonof.daneyon.com](https://sonof.daneyon.com/) redirects to the same paths on the primary domain.
- Public source: **danehans/jayden-hansen**
- Private coaching workspace: **danehans/jayden-hansen-reports** (separate repository)
- Private reports login: **https://jayden-hansen-reports.danehans.workers.dev/login**

The footer and public Reports page link to a separate password-protected
Cloudflare Worker portal. Only the login link belongs here: portal code, reports,
credentials and deployment remain in the private workspace. GitHub Pages has no
access to that repository. No public-domain DNS change is required.

## Important: this repository is public

Every committed file, draft, pull request, and historical revision may be visible. `draft = true` prevents normal website rendering, **not public source access**. Never put confidential reports here. Do not copy the private five-day El Modena plan into this repository.

The public deployment has no credential, checkout, or dependency that accesses the private reports repository. Publish a separately reviewed public-safe summary, never an automatic export of private analysis. Pattern checks reduce accidental leaks; they cannot determine privacy, truth, or media rights. Human review is mandatory.

## Local use

Requirements: Hugo **0.163.0** (see `.hugo-version`), Python **3.11+**, and Make. No theme download, Node packages, or database required.

```sh
make build       # source checks, tests, Hugo, generated link/metadata checks
make serve       # http://localhost:1313; public content only
```

The generated `site/public/` directory is ignored by Git. To preview public-safe drafts locally, use `hugo server --source site --buildDrafts`; do not enable drafts in the publishing workflow.

## Weekly workflow

1. Create the week's quarterback and offense reports in the **private** repository.
2. Verify team, uniform, #17, games reviewed, sources, and uncertainty.
3. Review the full reports privately with the family/coaches.
4. If appropriate, create a **new, public-safe** summary here:

   ```sh
   python3 scripts/new_content.py report --date 2026-09-05 --title "Weekly development update" --season 2026 --opponent "El Modena"
   ```

5. Write only approved-for-public-source content. Select category `Quarterback development` or `Tesoro offense` and fill `params.review_scope`.
6. After owner review, set `draft = false`, `params.approved = true`, and `params.reviewed_by` to the actual reviewer/date. Resolve all placeholders.
7. Run `make build`, open a pull request, review changes and checks, then merge to `main` to deploy.

Future-dated entries are not built before their date. There is no scheduled auto-publication: push a reviewed change or manually run the Pages workflow when ready.

## Film

The film room opens with three varsity YouTube editions, a direct Hudl season
reel, and ten individual Hudl highlights organized by opponent. Use the public
video URLs because the general Hudl profile can redirect signed-out visitors.
The three 2025 freshman videos and seven youth reels remain in separate sections.

Edit the `editions`, `games` and Hudl fields in `site/content/film/_index.md`.
The homepage and profile reuse these fields. Videos are curated manually.
Edit the Instagram, X and YouTube handles in the contact page’s
`params.social` section in `site/content/contact/index.md`. Omit the leading
`@`. The film room links directly to the [channel’s videos](https://www.youtube.com/@jaydenmateohansen/videos).

The Contact page features selected public posts. Its profile link leads to
all posts. The former profile timeline could return HTTP 429 even when
individual posts loaded. “Show posts” requests each embed separately.
The post titles and links to the site's photos or film work without JavaScript.

To change the selection, edit `[[params.x_posts]]` in
`site/content/contact/index.md`, newest first. Verify the author and public
post before adding its numeric ID as a quoted string, the local publication
date, a short title and an on-site link with a label. Remove withdrawn posts.
After `make build`, check the Contact page signed out with X both available
and blocked. Each post should work independently.

To add a separate game-film entry:

```sh
python3 scripts/new_content.py film --date 2026-09-05 --title "El Modena game reel" --season 2026 --opponent "El Modena"
```

Use an approved public Hudl/video link in Markdown, or embed a public YouTube reel with an 11-character video ID:

```text
{{< youtube id="VIDEO_ID_11" title="Jayden Hansen — game highlights" >}}
```

Replace the example ID with the real video ID. The embed uses YouTube's privacy-enhanced domain, lazy loading, no autoplay, a descriptive title, and a direct-link fallback. Confirm playback and sharing permission before publishing. Store large video externally; the source check rejects video files and assets over 8 MiB.

## Content and design

### Season photographs

The family approved 16 varsity pictures on December 16, 2026. The homepage
leads with IMG_2009, the profile uses IMG_1785, the film room uses IMG_1835,
and the season cover features IMG_1987. The homepage and 2026 gallery both
read `site/content/seasons/2026/index.md`. The 2025 frosh gallery retains all
ten freshman photos of Jayden wearing #2. Use #17 for the 2026 varsity season.

Each folder in `site/assets/photos/` contains lossless WebP source photos.
The 2026 files use the camera number, e.g. `varsity-2009.webp`, exported with
`cwebp -lossless -metadata none`. Hugo generates responsive WebP display copies
and JPEG previews. The gallery provides direct links to larger images and
supports an in-page viewer. See [social card](docs/social-card.md) for the
homepage sharing image.

`scripts/import_photos.cjs` is an optional 2025 import helper requiring
Sharp (or an existing installation via `PHOTO_SHARP_MODULE`). It is not a build
dependency. Photographer attribution can be added when supplied; "supplied by
family" describes provenance, not authorship or a reuse license. New photographs
still require owner approval and appropriate publishing permission.

`site/content/` holds Markdown, `site/layouts/` reusable Hugo templates, and `site/assets/css/main.css` the responsive theme. Page bundles keep each entry and its optimized images together. Each content page uses TOML front matter (`+++`) with title, description, and explicit public approval metadata.

The owner approved a privacy-safe NCSA recruiting overview on August 30, 2026.
It includes Class of 2029, right-handed throwing preference, an adapted personal
statement, and concise training and multi-sport background. The Division I goal
is Jayden's aspiration, not a scouting grade or commitment. The homepage and
profile read height, weight, throwing hand, and graduation
year from `site/content/recruiting/index.md`. The family confirmed height and
weight on December 16, 2026.

The family approved three coaching references on December 16, 2026 and
Jayden’s and Daneyon’s recruiting email addresses on December 17, 2026.
Maintain the coaches in `site/content/recruiting/index.md` and the two
recruiting contacts in `site/content/contact/index.md`. Each page uses its
own `params.contacts` list. Keep phone numbers, addresses, birthdates and
private account pages out of this public repository. Keep testing results,
GPA, statistics and additional contacts private until the family approves them.

On August 30, 2026, the owner confirmed that the exact NCSA athlete
URL stored in the recruiting page's `params.ncsa_url` displays Jayden's profile
in a private window without signing in. The homepage and recruiting profile
link to NCSA. Recruiting inquiries go to the direct email links on the contact
page. The source/build checks allow only that reviewed NCSA URL and reject
other clientrms routes and URL suffixes. Profile pages retain a print
stylesheet for a recruiting handout.

## Deployment and domain

The Pages workflow validates pull requests and deploys `main` using GitHub's short-lived token. It does not commit generated HTML or use a personal access token. See [domain setup](docs/domain-setup.md).

## Maintenance

- Run all checks when editing templates or metadata. Tests include private-draft, private-marker, symlink, video, and unapproved-content rejection.
- Do not bypass failed checks to publish. Fix the content or make an explicitly reviewed policy change.
- Revert a bad public commit and redeploy for rollback. Removing a file does not erase it from public Git history.
- The site contains no analytics script or form backend. X and external video services have their own privacy practices.
- No blanket license to player photos, film, or written content is granted by making this repository public.

Follow `AGENTS.md` for publication and Git conventions.
