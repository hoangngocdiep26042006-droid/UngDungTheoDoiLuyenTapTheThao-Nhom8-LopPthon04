import tkinter as tk,tempfile,csv
from tkinter import ttk
from pathlib import Path
from datetime import date,timedelta
from unittest.mock import patch
from auth import AuthManager
from ui import App
from gui_smoke import descendants,button
with tempfile.TemporaryDirectory() as folder,patch('ui.messagebox.showinfo'),patch('ui.messagebox.showerror') as errors,patch('personal_ui.messagebox.askyesno',return_value=True):
    root=tk.Tk(); auth=AuthManager(Path(folder));auth.register('demo','demo@example.com','Password1');a=App(root,auth);a.user=auth.login('demo','Password1');a.dashboard();root.update()
    def dialog():return [w for w in root.winfo_children() if isinstance(w,tk.Toplevel)][-1]
    fields=dict(date=date.today().isoformat(),sport='Đi bộ',exercise='Đi bộ nhẹ',minutes=20)
    a.m.save('plans',fields);a.m.save('plans',dict(fields,date=(date.today()-timedelta(days=2)).isoformat()));a.draw();root.update()
    a.start_session();root.update();d=dialog();table=next(w for w in descendants(d) if isinstance(w,ttk.Treeview));table.selection_set('0');button(d,'Tiếp tục').invoke();root.update();d=dialog();radio=next(w for w in descendants(d) if isinstance(w,ttk.Radiobutton) and w.cget('text')=='Mệt mỏi');radio.invoke();root.update();assert button(d,'Bắt đầu luyện tập').instate(['disabled']);next(w for w in descendants(d) if isinstance(w,ttk.Radiobutton) and w.cget('text')=='Bình thường').invoke()
    class FakeClock:
        def __init__(self, **kwargs):self.started=None;self.seconds=120
        def start(self):self.started=1
        def pause(self):self.started=None
        def minutes(self):return 2
    with patch('personal_ui.SessionClock',FakeClock):
        button(d,'Bắt đầu luyện tập').invoke();root.update();d=dialog();button(d,'Tạm dừng').invoke();button(d,'Tiếp tục').invoke();button(d,'Kết thúc và lưu').invoke();root.update();assert a.m.list('workouts')[0]['minutes']==2
    print('PASS: select plan, fatigue block, timer controls and confirmed journal save (simulated clock)')
    a.reschedule_dialog();root.update();d=dialog();button(d,'Áp dụng lịch mới').invoke();root.update();assert all(p['date']>=date.today().isoformat() for p in a.m.list('plans'));print('PASS: reschedule missed plan')
    a.weekly_dialog();root.update();d=dialog();button(d,'Xuất báo cáo CSV').invoke();root.update();e=dialog();path=str(Path(folder)/'report.csv')
    with patch('personal_ui.filedialog.asksaveasfilename',return_value=path):button(e,'Xuất CSV').invoke();root.update()
    assert Path(path).exists();assert root.grab_current()==d;d.destroy();a.achievements_dialog();root.update();dialog().destroy();assert list((Path(folder)/'backups').glob('*.zip'));assert not errors.called,errors.call_args_list;root.destroy();print('PASS: weekly report, CSV, achievement window and automatic backup')
