# Job Timer panel for the WebUI (v3)

`webui/bittimer.html` is a WebUI v3 extension. It shows as a panel on the dashboard like the others and gives:

- **The job clock**, which starts when a job starts and stops when it ends, with % done and a rough time left.
- **Where the time went:** spindle on, moving with the spindle off, tool changes (with a count) and paused.
- **Time per bit in this job:** running time and spindle-on time for each tool used, with the bit's name.
- **Bit totals across all jobs**, with a **New bit** button that restarts a bit's count when you fit a new one.
- **Recent jobs**, plus **Export CSV** (one row per bit per job, ready for the Bit life sheet), **Back up data** and **Restore data**.

## Link to the Cabinet Builder app (bit storage and hours)

The panel talks to the Cabinet Builder web app on the Unraid server (Setup, **Cabinet Builder app**,
default `http://192.168.0.194:8077`; blank turns it off):

- **Bit names:** at page load, at the start of each job and every 5 minutes while idle, it reads which bit
  is in each ATC pocket from the app (the Storage table in `docs/bit-catalogue.md`). Those names win over
  the loadout lists below, unless a name has been typed over in the Setup table.
- **Hours:** when a job ends (not a `$C` dry run), it sends each tool's spindle-on time to the app, which
  adds it to the **Hours** of the bit in that ATC pocket and commits the change to `docs/bit-catalogue.md`.
  Hours move with the bit when it goes back to a rack; discarding a bit in the app moves its hours to
  Retired bits. A job is only counted once. If the app can't be reached, the job waits in the panel's
  outbox and is sent later (when the page next loads, at the next job end, or within 5 minutes).
- The panel's own **Bit totals** table is still kept in the browser as before; the hours in the app are
  the ones that follow each physical bit.
- Chrome may ask once to allow the page to reach devices on the local network: allow it.

## Installing (machine idle only)

1. Run `tools\deploy.cmd` (or `deploy.sh` / `deploy.ps1`). It now uploads `bittimer.html` to the controller's flash with the macros. Or upload it by hand in the WebUI's flash file manager.
2. In the WebUI: **Settings → Interface → Extra content → +** (add).
   - Name: `Job Timer`
   - Type: **Extension**
   - Target: **Panel**
   - Source: `/bittimer.html`
   - Refresh time: 0
   - Visible on start: on
3. Click **Save**, then reload the page. The panel appears on the dashboard; drag it where you want it.

## How it decides what's happening

It reads the status reports the WebUI already gets from FluidNC. It sends two read-only commands, both allowed in any state:

- `$G` reads the tool number.
- `$Report/Interval=1000` asks FluidNC to push status reports to this browser by itself: every second while moving, and at once on every state change and tool change. It only affects this browser's connection. It matters when the window is minimized, because browsers slow the WebUI's own 3 s `?` polling to about once a minute after a few minutes in the background, but messages FluidNC pushes still arrive at once.

| What | How it's detected |
|---|---|
| Job start | The status shows `SD:` with a file that isn't one of the macros (`tc.nc`, `measuretool.nc`, `findzposition.nc`, the dust shoe macros, `zprobe.nc`, `heightcheck.nc`, `boardthickness.nc`, `boardthickness_plate.nc`). |
| Job end | The `SD:` field is gone from two status reports in a row. Marked **done** if it had reached 99 %+, **alarm** if the machine is in Alarm, otherwise **stopped**. |
| Tool change | `tc.nc` or `measuretool.nc` is the running file, **or** the spindle is at machine X −1195 or further left (magazine, setter and dust shoe stand). Jobs never cut out there (machine reference, section 8). |
| Current tool | The `T` in the `$G` reply, read at job start and after each tool change. |
| Spindle on | The spindle speed in the status report's `FS:` is above 0. |
| Paused | State `Hold` or `Door`. |
| `$C` check runs | Logged as **dry run** and not added to bit totals. |

Jobs streamed from a sender on the PC don't show `SD:`. Use **Setup → Start timer by hand / Stop timer by hand** for those.

## Bit names

T1 to T3 are the fixed tools from `docs/bit-catalogue.md`. For T4 to T6, pick the loadout in **Setup** (Signs, Cabinets, 3D carving, Bowls and trays, Plastics and acrylic, Aluminum) before the job. Any name can be typed over in the Setup table. Totals are kept **by bit name**, not tool number, so a bit's hours follow it between loadouts. **When the catalogue changes, update the `FIXED` and `LOADOUTS` lists at the top of the script too.**

**Hand-loaded tools** have numbers above 6: T10 is the W05004 surfacing cutter, T99 the 3D probe. The job sets the number with `M61`. The app adds the hours to the bit that has that number in the **Tool** column of the catalogue's Storage table, wherever it is kept: hours are tracked by bit, not by tool number.

## Limits

- **It only times while a WebUI page with the panel is open.** A minimized window or a tab in the background is fine. If no WebUI tab is open, nothing is recorded. If the page is closed, or the connection drops, mid-job, the job carries on when it comes back and the missing time is logged as **untracked**.
- **The computer must stay awake.** If it sleeps, the connection drops and that time is untracked.
- **Data lives in that browser** (local storage on the 192.168.0.23 page). A different computer or browser keeps its own separate log. Use **Back up data** and **Restore data** to move it.
- The tool-change and job detection relies on FluidNC showing the running macro's name in `SD:` during `M6`. Current FluidNC does; if yours doesn't, the X −1195 position test still catches tool changes.
- Time left is a straight-line guess from % done, which counts lines, not time.
