# Handover, 30 December 2026

For the next person or AI working on the tools. The method is in `.claude/skills/map-a-road/SKILL.md` and `playbook/`; the state of each road is in `roads/`. This page holds what isn't written there.

## Set up (Claude on claude.ai)
Attach the repo with push access, then clone both branches to exactly these folders, because the tests expect them:

```
/home/claude/slemani_shop_mapper    branch main, the live site
/home/claude/slemani_shop_tools     branch tools, with:  ln -s ../slemani_shop_mapper shop_mapper
```
`bash setup.sh` installs the Python packages. Check: `python3 road.py` prints road39, `python3 next_step.py 198` says that the section is finished.

- The shell reaches GitHub but not Mapillary, OpenStreetMap or github.io. Those go through GitHub jobs (`fetch.sh`) or, for the live site, the cloud browser.
- After a push to `main` the site needs about 75 s. Every job commits to `tools`, so `git pull --rebase` before you commit.
- A new cloud browser has no Mapbox token. Rawaz enters it himself on `mapbox.html`; it never goes into a chat or the repo. Without it the pages show Bing.

## Works, used for real
Jobs "osm shops and streets", "shop signs", "front photos" (also with `198 drive <day>` and `198 solve`, 25 minutes), "sign crops". `after_upload.sh`. Both pages for Road 39. `sections.py` and the claim map.

## Written, but never used on a real case
- **The scripts on a second road.** `ROAD=<id>` works in `road.py`, `build_strip.py`, `buildings.py`, `settle.py`, `check_upload.py`, `osm_notes.py`, `address39.py`, `drafts_geojson.py`. Road 39 builds to the same files as before; a real second road hasn't been tried. Expect small repairs, and make them in the scripts.
- **The check for pull requests** (`.github/check_road.py` on `main`): tried by hand on examples only, see below.
- **The claim forms:** nobody has confirmed yet that they open filled in on GitHub.

