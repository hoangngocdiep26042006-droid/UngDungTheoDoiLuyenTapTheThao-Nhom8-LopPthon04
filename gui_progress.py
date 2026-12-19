import tempfile, tkinter as tk
from tkinter import ttk
from datetime import date, timedelta
from pathlib import Path
from unittest.mock import patch
from auth import AuthManager
from manager import FitnessManager
from ui import App
from rounded import RoundedProgress, RoundedButton
from gui_smoke import descendants
with tempfile.TemporaryDirectory() as folder, patch('ui.messagebox.showinfo'), patch('ui.messagebox.showerror') as errors:
    root=tk.Tk(); auth=AuthManager(Path(folder));auth.register('demo','demo@example.com','Password1');user=auth.login('demo','Password1');m=FitnessManager(Path(folder),user)
    a=App(root,auth);a.user=user;a.dashboard();root.update()
    def texts():return [w.cget('text') for w in descendants(a.stat) if isinstance(w,ttk.Label)]
    def bars():return [float(w.value) for w in descendants(a.stat) if isinstance(w,RoundedProgress)]
    assert 'Hôm nay không có kế hoạch luyện tập' in texts();assert not bars()
    buttons=[w for w in descendants(a.stat) if isinstance(w,RoundedButton) and w.text!='Tạo lịch tự động'];assert len(buttons)==4;assert [int(w.grid_info()['row']) for w in buttons]==[0,0,1,1];assert buttons[1].text=='Điều chỉnh lịch (0)' 
    fields=dict(date=date.today().isoformat(),sport='Đi bộ',exercise='Đi bộ nhanh',minutes=40)
    m.save('plans',fields);m.save('workouts',dict(fields,minutes=20,intensity=3));m.save('workouts',dict(fields,exercise='Khác',minutes=30,intensity=3))
    m.save('plans',dict(fields,date=(date.today()-timedelta(days=1)).isoformat()))
    a.draw();root.update();assert bars()==[50.0,25.0],bars();assert 'Đã hoàn thành: 20 phút' in texts()
    m.save('workouts',dict(fields,minutes=25,intensity=3));a.draw();root.update();assert bars()==[100.,50.],bars();assert not errors.called;root.destroy()
print('PASS: empty periods, daily and weekly matched progress, unrelated exercise excluded, capped at 100%')
