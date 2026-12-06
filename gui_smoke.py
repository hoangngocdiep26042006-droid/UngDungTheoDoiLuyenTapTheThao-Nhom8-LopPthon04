"""Integration checks using real Tk widgets with isolated temporary JSON files.
Run in a graphical environment: python gui_smoke.py. This does not test Windows IME.
"""
import tempfile
import tkinter as tk
from tkinter import ttk
from pathlib import Path
from datetime import date,timedelta
from unittest.mock import patch
from auth import AuthManager
from date_widget import DateEntry
from manager import FitnessManager
import ui
from ime import install


def descendants(w):
    for child in w.winfo_children():
        yield child
        yield from descendants(child)


def button(w,text):
    return next(c for c in descendants(w) if isinstance(c,(ttk.Button,tk.Button)) and c.cget('text')==text)


def fill(w,text):
    w.delete(0,'end');w.insert(0,str(text))


def run():
    with tempfile.TemporaryDirectory() as d, patch('ui.messagebox.showinfo'), patch('ui.messagebox.askyesno',return_value=True), patch('ui.messagebox.showerror') as errors:
        previous=ui.DATA;ui.DATA=Path(d)
        root=tk.Tk();exceptions=[];root.report_callback_exception=lambda *args:exceptions.append(str(args[1]));install(root)
        try:
            auth=AuthManager(ui.DATA);auth.register('admin','admin@example.com','Demo12345','admin');auth.register('student','student@example.com','Demo12345')
            a=ui.App(root,auth);root.update()
            def login(name):
                entries=[w for w in descendants(root) if type(w) is tk.Entry]
                fill(entries[0],name);fill(entries[1],'Demo12345');button(root,'Đăng nhập').invoke();root.update()
            login('student');assert len(a.tabs.tabs())==6;assert a.user['role']=='user';print('GUI01: login / user navigation — PASS')
            a.tabs.select(2);root.update();page=a.tabs._pages[2]
            widgets=[w for w in descendants(page) if type(w) is tk.Entry]
            combos=[w for w in descendants(page) if isinstance(w,ttk.Combobox)];combos[0].set('Gym')
            fill(widgets[0],'Tập luyện thể thao');fill(widgets[1],60);fill(widgets[2],7)
            button(page,'Thêm bản ghi').invoke();root.update();assert a.m.summary()[0]==60;print('GUI02: create workout / Unicode JSON — PASS')
            tree=next(w for w in descendants(page) if isinstance(w,ttk.Treeview));key=tree.get_children()[0];tree.selection_set(key);tree.event_generate('<<TreeviewSelect>>');root.update()
            fill(widgets[1],90);button(page,'Cập nhật').invoke();root.update();assert a.m.summary()[0]==90;print('GUI03: update workout / selection — PASS')
            fill(widgets[-1],'thể thao');button(page,'Lọc').invoke();root.update();assert len(tree.get_children())==1
            fill(widgets[-1],'không tồn tại');button(page,'Lọc').invoke();root.update();assert len(tree.get_children())==0;button(page,'Đặt lại').invoke();root.update();assert len(tree.get_children())==1;print('GUI04: Unicode search / reset — PASS')
            a.tabs.select(3);root.update();goal_page=a.tabs._pages[3]
            dates=[w for w in descendants(goal_page) if isinstance(w,DateEntry)]
            dates[0].set_date(date.today());dates[1].set_date(date.today()+timedelta(days=7))
            next(w for w in descendants(goal_page) if isinstance(w,ttk.Combobox)).set('Gym')
            fill(next(w for w in descendants(goal_page) if type(w) is tk.Entry),120);button(goal_page,'Thêm bản ghi').invoke();root.update()
            assert a.m.progress(a.m.list('goals')[0])==(90,75);a.tabs.select(0);root.update();print('GUI05: goal / dashboard refresh — PASS')
            a.tabs.select(2);root.update();tree.selection_set(tree.get_children()[0]);tree.event_generate('<<TreeviewSelect>>');root.update();button(page,'Xóa').invoke();root.update();assert a.m.summary()[0]==0;print('GUI06: delete / confirmation — PASS')
            button(root,'Đăng xuất').invoke();root.update();assert a.user is None;login('admin');assert len(a.tabs.tabs())==7;assert a.user['role']=='admin';assert len(a.m.list('goals'))==1;print('GUI07: logout / admin access — PASS')
            assert root.cget('menu')
            a.tabs.select(2);root.update();page=a.tabs._pages[2]
            combos=[w for w in descendants(page) if isinstance(w,ttk.Combobox)]
            assert any(c.get()=='student' for c in combos);next(c for c in combos if 'Gym' in c.cget('values') and 'Tất cả' not in c.cget('values')).set('Gym')
            entries=[w for w in descendants(page) if type(w) is tk.Entry]
            fill(entries[0],'Squat');fill(entries[1],45);fill(entries[2],5)
            button(page,'Thêm bản ghi').invoke();root.update()
            assert a.m.list('workouts')[0]['owner']=='student';print('GUI09: admin creates for user — PASS')
            a.tabs.select(6);root.update();page=a.tabs._pages[6]
            table=next(w for w in descendants(page) if isinstance(w,ttk.Treeview));table.selection_set('student')
            button(page,'Khóa tài khoản').invoke();root.update()
            assert not a.m.users()
            page=a.tabs._pages[6];table=next(w for w in descendants(page) if isinstance(w,ttk.Treeview));table.selection_set('student')
            button(page,'Mở khóa').invoke();root.update();assert a.m.users()==['student'];print('GUI10: lock/unlock via UI — PASS')
            menu = root.nametowidget(root.cget('menu'))
            labels = [menu.entrycget(i, 'label') for i in range(menu.index('end')+1) if menu.type(i)=='cascade']
            assert labels == ['Tài khoản', 'Công cụ'], labels
            tools = root.nametowidget(menu.entrycget(menu.index('Công cụ'), 'menu'))
            assert [tools.entrycget(i,'label') for i in range(tools.index('end')+1)] == ['Xuất nhật ký CSV']
            chart_mode=next(w for w in descendants(a.stat) if isinstance(w,ttk.Combobox) and 'Theo người dùng' in w.cget('values'))
            chart_mode.set('Theo người dùng');chart_mode.event_generate('<<ComboboxSelected>>');root.update()
            print('GUI11: simplified menu / admin chart — PASS')
            for geometry in ('900x620','1280x800'):
                root.geometry(geometry);root.update()
                for i in range(len(a.tabs.tabs())):
                    a.tabs.select(i);root.update()
            assert not exceptions, exceptions
            assert not errors.called,errors.call_args_list
            print('GUI08: 7 pages, two sizes, no Tk callback errors — PASS')
        finally:
            root.destroy();ui.DATA=previous

if __name__=='__main__':run()
