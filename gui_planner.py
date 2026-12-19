import tkinter as tk,tempfile
from pathlib import Path
from unittest.mock import patch
from datetime import date,timedelta
from tkinter import ttk
from auth import AuthManager
from ui import App
from weight_goal import WeightCoach
from gui_smoke import descendants,button
with tempfile.TemporaryDirectory() as folder,patch('ui.messagebox.showinfo'),patch('ui.messagebox.showerror') as errors:
    auth=AuthManager(Path(folder));auth.register('demo','demo@example.com','Password1');root=tk.Tk();a=App(root,auth);a.user=auth.login('demo','Password1');a.dashboard();root.update();a.m.save('metrics',dict(date=date.today().isoformat(),weight=58,height=157));WeightCoach(a.m).set(55,True);a.draw();root.update();button(a.stat,'Tạo lịch tự động').invoke();root.update();d=next(w for w in root.winfo_children() if isinstance(w,tk.Toplevel));button(d,'Tạo đề xuất').invoke();root.update();table=next(w for w in descendants(d) if isinstance(w,ttk.Treeview));assert len(table.get_children())==13;assert not a.m.list('plans');button(d,'Lưu kế hoạch').invoke();root.update();assert len(a.m.list('plans'))==9;assert not errors.called,errors.call_args_list;root.destroy();print('GUI: preview 7 days and save 9 tasks — PASS')
