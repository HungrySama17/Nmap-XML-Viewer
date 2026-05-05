# nmap-parser

A local web tool for parsing and exploring nmap XML scan output. Upload one or more nmap XML files and interactively filter results by IP, hostname, port, service, and script — then copy or download the matching hosts.

## Requirements

- Python 3.8+
- No other system dependencies

## Setup

```bash
cd nmap-parser
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

## Run

```bash
.venv/bin/python main.py
.venv/bin/python main.py --port 9000   # custom port
```

Opens at **http://127.0.0.1:8000** by default (loopback only — not exposed to the network).

## Usage

1. **Upload** — drag and drop nmap XML files onto the page, or use the browse button. Re-uploading the same file is a no-op.
2. **Filter** — narrow results using any combination of:
   - **IP** — substring match
   - **Hostname** — case-insensitive substring match
   - **Port** — single port (`22`), comma list (`22,80,443`), or range (`8000-8080`)
   - **Service** — comma-separated substrings (`http, ssh`)
   - **Script** — select a script ID from the dropdown to show its output inline

   Press **Enter** in any text filter to save it to that field's history, then use **↑ / ↓** to cycle through past values. A `▲▼` indicator appears on the right of the input when history is available. Use **Clear history** to wipe it.
3. **Search script output** — when a script is selected, type in the "Search output" box and click **Select** to bulk-select all hosts whose script output matches (case-insensitive).
4. **Copy** — select rows and copy as `host:port`, `host`, or `host (hostname)`.
5. **Download** — save a `hosts.txt` of unique IPs from the current filtered view.
6. **Toggle files** — check/uncheck loaded files to include or exclude their results.

## Notes

- All parsed data is **in-memory** and lost when the server stops.
- The xmlstarlet and nmap command panels show CLI equivalents of the current filter, useful for re-running scans or scripting.
- **Amber row highlighting** marks IPs that appear in two or more active files. A row may be highlighted even if the IP only appears once in the visible table — this happens when the same IP was detected as a live host in another loaded file but produced no visible rows there (e.g., no ports were open, all ports were filtered, or the host timed out during port scanning with no results returned).

## .gitignore

If you initialise a git repo here, exclude generated directories:

```
.venv/
__pycache__/
```
