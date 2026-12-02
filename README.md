# Touchline Rotations ⚽

Less sideline arithmetic, more coaching. A small, offline soccer rotation planner that suggests who plays each segment and shows planned minutes.

Includes a Python scheduling engine, printable text plans, and an offline HTML match sheet. A local browser roster editor is included; position constraints remain planned.

## Try it

Requires Python 3.9+. No installation or external packages.

```sh
python3 touchline.py example.json
python3 touchline.py example.json > match-plan.txt
python3 touchline.py example.json --json
python3 touchline.py example.json --csv > rotations.csv
python3 match_sheet.py example.json match-sheet.html
python3 -m unittest -v
```

Open match-sheet.html in your browser for rotation cards and playing-time bars; use Print to print or save as PDF. The output must be a new file to avoid overwriting an existing plan. The HTML has no external assets or scripts. The local editor has been checked in a desktop browser; physical printing and pagination have not been verified. Print match-plan.txt from any text editor. Example nicknames are fictional. Keep real rosters on your own device; the tool sends no data anywhere.

## Roster format

Copy example.json. Set `on_field` (all players on the field, including any goalkeeper), `segments`, and `minutes_per_segment`. Each player needs a unique `name`; optional `from` and `through` specify inclusive availability using segment numbers starting at 1. Omit them for full-match availability. Use short nicknames.

## How selection works

For each equal-length segment, available players with the fewest planned minutes are selected first. Ties favor those who played least recently, then roster order. Reorder nicknames to change initial tie preferences. With identical availability, minutes differ by at most one segment. With different availability, equal minutes are not guaranteed: late arrivals are prioritized when available. This is a transparent greedy suggestion, not a globally optimal schedule.

The tool reports unfilled field slots rather than silently inventing players. Exit codes: 0 = full plan, 1 = plan with shortages, 2 = invalid input. JSON output includes rounds, per-player minutes, and warnings.

There are no position assignments, goalkeeper restrictions, halftime rules, injury decisions, or live-match history yet. Changing the roster rebuilds the entire plan. The coach should review the plan and apply their league's rules.

## Next plays

- Visual rotation board with printable cards
- Preserve completed segments when someone arrives late
- Optional position and goalkeeper constraints with explicit conflict explanations
- Browser-local import/export

## Contributing

Keep the core dependency-free. Add regression tests for scheduling or validation changes. Run `python3 -m unittest -v` before publishing. MIT licensed.

## Spreadsheet export

`--csv` writes one row per available player per segment with segment number, start/end minutes, nickname, and Field/Bench status. Absent players are omitted. It cannot be combined with `--json`. CSV shortages are reported on stderr and still produce exit code 1, so warning text never contaminates the table. Nicknames beginning with `=`, `+`, `-`, or `@` (including after whitespace) receive a leading apostrophe to keep them as text when opened in spreadsheet software; this may be visible in some importers. Commas and quotation marks are escaped with Python's standard CSV writer. Review import settings when using any spreadsheet application.

## Local browser roster editor

Run `python serve.py` and open **http://127.0.0.1:8766**. Replace the fictional nicknames, set field capacity and segment lengths, then choose **Build rotations**. Each roster line accepts a nickname alone (available all match), or `nickname,first segment,last segment`. Use CSV quotes around nicknames containing commas. Edit and submit again to recalculate; inputs remain in the form. Use the browser's Print command for the match sheet; the editor is hidden when printing.

The editor uses the existing rotation engine, including shortage warnings. It recalculates the whole match and does not preserve played segments or assign positions. It requires a local Python server, not a hosted site. It binds only to 127.0.0.1, serves no files, and does not save or log roster submissions. Form values are sent locally by POST rather than placed in URLs. Browser form restoration may retain values; use nicknames and close the tab after use. Ctrl+C stops the server. If port 8766 is occupied, stop the other local service or use the CLI.
