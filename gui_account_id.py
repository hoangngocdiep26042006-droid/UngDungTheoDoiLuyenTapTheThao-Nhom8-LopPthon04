import tkinter as tk,tempfile
from pathlib import Path
from unittest.mock import patch
from auth import AuthManager
from ui import App
from gui_smoke import descendants,button
from tkinter import ttk
with tempfile.TemporaryDirectory() as d,patch('ui.messagebox.showerror') as errors,patch('ui.messagebox.showinfo'):
    auth=AuthManager(Path(d));auth.register('student','student@example.com','Password1');root=tk.Tk();app=App(root,auth)
    app.user=auth.login('student','Password1');app.dashboard();root.update();assert len(app.tabs.tabs())==6
    app.tabs.select(5);root.update();assert button(app.api_page,'Cập nhật thư viện')
    menu=next(w for w in descendants(root) if isinstance(w,tk.Menubutton))
    popup=menu.nametowidget(menu.cget('menu'))
    labels=[popup.entrycget(i,'label') for i in range(popup.index('end')+1) if popup.type(i)=='command']
    assert labels==['Xuất CSV','Sao lưu dữ liệu','Thoát'], labels
    app.profile_button.invoke();root.update()
    dialog=app._profile_window
    texts=[str(w.cget('text')) for w in descendants(dialog) if isinstance(w,(tk.Label,ttk.Label))]
    assert 'student' in texts and 'student@example.com' in texts and 'Tên đăng nhập' in texts
    assert not any('Mã tài khoản' in t or 'Vai trò' in t for t in texts)
    assert dialog.winfo_width()>=min(620,root.winfo_screenwidth()-40)
    assert dialog.winfo_height()>=min(540,root.winfo_screenheight()-80)
    with patch.object(app,'change') as change:
        button(dialog,'Đổi mật khẩu').invoke();assert change.called and not dialog.winfo_exists()
    app.profile_button.invoke();root.update();dialog=app._profile_window
    with patch.object(app,'logout') as logout:
        button(dialog,'Đăng xuất').invoke();assert logout.called and not dialog.winfo_exists()
    app.profile_button.invoke();root.update();dialog=app._profile_window
    dialog.destroy();root.update();app.profile_button.invoke();root.update();assert app._profile_window.winfo_exists()
    app._profile_window.destroy();assert not errors.called
    root.destroy();print('GUI: simplified menu, profile via name, API button — PASS')
