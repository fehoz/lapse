# lapse
lapse is a stopwatch for the desktop that records laps the way a runner's watch does, shows lap time and running split side by side, and hands you the whole table as tab-separated text when you are done.

---

## Why it exists

Most stopwatch widgets give you a number and nothing else. Timing a swim set, a code compile loop, a presentation rehearsal or a series of lab steps means writing down every lap by hand. lapse keeps the list, marks your fastest and slowest laps, and lets you paste the result straight into a spreadsheet or a message.

## Quick start

Requirements: Python 3.8+ with tkinter.

```
python3 app.py
```

Packaged copy: `python3 lapse.pyz`.

That is the entire setup. There are no third-party modules.

## Using it

Press **Space** to start. The big readout shows minutes, seconds and hundredths (hours appear once you pass 59:59.99). Press **L** whenever a lap ends; a new row appears at the top of the table with:

| Column | Meaning |
| --- | --- |
| # | Lap number, counting from 1 |
| Lap time | Time since the previous lap press (or since the start for lap 1) |
| Split (total) | Total elapsed time at the moment you pressed L |

When there are at least two laps, the shortest is shown in green and the longest in red.

Press Space again to stop. The clock holds its value, and Space continues from there; laps keep accumulating across stop and resume. **R** wipes the clock and the table.

### Copying the results

**Ctrl+C** (or the Copy button) puts this on the clipboard, oldest lap first:

```
#	Lap	Split
1	00:31.40	00:31.40
2	00:29.87	01:01.27
```

Because the columns are separated by tabs, spreadsheets split them into cells on paste.

## Keyboard reference

- `Space` start / stop / resume
- `L` record a lap (only while running)
- `R` reset everything
- `Ctrl+C` copy laps to the clipboard
- `Ctrl+Q` quit

## Storage

Your laps are written to a JSON file every time you record one, and again when you close the window:

- Linux and macOS: `~/.config/lapse/laps.json`
- Windows: `%APPDATA%\lapse\laps.json`

Only the list of split times is stored. After a restart the table comes back and the clock sits at the last split, ready to resume; it does not keep counting while the program is closed.

## Accuracy notes

The elapsed time comes from a monotonic clock, not from counting display refreshes, so a busy machine or a slow redraw does not make it drift. The display refreshes about thirty times per second. Hundredths are rounded for display, so adding the lap times by eye can differ from the split by 0.01.

## Known limits

- Pressing L right at the same instant twice gives a lap of zero. It is allowed.
- Lap labels cannot be edited.
- There is a single stopwatch; for two athletes run two windows. They share one save file, so only the last one closed will be remembered.
- Closing the program while the clock is running stops it; the partial lap since your last press is lost.
- No export to CSV file. Clipboard only.

## FAQ

*Does it keep running in the background when minimised?* Yes. The measurement is wall-clock based and unaffected by the window state.

*Why is the L key ignored sometimes?* Laps only register while the clock is running.

*Can I see the average lap?* Not yet. Copy the table and compute it in a spreadsheet.

*Will it survive my laptop sleeping?* The monotonic clock on most systems keeps counting through sleep on Windows but may pause on macOS and Linux. Do not rely on it for multi-hour timing across suspends.

## Situations where it helps

**Interval training.** Tap L at the end of each repeat and compare the numbers; green and red rows show you at a glance which interval was your best and which dragged. After the session, Ctrl+C and paste the table into your training log.

**Rehearsing a talk.** Press L as you finish each slide or section. The split column tells you how far into the talk you were at every transition, which is the number you want when trimming to a slot.

**Benchmarking by hand.** When you run the same command repeatedly and want rough timings without writing a script, start the clock once and lap at the end of each run.

**Process steps.** Timing the stages of a recipe, a lab protocol or a build pipeline works the same way: one start, one lap per stage, one paste at the end.

## What happens under the hood

The program stores two values: the moment the clock was last started (from `time.monotonic`) and the time accumulated before that. Elapsed time is always the sum of the two, which is why stopping and resuming adds no error. A lap press appends the current elapsed value to a list of splits; lap times are computed from neighbouring splits when the table is drawn, so the list on disk holds just one number per lap. That makes the file easy to inspect or edit by hand, for example:

```
{"splits": [31.4, 61.27, 93.02]}
```

If the file is missing, empty or not valid JSON, lapse starts with an empty table instead of complaining.

## Wishlist

1. Average and median lap shown under the table.
2. CSV file export.
3. Countdown mode.
4. Editable lap names.

## Licence

MIT, see LICENSE.
