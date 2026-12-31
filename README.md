# Haunted Tech

A cyber-deco WordPress theme built for [codalanguez.com](https://codalanguez.com) — dark romance, web novels, art commissions, and morally ambiguous protagonists.

High-contrast black + vivid gold + oxblood red with art-deco frames, animated CRT scanlines, live glitch effects, a reader-first serial gateway, a 3D-spine bookshelf, a working CRT-monitor serial archive, a tabbed masonry gallery with lightbox, an about modal, and a sticky-header reading CTA.

---

## Requirements

| Dependency | Version | Notes |
|---|---|---|
| WordPress     | 6.4+ | tested up to 6.6 |
| PHP           | 7.4+ | 8.x recommended |
| **ACF** (Advanced Custom Fields) | 6.x | required — manages the Book / Web Novel / Chapter post types and their fields |
| **Sekura REST Bridge for ACF** (or **ACF to REST API**) | any | required for writing ACF fields via REST (used by the bundled Claude MCP workflow) |

Install ACF + the REST bridge before activating this theme. The theme registers its own `Hero Update` CPT — no separate plugin needed for that.

---

## Quick install

1. Zip the `haunted-tech` folder (or `git clone` it into `wp-content/themes/`).
2. **WP Admin → Appearance → Themes → Add New → Upload Theme** → choose the zip.
3. Activate.
4. **Appearance → Customize → Site Identity** → upload your own logo (PNG/SVG, square). The bundled `assets/logo.png` is the Coda Languez medallion; the customizer override takes precedence.
5. **WP Admin → Menus** → create three menus and assign locations:
   - **Primary** — Read Serials / Finished Books / Newsletter / Studio / The Lab / About
   - **Social** — Custom Links to Patreon, Ream, Substack, Discord, etc. (icons are picked automatically from the URL host)
   - **Footer** — secondary links
6. Configure the homepage serial gateway. For a normal `webnovel`, open the title and fill in **Web Novel — Reader Path**. For an anthology story such as *The First Sky*, open its `hero_update` and fill in **Hero Update — Serial Gateway** instead.
7. Use a direct Lantern story or Episode 1 route as the **Primary Reading URL** / `cta_link`. Use the Substack publication as **Secondary Follow URL**. The first button is for reading; the second is for staying connected.
8. Create a page with slug `about` to populate the About modal (post content becomes the bio; featured image becomes the portrait).

---

## Architecture

This is a **Full Site Editing (FSE) block theme**. Every section of the site is exposed as a server-side-rendered **dynamic block** (a PHP render callback that returns HTML), and templates are HTML block markup in `/templates/` that the Site Editor can open and rearrange.

```
haunted-tech/
├── style.css                       WP theme-metadata header (minimal)
├── theme.json                      design tokens + custom templates + template parts
├── functions.php                   theme supports, enqueues, CPT, ACF, helpers, includes
├── searchform.php                  classic search form (still used by `get_search_form()`)
│
├── inc/                            PHP includes
│   ├── render-callbacks.php          render functions for every block
│   ├── serial-funnel.php              reader-path fields, destination rules + homepage blocks
│   ├── blocks.php                    register_block_type() for each dynamic block
│   ├── patterns.php                  register_block_pattern() compositions
│   └── gallery-static.php            placeholder gallery markup (TODO: gallery_item CPT)
│
├── parts/                          FSE template parts (HTML block markup)
│   ├── header.html                   overlays + social-bar + site-header
│   └── footer.html                   lightbox + about-modal + site-footer
│
├── templates/                      FSE block templates
│   ├── front-page.html               homepage — composes all section blocks
│   ├── index.html                    blog fallback
│   ├── page.html                     default page
│   ├── single.html                   default post
│   ├── single-book.html              wraps the haunted-tech/single-book block
│   ├── single-webnovel.html          wraps the haunted-tech/single-webnovel block
│   ├── single-chapter.html           wraps the haunted-tech/single-chapter block
│   ├── archive.html                  generic archive
│   ├── archive-book.html             bookshelf-style listing
│   ├── archive-webnovel.html         CRT-monitor-style listing
│   ├── search.html
│   └── 404.html
│
└── assets/
    ├── main.css                    all the design CSS (~66 KB) — also loaded as editor-style
    ├── main.js                     hero slider + gallery + lightbox + about modal
    ├── logo.png                    default site logo (512×512)
    └── coda-portrait.png           (drop in your own — used by About modal fallback)
```

### Block catalogue

All blocks live under the **Haunted Tech** category in the block inserter:

| Block | Purpose | Dynamic source |
|---|---|---|
| `haunted-tech/social-bar`     | Icon row above the header | Social menu (fallback to defaults) |
| `haunted-tech/site-header`    | Logo + nav + Subscribe CTA | Primary menu |
| `haunted-tech/site-footer`    | Footer logo + links + copyright | Footer menu |
| `haunted-tech/overlays`       | CRT scanline band + static burst | static |
| `haunted-tech/hero-slider`    | Up to 6-story rotating hero | Canonical Start Here shelf |
| `haunted-tech/featured-serial`| Primary serial promise + Lantern/Substack routes | featured `webnovel` or `hero_update` |
| `haunted-tech/serial-doors`   | Up to three reader-choice cards | prioritized `webnovel` posts |
| `haunted-tech/latest-episodes`| Newest chapter releases with direct reading links | `chapter` CPT |
| `haunted-tech/bookshelf`      | Spine grid of published books | `book` CPT |
| `haunted-tech/crt-monitor`    | Terminal-style web novel list | `webnovel` CPT (+ chapter counts) |
| `haunted-tech/services`       | Three service cards | static |
| `haunted-tech/gallery`        | Tabbed masonry with lightbox | static (TODO: `gallery_item` CPT) |
| `haunted-tech/newsletter`     | Subscribe callout | placeholder form |
| `haunted-tech/lightbox`       | Singleton gallery enlarger | populated by JS |
| `haunted-tech/about-modal`    | Singleton bio modal | "about" page (post_content + featured image) |
| `haunted-tech/single-book`    | Bespoke single-book layout | current queried post |
| `haunted-tech/single-webnovel`| Bespoke single-webnovel layout | current queried post |
| `haunted-tech/single-chapter` | Bespoke single-chapter reader layout | current queried post |
| `haunted-tech/linktree`       | Reader-first bio-link page: featured serial, newest episodes, follow route, serials, books, social | featured campaign + `chapter`, `book`, `webnovel` CPTs + social menu |

### Block patterns

Pre-built compositions in the inserter (Patterns → Haunted Tech):

- **Full Homepage** — featured serial + reader doors + serial archive + newsletter + books + studio + gallery + lab
- **Books + Web Novels** — bookshelf + CRT
- **Services + Gallery** — services + gallery

Drop any of these into a page in two clicks.

### Editing the site

After activation, **Appearance → Editor (beta)** opens the Site Editor. From there you can:

- Rearrange any section by drag-dropping our blocks
- Edit the `header` and `footer` template parts (e.g. swap the Subscribe CTA's destination)
- Override per-post templates (e.g. give one specific book a custom-themed page)
- Tweak design tokens (colors, fonts) via the Styles panel — they sync from `theme.json`

---

## What lives where

### CodeMonkeyArts links

The gallery is followed by one [Author Suite announcement](https://codemonkeyarts.com/mechape-author-suite/). The default footer omits the old product modal. WordPress Site Editor copies of the front page and footer take precedence over the matching theme files. Keep both versions aligned when changing either template.

The primary menu, About bio and historical launch article are WordPress content. The Lab points to https://codemonkeyarts.com/ and the desktop and Obsidian tour points to https://codemonkeyarts.com/mechape/. The theme supplies the fallback menu and Links tile. The author social bar omits Payhip. The old store redirect still works for bookmarks. The historical MechApe migration scripts remain in the repository and no longer run during deployment.

### Hero slider — Start Here story shelf

The carousel uses `ht_get_reader_index_entries()`, the same canonical collection rendered by the Start Here reader index. Each slide receives the story title, reader lane, hook, cover art, and true Episode One destination from that normalized entry. The featured serial leads; remaining web novels and anthology arcs retain their Start Here order. Up to six entries are shown. The slide stage keeps a 3:2 aspect ratio and scales against the available viewport height so the complete carousel is visible on entry without scrolling.

Auto-rotation is 5 s per slide and pauses on hover. Arrow keys, labeled previous/next buttons, and labeled story dots support manual navigation. When a visitor requests reduced motion, the carousel stays on its first story until they navigate it manually and all hero glitch/zoom animation is disabled.

### Serial reader gateway *(v0.20)*

The homepage begins with the animated, glitching hero carousel. Its six slides are drawn from the same ordered story collection as `/start-here/`: the featured `hero_update` first, followed by the published `webnovel` entries (including anthology arcs). This keeps the homepage and reader index in sync. `haunted-tech/featured-serial` remains available for campaign landing pages and other templates.

The primary button should lead to the place where the story is actually read. For *The First Sky*, that is Lantern. The secondary button is a continuity route—normally Substack—so it is labeled **Follow on Substack**, not as though the serial were hosted in both places.

Reader-path fields on `webnovel` posts include campaign priority, reader lane, sourced hook, primary URL/platform/label, secondary follow URL/label, current access message, manuscript state, episode progress, and next release date. `hero_update` posts expose the smaller subset needed for anthology arcs and externally hosted serials. Blank facts do not render.

`haunted-tech/serial-doors` shows up to three deliberately selected serials (`gateway_serial`) ordered by `campaign_priority`. If none have been selected yet, it falls back to the newest web novels.

Recommended *The First Sky* setup:

- Featured source: a chapter-type `hero_update`, because the story is an arc inside *Letters Between Sex and Violence*, not a separate `webnovel` post.
- Primary destination: `https://codalanguez.com/go/FirstSkyLantern` (Episode 1 on Lantern).
- Primary label: **Start The First Sky on Lantern**.
- Secondary destination: `https://newsletter.codalanguez.com/`.
- Secondary label: **Follow on Substack**.
- Access message: state the current invitation/adult-access situation only after verifying it; do not let an old launch claim become evergreen copy.

Reader actions carry `data-serial-action` plus serial, episode, book and retailer identifiers when relevant. Theme 0.22 sends separate GA4 events for `start_reading`, `episode_read`, `story_select`, `follow_substack`, `view_book`, `buy_book_click`, and `free_book_download`; tracking remains a no-op when Site Kit's Google tag is absent or blocked.

### Start Here reader index *(v0.22)*

`haunted-tech/reader-index` powers the permanent `/start-here/` page. It lists the deliberately featured external serial first, followed by published `webnovel` posts. Each entry uses only stored WordPress campaign fields and offers whichever routes actually exist: Episode One, newest episode, and the local episode index. The closing Substack action supplies the return path. No card invents a hook, schedule, platform, or story fact when its field is blank.

Single chapter pages now finish with a return-path panel. It prefers the next direct reading destination, then offers Episode One, Substack follow, and the Start Here shelf. External Lantern and Substack links retain the outbound relationship rules used elsewhere in the theme.

### Flagship serial landing page *(v0.23)*

`haunted-tech/flagship-serial-page` powers dedicated acquisition pages for externally hosted anthology stories. Pass its `serialTitle` attribute to select the matching `hero_update`; when omitted it remains backward-compatible with *The First Sky*. The theme provisions `/the-first-sky/` and `/the-rust-that-remains/` with this block. Each page reads its matching Hero Update and live chapter records rather than duplicating campaign facts in page content. All reader actions retain the named funnel-event attributes used elsewhere in the theme.

### Bookshelf — `book` CPT (ACF-registered)

Each book renders as a vertical spine on the shelf. Hover lifts the spine and glitches the title. **Click opens a modal overlay** (the whole single-book layout slides in over the homepage) — the standalone `/books/<slug>/` page still works for direct links + SEO and contains identical content.

ACF fields consumed:

| Field | Use |
|---|---|
| `subtitle`, `series`, `series_number` | hero meta + cover engraving |
| `blurb`, `genre`, `isbn`, `asin`, `page_count`, `publish_date`, `cover`, `kindle_unlimited` | hero details |
| `buy_amazon`, `buy_bn`, `buy_kobo`, `buy_apple` | retailer buttons |
| `goodreads_url`, `bookbub_url`, `storygraph_url` *(v0.8)* | "Find online" discovery row |
| `content_warnings_graphic`, `content_warnings` *(v0.8)* | collapsible warning panel (comma-separated lists; graphic items render in brighter red) |
| `excerpt_eyebrow`, `excerpt_html` *(v0.8)* | "Chapter One" preview with drop-cap |
| `download_url` *(v0.9)* | When set, the buy row renders a primary "Download Free" CTA (gold-filled, `buy-btn-download` class) before the paid retailer buttons. Use a Pretty Link for click tracking. |

If `buy_amazon` is empty but `asin` is set, the theme builds the Amazon URL from the ASIN. **Every field is conditional** — empty values collapse out of the layout entirely (no empty labels, no broken buttons).

### Book Modal *(v0.8)*

A site-wide singleton (`haunted-tech/book-modal` block, lives in the footer template part). Click any book spine, "Also by" card, or "More in series" sibling and the modal fetches that book's HTML via `/wp-json/haunted-tech/v1/book-modal/<slug>` and injects it. URL updates to `#book-<slug>` (shareable + back/forward works). Esc, ×, or backdrop click closes.

Same content shape as the standalone `/books/<slug>/` page — composed of:

1. Book hero (`haunted-tech/single-book`)
2. Excerpt (`haunted-tech/book-excerpt`)
3. More in this Series (`haunted-tech/book-more-in-series`)
4. Also by *Author* (`haunted-tech/also-by`)

Sections 2–4 each return `''` if their data is empty, so a brand-new book with just a blurb still renders cleanly.

### Back to Top *(v0.8)*

A floating gold-bordered arrow in the bottom-right corner, also a footer singleton. Fades in after the user scrolls past 600 px, smooth-scrolls to `#top` on click.

### CRT Monitor — `webnovel` CPT (ACF-registered)

Lists your serialized novels in a terminal-style monitor. Status indicator (●/◯/✓) reflects the `status` ACF field. Chapter count is computed by counting `chapter` posts whose `webnovel` relationship field points to this novel.

On a single web-novel page, the primary reading destination and secondary Substack route use the same reader-path rules as the homepage. Duplicate URLs collapse to one button.

### Latest episodes and chapter reading — `chapter` CPT (ACF-registered)

The homepage’s **Latest Episodes** block pulls the six newest published chapter posts. When a chapter has `external_read_url`, its card goes directly to that verified Lantern or Substack installment and names the platform. Without an external URL, it links to the local chapter page. Release dates and access badges appear only from stored chapter data.

The chapter index on each web-novel page follows the same destination rule. This prevents an off-platform chapter from looking like a full local reading page while preserving local chapter pages where the text actually lives.

`single-chapter.php` renders the chapter content with optional author's note, content warnings, paywall metadata, and prev/next navigation. Prev/next default to the previous/next chapter by `chapter_number` within the same web novel, unless manually overridden via the `prev_chapter` / `next_chapter` ACF fields.

If the chapter has an `external_read_url` set, an "off-site" callout appears above the body — used when the actual premium content lives on Patreon / Ream / Substack and WordPress is just the catalog page.

### Gallery — `gallery_item` CPT

Each tile is a post of type `gallery_item`. Fields (ACF, registered in PHP — no import needed):

| Field | Use |
|---|---|
| `service_tab`   | Which tab the tile lands on (`art` / `covers` / `ai`) |
| `category`      | Lower-case slug for the Art Commissions filter chips (`portrait`, `bust`, `couple`, `scene`, `ritual`, …). Leave blank for non-art tabs. |
| `tag`           | Small badge label shown on the card and in the lightbox (e.g. "Portrait", "Bone Frequencies · I", "Chapter Banner") |
| `description`   | Long caption for the lightbox; first ~18 words also show on the card |
| `image`         | The artwork. Falls back to the post's featured image, then to a gradient placeholder if neither is set. |
| `aspect_ratio`  | Tile shape: 1:1 / 3:4 / 4:5 / 2:3 / 16:10 / 16:9 |

Order tiles via the standard *Page Attributes → Order* field; ties break by date DESC.

Filter chips on the **Art Commissions** tab are derived automatically from the unique `category` values across that tab's items. Pagination caps at 9 tiles per page; client-side pagination via the existing JS handles the rest.

If you have **zero** `gallery_item` posts, the section gracefully falls back to the static placeholder shipped with the theme — so the homepage never looks broken.

### About modal — `about` page

If you create a page with the slug `about`, its post content becomes the bio displayed in the About modal. The page's featured image becomes the portrait. The "About" nav link opens the modal via JS instead of navigating to `/about` (the URL hash still works for direct linking, including `…?#about`).

### Linktree page — `haunted-tech/linktree` block *(v0.9.1)*

A single-block dynamic page for social-bio-link use (Instagram bio, TikTok bio, email signature, business cards). Drop the **Linktree Page** block on any WP page and it renders, in order:

- **Avatar** — site custom-logo (or `assets/logo.png` fallback), 120 px circle with gold ring + glow
- **Site name** — Forum-serif, gold, with the existing glitch tear animation
- **Bio** — pulled from Settings → General → Tagline (`blogdescription`)
- **Start Reading** — the same deliberately selected featured serial used on the homepage, linked to its configured reading destination
- **Latest Episodes** — the three newest `chapter` posts, linked directly to their Lantern, Substack, or local reading destinations
- **Subscribe on Substack** — responsive signup embed with a direct signup-page fallback
- **Choose a Serial** — every remaining published `webnovel` post (cover, status eyebrow, title, tagline)
- **Free Books** — published `book` posts with a download URL, separated from the paid catalogue
- **Books** — the remaining published books
- **Elsewhere** — commissions, the Lab, the Lantern invitation referral, and the full site
- **Follow** — `social` nav menu rendered through `Haunted_Tech_Social_Walker`, so all auto-mapped brand icons (YouTube, Facebook, BookBub, Civitai, Redbubble, etc.) light up here too

All catalogue sections are conditional — empty CPTs or an unassigned social menu collapse out of the layout. The featured campaign is controlled by the `featured_serial` field rather than publication order, so the homepage and Links page stay in sync. Mobile-friendly 640 px column max-width; cards reflow at ≤480 px.

Suggested page slug: `/links`. Set the page as a draft, drop a single `haunted-tech/linktree` block in the body, publish, then use `https://yoursite.com/links` as your social-bio destination.

### Newsletter

Configured via **Appearance → Customize → Haunted Tech → Newsletter**. Pick a provider:

| Provider | What you provide | What renders |
|---|---|---|
| Placeholder | nothing | Non-functional demo form + admin-only "Connect your provider" link |
| **Substack** | your Substack URL (e.g. `https://yourname.substack.com`) | Substack's official iframe widget — handles double-opt-in, confirmation, etc. |
| Custom embed | raw HTML/script from any other provider | Inserted as-is inside the callout (Mailchimp, ConvertKit, Beehiiv, ...) |

The Substack URL field tolerates trailing slashes and accidental `/embed` suffixes — the theme normalizes the URL before building the iframe.

---

## Custom logo

The Customizer's "Site Identity → Logo" setting is wired through `haunted_tech_logo_url()`. If set, it replaces:

- Header logo (96 px desktop, 64 px mobile)
- Footer logo (80 px centered)
- Browser favicon
- Hero watermark (720 px, slow rotation, opacity pulse)
- Lightbox brand mark (top center)

---

## Anchor / deep linking

Every meaningful spot on the homepage has a stable `id`. Use any of them as a Custom Link URL in **Appearance → Menus**, in any Button block, or as a CTA.

| Anchor | Where it lands |
|---|---|
| `#hero` | Homepage story carousel sourced from Start Here |
| `#serial-doors` | Three reader-choice cards |
| `#latest-episodes` | Most recently published chapter links |
| `#top` | Top of the page (use for a "back to top" button) |
| `#hero` | Legacy hero slider, when that block is used |
| `#books` | Bookshelf section |
| `#book-<slug>` | A specific book's spine on the shelf (slug = the book's post slug) |
| `#web-novels` | CRT-monitor web novels section |
| `#webnovel-<slug>` | A specific web novel row in the CRT monitor |
| `#services` | Services section |
| `#service-art` / `#service-covers` / `#service-ai` | The individual service cards |
| `#gallery` | Gallery section (lands on whichever tab is currently active) |
| `#gallery-art` / `#gallery-covers` / `#gallery-ai` | Gallery section with a specific tab pre-selected (the JS reads the hash) |
| `#newsletter` | "Join the Signal" newsletter callout |
| `#about` | Opens the About modal instead of scrolling (handled by JS) |
| `#footer` | Site footer |

The full reader index is a page rather than a homepage anchor: `/start-here/`.

CSS `scroll-margin-top: 140px` is applied to all of these so they clear the sticky social bar + header on landing.

A read-only **Anchors Reference** section also lives inside *Appearance → Customize → Haunted Tech* — same list, in case you don't want to flip back to the README while wiring up menus.

---

## Theme options (Appearance → Customize → Haunted Tech)

| Section | Setting | Default | Notes |
|---|---|---|---|
| Anchors Reference | (read-only)  | n/a      | Cheat-sheet of every in-page anchor URL the theme exposes |
| Newsletter   | Provider         | placeholder | placeholder / substack / embed |
| Newsletter   | Substack URL     | empty    | Used when provider = substack; theme builds the iframe |
| Newsletter   | Custom embed     | empty    | Used when provider = embed; raw HTML/script |
| Hero Slider  | Slide duration   | 5000 ms  | Range 1500–30000; advances each slide after this many ms |
| Hero Slider  | Auto-rotate      | on       | Uncheck to require manual navigation only |

Slider settings are localized to the front-end JS as `window.HauntedTechOpts.{sliderDuration,sliderAutoplay}` — `assets/main.js` reads them on init.

## Roadmap

- [x] Replace `inc/gallery-static.php` with a `gallery_item` CPT + WP_Query loop (still kept as fallback for empty state)
- [x] Block patterns for each section so they're insertable from the block editor
- [x] FSE block theme (templates in `/templates/*.html`, parts in `/parts/*.html`)
- [x] Theme-options panel for newsletter provider config + slider rotation duration
- [x] Self-host the Google Fonts for performance + GDPR (24 woff2 files in `assets/fonts/`)
- [x] **v0.8** — Book modal SPA + back-to-top + book single overhaul
- [x] **v0.9** — Web novel modal (parity with book modal, REST-fetched, hash-routed at `#webnovel-<slug>`)
- [x] **v0.9** — Author byline on book hero (links to About modal)
- [x] **v0.9** — Self-host Font Awesome 6.5.1 Free (`assets/fontawesome/`)
- [x] **v0.9** — Onboarding admin notice with 7-step setup checklist (`inc/onboarding.php`)
- [x] **v0.9** — `download_url` book field + `.buy-btn-download` primary-CTA styling (free-download support for reader magnets)
- [x] **v0.9** — Extra social-bar brand icons (YouTube, Facebook, BookBub, Civitai, Redbubble)
- [x] **v0.9.1** — Linktree page block (avatar + bio + stacked Books / Web Novels / Follow)

## Setup checklist (admin notice)

After activation, an admin notice at the top of every WP admin screen guides you through the 8-step setup. Each row is either a green ✓ (done) or a red ◆ with a "Set up" button that deep-links to the right page:

| # | Step | Where to fix |
|---|---|---|
| 1 | Upload your site logo | Customizer → Site Identity |
| 2 | Set up the Primary menu | Appearance → Menus |
| 3 | Set up the Social menu | Appearance → Menus → Social |
| 4 | Connect a newsletter provider | Customizer → Haunted Tech → Newsletter |
| 5 | Publish your first Hero Update | Hero Updates → Add New |
| 6 | Publish your first Book | Books → Add New |
| 7 | Create an About page (slug `about`) | Pages → Add New |
| 8 | Create a Links page (slug `links`, contains the Linktree block) | Pages → Add New |

A progress bar shows N of 8 done. Once all 8 are done, the notice hides automatically. Dismissible per user — the Dismiss link sets a `user_meta` flag so each editor sees the checklist on their first visit but can hide it afterward. On theme reactivation, dismiss flags reset across all users.

The Onboarding renderer lives in `inc/onboarding.php` and only loads in admin (gated behind `is_admin()`).

---

## License

MIT — see `LICENSE`.

## Credits

Theme built collaboratively by Coda Languez and Claude (Anthropic).
Logo: Coda Languez. Portrait placeholder: Coda Languez.
Built atop ACF, Sekura REST Bridge, Font Awesome 6.

---

*"She traded her firewall for a heartbeat."*
