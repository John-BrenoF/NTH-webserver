import os
import shutil
import subprocess
import webbrowser


def abrir_no_navegador(url: str):
    if os.environ.get("FLATPAK_ID") and shutil.which("gio"):
        subprocess.Popen(
            ["gio", "open", url],
            env={**os.environ, "GIO_USE_PORTALS": "1"},
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        return
    webbrowser.open(url)
