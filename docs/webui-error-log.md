# Error Log panel for the WebUI (v3)

`webui/errorlog.html` is a WebUI v3 extension. It shows as a panel on the dashboard and keeps every alarm, error and warning from the terminal, so they aren't lost when a job goes bad. It only listens: it never sends anything to the controller.

## Installing (machine idle only)

1. Run `tools\deploy.cmd`. It uploads `errorlog.html` with the config, macros and Job Timer, then restarts the controller, so home again afterwards.
2. In the WebUI: **Settings → Interface → Extra content → +** (add).
   - Name: `Error Log`
   - Type: **Extension**
   - Target: **Panel**
   - Source: `/errorlog.html`
   - Refresh time: 0
   - Visible on start: on
3. Click **Save**, then reload the page.
4. Press **Show a sample** to check it works, then **Clear log**.

## What it records

| Event | How it's detected |
|---|---|
| Alarm | `ALARM:n`. ALARM:14 (Unhomed) is ignored when no job is running, because it is normal after power-up or a reset. |
| Error | `error:n` or `[MSG:ERR: ...]`. For a job this gives the file and line number. |
| Warning | `[MSG:WARN: ...]`, marked amber |
| Controller restart or reset during a job | The `Grbl` start-up line arrives while a file is running |
| Connection lost during a job | The WebUI reports it is disconnected |
| Alarm with no message seen | The status changes to Alarm during a job but no message arrived |

Each entry has the time, job file, % done, failed line, position, spindle speed, inputs that were on, what the alarm means, and up to 30 terminal lines from before and 30 from after. Messages within 3 seconds of each other are one entry. A repeat of the same unread message within a minute is counted, not listed again.

The alarm advice is in the `ALARMS` and `ERROR_HELP` lists at the top of the script. If travel limits change in `docs/machine-reference.md`, update the ALARM:2 text there too.

## Limits

- **It only records while a WebUI page with the panel is open** and the computer is awake.
- **The log lives in that browser** (last 200 entries). Another computer keeps its own. Use **Save to file** to keep a copy.
- **Jobs started from the pendant:** FluidNC sends some file errors, with the line number, only to whatever started the job. The alarm still shows.
- Tested in a simulated dashboard on 2026-12-22, not yet on the machine.
