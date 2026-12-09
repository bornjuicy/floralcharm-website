# PROJECT NOTES: Born Juicy websites (read this first, every run)

This branch (`project-notes`) holds the notes only. It is never merged into main.
main = the LIVE website (GitHub Pages). A push to main publishes it to the public.

## Repos (same rules for both)
- bornjuicy/bornjuicy-website -> https://bornjuicy.sg (Born Juicy juice bar)
- bornjuicy/floralcharm-website -> https://floralcharm.shop (Floral Charm florist)

## Instructions (hard rules)
1. Never push to main. Never merge. Work on a branch `project/jobN-<topic>` made from origin/main, open ONE pull request into main, assign bornjuicy, stop. Juno (Home PC) checks it on phone + desktop sizes; it goes live only after Nicol's typed yes.
2. Never delete or rename googlecd75959e190ca633.html (Google Search Console proof), CNAME, sitemap.xml, robots.txt, or any redirect page for old Square shop URLs.
3. Real facts only: prices, address, hours, phone and WhatsApp numbers stay exactly as on main. Never invent a review, rating, award, price or opening hour. Prices end in .90 (or .50).
4. No AI pictures of products. No new paid service, tracker, cookie or third-party script.
5. Keep the look: do not restyle, recolour or move sections unless the job says so. Keep every feature that is there now (improve, never replace).
6. Every PR body: what changed, a before/after from the check tool, and the result of the checks. One job per run.
7. When done, put 1 to 3 dated lines under "Notes for PROJECT-NOTES" in the PR body; Juno copies them into the Memory section below.

## Job queue (do the first job marked READY that has no PR yet, in BOTH repos in one run: one PR per repo)
- JOB 1: READY. "Site check tool" (no change to any page).
  1. Add tools/check-site.mjs (Node, no network, no new dependency beyond Node itself). It reads every .html file and reports: broken internal links and missing files; images without alt text; images over 300 KB; pages missing a <title> or meta description, or with duplicates across pages; JSON-LD blocks that do not parse as JSON; pages that exist but are not in sitemap.xml, and sitemap entries with no page; http:// links to our own domain.
  2. Run it and put the full report in the PR body (counts + the top items).
  3. Do not fix anything in this job. Only the tool file is added. The PR is safe to merge because tools/ is not linked from any page.
- JOB 2: WAITING until JOB 1 is merged. "Fix what the check found": fix only the items JOB 1 reported, smallest change each (alt text that describes the real picture, compress images with no visible change, add missing pages to sitemap.xml, fix broken links). Re-run the tool: before/after counts in the PR body.
- JOB 3: WAITING until 28 Dec 2026, floralcharm-website only. "Takashimaya over": remove the Takashimaya booth line and its Event JSON-LD (the event ends 27 Dec). Change nothing else.

## Memory (dated, newest last)
2026-12-09 | setup | Juno made this branch; both sites already have Search Console verified and old Square URL redirects (keep them).
