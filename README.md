# Caviar Series

Public magazine and retro/AI forum: **Caviar Series**. In-house porting and conversion laboratory: **ZX Port Factory** (Slider & Wolfman). The existing GitHub repository and public URL remain unchanged.

Independent bilingual magazine about retro gaming and development. Caviar Series (Slider & Wolfman) is our own development studio, not the whole editorial scope. All platforms are welcome.

## Site
GitHub Pages serves the static `docs/` directory on `main`. Spanish at root, English at `en/`. Each story has its own page, source attribution and paired language alternative. The public website uses no server-side secrets.

## Editorial workflow (initial supervision)
- `content/sources.json`: RSS/Atom feeds and a manually reviewed directory of specialist sites and forums; the discovery job tries configured feeds and generally falls back to homepage feed discovery. Manual-only sources are identified separately. Failed feeds are reported in the artifact, never silently treated as successful.
- `tools/ingest.py`: deduplicates items by normalized source URL and produces an editorial inbox. It saves only candidate titles, links, source metadata and status, not full articles.
- GitHub Actions runs discovery every six hours and saves a review artifact. It has read-only repository permissions and cannot publish.
- `tools/draft.py`: optional OpenAI-compatible local LLM draft helper for Wolfman/Hermes/Ollama (configure URL/model in the local environment). It cannot publish; candidates are untrusted metadata. It must not be used as evidence of reading the original article.
- Review each source and article manually; write a factual bilingual summary with primary sources when available and use a distinct verified visual for each story. Confirm exact subject relevance and permission/preview scope, never repeat a platform picture. Keep `status: "published"` only after review.
- Edit `content/news.json`, with both languages, then run `python3 tools/build.py && python3 tools/check.py`. Commit the source and built pages after approval.

## Next stages
1. Harden feeds and add a persistent queue, editorial approval UI, author roles, corrections, canonical duplicate clustering, structured data and analytics (with privacy review).
2. Production forum with dedicated membership and moderation, if the GitHub Discussions community is insufficient.
3. Podcast and YouTube/TikTok/Instagram/Facebook/X/Discord channels: connect official accounts only, generate narration, scripts, licensed visuals, captions, thumbnails, and a draft video. Human approve before external publication. Never publish to accounts without configured permission.
4. Automation target: 95% of routine production after monitoring source coverage, factual accuracy, rights checks, translations, moderation, and platform-specific policy. Editorial exceptions remain manual.

The current implementation is a launch edition. It does not claim that the AI worker, social publishing, newsletter email delivery or streaming channels are connected. RSS feeds are provided separately for ES and EN. The initial news selection uses public sources and archive images with credits. No source code or assets from the private ZX Port Factory game repository are used.

## Rebuild
Python standard library; no dependency installation required. Use `python3 tools/build.py` and `python3 tools/check.py`.

## AI Music
The bilingual `music/` section uses `content/music.json`. Published records can link to credited music on its original website, or use a local `audio` path to a licensed/original MP3 served from `docs/assets/music/`. New entries require rights and credit review; no third-party tracks are copied.

