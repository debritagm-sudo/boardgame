# Logging game art: ChatGPT shot list

Chat: "Create logging landing image" in Gabe's ChatGPT (free plan, about 3 images a day; reset time moves each day (Dec 19: 9:23 AM Eastern)).
Browser pane tab opened at chatgpt.com; Gabe is signed in.
Every prompt starts with "Same style again." and ends with "No people. Wide 3:2, no text." (machines: "square 1:1, plain soft background").
Rules: modern equipment only, machines parked with no operators, no animals, no text.

## Done
1. Sale – mixed hardwood landing (green forwarder, maple/oak piles, Catskill hills, fall)
2. Sale – red pine plantation (yellow tracked feller-buncher, summer)
3. Sale – spruce/fir swamp (red small forwarder, late winter, snow)
4. Sale – bottomland hardwood (yellow grapple skidder, mat bridge, flooded trail, spring) – Dec 16
5. Sale – maple sugarbush (cable skidder, blue tubing, sugarhouse, late winter) – Dec 16
6. Sale – walnut job (walnut butt logs, saw on stump, grapple skidder, red barn, fall) – Dec 16
7. Machine – chainsaw crew kit (saw, fuel/oil jugs, helmet with screen, chaps on a stump) – Dec 18
8. Machine – small cable skidder (worn yellow, winch, blade) – Dec 18
9. Machine – medium grapple skidder (green; grapple arm reaches farther than a real skidder arch – Gabe to judge) – Dec 18

## To do (in this order)
10. Machine – big grapple skidder (new, dual-arch grapple)
11. Machine – small forwarder
12. Machine – big 8-wheel forwarder
13. Machine – Bell three-wheel harvester/feller
14. Machine – tracked feller-buncher (can reuse #2 crop if close enough)
15. Machine – processor (tracked carrier with processing head)
16. Machine – slasher (circular slasher deck on a trailer)
17. Mill – hardwood sawmill with log yard (maple, oak, walnut piles)
18. Mill – softwood stud mill with lumber stacks
19. Weather – spring mud season (rutted skid trail, standing water)
20. Weather – summer thunderstorm over the woods
21. Weather – fall rain and leaves
22. Weather – deep winter snow, frozen ground (good logging)
23. Box cover / board header: wide panoramic logging landing at sunrise with several machines parked, 16:9

## Accuracy (Gabe, Dec 18: "some of these images look too inaccurate")
Before each new machine prompt: WebSearch for 2–3 real examples of that machine type (manufacturer product pages: Tigercat, John Deere, Ponsse, Komatsu, Bell, Barko, Waratah, CTR/Hultdins slasher decks), note the defining features (arch/grapple position, boom type, cab placement, wheel/track count, bunk layout, head type), and write them into the prompt as plain words. Never paste or upload a real photo into ChatGPT (copyright); describe features in words only.

## Review phase (start when the To do list is empty)
For every image, in order 1→23:
1. Find 2–3 real reference photos of that machine type or scene (image_search / WebSearch; manufacturer pages preferred) and look at them.
2. Compare: machine type and proportions, how the attachment mounts (skidder grapple on a rear arch close to the axle, forwarder loader crane behind the cab with bunks and stakes, feller-buncher saw head on a boom, processor/harvester head, Bell three-wheeler layout), wheel/track count, cab position, tire chains, log form and stacking, tree species look, no people/text, modern equipment only.
3. List concrete faults. If any matter, open that image in ChatGPT (Edit on the image, or a reply quoting it) and give 1–3 specific corrections in words. Max 2 correction rounds per image; if still wrong after 2, regenerate from a rewritten prompt once, then flag it for Gabe.
4. Download the corrected image (name: loggame-NN-<item>-v2.png), replace the card art, push to the repo and canvas.
5. Log each image's verdict below (OK / fixed / flagged + the faults).
Corrections use the same ~3/day ChatGPT allowance.

## Review log
- (empty)

## Pipeline (Gabe approved downloads on Dec 15)
- Download: in the ChatGPT tab run JS that fetches each new img[alt^="Generated image"] blob and clicks an <a download="loggame-NN-....png">. Gabe's computer shows a Save dialog; he must click Save (Downloads folder). If he's away, the files wait — tell him which to save.
- Read access to C:\Users\valmi\Downloads is granted (read-only). Stage with device_stage_files.
- Convert to 960×640 JPEG (quality 84) into /home/claude/canvas/project/art/ (sale-<type>.jpg, machine-<id>.jpg, ...).
- Cards: /home/claude/gen is OUT OF DATE since Dec 16. Use the repo: git pull, put the JPEG in /home/claude/boardgame/art/, run python3 gen/build.py there (it picks up art automatically), commit and push. Then copy the changed cards/*.dc.html + cards/art/*.jpg into /home/claude/canvas/project, run /tmp/fit.py on them, and publish only those files + art (patch mode; list_files first for the live version; Gabe edits the canvas too). Don't send canvas.json wholesale; patch w/h with edit_version if a size changed.
- Placed so far: all 6 sale scenes; machine-saw, machine-sskid, machine-mskid (equipment cards pick up art/machine-<id>.jpg automatically; used side gets a weathered filter).
- Download tip: ChatGPT only keeps the images near the screen loaded. Match each image to its prompt by scrolling, then download by exact source; don't assume the last N images on the page are the newest.
- Waiting to be saved by Gabe: none.
- Computer offline: retry every 2 hours, never stop (Gabe's instruction, Dec 16).
- Offline attempts in a row: 0 (last success: Dec 18 9:25 AM)
