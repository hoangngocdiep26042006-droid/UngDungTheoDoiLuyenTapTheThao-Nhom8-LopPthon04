"""Verify responsive dashboard sizing at several window sizes and Tk scales."""
import tkinter as tk
from tkinter import font
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from auth import AuthManager
from ui import App
from rounded import RoundedButton
from gui_smoke import descendants
with TemporaryDirectory() as folder, patch('ui.messagebox.showinfo'), patch('ui.messagebox.showerror') as err:
    root=tk.Tk(); auth=AuthManager(Path(folder));auth.register('demo','demo@example.com','Password1'); app=App(root,auth); app.user=auth.login('demo','Password1');app.dashboard()
    for scale in (1.33,2.0):
        root.tk.call('tk','scaling',scale)
        for w,h in ((1000,700),(1280,850),(1600,1000)):
            root.geometry(f'{w}x{h}');app.draw();root.update()
            buttons=[x for x in descendants(app.stat) if isinstance(x,RoundedButton)]
            for b in buttons+app.tabs._buttons:
                assert b.winfo_height()>=b.minimum_height,(b.text,b.winfo_height(),b.minimum_height)
                assert b.winfo_width()>=font.Font(root=root,font=b.font).measure(b.text)+10,(b.text,b.winfo_width())
            print(f'PASS {w}x{h}, scale={scale}: {len(buttons)+len(app.tabs._buttons)} buttons')
    assert not err.called;root.destroy()
