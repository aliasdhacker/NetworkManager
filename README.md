# NetManager

Local network management tool — track subnets, IP assignments, and devices across your network.

Built with Python, Flask, SQLite, and Bootstrap 5.

## Quick Start (Development)

```bash
pip install -r requirements.txt
python app.py
```

Opens at http://127.0.0.1:5000 with the Flask dev server.

## Production Server

```bash
pip install -r requirements.txt
python run_server.py
```

Uses [Waitress](https://docs.pylonsproject.org/projects/waitress/) (production WSGI server) and automatically opens your browser.

## Configuration

All settings can be overridden with environment variables:

| Variable              | Default     | Description                        |
|-----------------------|-------------|------------------------------------|
| `HOST`                | `0.0.0.0`  | Bind address                       |
| `PORT`                | `5000`      | Bind port                          |
| `DATABASE_PATH`       | `data/netmanager.db` | SQLite database location  |
| `SECRET_KEY`          | `dev-key-…` | Flask secret key                  |
| `SCAN_MAX_WORKERS`    | `50`        | Concurrent ping threads            |
| `SCAN_PING_TIMEOUT_MS`| `1000`     | Ping timeout in milliseconds       |
| `SCAN_PING_COUNT`     | `1`         | Pings per host                     |

The database is created automatically on first run.

## Building a Portable Executable (Windows)

### Prerequisites

- Python 3.10+
- All runtime dependencies installed (`pip install -r requirements.txt`)
- PyInstaller (installed automatically by the build script)

### Build

```
build.bat
```

This runs three steps:

1. Installs PyInstaller (if not already present)
2. Builds the executable via `pyinstaller netmanager.spec`
3. Zips the output into `dist\NetManager.zip`

### Output

```
dist\
  NetManager\          <- portable folder (run NetManager.exe from here)
    NetManager.exe
    data\              <- SQLite DB created here on first run
    …
  NetManager.zip       <- ready to distribute
```

### Distributing

Copy either the `dist\NetManager\` folder or `dist\NetManager.zip` to the target machine. No Python installation is required — everything is bundled.

Run `NetManager.exe` to start the server. It will open the browser automatically and print the URL in the console.

## Project Structure

```
app.py               Flask app factory
run_server.py        Production entry point (Waitress launcher)
config.py            Configuration (env vars)
db/
  schema.sql         Database schema
  models.py          CRUD operations
routes/              Flask Blueprints (dashboard, subnets, devices, scanner, integration)
services/            Business logic (scanning, PDF reports, import/export)
templates/           Jinja2 templates (Bootstrap 5 dark theme)
static/              CSS / JS assets
netmanager.spec      PyInstaller build spec
build.bat            Windows build script
```
