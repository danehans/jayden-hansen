# Jayden Hansen · Tesoro QB #17

Public recruiting and development website. Built from Markdown with Hugo, published by GitHub Actions to GitHub Pages.

- Intended domain: **https://sonof.daneyon.com/**
- Public source: **danehans/jayden-hansen**
- Private coaching workspace: **danehans/jayden-hansen-reports** (separate repository)
- Private reports login: **https://jayden-hansen-reports.danehans.workers.dev/login**

The navigation and public Reports page link to a separate password-protected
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

The film room embeds ten owner-requested football videos from
[Jayden Hansen Football Highlights](https://www.youtube.com/@daneyonhansen).
The curated list lives in `site/content/film/_index.md`, grouped into 2025
freshman, Pop Warner, and 4 Vert collections. It does not automatically import
future channel uploads. Video titles and embed metadata were checked against
YouTube on August 30, 2026; youth footage is labeled separately from varsity film.
The players load lazily, do not autoplay, and include direct YouTube links.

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

### Freshman photographs

The owner supplied ten photographs and approved their use on August 30, 2026.
They show Jayden's **2025 freshman season, wearing #2**, not current #17 game
action. Photo 8 leads the homepage, Photo 5 illustrates the profile, and
`site/content/seasons/2025/index.md` curates six lead photos plus four additional
images. The archive and freshman highlight collection link to each other.

Images in `site/assets/photos/2025/` are lossless WebP imports with orientation
normalized and embedded metadata removed. The supplied JPEGs are not committed.
Hugo produces appropriately sized compressed WebP display copies without
upscaling. Original compositions and jersey numbers are retained. Captions do
not invent game dates, opponents, results, or mechanics assessments.

`scripts/import_photos.cjs` is an optional one-time import helper requiring
Sharp (or an existing installation via `PHOTO_SHARP_MODULE`). It is not a build
dependency. Photographer attribution can be added when supplied; "supplied by
family" describes provenance, not authorship or a reuse license. New photographs
still require owner approval and appropriate publishing permission.

`site/content/` holds Markdown, `site/layouts/` reusable Hugo templates, and `site/assets/css/main.css` the responsive theme. Page bundles keep each entry and its optimized images together. Each content page uses TOML front matter (`+++`) with title, description, and explicit public approval metadata.

The owner approved a privacy-safe NCSA recruiting overview on August 30, 2026.
It includes Class of 2029, right-handed throwing preference, an adapted personal
statement, and concise training and multi-sport background. The Division I goal
is Jayden's aspiration, not a scouting grade or commitment. Training participation
does not imply endorsement. The profile's Markdown front matter is the source
for graduation year and throwing hand; the homepage reuses that graduation year.

Measurements, testing results, GPA, statistics, and direct recruiting contacts
remain withheld pending current family confirmation. Do not copy private account
pages, birthdates, addresses, family contacts, or coach contacts into this public
repository. On August 30, 2026, the owner confirmed that the exact NCSA athlete
URL stored in the recruiting page's `params.ncsa_url` displays Jayden's profile
in a private window without signing in. The profile button and contact page link
to it; neither embeds NCSA nor imports account details. The source/build checks
allow that reviewed URL only, continuing to reject other clientrms routes and
URL suffixes. A family-approved recruiting email can later be added to the
contact page. Profile pages retain a print stylesheet for a recruiting handout.

## Deployment and domain

The Pages workflow validates pull requests and deploys `main` using GitHub's short-lived token. It does not commit generated HTML or use a personal access token. See [domain setup](docs/domain-setup.md).

## Maintenance

- Run all checks when editing templates or metadata. Tests include private-draft, private-marker, symlink, video, and unapproved-content rejection.
- Do not bypass failed checks to publish. Fix the content or make an explicitly reviewed policy change.
- Revert a bad public commit and redeploy for rollback. Removing a file does not erase it from public Git history.
- The site contains no analytics script or form backend. External video services have their own privacy practices.
- No blanket license to player photos, film, or written content is granted by making this repository public.

Follow `AGENTS.md` for publication and Git conventions.
