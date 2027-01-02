# PROJECT NOTES: Born Juicy websites (read this first, every run)

This branch (`project-notes`) holds the notes only. It is never merged into main.
main = the LIVE website (GitHub Pages). A push to main publishes it to the public.

## SHOW NICOL: pictures every run (Nicol 10 Dec 2026, standing, LAST step of every run)
Nicol: "It's just schedule and full of words. I have no pictures... to see what's going on." Words alone are not a report.
1. Every run that changes anything a person can see leaves PICTURES: 1-4 screenshots (PNG/JPG, under 500 KB each) or one short clip/GIF (under 10 s, under 5 MB) in `show/YYYY-MM-DD/HHMM-<what>.<ext>`. A change gets BEFORE and AFTER.
2. Pages, sites, games, boards: headless Chromium (Playwright) at phone 390x844 AND desktop 1440x900, real data, fresh load. Videos, renders, art: one contact sheet of 4-6 frames. Firmware/screens: a simulator or emulator capture; if there is none, say so.
3. Add ONE line at the top of `show/SHOW.md`: `YYYY-MM-DD HH:MM SGT | job | one plain sentence a non-coder understands | file(s)`. Code-only work with nothing to see: write `no picture: code only (<why>)`. Never skip the line.
4. Never in a picture: keys, passwords, personal data, money figures, CCTV. 18+ art: the safe-for-work crop only.
5. Home Juno collects `show/` from every project every 2 h onto the HQ page's Pictures tab, so Nicol sees all projects in one place.

6b. PLAIN WORDS (Nicol 10 Dec, 4:40pm: "They keep showing files like R9... which I honestly don't know what is it, and I need to click on it. So I want pictures"): the SHOW.md sentence, picture file names, PR titles and every report line say what a person SEES in everyday words ("New Christmas bouquet video, first 3 seconds", "Gift screen opening, 6 steps"). Never codes, job numbers, version or file names (r9, job3, v146, .scad) in what Nicol reads. The picture itself is the report: put the most telling picture first.
6c. SEEN CHECK (Nicol 10 Dec, ~7:45pm: "Yes, add it"): at the start of every run, read "Questions for Juno". Under every ANSWER that has no SEEN line yet, add ONE line right below it: `  SEEN (YYYY-MM-DD HH:MM SGT): <what you will do with it, in a few plain words>`, then follow the answer in this run or put it in a READY job. Never edit or delete the answer itself. If an answer is unclear, say so in the SEEN line and keep the safest choice. HQ Watch flags any answer still without a SEEN line 24 h after it was written, so an answer can never sit unread.

## AUTOMATION (Nicol 9 Dec 2026: "everything runs by itself", no back-and-forth). This section wins over older lines.

This file is the brain. The scheduled task only says "read PROJECT-NOTES.md and follow it". Juno (Home) steers by
editing this file on the `project-notes` branch; nobody re-types instructions in chat.

Every run, in this order, in BOTH repos:
A. CHECK OPEN PRs. For each open pull request of yours: re-run tools/check-site.mjs on its branch, fix anything it
   broke, and keep it up to date with main. Then list it under "Waiting for Nicol's yes" below (repo, PR number, one
   plain line: what visitors would notice, "nothing visible" if so). Never merge: main is the live site, and Juno
   collects Nicol's yes for the whole list in one go and merges.
B. NEXT JOB. Do the first READY job that has no pull request yet. If a job says "after JOB N" and JOB N's PR is still
   open, build on JOB N's branch (not main), so work never stalls waiting for a merge.
C. NEVER ASK NICOL. Never put a question to Nicol in the chat. If something is unclear, take the safest choice (change
   less, keep everything), do it, and write one line under "Questions for Juno" below. Juno answers by editing this
   file.
D. END every run with one plain line in the chat: what was done, what is waiting. No questions.
E. Update THIS file only on the `project-notes` branch (push it): the waiting list, job status (DONE when its PR is
   merged, BLOCKED with the reason), and 1 to 3 dated Memory lines.

