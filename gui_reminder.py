import tempfile, tkinter as tk
from tkinter import ttk
from datetime import date
from pathlib import Path
from unittest.mock import patch
from auth import AuthManager
from ui import App
from manager import FitnessManager
from gui_smoke import descendants
with tempfile.TemporaryDirectory() as folder, patch('ui.messagebox.showinfo') as info, patch('ui.messagebox.showerror') as errors:
    root=tk.Tk(); auth=AuthManager(Path(folder));auth.register('demo','demo@example.com','Password1');user=auth.login('demo','Password1');m=FitnessManager(Path(folder),user)
    def fields(name):return dict(date=date.today().isoformat(),sport='Đi bộ',exercise=name,minutes=30)
    for name in ('A','B','C'):m.save('plans',fields(name))
    m.save('workouts',dict(fields('A'),intensity=3));m.save('workouts',dict(fields('B'),minutes=15,intensity=3))
    a=App(root,auth);a.user=user;a.dashboard();root.update();assert '2 bài' in info.call_args.args[1]
    a.start_session();root.update();d=next(w for w in root.winfo_children() if isinstance(w,tk.Toplevel));table=next(w for w in descendants(d) if isinstance(w,ttk.Treeview));rows=[table.item(i,'values') for i in table.get_children()];assert rows==[('B','Đi bộ','15'),('C','Đi bộ','30')],rows;d.destroy()
    m.save('workouts',dict(fields('B'),minutes=15,intensity=3));m.save('workouts',dict(fields('C'),intensity=3));a.draw();root.update();info.reset_mock();a.remind_today();assert not info.called;a.start_session();assert 'hoàn thành toàn bộ' in info.call_args.args[1];assert not errors.called;root.destroy()
print('PASS: reminder, pending picker, remaining minutes, and no reminder after all completed')
