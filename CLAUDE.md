# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## nmap-parser

Local web tool for parsing and exploring nmap XML output.

**Setup & run:**
```bash
cd nmap-parser
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python main.py       # opens at http://127.0.0.1:8000
```

**Stack:** FastAPI + lxml + Pydantic (backend), Alpine.js + Tailwind (frontend, all assets local, no build step).

**Key files:**
- `nmap-parser/main.py` — FastAPI app, in-memory store, API routes
- `nmap-parser/parser.py` — nmap XML → Pydantic models via lxml
- `nmap-parser/models.py` — data models (Host, Port, Script, NmapFile)
- `nmap-parser/static/index.html` — Alpine.js SPA
- `nmap-parser/static/alpine.min.js` — Alpine.js v3.14.8 (local copy)
- `nmap-parser/static/tailwind.css` — Tailwind v3.4.17 (pre-generated, do not hand-edit)

**Test/sample XML files:** All nmap XML files used for manual testing live in the **project root** (one level above `nmap-parser/`), not inside the app directory. Examples: `sample-scan.xml`, `test-1000-hosts.xml`, `nmap_example.xml`, `sample-scan-conflict.xml`, `sample-scan-conflict2.xml` (the last two share IPs with `sample-scan.xml` to test conflict highlighting).

**Asset policy:** All frontend assets are served locally — no CDN. Do not add `<script src="https://...">` or `<link href="https://...">` tags.

**Tailwind CSS regeneration** (required after adding any new Tailwind class to index.html):
```bash
cd nmap-parser
curl -sLo tw https://github.com/tailwindlabs/tailwindcss/releases/download/v3.4.17/tailwindcss-macos-arm64
chmod +x tw
./tw --content ./static/index.html --minify -o ./static/tailwind.css
rm tw
```
Verify the new class was included: `grep -c 'your-class' static/tailwind.css`

**In-memory store:** All parsed data lives in `_store` in `main.py` and is lost on server restart. File IDs are `MD5(content)[:12]`; re-uploading the same file is a no-op.

**Alpine.js reactivity rules:**
- `Set`/`Map` mutations are NOT reactive — always reassign the whole variable:
  `this.activeFiles = new Set([...this.activeFiles, id])` ✓  `this.activeFiles.add(id)` ✗
- Use `$nextTick(() => ...)` when acting after DOM updates (e.g., restoring scroll position).
- Computed getters (`filteredRows`, `xmlstarletCommand`, `nmapCommand`, `allScripts`) auto-recompute on any referenced state change.

**App state shape** (top-level keys in `app()` in index.html):
- `files` — NmapFile[] metadata; `hosts` — Host[] all parsed hosts
- `activeFiles` — Set\<string\> of file IDs toggled on
- `filters` — `{ ip, hostname, port, service, script }` (all strings)
- `sort` — `{ col: null|'ip'|'port'|'service', dir: 'asc'|'desc' }`
- `selectedRows` — Set\<number\> of indices into filteredRows
- `modal` — `{ open, message, confirmLabel, confirm: fn }` for confirmation dialogs
- `fileColors` — string[] hex palette cycling per file index; drives row border and chip border colors

**Filter semantics:**
- `ip`: case-sensitive substring match (irrelevant in practice — IPs are digits/dots)
- `hostname`: case-insensitive substring match
- `port`: comma-separated exact ports or inclusive ranges — `80`, `80,443`, `8000-8080`
- `service`: comma-separated case-insensitive substring match — `http, ssh` matches rows containing either
- `script`: exact script ID match; selected from dropdown, not free-typed

**Key frontend patterns:**
- `filteredRows` returns flattened port rows: `{...port, ip, hostnames, source_filename, source_file_id}`
- Table `x-for` key is `row.source_file_id + '-' + row.ip + '-' + row.port` — do not change to index-based (causes scroll jumps)
- `toggleScriptFilter(id)` saves/restores `window.scrollY` via `$nextTick` — required because the nmap panel above the table shifts layout when it appears/disappears
- `xmlstarletCommand` and `nmapCommand` are getters; they update automatically
- `multiFileIPs` (getter) — reactive `Set<string>` of IPs present in ≥2 active files; drives amber row tint
- `fileColor(fileId)` — returns hex color for a file by its index in `files[]`; used for left-border on table rows and chip border

**Multi-file conflict highlighting:**
- Each file gets a unique color from `fileColors` (8-hue palette, cycles if >8 files). The color appears as a 4px `border-left` on the checkbox `<td>` of every table row and as the border of the file chip in the Loaded Files panel.
- When the same IP appears in ≥2 currently active files, every row for that IP gets a subtle amber background tint (`rgba(234,179,8,0.09)`).
- Both styles are applied via inline `:style` bindings — no Tailwind classes involved, so no CSS regeneration is needed when modifying this feature.
- `multiFileIPs` recomputes automatically whenever `activeFiles` or `hosts` changes.

**No automated tests.** Verify changes manually using test files from the project root (`sample-scan.xml` for a small scan, `test-1000-hosts.xml` for a large dataset). Test: upload, filters (ip/hostname/port ranges/service/script), copy buttons, xmlstarlet + nmap command output, file remove confirmation, sort arrows, host file download; multi-file conflict highlighting (upload `sample-scan.xml` + `sample-scan-conflict.xml` — overlapping IPs should get amber tint and distinct border colors per file).
