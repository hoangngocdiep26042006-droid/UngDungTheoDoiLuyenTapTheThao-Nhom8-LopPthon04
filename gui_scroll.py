import tkinter as tk
from tkinter import ttk
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from auth import AuthManager
from ui import App
from gui_smoke import descendants
with TemporaryDirectory() as folder, patch('ui.messagebox.showinfo'):
    root=tk.Tk(); auth=AuthManager(Path(folder));auth.register('demo','demo@example.com','Password1');app=App(root,auth);app.user=auth.login('demo','Password1');app.dashboard();root.geometry('900x620');app.tabs.select(app.metrics_page);app.body_tabs.select(app.weight_page);root.update()
    host=next(w for w in descendants(app.weight_page) if hasattr(w,'_fitora_scroll_canvas')); canvas=host._fitora_scroll_canvas
    assert canvas.yview()[1]<1,canvas.yview()
    for cls in (tk.Entry,ttk.Combobox,tk.Label,tk.Canvas):
        w=next(w for w in descendants(host) if isinstance(w,cls) and w.winfo_ismapped());canvas.yview_moveto(0);root.update();w.event_generate('<MouseWheel>',delta=-120);root.update();assert canvas.yview()[0]>0,cls
        w.event_generate('<MouseWheel>',delta=120);root.update();assert canvas.yview()[0]<0.001,cls
    print('PASS: wheel down/up over entry, combobox, label and canvas')
    root.destroy()
