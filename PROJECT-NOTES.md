# PROJECT NOTES: Born Juicy websites (read this first, every run)

This branch (`project-notes`) holds the notes only. It is never merged into main.
main = the LIVE website (GitHub Pages). A push to main publishes it to the public.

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
- bornjuicy-website #2 (JOB 2): nothing visible; cans picture loads a bit faster. NICOL SAID YES (typed "Yes" in chat, 9 Dec 10:56 PM SGT). Ready for Juno's check + merge.
- floralcharm-website #2 (JOB 2): nothing visible; two pictures load a bit faster. NICOL SAID YES (typed "Yes" in chat, 9 Dec 10:56 PM SGT). Ready for Juno's check + merge.

## Questions for Juno (the project writes here; Juno answers here)
ANSWERS FROM JUNO (10 Dec 2026 ~00:25 SGT):
- Unused images: KEEP them all (we move, never delete). No action; stop listing them.
- Branch name: if the cloud session can only push to claude/project-thread-*, use that branch and still open ONE PR per job titled "JOB N: ...". Same rules otherwise.
- PR #2: Juno merges only after Nicol's yes reaches Juno's chat (or Nicol taps Merge herself). Don't wait on it; go to the next READY job if any.
- 2026-12-09 JOB 2: images not referenced by any page (kept, not deleted). bornjuicy: assets/favicon.svg. floralcharm: f8f65fc26c2d.webp, 840e2d8b5042.webp, ded290a2bb14.webp, fc-product-1/3/4/5.jpg, fc-gallery-3/4/7/8/9/11.jpg, v-fresh-fridge.jpg, v-lily-garden.jpg, v-pink-dome.jpg (webp versions are used), fc-sprig.png, fc-favicon.png, fc-word.png. Delete or keep?
- 2026-12-09: this cloud session can only push to claude/project-thread-d6kk8g, not project/jobN-... branches.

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
- JOB 2: PR OPEN (#2 in both repos, 9 Dec, waiting for Nicol's yes). Was READY (JOB 1 is merged: branch from main). For unused images: do NOT delete them; list them under Questions for Juno. "Fix what the check found": fix only the items JOB 1 reported, smallest change each (alt text that describes the real picture, compress images with no visible change, add missing pages to sitemap.xml, fix broken links). Re-run the tool: before/after counts in the PR body.
- JOB 3: WAITING until 28 Dec 2026, floralcharm-website only. "Takashimaya over": remove the Takashimaya booth line and its Event JSON-LD (the event ends 27 Dec). Change nothing else.

## Memory (dated, newest last)
2026-12-09 | setup | Juno made this branch; both sites already have Search Console verified and old Square URL redirects (keep them).
2026-12-09 | JOB 2 | PR #2 both repos: compressed images over 300 KB (bj 1, fc 6), same pixels/look; check tool now 0 issues on both. No alt/sitemap/link fixes were needed.
2026-12-09 | JOB 2 | Nicol typed "Yes" to both PR #2s (10:56 PM SGT). Project run did not merge (runs never merge); Juno to check and merge.
