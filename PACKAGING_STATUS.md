# NetManager Packaging — Status & Resume Guide

## Goal
Make NetManager completely portable as a single-directory Windows executable using PyInstaller.

## Status: READY TO DISTRIBUTE

Build tested successfully on 2026-02-08. All checks pass.

## Build Results

| Check | Status |
|-------|--------|
| `pyinstaller netmanager.spec` completes without errors | PASS |
| `dist/NetManager/NetManager.exe` launches correctly | PASS |
| Templates and static assets load (no 404s) | PASS |
| SQLite DB auto-creates in `dist/NetManager/data/` | PASS |
| All routes return 200 (dashboard, subnets, devices, scanner, integration) | PASS |
| Bootstrap CSS/JS/fonts load from local vendor | PASS |
| Custom CSS and JS load | PASS |
| `mac-vendor-lookup` bundled (aiofiles included) | PASS |
| `fpdf2` works (unittest.mock available) | PASS |
| Build size | ~30 MB |

### Known Harmless Warnings
- `fpdf2` warns "Pillow could not be imported" — we don't embed images in PDFs, so this is fine.
- Antivirus may flag PyInstaller exes as false positives. Code signing would help for distribution.

## What Was Fixed During Build Testing

### Issue 1: `unittest` excluded but `fpdf2` needs it
- `fpdf2.sign` imports `unittest.mock` at top level
- **Fix**: Removed `'unittest'` from the `excludes` list in `netmanager.spec`

### Issue 2: `aiofiles` not bundled
- `mac-vendor-lookup` depends on `aiofiles` (async file I/O for vendor DB cache)
- PyInstaller didn't auto-detect it as a dependency
- **Fix**: Added `'aiofiles'`, `'aiofiles.os'`, `'aiofiles.ospath'` to `hiddenimports` in `netmanager.spec`

### MAC Vendor Cache
- `mac-vendor-lookup` caches its OUI database at `~/.cache/mac-vendors.txt`
- This works fine when frozen — it uses the user's home directory, not `_MEIPASS`
- On first scan with MAC lookup, it downloads the IEEE OUI list (requires internet once)

## What's Done

### 1. Portable Path Resolution (COMPLETE)
- **`config.py`** — `BASE_DIR` uses `sys.executable` parent when frozen, so the `data/` folder (SQLite DB) lives next to the .exe
- **`app.py`** — Added `_get_resource_path()` helper that resolves `templates/` and `static/` from `sys._MEIPASS` when frozen
- **`db/database.py`** — `init_db()` finds `schema.sql` from `sys._MEIPASS` when frozen

### 2. Local Bootstrap Assets (COMPLETE)
- Downloaded to `static/vendor/`:
  - `bootstrap.min.css` (v5.3.3)
  - `bootstrap.bundle.min.js` (v5.3.3)
  - `bootstrap-icons.min.css` (v1.11.3)
  - `fonts/bootstrap-icons.woff2`
  - `fonts/bootstrap-icons.woff`
- **`templates/base.html`** — Updated from CDN URLs to `{{ url_for('static', ...) }}` local vendor paths
- App now works **100% offline**, no internet required

### 3. PyInstaller Spec (COMPLETE)
- **`netmanager.spec`** — Single-directory build config:
  - Entry point: `run_server.py`
  - Bundles: `templates/`, `static/`, `db/schema.sql`
  - Hidden imports: all routes + services + waitress + aiofiles
  - Excludes: pytest, tkinter, numpy, pandas, etc. (keeps build lean)
  - Output: `dist/NetManager/` folder

### 4. Launcher & Build Scripts (COMPLETE)
- **`run_server.py`** — Production launcher using Waitress, auto-opens browser
- **`run.bat`** — Quick launcher from source (runs `python run_server.py`)
- **`build.bat`** — One-click build: installs pyinstaller, cleans previous build, runs pyinstaller, creates data dir

## File Changes Summary

| File | Change |
|------|--------|
| `config.py` | `BASE_DIR` = `sys.executable.parent` when frozen |
| `app.py` | `_get_resource_path()` + Flask `template_folder`/`static_folder` |
| `db/database.py` | `schema.sql` path from `sys._MEIPASS` when frozen |
| `templates/base.html` | CDN → local `static/vendor/` paths |
| `static/vendor/` | NEW — Bootstrap CSS/JS/fonts (offline) |
| `run_server.py` | NEW — Waitress launcher + browser auto-open |
| `netmanager.spec` | NEW — PyInstaller build spec |
| `build.bat` | NEW — One-click build script |
| `run.bat` | NEW — One-click source launcher |

## How to Build
```
cd C:\Users\Andrew Carr\local-network-management
pip install pyinstaller
build.bat
```
Output: `dist\NetManager\` — copy this entire folder anywhere, run `NetManager.exe`.

## How to Distribute
1. Copy the entire `dist\NetManager\` folder
2. The user runs `NetManager.exe` — browser opens automatically to `http://127.0.0.1:5000`
3. SQLite DB is auto-created in `data/` next to the .exe on first run
4. No Python installation required on target machine

## How to Run from Source (unchanged)
```
python run_server.py
```
Or just double-click `run.bat`.
