# V2.4 SEO and measurement launch guide — December 16, 2026

## Status and safety
- Private preview: default noindex, no tracking beacon, unchanged live main and DNS. Canonicals point to the intended production URLs, not the staging host.
- Google Search Console: URL-prefix property for https://www.abeltreefarm.com/ initiated under info@adamsinc.co; actual HTML meta tag recorded in tools/seo.json. This publicly visible ownership token is not a password. Verification awaits approved production publication.
- Cloudflare Web Analytics: dashboard requires account sign-in. Create a manual Web Analytics site for www.abeltreefarm.com and obtain its site token; no DNS or nameserver change is required. No token is invented or loaded before configuration.
- Cloudflare counts page views/visits/performance, not custom conversions. Local action hooks are implemented and tested; no event data is sent to any provider. Choose an event collector (e.g., consent-managed GA4 or a separately approved privacy-focused collector) before promising event reports. Do not infer sent inquiries or completed phone calls from clicks.

## Launch steps
1. Confirm the owner account, registration, contact details, photos, buyer terms and disclosures in launch-review.md. Review analytics privacy/consent obligations with counsel before activation. Configure Cloudflare site with manual installation, copy public site token into tools/seo.json, no account credential.
2. Run `python3 tools/build.py` and `python3 tools/check_seo.py` in a review checkout. Preview must stay noindex and never load analytics.
3. Obtain explicit public-release approval; run `ABEL_PRODUCTION=1 python3 tools/build.py` in release checkout. Verify the root canonical, all sitemap URLs return 200, 404 remains noindex, the HTML verification tag is on the live homepage, and no privacy preview wording remains. Check security headers actually served by GitHub Pages (legacy Netlify header files are not evidence of enforcement).
4. Open [Search Console](https://search.google.com/search-console), select the HTTPS www property, click Verify and submit https://www.abeltreefarm.com/sitemap.xml. Inspect homepage and representative plant URLs, request recrawl. Track indexing and coverage; rankings are not guaranteed. Optional: add a domain property via DNS only with domain owner approval.
5. Visit the live site using browser devtools with a clean test session, confirm beacon requests only to Cloudflare and dashboard reporting; do not use private preview visits to inflate totals. Check that the privacy page matches what is actually deployed.
6. Establish baseline: 28- and 90-day organic clicks/impressions, page views, referral sources, devices, top plants, mobile Core Web Vitals, qualified inquiries and quote-to-order rate. Use Search Console for search discovery, dashboard for sessions/traffic, and farm's sales records for confirmed leads. Add event collector only after a separate privacy review. No fabricated historic data.

## Local conversion intent contract
Event: window CustomEvent('abel:conversion-intent'). detail contains only action and (where appropriate) a known catalog slug. Actions: phone_click, text_click, email_click, directions_click, plant_interest, quote_add, quote_review, quote_email_draft, quote_download, quote_print, plant_list_import. No buyer contact fields, names, quantities, URLs, free text, or email bodies. No network activity by the hook. These are intent signals, not lead completion. A collector must not use auto-captured link URLs or form fields.

## Technical SEO changes
Unique titles/descriptions canonical URLs, full Open Graph/Twitter sharing cards with species imagery, a single business identity and WebSite/WebPage/BreadcrumbList graph, genuinely descriptive common and botanical names, cross-linked related plant pages and public sitemap. No offer/pricing/ratings schema for non-commerce pages, no keyword stuffing, no fabricated reviews, no hidden city doorway pages.

## Official references
- https://support.google.com/webmasters/answer/9008080
- https://developers.google.com/search/docs/crawling-indexing/sitemaps/overview
- https://developers.google.com/search/docs/crawling-indexing/block-indexing
- https://developers.google.com/search/docs/appearance/structured-data/local-business
- https://developers.google.com/search/docs/appearance/structured-data/product-snippet
- https://developers.cloudflare.com/web-analytics/get-started/
- https://developers.cloudflare.com/web-analytics/faq/
