import tkinter as tk
from tkinter import ttk
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from auth import AuthManager
from ui import App
from gui_smoke import descendants
for scale in (1.33, 2.0):
    with TemporaryDirectory() as d, patch('ui.messagebox.showinfo'), patch('ui.messagebox.showerror') as err:
        root=tk.Tk();root.tk.call('tk','scaling',scale)
        auth=AuthManager(Path(d));auth.register('demo','demo@example.com','Password1');app=App(root,auth);app.user=auth.login('demo','Password1');app.dashboard();root.update();app.tabs.select(1);root.update()
        for width,height in ((1000,700),(1280,850),(1600,1000)):
            root.geometry(f'{width}x{height}');root.update();root.update_idletasks()
            page=app.form_vars['plans'][0]
            button=next(x for x in descendants(page) if isinstance(x,ttk.Button) and x.cget('text')=='Bản ghi mới')
            for b in button.master.winfo_children():
                assert b.winfo_width()>=b.winfo_reqwidth(),(scale,width,b.cget('text'),b.winfo_width(),b.winfo_reqwidth())
                assert b.winfo_x()+b.winfo_width()<=button.master.winfo_width(),(scale,width,b.cget('text'))
            print(f'PASS scale={scale}, {width}x{height}: {len(button.master.winfo_children())} buttons')
        assert not err.called;root.destroy()
