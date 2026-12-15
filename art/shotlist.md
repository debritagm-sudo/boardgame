# Logging game art: ChatGPT shot list

Chat: "Create logging landing image" in Gabe's ChatGPT (free plan, about 3 images a day, resets ~7:39 AM Eastern).
Browser pane tab opened at chatgpt.com; Gabe is signed in.
Every prompt starts with "Same style again." and ends with "No people. Wide 3:2, no text." (machines: "square 1:1, plain soft background").
Rules: modern equipment only, machines parked with no operators, no animals, no text.

## Done
1. Sale – mixed hardwood landing (green forwarder, maple/oak piles, Catskill hills, fall)
2. Sale – red pine plantation (yellow tracked feller-buncher, summer)
3. Sale – spruce/fir swamp (red small forwarder, late winter, snow)

## To do (in this order)
4. Sale – bottomland hardwood: oak floodplain along a river, spring, wet ground and a corduroy mat crossing, parked grapple skidder
5. Sale – maple sugarbush: big sugar maples with blue sap tubing lines, light snow, small cable skidder parked, careful selective cut
6. Sale – walnut job: open-grown black walnuts at a hayfield edge, early fall, a few high-value walnut butt logs on the ground, small crawler-free setup with a chainsaw and fuel jug on a stump
7. Machine – chainsaw crew kit: modern chainsaw, fuel and bar-oil jugs, hard hat with face screen, chaps, on a stump
8. Machine – small cable skidder (older, well used)
9. Machine – medium grapple skidder (used)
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

## Pipeline (Gabe approved downloads on Dec 15)
- Download: in the ChatGPT tab run JS that fetches each new img[alt^="Generated image"] blob and clicks an <a download="loggame-NN-....png">. Gabe's computer shows a Save dialog; he must click Save (Downloads folder). If he's away, the files wait — tell him which to save.
- Read access to C:\Users\valmi\Downloads is granted (read-only). Stage with device_stage_files.
- Convert to 960×640 JPEG (quality 84) into /home/claude/canvas/project/art/ (sale-<type>.jpg, machine-<id>.jpg, ...).
- Sale cards: no code change needed any more: art/sale-<type>.jpg is picked up automatically by gen/build.py (card data now lives in data/game-data.json). Run build.py, then /tmp/fit.py on the changed files, publish only changed files + art in patch mode (check live version first; Gabe edits the canvas too).
- Placed so far: sale-mixed, sale-pine, sale-swamp.