## Where the work stands (30 Dec 2026)
The home page shows it live: https://rawazrauf.github.io/slemani_shop_mapper/ . It reads OSM each time. By-hand jobs come from `data/<id>/todo.json`; `publish_section.py` copies it and keeps the list of sections.
- Section 198 is finished (30 Dec, 14:49, all 37 buildings and 68 shops read back). Box for OSM: `45.3939 35.5761 45.4016 35.5818`.
- **Sections 291 and 588 are finished (31 Dec),** each with its release. After the fixes: `sync_shops.py`, `address_check.py`, then `release_section.py`.
- **Section 468 (B&R Dental Center), prepared by ArinFaraj, published 30 Dec, 20:40:** 13 buildings, 20 shops, nothing in OSM yet. Box: `45.4240 35.5826 45.4314 35.5874`. His outlines needed no change; petrol station and school are areas in OSM, so they aren't points. `data/s468/checked.md`.
- **Section 128, Goran216 (issue 14), approved 30 Dec, 20:27:** 454 m after lengthening, 56 cut-outs. 501 photos (347 of them on the right side on one day), so the camera step takes much longer than usual.
- **Idea from ArinFaraj, not built:** the drive job picks the day that covers most, which on the Ring Road is the far lane. The drives on the slip roads (24 June right side, 9 November left side) pass right in front of the shops and answered most of his open questions.
- **What the checks didn't see in 588:** two pieces of the street picture were joined with 20 m of front missing, and the outlines followed that. Every check said "complete". So for each returned section: compare the order of the fronts in the picture with one photo that shows the joint, and lay `outlines_roofs.geojson` over the satellite picture. GPS against Mapillary's computed positions (`views.json`) shows which piece is off.
- New in `front_strip.py`: `pins.json` may hold `"depth"` (distance of the fronts for one piece) and `"front"` (a plain line for a side without new buildings).
- **After an upload or corrections: `check_section.py`** (its first lines say how). It lists what changed, missing tags, overlaps, streets through buildings, points outside buildings, older points and doubles. What it finds goes into `data/<id>/todo.json` and `sections/<id>/todo.json`.
- New on the pages, 30 Dec: another photo for anything, also in OSM (`photo.js`, `tests/photos.py`), and corners added and removed on `section.html` (`tests/corners.py`).
- Making the right street picture of 291 again: `front_picture.py s291`, then `front_gap.py s291 right <folder>`. The folder needs the photos named in `front_gap_right.json`; fetch them with the job "look up photos" (branch `previews`, overwritten by every run).
- **The buildings page reads from OSM what is in OSM (30 Dec),** for every visitor, by the same measure as the home page (half of the outline covered), and shows those buildings as OSM has them. A section with everything in OSM says "Finished"; the name of the mapper is `"by"` in `outlines.geojson` (an OSM user name, written by hand). Since 30 Dec, 16:30 it also shows the shops (checked points, `check_date`), on the street picture, the map and in a list, each with the building it stands in; "Finished" needs the shops too. `shops.html?s=s198&node=<number>` opens one shop. Test: `tests/section_in_osm.py`; its pretend OSM answers only for the box asked for, as the real one does.
- **A finished section gets small (30 Dec):** its data and pictures go into a GitHub release (tag `section-<no>`, two zips, published by Rawaz because Claude's session may not), then `python3 finish_section.py s198 <OSM user> <release address>` takes the sign cut-outs off the site and writes the download link. The stitched street pictures always stay. Section 198 went from 20 to 2.2 MB. Never run `publish_section.py` for a finished section: it brings the cut-outs back.
- Section 198 has no `checked.md` yet, so `publish_section.py s198` refuses until someone writes it.
- Pages: `index.html` home, `road.html` Jamal Erfan, `section.html` buildings, `shops.html` shops, `types.json` the list of types. The editor works alike on `road.html` and `shops.html`; keep it so.
- **"Check a road" has never run on a pull request.** GitHub blocks `pull_request_target` on public repositories by default (every run says "startup failure"). `check_road.py` itself works when started by hand. Until it's repaired, run it by hand on every pull request.
- **Code from others that is merged into `tools` runs in jobs that hold the Mapillary token.** Read every line first.

## Sections prepared by others (28 Dec 2026)
- **One sentence** for the preparer: "Prepare section 291: do the next step." `next_step.py` looks at the files, runs the checks and names one step and one page. Five steps, a new chat for each.
- **The label `approved` on a claim** starts the job "Prepare a section" (`.github/workflows/prepare_section.yml` on `main`): signs, front photos, OSM and grid in about 5 minutes, then a comment with the sentence; then the drive photos (branch `photos-s291`) and the camera positions. By hand: Actions, Prepare a section, the number. `data/<id>/job.json` says whether the camera positions worked.
- **Handed in:** a pull request into `tools` with files of one section only (`check_road.py` refuses anything else), or a zip on the claim: `python3 next_step.py 291 section_s291.zip`. Read `stuck.md`, `front_report.md` and `shops_report.md` first. **Repair every problem they report before anything goes on the site (Rawaz, 30 Dec 2026)**; if it can't be repaired, don't publish and tell him why. Write what was done into `data/<id>/checked.md`, one line each (`OPEN:` in front of what isn't done). `publish_section.py` refuses without it, and refuses a building whose street picture is black. After merging: `python3 publish_section.py s291`, commit `sections/` on `main`, label `prepared`. When the section is finished, delete the branch `photos-<id>`; it's big.
- The outlines and points overlap nothing only as long as OSM hasn't changed. Fetch OSM again before a mapper uploads.
- **Tried on section 291** (212 m) with Gemini doing all five steps from the one sentence. Every step needed corrections that the checks did not find, most in the outlines (9 of 26, then more walls), so an experienced person has to look before a mapper gets it. Its right side has no photos from 140 to 200 m on 15 October; since then the job adds a second day.

- **A drive may come from the iPhone (31 Dec 2026):** `reconstruct.py` took the dashcam lens for every section drive, so the right side of 603 came out as sky although the job said "ready". Photos of 4:3 now get the iPhone lens. After a job, look at how many metres each piece covers (`python3 front_strip.py <id> <side> /tmp/photos`), not only at "ready". The left side of 128 and second days in 551 and 588 were solved before this repair.
- **Repairs after Arin Abdulmajeed's notes (30 Dec):** `next_step.py` names only the preparer's own files under SAVE (before, `cameras.json`, `job.json` and newer sheets went along, and `check_road.py` refuses them), no longer cuts the history of a whole copy, stops at finished sections, and `stuck.md` can't hand on a step that was hardly begun. An unknown floor stays empty with the question "Which floor?" in `ask`; before, it became 0. Missed shops go into `note` after `MISSED:`. The picture step has no zip of its own any more. **Not solved:** the checks can't see swapped names, a wrong type for all shops, or floors that are too high; he offers an extra check for some of that.
- **What the preparer checks (30 Dec):** `show_person.py <no> <step>` prints the AI's list as tables with links to the sheets or photos. `next_step.py` and `AGENTS.md` tell the assistant to paste it into the chat; the explanation for people is in `CONTRIBUTING.md`, "How to check what the AI made". Tried on the data of 198 and 291, not yet by a real preparer.

## Check the shops before the mapper uploads them (learned on 588, 31 Dec)
Lay the names beside enlarged signs from the full photos, letter by letter. The checks can't see any of this: small marks (ێ ڕ ئ), a type that the sign's second line contradicts (medical supplies, not a pharmacy), an advertising banner taken for a shop, a name cut short (فەرش و کومباری left out), phone numbers. In 588 all this was found only after the upload.

## When a preparer hands in a section (done three times: 588, 468, 551)
1. `git fetch origin +refs/pull/<n>/head:refs/remotes/pr/<n>`, then `check_road.py origin/tools pr/<n>` from `main`'s `.github/` (the name must end in `/tools`). Read their text and reports; code gets read line by line.
2. In a separate worktree run `check_reading`, `check_buildings`, `draw_outlines`, `check_front`, `section_shops check`. "Complete" says little: 588 passed them all.
3. **Look:** compare the names with the sign sheets; the joints of `front_*_check.jpg` with single photos; the outlines over the satellite picture, in the cloud browser: `https://ideditor-release.netlify.app/?a=1#background=Mapbox&map=19.9/<lat>/<lon>&disable_features=points,traffic_roads,service_roads,paths,building_parts,indoor,landuse,boundaries,water,rail,pistes,aerialways,power,past_future,others&gpx=<raw address of outlines_roofs.geojson or grid.geojson>` (a new `?a=` number each time, or iD keeps the old layer).
4. Merge only on Rawaz's yes. Repair, leave out points for places OSM has as an area, write `checked.md` and `todo.json`, job "look up photos" with `s<no>` for `views.json`, then `publish_section.py`.
5. Look at both pages, commit `sections/` on `main`, label `prepared` on the claim, the "Progress" table in `CONTRIBUTING.md`, and draft a thank-you for Rawaz (comments posted from here carry a line "Generated by Claude Code").

## Traps we fell into
- **Mapillary's positions can lie 30 m beside the road (31 Dec 2026, section 551).** Street picture and outlines were both wrong and every check said "complete". Repair: `lane` in `pins.json`. Before trusting a row of outlines, triangulate two or three corners and compare them with the roofs.
- **`check_drives.py` warns of that since 1 Jan 2027,** at the start of `front_picture.py`: it compares Mapillary's positions with the camera's own GPS, drive by drive, in a second and without looking at a picture. On the finished sections it names the drives that were repaired by hand in 551 and 588 (588 r2: says +40, by hand +42) and calls 468 fine. It missed 588 r1 (14 m). Its limits were set on the same sections, so 128 and 603 (both "fine") are its first real test. The dashcam's GPS lags 0.1 to 1.8 s behind the picture, so never take positions from the GPS alone.
- **In a fresh clone `git fetch origin tools` doesn't move `origin/tools`,** because the clone knows only `main`. Use `git fetch origin +refs/heads/tools:refs/remotes/origin/tools`. On 30 Dec a commit was built on an old state that way.
- **Never put a comment in the middle of a long line of code:** everything behind it is switched off, and nothing says so. Comments go at the end or on a line of their own.
- Mapillary gives two camera directions. `compass_angle` is the car's and wrong for side windows; use `computed_compass_angle`.
- Signs within 6 m share one cut-out number, but only the largest was read. The others are the thin white boxes in the front photos, and some of them are shops of their own.
- Corner buildings slid into side streets on Road 39, because roofs of shop buildings lean more than expected.
- A removal list made from data a few minutes old deleted a shop. Fetch OSM again right before.
- **Sections stopped inside a block** (669 of 794 at one end at least). New ones are lengthened to the side streets by `blocks.py`; not run in a real preparation job yet, so look at the first one. It knows only the streets OSM has.
- **A day with few photos can still fill a hole in the street picture.** The drive job needs a photo every few metres; a phone photo every 15 m is enough for `front_gap.py` (section 291, right side, R15 to R21). Look in `views.json` for other days before publishing a black stretch.
- **A job runs the script that is on `tools` at GitHub.** Check that the push went through before starting one. On 30 Dec a failed push made the old script number the signs of 198 and 291 anew; undone at once.
- `tests/t60`, `t240`, `t270`, `t290` stop on the finished Road 39; `shops_page`, `section_page s198`, `claim`, `photos`, `corners` run (30 Dec); `home_page` stops at a card that is gone, and `section_page s291` expects older building numbers. `t300`, `t291`, `t250`, `two_roads` open the base address, which is the home page now: change it to `road.html` first. `two_roads.py` needs its pretend site in `/tmp/site`, which has to be made again.

## To do, not urgent
- **Counting the claim map again** (done on 28 Dec 2026, about 10 minutes): `bash fetch.sh "whole city"`, `git pull`, `python3 sections.py` (it takes the photo list from the branch `city-images`), compare with the old `sections.json`: numbers and lines must be the same. Then put it on `main`.
- "Send for review" (`playbook/4-pages.md`), a Kurdish version of the pages, a smaller upload limit for beginners.
- **Preparing is open (30 Dec 2026, on his word).** `OPEN_PREPARE` is true. First claim: section 588, mhmd-azeez (issue 10), approved by Rawaz on 30 Dec, 17:25. The job from the label works: signs and photos in about 2 minutes, all done after about 11. Two repairs were needed: `shop_signs.py` no longer made its folder (a comment put in the middle of a line had swallowed the command), and `front_photos.py` refused every photo of the left side (six signs stood on the road). To start a failed job again: `gh api -X POST repos/rawazrauf/slemani_shop_mapper/actions/runs/<id>/rerun`; it takes the newest `tools`. In 588 the cut-outs 1 to 6 say "left" but show shops of the right side; the left side is a long wall with Shar Hospital behind it. **Second claim: section 468, ArinFaraj (issue 11), approved 30 Dec, 18:21.** Its job failed because Mapillary sent a sign without a position (repaired), then the drive photos failed because the repair in `front_photos.py` had broken `drive_photos.py`, which runs a piece of it (repaired). The job says "success" even if the drive photos or the camera positions failed: look at `data/<id>/job.json`, it has to say "ready". To fetch again without a new comment: start "Prepare a section" by hand with the number and "again"; then compare `signs.json`, because sign numbers can move (468: they didn't). **After any change to `shop_signs.py`, `front_photos.py` or `drive_photos.py`: `python3 tests/drive.py s468`.** Still missing in `CONTRIBUTING.md`: how much of an AI plan a section takes (not measured).
