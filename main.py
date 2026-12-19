"""FITORA launcher: keep Tk and Windows in a consistent DPI context."""
import os
import sys
import subprocess
from pathlib import Path


def configure_dpi(mode):
    # System-aware DPI is enabled before creating any Tk window. Native mode
    # leaves the interpreter default unchanged; never force Tk scaling.
    if sys.platform != 'win32' or mode == 'native':
        return
    import ctypes
    try:
        # System-aware (1), not per-monitor-aware (2).
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except (AttributeError, OSError):
        ctypes.windll.user32.SetProcessDPIAware()


def run():
    mode = 'native' if '--dpi=native' in sys.argv else 'system'
    if sys.platform == 'win32' and '--info' not in sys.argv and '--direct' not in sys.argv and '--standalone' not in sys.argv and not getattr(sys, 'frozen', False):
        path = Path(__file__).resolve()
        env = os.environ.copy()
        for key in ('QT_SCALE_FACTOR', 'QT_SCREEN_SCALE_FACTORS', 'QT_AUTO_SCREEN_SCALE_FACTOR', 'QT_ENABLE_HIGHDPI_SCALING', 'QT_DEVICE_PIXEL_RATIO'):
            env.pop(key, None)
        subprocess.Popen([sys.executable, str(path), '--standalone', *sys.argv[1:]], cwd=str(path.parent), env=env)
        return
    if '--direct' not in sys.argv and '--info' not in sys.argv:
        configure_dpi(mode)
    import tkinter as tk
    from tkinter import messagebox
    from config import DATA, APP_NAME
    from auth import AuthManager
    from ui import App
    root = tk.Tk()
    from ime import install
    install(root)
    # Let Tk determine scaling once; never override it after window creation.
    if '--info' in sys.argv:
        print('Python:', sys.version, '\nTcl/Tk:', root.tk.call('info', 'patchlevel'), '\nScaling:', root.tk.call('tk', 'scaling'), '\nDPI mode:', mode, '\nData:', DATA)
        root.destroy()
        return
    try:
        App(root, AuthManager(DATA))
        root.mainloop()
    except (ValueError, OSError) as exc:
        messagebox.showerror(f'Lỗi khởi động {APP_NAME}', str(exc))
        root.destroy()


if __name__ == '__main__':
    run()
