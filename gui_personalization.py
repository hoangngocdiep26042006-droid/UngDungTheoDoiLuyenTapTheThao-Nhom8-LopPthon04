import tkinter as tk,tempfile
from pathlib import Path
from unittest.mock import patch
from auth import AuthManager
from gui_smoke import descendants,button
from ui import App
with tempfile.TemporaryDirectory() as d,patch('ui.messagebox.showerror') as errors,patch('ui.messagebox.showinfo'):
    root=tk.Tk();root.geometry('1280x800');auth=AuthManager(Path(d));auth.register('otheruser','admin@example.com','Demo12345');auth.register('student','student@example.com','Demo12345');app=App(root,auth);app.user=auth.login('student','Demo12345');app.dashboard();root.update();app.tabs.select(1);root.update()
    page,values,widgets,owner=app.form_vars['plans'];values['sport'].set('Pilates');root.update();button(page,'Chọn nhiều bài').invoke();root.update();dialog=next(w for w in root.winfo_children() if isinstance(w,tk.Toplevel));box=next(w for w in descendants(dialog) if isinstance(w,tk.Listbox));box.selection_set(0,1);button(dialog,'Lưu các bài đã chọn').invoke();root.update();assert len(app.m.list('plans'))==2;assert not errors.called,errors.call_args_list;print('PERSONAL GUI01: Pilates multi-select and batch save — PASS');root.destroy()