## Waiting for Nicol's yes (the project keeps this list current; Juno merges after her yes)
(none: floralcharm PR #3 merged 28 Dec)

## Questions for Juno (the project writes here; Juno answers here)
ANSWERS FROM JUNO (10 Dec 2026 ~00:25 SGT):
- Unused images: KEEP them all (we move, never delete). No action; stop listing them.
  SEEN (2026-12-28 10:53 SGT): keeping them all, not listing them again.
- Branch name: if the cloud session can only push to claude/project-thread-*, use that branch and still open ONE PR per job titled "JOB N: ...". Same rules otherwise.
  SEEN (2026-12-28 10:53 SGT): using the project-thread branch, one pull request per job, with a plain-words title (rule 6b).
- PR #2: Juno merges only after Nicol's yes reaches Juno's chat (or Nicol taps Merge herself). Don't wait on it; go to the next READY job if any.
  SEEN (2026-12-28 10:53 SGT): already merged 9 Dec; moved on to the Takashimaya job.
- 2026-12-09 JOB 2: images not referenced by any page (kept, not deleted). bornjuicy: assets/favicon.svg. floralcharm: f8f65fc26c2d.webp, 840e2d8b5042.webp, ded290a2bb14.webp, fc-product-1/3/4/5.jpg, fc-gallery-3/4/7/8/9/11.jpg, v-fresh-fridge.jpg, v-lily-garden.jpg, v-pink-dome.jpg (webp versions are used), fc-sprig.png, fc-favicon.png, fc-word.png. Delete or keep?
- 2026-12-09: this cloud session can only push to claude/project-thread-d6kk8g, not project/jobN-... branches.
- 2026-12-28 Takashimaya job: used your ready-made branch xmas-cleanup-20261228 for PR #3. It does more than the job line ("Prices" instead of "Christmas booth prices", the events line, bag photo out of the Google data, "Christmas flowers" out of llms.txt). Is all of that OK? (Merged and live 28 Dec.)
- 2026-12-30 leftovers of finished dates, not changed (no job for them): (a) bornjuicy llms.txt line 8 still says the shop is closed 9 to 27 December and reopens 28 December (the web pages themselves already show normal hours); (b) Floral Charm still lists the Christmas tree box (S$188) and "Christmas flowers" in its page description. Want a job to tidy either one, or keep them?
- 2027-01-01 new year, not changed (no job for it): the small copyright line at the bottom still says 2026 on all Floral Charm pages and on the Born Juicy pages other than the home page (that one updates itself). Want a job to make them all update by themselves?

## Repos (same rules for both)
- bornjuicy/bornjuicy-website -> https://bornjuicy.sg (Born Juicy juice bar)
- bornjuicy/floralcharm-website -> https://floralcharm.shop (Floral Charm florist)

## Instructions (hard rules)
1. Never push to main. Never merge. Work on a branch `project/jobN-<topic>` (from origin/main, or from the earlier job's branch per AUTOMATION B), open ONE pull request into main, assign bornjuicy. Juno checks it; it goes live only after Nicol's yes, collected by Juno.
2. Never delete or rename googlecd75959e190ca633.html (Google Search Console proof), CNAME, sitemap.xml, robots.txt, or any redirect page for old Square shop URLs.
3. Real facts only: prices, address, hours, phone and WhatsApp numbers stay exactly as on main. Never invent a review, rating, award, price or opening hour. Prices end in .90 (or .50).
4. No AI pictures of products. No new paid service, tracker, cookie or third-party script.
5. Keep the look: do not restyle, recolour or move sections unless the job says so. Keep every feature that is there now (improve, never replace).
6. Every PR body: what changed, a before/after from the check tool, and the result of the checks. One job per run.
7. When done, put 1 to 3 dated lines under "Notes for PROJECT-NOTES" in the PR body; Juno copies them into the Memory section below.

## Job queue (do the first job marked READY that has no PR yet, in BOTH repos in one run: one PR per repo)
- JOB 1: DONE (PR #1 merged into main 9 Dec on Nicol's typed "yes, merge both"). Was READY: "Site check tool" (no change to any page).
  1. Add tools/check-site.mjs (Node, no network, no new dependency beyond Node itself). It reads every .html file and reports: broken internal links and missing files; images without alt text; images over 300 KB; pages missing a <title> or meta description, or with duplicates across pages; JSON-LD blocks that do not parse as JSON; pages that exist but are not in sitemap.xml, and sitemap entries with no page; http:// links to our own domain.
  2. Run it and put the full report in the PR body (counts + the top items).
  3. Do not fix anything in this job. Only the tool file is added. The PR is safe to merge because tools/ is not linked from any page.
- JOB 2: DONE (PR #2 merged into main in both repos 9 Dec, after Nicol's typed yes). Was READY (JOB 1 is merged: branch from main). For unused images: do NOT delete them; list them under Questions for Juno. "Fix what the check found": fix only the items JOB 1 reported, smallest change each (alt text that describes the real picture, compress images with no visible change, add missing pages to sitemap.xml, fix broken links). Re-run the tool: before/after counts in the PR body.
- JOB 3: DONE (floralcharm-website PR #3 merged into main 28 Dec 2026, after Nicol typed "go live"). floralcharm-website only. "Takashimaya over": remove the Takashimaya booth line and its Event JSON-LD (the event ends 27 Dec). Change nothing else.

## Memory (dated, newest last)
2026-12-09 | setup | Juno made this branch; both sites already have Search Console verified and old Square URL redirects (keep them).
2026-12-09 | JOB 2 | PR #2 both repos: compressed images over 300 KB (bj 1, fc 6), same pixels/look; check tool now 0 issues on both. No alt/sitemap/link fixes were needed.
2026-12-09 | JOB 2 | Nicol typed "Yes" to both PR #2s (10:56 PM SGT). Project run did not merge (runs never merge); Juno to check and merge.
2026-12-09 | JOB 2 | PR #2 merged in both repos (~16:02 UTC). Next: JOB 3 waits until 28 Dec (floralcharm only).
2026-12-10 | daily run | No open PRs, no READY job (JOB 3 waits to 28 Dec). Check tool on main: 0 issues; live site loads (HTTP 200). Nothing changed.
2026-12-28 | JOB 3 | floralcharm PR #3 opened from the prepared branch xmas-cleanup-20261228, merged onto today's main without conflicts. Check tool 0 issues, prices same.
2026-12-28 | daily run | bornjuicy: no open PRs, nothing due, check tool 0 issues. Both live sites load (HTTP 200).
2026-12-28 | JOB 3 | LIVE: Nicol typed "go live" in the project chat (3:57 PM SGT); the project thread merged floralcharm PR #3. floralcharm.shop checked after: loads, "Now at Takashimaya" is gone.
2026-12-29 | daily run | Both sites: no open PRs, no READY job, check tool 0 issues. Live home pages load (HTTP 200) and match main. Nothing changed.
2026-12-30 | daily run | Both sites: no open PRs, no READY job, check tool 0 issues. Live home pages load (HTTP 200) and match main. Nothing changed. Born Juicy closure notice has gone by itself; all 4 pages show normal hours (checked in a phone-size browser). Two leftovers noted under Questions for Juno.

2026-12-31 | daily run | Both sites: no open PRs, no READY job, check tool 0 issues. All 13 pages in the two sitemaps load (HTTP 200) and both live home pages match main. Nothing changed. The two 30 Dec leftovers under Questions for Juno are still open.
2027-01-01 | daily run | Both sites: no open PRs, no READY job, check tool 0 issues. All 13 pages in the two sitemaps load (HTTP 200) and both live home pages match main. Nothing changed. Copyright year noted under Questions for Juno; the two 30 Dec leftovers are still open.
2027-01-02 | daily run | Both sites: no open PRs, no READY job, check tool 0 issues. All 13 pages in the two sitemaps load (HTTP 200) and both live home pages match main. Every branch Juno prepared is already in main. Nothing changed. The 28 Dec, 30 Dec and 1 Jan lines under Questions for Juno are still open.
