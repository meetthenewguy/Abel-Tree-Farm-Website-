# Abel Tree Farm · Version 2 preview

This branch is for review only. Keep main, the custom domain and the live hosting configuration unchanged. The preview pages use noindex. Remove that directive only for an approved production release.

## Run and maintain

Serve the repository root as a static site. No runtime packages or third-party JavaScript are required. The existing 404 page still uses the original stylesheet. Run `python3 tools/build.py` from the project root after changing the HTML template, tools/business.json or tools/catalog.json. Commit the regenerated HTML, plant-list.csv and sitemap together. Each catalog row holds slug, common name, botanical name, filter categories, sample size choices separated by pipes, use, estimator notes, optional example specification and photo numbers. Numbered WebP images come from the species-named PNGs in images, sorted by filename. Reference artwork comes from the existing watercolor files. DM Sans and Source Serif 4 are self-hosted with their licenses.

## Buyer workflow

A plant link opens a quick view with a link to its own static page. The quote list stores plant rows in tab-scoped session storage. Project details remain in page memory. Clear saved list also removes the legacy V2 local copy. CSV or TSV imports accept one line per item in plant, quantity, size, optional specification order. Quoted CSV fields may contain commas. The downloadable template skips unchanged blank-quantity rows. Buyers can edit an unlisted item, print, download text or prepare a mail draft. Long lists need manual attachment. No submissions, live inventory, pricing, AI extraction or tracking are configured.

## Review before launch

Confirm stock feed ownership, permitted photography, varieties, measurements, phone and SMS routing, hours, pickup and delivery terms with the grower. Verify production inquiry delivery end to end before promising confirmations. Test real iPhone mail, Android and keyboard flows. Retire the draft noindex directive only after signoff. Check the production host and CSP with final URLs. Legacy planning notes in docs predate this preview.

## Research reviewed December 16, 2026

- [Abel Tree Farm](https://www.abeltreefarm.com/) supplies the contact details, artwork, uses and sample size baseline.
- [Abel on PlantANT](https://www.plantant.com/nursery-availability/1008116/abel-tree-farm) supplies examples of plant form and dimensions. Listings do not establish current availability.
- [Fish Branch inventory](https://fishbranchtreefarm.com/inventory/), [JWD availability](https://jwdtrees.com/availability/), [Becker](https://www.beckertreefarm.com/) and [Amplex quote intake](https://www.aboutamplex.com/request-a-quote) informed dual-name browsing, clear stock confirmation and bulk entry.
- [Google link guidance](https://developers.google.com/search/docs/crawling-indexing/links-crawlable) informed direct plant URLs.

## Family farm revision · December 16, 2026

The gate illustration introduces the farm. Compact list view uses reference photographs when available. The six-photo family section and ordering questions lead into directions. Verify acreage and generation count with the family before public release. No founding year or unverified customer promises are included.

Design comparisons included [Moon Valley wholesale](https://www.moonvalleynurseries.com/wholesale), [J. Frank Schmidt](https://jfschmidt.com/about/), [Prides Corner](https://www.pridescorner.com/), [Bailey](https://www.baileynurseries.com/), [Bold Spring](https://www.boldspring.com/), [Angelica](https://angelicanurseries.com/), [Greenleaf](https://www.greenleafnursery.com/), [Iseli](https://www.iselinursery.com/), [Cherrylake](https://cherrylake.com/), [Dave Wilson](https://www.davewilson.com/), [Brandywine](https://www.brandywinetrees.com/) and [Johnson's](https://www.johnsonsnursery.com/).

## V2.3 private review

Read [the release checklist](docs/launch-review.md) before considering a public release. The shared footer links to privacy, accessibility and draft wholesale pages generated from tools/guides.json. The only registration identifier shown is the FDACS firm number. Maintain tools/build.py and the printed request in js/farm.js together. No website order, automatic email delivery, analytics collection or payment integration is enabled.

## V2.4 search and measurement upgrade

The default build stays noindex and sends no analytics. The public Search Console verification tag is prepared for the farm's exact HTTPS www property in the owner's existing Google account. It cannot be verified until the approved release reaches the production domain. The Cloudflare Web Analytics loader is implemented but not configured; enter the site-specific public beacon token in tools/seo.json after account setup. Event hooks only dispatch anonymous action labels and known catalog slugs locally; Cloudflare Web Analytics is not a conversion-event collector. See [SEO and measurement launch guide](docs/seo-launch.md). Production build is deliberately explicit: `ABEL_PRODUCTION=1 python3 tools/build.py`. Do not commit generated production pages or change main before approval.

## Approved production build — December 16, 2026
The separate release/v2.4 branch contains generated production HTML after user approval. The default generator still makes a safe noindex preview; use `ABEL_PRODUCTION=1 python3 tools/build.py` and `ABEL_PRODUCTION=1 python3 tools/check_seo.py` for future approved public updates. Do not merge a default noindex build into main. Cloudflare collection is inactive until a real site token is provided. The previous main revision is preserved on backup/pre-v2.4-2026-12-16.
