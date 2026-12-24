Puzzle bank
===========
Open index.html at the repository root in a browser for untimed practice.
GitHub Pages excludes the root practice page and Puzzles/ via _config.yml.
Open prestige.html or prestige2.html for two fixed games with different
category lineups and no shared questions (3 easy, 4 medium, 3 hard).
Each question reveals and scores automatically after 30 seconds.
All pages use player.css and player.js. Practice loads Puzzles/bank.js;
the games load prestige-questions.js and prestige2-questions.js respectively.
After changing JSON, rerun the generator to refresh bank.js for offline play.

Open index.csv to filter by difficulty or category. Paths are relative to
this directory. Every ID is also the JSON filename without its extension.

From the repository root, with Python 3.10+ (no packages needed):

  python -B Puzzles\generate.py
  python -B Puzzles\generate.py --category dice --difficulty hard --target 30
  python -B Puzzles\generate.py --category card-games --target 40
  python -B Puzzles\generate.py --category calendars --target 40
  python -B Puzzles\generate.py --target 21

The target is a minimum per selected folder, not a number to add. Existing
files stay in place. New IDs continue after the largest number in the folder.
Keep the JSON files: they are the history used to rebuild the CSV.
Card games 1-20 are runs; from 21 onward the generator cycles through
mixed patterns by difficulty. The subtype field identifies each pattern.
Calendar IDs 21-40 follow the Calendars pattern table in GameRequirements.md
in level order. Keep row order and pattern names stable; calendar_pack.py
adds choices and grids by name. Existing JSON is never overwritten.
daily_visuals.py generates the seven Everyday visual reasoning categories.
Board and outfit options A-D correspond to visual.choices in display order.
Clock angles run clockwise from 12; status times use a 24-hour clock.

question and answer are strings. Show optional explanation only on reveal.
Render visual alongside the question
(preserve spacing for text grids). For recall puzzles, show preview first,
then hide it before displaying the question, all within the 60 seconds.
The first Easy Ball and ramps example uses visual.start and visual.steps
for the marble route. otherRamps lists [zero-based row, from basket, to
basket] for untouched ramps. Options are the basket labels, left to right.
options are optional. Do not display pattern: it is generator metadata.
Matchsticks: visual is the starting score. Tap a match and a dashed slot
to move it once, or type a score. Retry resets the board.
Mini Sudoku: each visual string is a table row. Dots mark missing digits;
Reveal Answer fills them from left to right, top to bottom.
Counting squares: visual lists [rows, columns] for each separate window in display order.
Elimination puzzles: visual lists [price, food type, status] in stall order.
Water flow: visual lists tanks in answer order. Capacity is in litres; inlet,
extra tap and drain rates are in L/min. Blocked applies only to the extra tap.
The pattern stores sorted [capacity, net rate] pairs, not display order.
Number rows from 1; the sorted pattern is not the display order.
3D views: visual.models holds four height grids (back row first), one per
letter. visual.paint colours each position. The right-side view shows the
front row on the left and the back row on the right.

The CSV hash covers question, preview, visual and sorted choices. The separate
pattern field identifies configurations within each type across all levels.
Ignore order when it cannot affect play (e.g. dice), retain it for sequences.
Generators may reuse a solving rule with different inputs. If a pool runs out,
extend its data or rules rather than adding variants with cosmetic changes.
Generation stops before writing if it cannot find enough unique candidates.
For a new type add its table row in Requirements\GameRequirements.md and a
matching slug branch in everyday.py, visual.py or reasoning.py.