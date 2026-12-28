# Dishtective

Guess the dish. You start with one clue, and every try opens the next. One dish, 10 tries.

This is a playable demo with ten dishes. Everything runs in the browser, and progress is saved there too.

## Run it

You need [Node.js](https://nodejs.org) 22.12 or newer.

```
cd dishtective
npm install
npm run dev
```

The game opens at http://localhost:5173, and changes show up as you save.

| Command | What it does |
|---|---|
| `npm run dev` | Runs the game while you work on it |
| `npm test` | Checks the rules, and that every dish and ingredient is complete |
| `npm run build` | Builds the site into `dist/`, ready for any static host |
| `npm run single` | Builds one file, `dist-single/index.html`, that opens with a double-click and works offline |

To see the cooking loops without playing a round, press **Name the dish** and type the answer:

1. Shakshuka
2. Guacamole
3. Pepperoni pizza
4. Spaghetti bolognese
5. Butter chicken
6. Falafel
7. Chocolate chip cookies
8. Ratatouille
9. Fried rice
10. Shepherd’s pie

## How a round works

- You start with one clue, the flavor. Every try opens the next: texture, how it's served, two cooking styles, region, two more cooking styles, a blurred picture of the dish, and its first letter.
- Each ingredient guess costs 1 try. **Green** is one of the 6 main ingredients, **yellow** means a close relative is in the dish, **grey** means nothing close.
- Name the dish at any time. Right wins on the spot. Wrong costs 2 tries and opens 2 clues.
- A cooking style is a short loop of a tool at work, with no food in it, so it never gives away an ingredient.
- When the round ends you see every clue, the dish, its 6 ingredients and four loops of how it's cooked. Those loops stay hidden until then because they'd give the dish away.

A few details the plan leaves open, and what the demo does:

- A repeated guess costs nothing, and opens nothing.
- A half-typed name never counts. If the text could mean several things, Enter highlights the best match and a second Enter guesses it.
- In the shared result, a wrong dish is 🟥.

## Where things are

| | |
|---|---|
| `src/game.ts` | The rules, with no interface code. Tested in `src/game.test.ts` |
| `src/main.ts`, `src/style.css`, `index.html` | The interface |
| `src/data/dishes.json` | Dishes: clues, 6 ingredients, 4 cooking styles, 4 recipe steps |
| `src/data/styles.json` | The 15 cooking styles, shared by all dishes |
| `src/data/ingredients.json` | The pantry. Foods with the same `family` are close relatives |
| `src/data/dish-names.json` | Other dish names a player can pick |
| `src/art/` | Finished pictures (WebP) and loops (MP4) |
| `art/` | The code that draws them |

## Add a dish

1. Add it to `src/data/dishes.json`. Choose exactly 6 main ingredients that every common version shares. Salt, pepper, oil and water never count, and a clue can't name an ingredient.
2. Add any new foods to `src/data/ingredients.json`.
3. Give it 4 cooking styles from `src/data/styles.json`, in the order the dish is made. Their loops are drawn already. The recipe has to mention each one, so the clues are always fair.
4. Draw what's missing: one picture for each new food, four recipe loops and one finished dish.
5. Run `npm test`. It names anything that's missing.

## The pictures

Every food and cooking action is a 3D model written in Python and rendered with [Blender](https://www.blender.org). There are no photos and no outside artwork, so there's nothing to license or credit.

| | |
|---|---|
| `art/kit.py` | Shapes, materials, lights and camera |
| `art/ingredients.py` | One function for each food |
| `art/scenes.py` | One function for each recipe step and finished dish of dishes 1 to 3. `go(t)` moves it, from 0 to 1 |
| `art/dishes.py` | The same, for dishes 4 to 10 |
| `art/styles.py` | One function for each cooking style, made the same way |
| `art/render.py` | Renders them to PNG |
| `art/encode.py` | Turns the PNGs into the files in `src/art/`, and adds the steam |
| `art/sheet.py` | Puts many pictures on one sheet, for checking them side by side |

Blender's Python module needs Python 3.13.

```
cd art
pip install bpy numpy pillow imageio-ffmpeg

python render.py ingredients --out renders/ing
python render.py ingredients --px 480 --samples 48 --out renders/ing plate
python render.py scenes --px 960 --samples 64 --out renders/stills shakshuka_5 guacamole_5 pizza_5
python render.py scenes --loop --px 640 --samples 14 --out renders/loops shakshuka_1 shakshuka_2 shakshuka_3 shakshuka_4
python render.py dishes --px 960 --samples 64 --out renders/stills falafel_5
python render.py dishes --loop --px 640 --samples 14 --out renders/loops falafel_1 falafel_2 falafel_3 falafel_4
python render.py styles --loop --px 480 --samples 16 --out renders/loops
python encode.py renders ../src/art
```

Add names at the end of a `render.py` command to draw only those. On a laptop, expect about 10 seconds for a food and a few minutes for a loop.

## Not in the demo yet

- A new dish every day, streaks and stats
- Scrambled answers, so they can't be read in the page's code
- The full lists: the pantry has 57 of about 300 foods, and there are 137 of about 500 dish names
