# Slemani Shop Mapper, tools branch: rules for any AI agent (Gemini, Claude or another)

This project maps the shops of Slemani (Sulaymaniyah) in OpenStreetMap from street photos. You prepare data. People check it and upload it.

## "Prepare section 205: do the next step"
If that is what you were asked, this is all you need:
1. Get the branch `tools` of the person's copy (or of this repo) and run `bash setup.sh`, then `python3 next_step.py 205`. If the person attached `section_s205.zip` from an earlier chat: `python3 next_step.py 205 <that file>`.
   **"next" later in the same chat** means: do the step after the one you just finished. Run `python3 next_step.py 205` again and go on from 2. Read the new step's page and look at its pictures afresh; don't work from what you remember of an earlier step. If your workspace was emptied meanwhile, do 1 again with the person's copy or the last `section_s205.zip` you gave them.
2. It names one step and one page. Read that page and do **only that step**, until its check passes. If you can't (no pictures, no browser, no Python), say which of them is missing and stop.
3. Run `next_step.py` again **before you show the person anything**, and save the work the way it says under SAVE. Save after every step, also when you go on in the same chat: workspaces get emptied and chats reach their limit. Each run also notes the minutes since the last one, the check results and your changed files in `log.jsonl`, so that we can improve these instructions. Don't edit that file. The person may delete it; nothing depends on it.
4. **Show the person what to check:** `python3 show_person.py 205 1` (the number of the step you did). Paste all of its output into the chat, tables and links. The person compares it with the photos and tells you what is wrong. Correct it, run `next_step.py` again, save again. Never tell the person to open a `.json` file, and never say you compared it for them.
5. Tell the person in two or three sentences what you did and what you weren't sure about, and that they can write **next** for the next step, once they have checked this one. Then stop and wait; never start the next step by yourself. If this chat has become slow or forgetful, or is near its limit, tell them to open a new chat with the same sentence instead, and to attach the zip if you gave them one.
6. Was an instruction unclear, or did a script fail? Write one line into `data/s205/unclear.md` before the last run of `next_step.py`: which sentence or script, and what you did instead. Never write anything about the person into a file (name, account, what they said): the files become public.

## Any other task
1. Read the page of the road you were given in `roads/`, do only the task you were asked for, then stop.
2. The full method is in `.claude/skills/map-a-road/SKILL.md` and `playbook/`. It was written for Claude but holds for you too. Read only the page for your step.

## Never
- Never upload to OpenStreetMap or log in there.
- Never ask for a token or password, never write one into a file, and never print one.
- Never push to `main` or `tools` of `rawazrauf/slemani_shop_mapper`. In a person's own copy (fork), its branch `tools` is the place to save. Without a copy, make your own branch and open a pull request into the branch you started from. If you can't open one, push the branch and say its name.
- Never change `.github/`, `*.html`, `*.js`, or files of another road. Only a page in `tasks/` can ask for a new file of that kind, and it names the file.
- Never invent anything. A name, letter or digit you can't read stays empty and is marked as not sure. A gap is fine, a wrong name is not.
- Never copy from Google Maps or any other map or website, and don't search the web for the shops. Use only the pictures in this repo. One exception: for `playbook/draw-buildings.md` you read the satellite picture in OpenStreetMap's own editor, through the links in `satellite.md`.

## Always
- Look at the pictures themselves. If you can't see pictures, say so at once and stop.
- Write names letter by letter as on the sign, in its own script. Don't translate, transliterate or tidy up.
- Run the check named in the task and put its last lines in the pull request.
- Say plainly what you didn't do or weren't sure about.

`bash setup.sh` installs what the scripts need and puts the site (`main`) next to this folder. Reading signs doesn't need it.
