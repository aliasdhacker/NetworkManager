"""
NetManager — Portable launcher.

This is the entry point used by the packaged .exe.
It starts the Waitress production server and opens the browser.
"""
import sys
import webbrowser
import threading

from app import create_app

HOST = '127.0.0.1'
PORT = 5000


def open_browser():
    """Open the user's default browser after a short delay."""
    import time
    time.sleep(1.5)
    webbrowser.open(f'http://{HOST}:{PORT}')


def main():
    app = create_app()

    print('=' * 55)
    print('  NetManager — Local Network Management Tool')
    print(f'  Serving on  http://{HOST}:{PORT}')
    print('  Press Ctrl+C to stop')
    print('=' * 55)

    # Open browser automatically
    threading.Thread(target=open_browser, daemon=True).start()

    try:
        from waitress import serve
        serve(app, host=HOST, port=PORT, threads=4)
    except ImportError:
        print('WARNING: waitress not found, falling back to Flask dev server')
        app.run(host=HOST, port=PORT, debug=False)


if __name__ == '__main__':
    main()
