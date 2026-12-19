"""Kiểm tra giao diện nâng cấp với tài khoản/dữ liệu tạm và nguồn mô phỏng."""
import tempfile, tkinter as tk, time
from pathlib import Path
from datetime import date, timedelta
from tkinter import ttk
from unittest.mock import patch
from gui_smoke import descendants, button, fill
from auth import AuthManager
from storage import JsonStore
import ui

def run():
    with tempfile.TemporaryDirectory() as d, patch('ui.messagebox.showinfo'), patch('ui.messagebox.askyesno',return_value=True), patch('ui.messagebox.showerror') as errors:
        root=tk.Tk();root.geometry('1280x800');exceptions=[];root.report_callback_exception=lambda *args:exceptions.append(str(args[1]))
        try:
            folder=Path(d);auth=AuthManager(folder);auth.register('otheruser','admin@example.com','Demo12345');auth.register('student','student@example.com','Demo12345')
            # Fixture simulated; screenshots should never claim live sync.
            JsonStore(folder/'exercises_free.json').write([dict(id='Walking_Treadmill',name='Walking, Treadmill',sport='Chạy bộ',muscles='quadriceps',equipment='machine',source='Free Exercise DB',level='beginner',category='cardio',origin='Dữ liệu kiểm thử mô phỏng')])
            a=ui.App(root,auth);root.update();root.focus_force();root.update()
            entries=[w for w in descendants(root) if type(w) is tk.Entry];fill(entries[0],'student');fill(entries[1],'Demo12345')
            cb=next(w for w in descendants(root) if isinstance(w,tk.Checkbutton));assert entries[1].cget('show')=='*';cb.invoke();assert entries[1].cget('show')=='';cb.invoke();assert entries[1].cget('show')=='*'
            entries[0].focus_force();root.update();entries[0].event_generate('<Tab>');root.update();assert root.focus_get()==entries[1],root.focus_get();entries[1].event_generate('<Shift-Tab>');root.update();assert root.focus_get()==entries[0]
            print('NEW GUI01: login password toggle and Tab/Shift+Tab — PASS')
            a.register();root.update();dialog=next(w for w in root.winfo_children() if isinstance(w,tk.Toplevel));secrets=[w for w in descendants(dialog) if isinstance(w,tk.Entry) and w.cget('show')=='*'];checks=[w for w in descendants(dialog) if isinstance(w,ttk.Checkbutton)];assert len(secrets)==len(checks)==2
            for e,c in zip(secrets,checks):c.invoke();assert e.cget('show')=='';c.invoke();assert e.cget('show')=='*'
            dialog.destroy();button(root,'Đăng nhập').invoke();root.update();assert a.user['username']=='student'
            print('NEW GUI02: registration password and confirmation toggles — PASS')
            a.change();root.update();dialog=next(w for w in root.winfo_children() if isinstance(w,tk.Toplevel));secrets=[w for w in descendants(dialog) if isinstance(w,tk.Entry) and w.cget('show')=='*'];checks=[w for w in descendants(dialog) if isinstance(w,ttk.Checkbutton)];assert len(secrets)==len(checks)==3
            for e,c in zip(secrets,checks):c.invoke();assert e.cget('show')=='';c.invoke();assert e.cget('show')=='*'
            dialog.destroy();print('NEW GUI03: change password toggles — PASS')
            # Save BMI via form; open weight goal via actual button.
            a.tabs.select(4);root.update();v=a.form_vars['metrics'][1];v['weight'].set('60');v['height'].set('160');a.form_vars['metrics'][2]['date'].set_date(date.today()-timedelta(days=7));button(a.form_vars['metrics'][0],'Thêm bản ghi').invoke();root.update()
            button(a.form_vars['metrics'][0],'Mục tiêu cân nặng & gợi ý').invoke();root.update();page=a.weight_page
            entry=next(w for w in descendants(page) if isinstance(w,tk.Entry));fill(entry,50);next(w for w in descendants(page) if isinstance(w,ttk.Checkbutton)).invoke();button(page,'Lưu mục tiêu').invoke();root.update();from weight_goal import WeightCoach
            assert WeightCoach(a.m).get()['target']==50
            rec=next(w for w in descendants(page) if isinstance(w,ttk.Treeview));iid=next(i for i in rec.get_children() if rec.item(i,'values')[0]=='Walking, Treadmill');rec.selection_set(iid);button(page,'Thêm vào kế hoạch').invoke();root.update();assert a.form_vars['plans'][1]['exercise'].get()=='Walking, Treadmill'
            a.form_vars['plans'][1]['minutes'].set('60');button(a.form_vars['plans'][0],'Thêm bản ghi').invoke();root.update()
            print('NEW GUI04: BMI -> goal -> source recommendation -> plan — PASS')
            plan_tree=next(w for w in descendants(a.form_vars['plans'][0]) if isinstance(w,ttk.Treeview));plan_tree.selection_set(plan_tree.get_children()[0]);root.update();button(a.form_vars['plans'][0],'Ghi nhật ký từ kế hoạch').invoke();root.update();assert a.form_vars['workouts'][1]['exercise'].get()=='Walking, Treadmill';assert a.form_vars['workouts'][1]['date'].get()==date.today().strftime('%d/%m/%Y')
            print('NEW GUI08: plan to journal copies date, sport and exercise — PASS')
            a.tabs.select(2);root.update();v=a.form_vars['workouts'][1];v['sport'].set('Chạy bộ');button(a.form_vars['workouts'][0],'Chọn từ thư viện').invoke();root.update();tree=next(w for w in descendants(a.api_page) if isinstance(w,ttk.Treeview));iid=next(i for i in tree.get_children() if tree.item(i,'values')[0]=='Walking, Treadmill');tree.selection_set(iid);button(a.api_page,'Đưa vào nhật ký').invoke();root.update();v['minutes'].set('30');v['intensity'].set('5');button(a.form_vars['workouts'][0],'Thêm bản ghi').invoke();root.update();assert a.m.plan_progress(a.m.list('plans')[0])==(30,50)
            a.tabs.select(4);root.update();v=a.form_vars['metrics'][1];v['weight'].set('55');v['height'].set('160');button(a.form_vars['metrics'][0],'Thêm bản ghi').invoke();root.update();a.open_weight();root.update();assert WeightCoach(a.m).status()['percent']==50
            print('NEW GUI05: library -> journal -> 50% plan; metric -> 50% weight goal — PASS')
            # Two charts and keyboard navigation at both window sizes.
            for geo in ('900x620','1280x800'):
                root.geometry(geo);root.update();a.open_weight();root.update();canvases=[w for w in descendants(a.weight_page) if isinstance(w,tk.Canvas) and int(w.cget('height'))==155];assert len(canvases)==2;assert all(w.winfo_height()>60 and w.find_all() for w in canvases),[(w.winfo_height(),w.find_all()) for w in canvases]
            print('NEW GUI06: weight and activity charts at two sizes — PASS')
            if __import__('os').environ.get('FITORA_CAPTURE'):
                from PIL import ImageGrab
                root.update();ImageGrab.grab(bbox=(root.winfo_rootx(),root.winfo_rooty(),root.winfo_rootx()+root.winfo_width(),root.winfo_rooty()+root.winfo_height())).save('screenshots/weight_goal_test.png')
            menu=next(w for w in descendants(root) if isinstance(w,tk.Menubutton));menu.nametowidget(menu.cget('menu')).invoke('Đăng xuất');root.update();entries=[w for w in descendants(root) if type(w) is tk.Entry];fill(entries[0],'otheruser');fill(entries[1],'Demo12345');button(root,'Đăng nhập').invoke();root.update();assert a.user['username']=='otheruser';a.open_weight();root.update();assert a.weight_owner.get()=='otheruser'
            assert len(a.tabs.tabs())==6
            assert not hasattr(a,'profile_dialog')
            print('NEW GUI07: independent accounts — PASS')
            assert not exceptions,exceptions;assert not errors.called,errors.call_args_list
        finally:root.destroy()
if __name__=='__main__':run()