## Design quality: Impeccable
The official [Impeccable](https://github.com/pbakaus/impeccable) CLI is pinned in the npm lockfile. Project-specific editorial and visual context is in `PRODUCT.md` and `DESIGN.md`.

- Install dependencies: `npm ci --ignore-scripts --no-audit --no-fund`.
- Scan generated HTML/CSS: `npm run design:audit`. Exit 2 means findings; exit 1 means an incomplete/error scan.
- For a local agent, opt in to its project skills with `npm run design:setup:codex` or `npm run design:setup:hermes` from a real Git checkout. These commands do not install automatic hooks; downloaded skills are not versioned here. Review the external skill and any optional hook before enabling it.
- Optional live-page scan: `npm run design:audit:live` (requires a supported browser runtime).
- GitHub Actions runs the static scan for relevant changes and exposes the report under **Design audit (Impeccable)**. Findings do not block publication at this stage; operational scan failures do fail the audit. No automatic design edits or publishing are performed.
- Review findings in context, fix shared source templates and CSS, rebuild, validate and audit again. A clean static report alone does not establish accessibility or responsive visual quality.

## Retro magazine theme
The 2026 editorial redesign uses original print-era styling, ZX Spectrum Unicode masthead by Jorge Ferrer (Unlicense), Epilogue headlines, Bitter article text and IBM Plex Sans interface, with locally hosted fonts and license texts. The original AI-generated homepage/music photographs are local WebP files; news visuals are subject-specific source-declared previews linked to the origin or licensed local assets, with bilingual alt text, credits, review and provenance in `content/images.json`. The mobile navigation is operable via the menu button, with search always visible. No new hosting service or paid runtime is required.

## Link integrity
`python3 tools/check.py` validates relative paths, anchor IDs, stylesheets and feeds. `python3 tools/check_links.py` checks unique published external URLs and saves a JSON report. Use `--include-site` to check the public canonical URLs after deployment. Confirmed 404/410 responses fail the audit; access blocks, server failures and network errors are marked inconclusive rather than reported as broken. The read-only GitHub Actions Link audit runs on changes and weekly. The Caviar Series profile is `https://caviarseries.itch.io/` and its catalogue is `https://caviarseries.itch.io/zx-port-factory`.

## SEO and OpenSEO
See [SEO.md](SEO.md) for the bilingual project scope, official OpenSEO/Hermes connection process, seed keyword hypotheses and Search Console setup. The free `python3 tools/seo_audit.py` check validates generated SEO metadata and sitemap via GitHub Actions. This local audit is not an OpenSEO API report. Remote metric requests, rank tracking and paid research require a configured account and budget approval; no secrets are committed.

### Long-form editorial standard (24 December 2026)

A news card remains a compact abstract; its linked article should normally aim for 250–400 words
in Spanish (and a complete equivalent in English), or longer when primary sources justify it.
This is a target, not a requirement to add padding. Explain the release, hardware requirements,
verified features, historical/technical context and current development status; distinguish reported
claims from editorial analysis and real tests. Include original links and further sources where useful.
Use short descriptive subheadings, and do not invent facts to meet the word count. The RSS collector
still produces review-only candidates; this writing standard applies to editorial review, not automatic publication.

ZX Spectrum Unicode (Jorge Ferrer, Unlicense) is retained for branding. Epilogue and Bitter (OFL) and IBM Plex Sans are locally hosted for readable editorial typography. The homepage selects the three newest stories, and the archive groups stories by source date.

## Editorial image gate

See [AGENTS.md](AGENTS.md) for all editors, including Fede and Hermes. The build and static audit require a dedicated visual per story slug and reject reused IDs, image URLs, SHA-256 digests and local files between distinct stories. The gate checks recorded metadata and consistency; it cannot judge the rights or visual relevance automatically. Use the candidate discovery helper on verified source URLs, inspect actual art and confirm the reuse scope before approving. RSS hints and AI suggestions are never automatically approved. Linked Open Graph previews load from the source; if they disappear the page offers a link, never a recycled platform photo.

## Community forum
The bilingual community index is assembled from content/forum.json and tools/forum.py. Its thirteen destinations are real, publicly readable GitHub Discussions categories; creating threads and replying take place in GitHub and require an account. No separate database, paid service, personal tokens or fabricated activity counters are used. Language tags [ES] / [EN] are encouraged. More elaborate features (embedded comments, reputation, assisted translation and moderation) are future integrations, not active features. Preserve existing discussions and category destinations when changing the site.
 
## Discovery radar
Verified RSS/Atom sources are configured in content/sources.json; sites without a usable feed or with restricted access remain manual. New items are sorted by reliable date, normalized URL duplicates are merged, dated entries older than 60 days are skipped, suspicious/missing dates are flagged for review, and origins are processed sequentially with bounded cross-origin concurrency. Rate-limited hosts are deferred and recorded; never bypass access controls. Creator-catalogue tags are hints, not proof of native hardware, AI use or permission. Trace aggregators to the actual original creator or source. Publication remains review-only.
