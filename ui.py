import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import date, timedelta
from threading import Thread
from queue import Queue, Empty

from config import DATA, SPORTS, APP_NAME, APP_SUBTITLE
from manager import FitnessManager
from models import BodyMetric
from storage import JsonStore
from widgets import CircularProgress
from api import fetch

from date_widget import DateEntry
from navigation import PageTabs

SCHEMAS = {
    'plans': [('date', 'Ngày'), ('sport', 'Môn'), ('exercise', 'Bài tập'), ('minutes', 'Phút')],
    'workouts': [('date', 'Ngày'), ('sport', 'Môn'), ('exercise', 'Bài tập'), ('minutes', 'Phút'), ('intensity', 'Cường độ (1–10)')],
    'goals': [('date', 'Từ ngày'), ('end', 'Đến ngày'), ('sport', 'Môn'), ('minutes', 'Mục tiêu phút')],
    'metrics': [('date', 'Ngày'), ('weight', 'Cân nặng kg'), ('height', 'Chiều cao cm')],
}

TAB_LABELS = {
    'overview': 'Tổng quan',
    'plans': 'Kế hoạch',
    'workouts': 'Nhật ký',
    'goals': 'Mục tiêu',
    'metrics': 'Chỉ số cơ thể',
    'api': 'Thư viện bài tập',
    'admin': 'Quản trị',
}

PALETTE = {
    'bg': '#F0F0F0',
    'panel': '#FFFFFF',
    'panel_2': '#E7E7E7',
    'card': '#FFFFFF',
    'card_2': '#F5F7FA',
    'card_soft': '#E3E9F0',
    'primary': '#2563EB',
    'primary_dark': '#1D4ED8',
    'secondary': '#2563EB',
    'accent': '#2563EB',
    'success': '#16835C',
    'danger': '#C93636',
    'warning': '#A16207',
    'text': '#202B3C',
    'text_muted': '#526175',
    'line': '#CCD5E0',
    'line_soft': '#E1E7EF',
    'white': '#FFFFFF',
    'entry_bg': '#FFFFFF',
    'selected': '#2563EB',
    'chart': '#3B82F6',
    'chart_2': '#1685A5',
    'chart_3': '#22C55E',
}


class App:
    def __init__(self, root, auth):
        self.root = root
        self.auth = auth
        self.user = None
        self.m = None
        self.refreshers = []

        root.title(f'{APP_NAME} | {APP_SUBTITLE}' + (' • Dữ liệu kiểm thử' if DATA.name=='sample_data' else ''))
        root.geometry(f'{min(1280, root.winfo_screenwidth()-80)}x{min(800, root.winfo_screenheight()-100)}')
        root.minsize(900, 620)
        root.configure(bg=PALETTE['bg'])
        root.protocol('WM_DELETE_WINDOW', self.close)

        self.style = ttk.Style()
        self.style.theme_use('clam')
        self._setup_theme()
        self.login_page()

    def _setup_theme(self):
        s = self.style
        default_font = ('Segoe UI', 11)
        semibold11 = ('Segoe UI', 11, 'bold')
        semibold12 = ('Segoe UI', 12, 'bold')

        root_font = __import__('tkinter.font', fromlist=['nametofont'])
        for name in ('TkDefaultFont','TkTextFont','TkMenuFont','TkHeadingFont'):
            root_font.nametofont(name).configure(family='Segoe UI', size=11)
        s.configure('.', font=default_font, bordercolor=PALETTE['line'], lightcolor=PALETTE['line'], darkcolor=PALETTE['line'])
        s.configure('TFrame', background=PALETTE['bg'])
        s.configure('Surface.TFrame', background=PALETTE['card'])
        s.configure('Panel.TFrame', background=PALETTE['panel'])

        s.configure('TLabel', background=PALETTE['bg'], foreground=PALETTE['text'])
        s.configure('Surface.TLabel', background=PALETTE['card'], foreground=PALETTE['text'])
        s.configure('Panel.TLabel', background=PALETTE['panel'], foreground=PALETTE['text'])
        s.configure('Muted.TLabel', background=PALETTE['bg'], foreground=PALETTE['text_muted'])
        s.configure('SurfaceMuted.TLabel', background=PALETTE['card'], foreground=PALETTE['text_muted'])
        s.configure('PanelMuted.TLabel', background=PALETTE['panel'], foreground=PALETTE['text_muted'])
        s.configure('CardTitle.TLabel', background=PALETTE['card'], foreground=PALETTE['text_muted'], font=('Segoe UI', 11))
        s.configure('CardValue.TLabel', background=PALETTE['card'], foreground=PALETTE['text'], font=('Segoe UI', 24, 'bold'))
        s.configure('Section.TLabel', background=PALETTE['bg'], foreground=PALETTE['text'], font=('Segoe UI', 14, 'bold'))
        s.configure('Heading.TLabel', background=PALETTE['bg'], foreground=PALETTE['text'], font=('Segoe UI', 22, 'bold'))
        s.configure('SurfaceSection.TLabel', background=PALETTE['card'], foreground=PALETTE['text'], font=('Segoe UI', 14, 'bold'))

        s.configure('TButton', padding=(12, 7), relief='flat', borderwidth=0, focuscolor=PALETTE['accent'])
        s.configure('TEntry', padding=5)
        s.configure('TCombobox', padding=5, arrowsize=16, background=PALETTE['card_soft'])
        s.configure('Accent.TButton', background=PALETTE['primary'], foreground='white')
        s.map('Accent.TButton', background=[('active', PALETTE['primary_dark'])])
        s.configure('Neutral.TButton', background=PALETTE['card_soft'], foreground=PALETTE['text'])
        s.map('Neutral.TButton', background=[('active', '#D3E0F1')])
        s.configure('Danger.TButton', background=PALETTE['danger'], foreground='white')
        s.map('Danger.TButton', background=[('disabled', PALETTE['card_soft']),('active', '#DC2626')],foreground=[('disabled',PALETTE['text_muted'])])
        s.map('Neutral.TButton', background=[('disabled',PALETTE['panel_2']),('active','#D3E0F1')],foreground=[('disabled','#64748B')])

        s.configure('Nav.TButton', background=PALETTE['panel_2'], foreground=PALETTE['text_muted'], font=semibold11, padding=(8,9), borderwidth=0)
        s.map('Nav.TButton', background=[('active',PALETTE['card_soft'])], foreground=[('active',PALETTE['text'])])
        s.configure('NavSelected.TButton', background=PALETTE['primary'], foreground=PALETTE['white'], font=semibold11, padding=(8,9), borderwidth=0)
        s.map('NavSelected.TButton', background=[('active',PALETTE['primary_dark'])])
        s.configure('TNotebook', background=PALETTE['bg'], bordercolor=PALETTE['bg'], lightcolor=PALETTE['bg'], darkcolor=PALETTE['bg'], borderwidth=0, tabmargins=(0, 0, 0, 0))
        s.configure('TNotebook.Tab', padding=(12, 7), background=PALETTE['panel_2'], foreground=PALETTE['text_muted'], font=semibold11, borderwidth=0, lightcolor=PALETTE['panel_2'], darkcolor=PALETTE['panel_2'], bordercolor=PALETTE['panel_2'])
        s.map('TNotebook.Tab', background=[('selected', PALETTE['primary']), ('active', PALETTE['card_soft'])], foreground=[('selected', PALETTE['white'])], expand=[('selected', [0, 0, 0, 0])])

        s.configure('Treeview', background=PALETTE['card'], fieldbackground=PALETTE['card'], foreground=PALETTE['text'], bordercolor=PALETTE['line'], rowheight=36)
        s.configure('Treeview.Heading', background=PALETTE['panel_2'], foreground=PALETTE['text'], font=semibold11, relief='flat', padding=7)
        s.map('Treeview.Heading', background=[('active', PALETTE['card_soft'])])
        self.root.option_add('*TCombobox*Listbox.background', PALETTE['entry_bg'])
        self.root.option_add('*TCombobox*Listbox.foreground', PALETTE['text'])
        self.root.option_add('*TCombobox*Listbox.selectBackground', PALETTE['primary'])
        self.root.option_add('*TCombobox*Listbox.selectForeground', 'white')
        s.map('Treeview', background=[('selected', PALETTE['selected'])], foreground=[('selected', 'white')])

        s.configure('TEntry', fieldbackground=PALETTE['entry_bg'], foreground=PALETTE['text'], insertcolor=PALETTE['text'], bordercolor=PALETTE['line'], lightcolor=PALETTE['line'], darkcolor=PALETTE['line'])
        s.configure('TCombobox', fieldbackground=PALETTE['entry_bg'], foreground=PALETTE['text'], arrowcolor=PALETTE['text'], bordercolor=PALETTE['line'], lightcolor=PALETTE['line'], darkcolor=PALETTE['line'])
        s.map('TCombobox', fieldbackground=[('readonly', PALETTE['entry_bg'])], foreground=[('readonly', PALETTE['text'])])

        for name in ('Vertical.TScrollbar','Horizontal.TScrollbar'):
            s.configure(name, background=PALETTE['card_soft'], troughcolor=PALETTE['entry_bg'], arrowcolor=PALETTE['text'], bordercolor=PALETTE['line'], lightcolor=PALETTE['line'], darkcolor=PALETTE['line'], arrowsize=12)

        s.configure('TLabelframe', background=PALETTE['card'], bordercolor=PALETTE['line'], relief='solid')
        s.configure('TLabelframe.Label', background=PALETTE['card'], foreground=PALETTE['text'], font=semibold12)

    def close(self):
        if messagebox.askyesno('Thoát', f'Bạn muốn thoát {APP_NAME}?'):
            self.root.destroy()

    def guard(self, fn):
        try:
            return fn()
        except (ValueError, OSError, KeyError, TypeError) as e:
            messagebox.showerror('Không thể thực hiện', str(e))

    def clear(self):
        for w in self.root.winfo_children():
            w.destroy()
        self.root.config(menu='')
        self.root.configure(bg=PALETTE['bg'])

    def _surface_card(self, parent, padding=18, card_bg=None):
        card_bg = card_bg or PALETTE['card']
        outer = tk.Frame(parent, bg=PALETTE['line'], highlightthickness=0, bd=0)
        inner = tk.Frame(outer, bg=card_bg, padx=padding, pady=padding)
        inner.pack(fill='both', expand=True, padx=1, pady=1)
        return outer, inner

    def _make_entry(self, parent, textvariable, show='', font=('Segoe UI', 11), width=12):
        entry = tk.Entry(
            parent,
            textvariable=textvariable,
            show=show,
            font=font,
            width=width,
            bg=PALETTE['entry_bg'],
            fg=PALETTE['text'],
            insertbackground=PALETTE['text'],
            relief='flat',
            bd=0,
            highlightthickness=1,
            highlightbackground=PALETTE['line'],
            highlightcolor=PALETTE['secondary'],
            selectbackground=PALETTE['primary'],
            selectforeground=PALETTE['white'],
        )
        return entry

    def _stat_card(self, parent, title, value, note='', icon='◈'):
        card, inner = self._surface_card(parent, padding=10, card_bg=PALETTE['card'])
        top = tk.Frame(inner, bg=PALETTE['card'])
        top.pack(fill='x')
        tk.Label(top, text=icon, bg=PALETTE['card'], fg=PALETTE['accent'], font=('Segoe UI', 14, 'bold')).pack(side='left')
        ttk.Label(top, text=title, style='CardTitle.TLabel').pack(side='left', padx=(8, 0))
        ttk.Label(inner, text=value, style='CardValue.TLabel').pack(anchor='w', pady=(4, 2))
        ttk.Label(inner, text=note, style='CardTitle.TLabel', wraplength=175).pack(anchor='w')
        return card

    def login_page(self):
        self.user = None
        self.m = None
        self.refreshers = []
        self.clear()
        shell = tk.Frame(self.root, bg=PALETTE['bg'])
        shell.pack(fill='both', expand=True)
        shell.columnconfigure(0, weight=1)
        shell.rowconfigure(0, weight=1)

        card = tk.Frame(
            shell,
            bg=PALETTE['card'],
            padx=36,
            pady=22,
            highlightbackground=PALETTE['line'],
            highlightthickness=1,
        )
        card.grid(row=0, column=0, padx=20, pady=12)

        tk.Label(card, text='FITORA', bg=PALETTE['card'], fg=PALETTE['accent'],
                 font=('Segoe UI', 34, 'bold')).pack(pady=(0, 6))
        tk.Label(card, text='Đăng nhập', bg=PALETTE['card'], fg=PALETTE['text'],
                 font=('Segoe UI', 24, 'bold')).pack()
        tk.Label(card, text='Chào mừng bạn đã đến với FITORA', bg=PALETTE['card'],
                 fg=PALETTE['text_muted'], font=('Segoe UI', 12)).pack(pady=(4, 18))

        u, p = tk.StringVar(master=card), tk.StringVar(master=card)
        entries = []
        for label, var, secret in [('Tên tài khoản', u, False), ('Mật khẩu', p, True)]:
            tk.Label(card, text=label, bg=PALETTE['card'], fg=PALETTE['text'],
                     font=('Segoe UI', 13)).pack(anchor='w', pady=(0, 5))
            entry = self._make_entry(card, var, show='*' if secret else '', font=('Segoe UI', 14), width=28)
            entry.pack(fill='x', ipady=8, pady=(0, 10))
            entries.append(entry)
        username_entry, password_entry = entries

        visible = tk.BooleanVar(master=card, value=False)
        tk.Checkbutton(
            card,
            text='Hiện mật khẩu',
            variable=visible,
            command=lambda: password_entry.configure(show='' if visible.get() else '*'),
            bg=PALETTE['card'],
            fg=PALETTE['text'],
            selectcolor=PALETTE['entry_bg'],
            activebackground=PALETTE['card'],
            activeforeground=PALETTE['text'],
            font=('Segoe UI', 12), highlightthickness=0, bd=0,
        ).pack(anchor='w')

        def login():
            self.user = self.auth.login(u.get().strip(), p.get())
            self.dashboard()

        self.style.configure('Login.Accent.TButton', font=('Segoe UI', 14), padding=(12, 10))
        self.style.configure('Login.Neutral.TButton', font=('Segoe UI', 12), padding=(12, 9))
        ttk.Button(card, text='Đăng nhập', command=lambda: self.guard(login),
                   style='Login.Accent.TButton').pack(fill='x', pady=(12, 8))
        ttk.Button(card, text='Tạo tài khoản mới', command=self.register,
                   style='Login.Neutral.TButton').pack(fill='x')

        for entry in entries:
            entry.bind('<Return>', lambda event: self.guard(login))
        self.root.after_idle(lambda: username_entry.focus_set() if username_entry.winfo_exists() else None)

    def account_dialog(self, title, fields, action):
        dialog = tk.Toplevel(self.root)
        dialog.title(title); dialog.transient(self.root); dialog.configure(bg=PALETTE['bg']); dialog.resizable(False,False)
        card, inner = self._surface_card(dialog,padding=22)
        card.pack(fill='both',expand=True,padx=12,pady=12)
        ttk.Label(inner,text=title,style='SurfaceSection.TLabel').pack(anchor='w',pady=(0,14))
        values=[]; entries=[]
        for label,secret in fields:
            v=tk.StringVar(master=dialog); values.append(v)
            ttk.Label(inner,text=label,style='Surface.TLabel').pack(anchor='w',pady=(0,4))
            entry=self._make_entry(inner,v,show='*' if secret else '',font=('Segoe UI',12),width=32)
            entry.pack(fill='x',ipady=6,pady=(0,10)); entries.append(entry)
        error=tk.StringVar(master=dialog)
        tk.Label(inner,textvariable=error,bg=PALETTE['card'],fg='#B42318',wraplength=330,justify='left').pack(anchor='w')
        def submit():
            try:
                action(*[v.get() for v in values])
            except (ValueError,OSError,KeyError,TypeError) as exc:
                error.set(str(exc));return
            dialog.destroy()
            messagebox.showinfo('Thành công','Thông tin tài khoản đã được lưu.',parent=self.root)
            if title=='Tạo tài khoản' and self.user and self.user['role']=='admin':
                self.dashboard()
                self.tabs.select(6)
        buttons=ttk.Frame(inner,style='Surface.TFrame');buttons.pack(fill='x',pady=(10,0))
        ttk.Button(buttons,text='Lưu thay đổi',command=submit,style='Accent.TButton').pack(side='left',fill='x',expand=True)
        ttk.Button(buttons,text='Hủy',command=dialog.destroy,style='Neutral.TButton').pack(side='right',padx=(8,0))
        dialog.update_idletasks()
        x=self.root.winfo_rootx()+max(0,(self.root.winfo_width()-dialog.winfo_reqwidth())//2)
        y=self.root.winfo_rooty()+max(0,(self.root.winfo_height()-dialog.winfo_reqheight())//2)
        dialog.geometry(f'+{x}+{y}');dialog.grab_set();entries[0].focus_set()
        dialog.bind('<Escape>',lambda e:dialog.destroy());dialog.bind('<Return>',lambda e:submit())

    def register(self):
        def action(username,email,password,confirm):
            if password!=confirm:raise ValueError('Hai mật khẩu chưa trùng khớp.')
            self.auth.register(username.strip(),email.strip(),password,role='admin' if not self.auth.store.read() else 'user')
        self.account_dialog('Tạo tài khoản', [('Tên tài khoản',False),('Email',False),('Mật khẩu (ít nhất 8 ký tự)',True),('Xác nhận mật khẩu',True)],action)

    def change(self):
        def action(old,new,confirm):
            if new!=confirm:raise ValueError('Hai mật khẩu chưa trùng khớp.')
            self.auth.change(self.user['username'],old,new)
        self.account_dialog('Đổi mật khẩu',[('Mật khẩu hiện tại',True),('Mật khẩu mới',True),('Xác nhận mật khẩu mới',True)],action)

    def logout(self):
        if messagebox.askyesno('Đăng xuất', 'Bạn muốn kết thúc phiên đăng nhập?',parent=self.root):
            try:self.auth.record_event(self.user['username'],'logout')
            except (ValueError,OSError) as exc:messagebox.showwarning('Nhật ký đăng nhập',str(exc),parent=self.root)
            self.login_page()

    def dashboard(self):
        self.clear()
        self.m = FitnessManager(self.auth.store.path.parent, self.user)
        self.refreshers = []

        top = tk.Frame(self.root, bg=PALETTE['panel'], padx=20, pady=8, highlightbackground=PALETTE['line'], highlightthickness=1)
        top.pack(fill='x')
        left = tk.Frame(top, bg=PALETTE['panel'])
        left.pack(side='left', fill='x', expand=True)
        role_title = 'Quản trị viên' if self.user['role'] == 'admin' else 'Người dùng'
        role_note = 'Quản lý toàn bộ dữ liệu và tài khoản' if self.user['role'] == 'admin' else 'Theo dõi và cập nhật thông tin luyện tập cá nhân'
        tk.Label(left, text=APP_NAME, bg=PALETTE['panel'], fg=PALETTE['primary'], font=('Segoe UI', 22, 'bold')).pack(anchor='w')
        tk.Label(left, text=role_title, bg=PALETTE['panel'], fg=PALETTE['text_muted'], font=('Segoe UI', 11)).pack(anchor='w')

        right = tk.Frame(top, bg=PALETTE['panel'])
        right.pack(side='right', padx=(12,0))
        ttk.Button(right, text='Đăng xuất', command=self.logout, style='Neutral.TButton').pack(side='right', padx=(8,0))
        ttk.Button(right, text='Đổi mật khẩu', command=self.change, style='Neutral.TButton').pack(side='right', padx=(8,0))
        tk.Label(right, text=self.user['username'], bg=PALETTE['panel'], fg=PALETTE['text'], font=('Segoe UI',12,'bold')).pack(side='right',padx=8)

        body = ttk.Frame(self.root)
        body.pack(fill='both', expand=True, padx=12, pady=8)
        self.tabs = PageTabs(body)
        self.tabs.pack(fill='both', expand=True)

        self.stat = ttk.Frame(self.tabs, padding=12)
        self.tabs.add(self.stat, text=TAB_LABELS['overview'])
        for kind, name, key in [
            ('plans', 'Kế hoạch', 'plans'),
            ('workouts', 'Nhật ký', 'workouts'),
            ('goals', 'Mục tiêu', 'goals'),
            ('metrics', 'Chỉ số cơ thể', 'metrics'),
        ]:
            self.build_tab(kind, ('Quản lý ' + name.lower() + ' người dùng') if self.user['role']=='admin' else name, TAB_LABELS[key])
        self.api_tab()
        if self.user['role'] == 'admin':
            self.admin_tab()

        self.install_menu()
        self.draw()
        self.tabs.bind('<<NotebookTabChanged>>', lambda e: self.guard(self.draw) if self.tabs.index('current') == 0 else None)
        due = [r for r in self.m.list('plans', day=date.today().isoformat()) if r['owner']==self.user['username']]
        if due:
            name=self.user['username']
            self.root.after_idle(lambda: messagebox.showinfo('Nhắc lịch', f'Hôm nay bạn có {len(due)} kế hoạch luyện tập.',parent=self.root) if self.user and self.user['username']==name else None)

    def install_menu(self):
        menu = tk.Menu(self.root)
        account = tk.Menu(menu, tearoff=0)
        account.add_command(label='Đổi mật khẩu', command=self.change)
        account.add_command(label='Đăng xuất', command=self.logout)
        account.add_separator()
        account.add_command(label='Thoát', command=self.close)
        menu.add_cascade(label='Tài khoản', menu=account)
        tools = tk.Menu(menu, tearoff=0)
        tools.add_command(label='Xuất nhật ký CSV', command=lambda:self.guard(self.export))
        menu.add_cascade(label='Công cụ', menu=tools)
        self.root.config(menu=menu)

    def admin_tab(self):
        tab=ttk.Frame(self.tabs,padding=10);self.tabs.add(tab,text=TAB_LABELS['admin'])
        card,inner=self._surface_card(tab,padding=12);card.pack(fill='both',expand=True)
        ttk.Label(inner,text='Quản lý tài khoản',style='SurfaceSection.TLabel').pack(anchor='w',pady=(0,8))
        controls=ttk.Frame(inner,style='Surface.TFrame');controls.pack(fill='x',pady=(0,10))
        selection=tk.StringVar(value='Tài khoản')
        mode=ttk.Combobox(controls,textvariable=selection,values=('Tài khoản','Lịch sử truy cập'),state='readonly',width=20);mode.pack(side='left')
        area=ttk.Frame(inner,style='Surface.TFrame');area.pack(fill='both',expand=True)
        def show(event=None):
            for w in area.winfo_children():w.destroy()
            if selection.get()=='Tài khoản':
                tree=self.make_table(area,[('user','Tài khoản'),('email','Email'),('role','Vai trò'),('active','Trạng thái')])
                for i,r in enumerate(self.auth.store.read()):tree.insert('','end',iid=r['username'],values=(r['username'],r['email'],'Quản trị viên' if r['role']=='admin' else 'Người dùng','Hoạt động' if r.get('active',True) else 'Đã khóa'),tags=('alternate',) if i%2 else ())
                def change_status(active):
                    if not tree.selection(): raise ValueError('Chọn tài khoản người dùng.')
                    name=tree.selection()[0]
                    if messagebox.askyesno('Xác nhận', f"{'Mở khóa' if active else 'Khóa'} tài khoản {name}?", parent=self.root):
                        self.auth.set_active(self.user['username'],name,active)
                        self.dashboard()
                        self.tabs.select(6)
                actions=ttk.Frame(area,style='Surface.TFrame');actions.pack(fill='x',pady=6)
                ttk.Button(actions,text='Khóa tài khoản',command=lambda:self.guard(lambda:change_status(False))).pack(side='left',padx=4)
                ttk.Button(actions,text='Mở khóa',command=lambda:self.guard(lambda:change_status(True))).pack(side='left',padx=4)
                ttk.Button(actions,text='Tạo người dùng',command=self.register).pack(side='left',padx=4)
            else:
                tree=self.make_table(area,[('user','Tài khoản'),('time','Thời gian'),('event','Hoạt động')])
                names={'login':'Đăng nhập','logout':'Đăng xuất','password_change':'Đổi mật khẩu'}
                for i,r in enumerate(reversed(self.auth.audit.read())):tree.insert('','end',values=(r.get('user'),str(r.get('time','')).replace('T',' ')[:19],names.get(r.get('event'),'Thao tác tài khoản')),tags=('alternate',) if i%2 else ())
        mode.bind('<<ComboboxSelected>>',lambda e:self.guard(show))
        ttk.Button(controls,text='Làm mới',style='Neutral.TButton',command=lambda:self.guard(show)).pack(side='left',padx=8)
        show()

    def build_tab(self, kind, name, tab_label):
        tab = ttk.Frame(self.tabs, padding=10)
        self.tabs.add(tab, text=tab_label)
        form_card, form_inner = self._surface_card(tab, padding=12)
        form_card.pack(fill='x', pady=(0,10))
        ttk.Label(form_inner, text=name, style='SurfaceSection.TLabel').pack(anchor='w', pady=(0,8))
        form = ttk.Frame(form_inner,style='Surface.TFrame');form.pack(fill='x')
        fields = SCHEMAS[kind]; values={}; widgets={}; labels=[]
        owner = tk.StringVar(master=form_inner)
        if self.user['role']=='admin':
            ownerbar=ttk.Frame(form_inner,style='Surface.TFrame');ownerbar.pack(fill='x',before=form,pady=(0,5))
            ttk.Label(ownerbar,text='Người dùng được quản lý:',style='Surface.TLabel').pack(side='left')
            ownerbox=ttk.Combobox(ownerbar,textvariable=owner,values=self.m.users(),state='readonly',width=20)
            ownerbox.pack(side='left',padx=8)
            if self.m.users(): ownerbox.current(0)
        for key,label in fields:
            labels.append(ttk.Label(form,text=label,style='Surface.TLabel'))
            v=tk.StringVar(master=form,value=date.today().isoformat() if key in ('date','end') else SPORTS[0] if key=='sport' else '')
            values[key]=v
            if key in ('date','end'):
                w=DateEntry(form,textvariable=v,date_pattern='yyyy-mm-dd',width=10,borderwidth=1,
                            background=PALETTE['primary'],foreground='white',headersbackground=PALETTE['panel_2'],
                            headersforeground=PALETTE['text'],normalbackground=PALETTE['card'],normalforeground=PALETTE['text'],
                            weekendbackground=PALETTE['card'],weekendforeground=PALETTE['text'],selectbackground=PALETTE['primary'],
                            selectforeground='white',othermonthbackground=PALETTE['entry_bg'],othermonthforeground=PALETTE['text_muted'])
            elif key=='sport':
                w=ttk.Combobox(form,textvariable=v,values=SPORTS,state='readonly',width=10)
            else:
                w=self._make_entry(form,v,width=17 if key=='exercise' else 7,font=('Segoe UI',11))
            widgets[key]=w
        last_cols=[0]
        def place_fields(event=None):
            width=form.winfo_width()
            # Wrap fields only when the actual available width is too small.
            required=sum(max(labels[i].winfo_reqwidth(),widgets[k].winfo_reqwidth())+12 for i,(k,_) in enumerate(fields))
            n=len(fields) if width<=1 or width>=required else min(3,len(fields))
            if n==last_cols[0]:return
            last_cols[0]=n
            for col in range(len(fields)):form.columnconfigure(col,weight=0)
            for i,(k,label) in enumerate(fields):
                col=i%n; row=(i//n)*2
                labels[i].grid(row=row,column=col,sticky='w',padx=(0,8),pady=(0,4))
                widgets[k].grid(row=row+1,column=col,sticky='ew',padx=(0,8),pady=(0,5),ipady=5 if isinstance(widgets[k],tk.Entry) else 0)
                form.columnconfigure(col,weight=2 if k=='exercise' else 1)
        place_fields();form.bind('<Configure>',place_fields)

        actions=ttk.Frame(form_inner,style='Surface.TFrame');actions.pack(fill='x',pady=(4,0))
        data_card, inner=self._surface_card(tab,padding=12);data_card.pack(fill='both',expand=True)
        bar=ttk.Frame(inner,style='Surface.TFrame');bar.pack(fill='x',pady=(0,8))
        count=tk.StringVar(master=inner,value='Danh sách')
        ttk.Label(bar,textvariable=count,style='SurfaceSection.TLabel').pack(side='left')
        filters=ttk.Frame(inner,style='Surface.TFrame');filters.pack(fill='x',pady=(0,8))
        sv,dv,kv=(tk.StringVar(master=inner,value=v) for v in ('Tất cả','',''))
        if kind!='metrics':
            ttk.Label(filters,text='Môn',style='Surface.TLabel').grid(row=0,column=0,sticky='w',padx=(0,6))
            ttk.Combobox(filters,textvariable=sv,values=('Tất cả',*SPORTS),state='readonly',width=10).grid(row=1,column=0,sticky='ew',padx=(0,6))
        ttk.Label(filters,text='Ngày (YYYY-MM-DD)',style='Surface.TLabel').grid(row=0,column=1,sticky='w',padx=(0,6))
        self._make_entry(filters,dv,width=12).grid(row=1,column=1,sticky='ew',padx=(0,6),ipady=5)
        ttk.Label(filters,text='Từ khóa',style='Surface.TLabel').grid(row=0,column=2,sticky='w',padx=(0,6))
        search=self._make_entry(filters,kv,width=16);search.grid(row=1,column=2,sticky='ew',padx=(0,6),ipady=5)
        filters.columnconfigure(2,weight=1)
        extra='BMI' if kind=='metrics' else 'Hoàn thành (%)' if kind in ('goals','plans') else ''
        headings=([('owner','Người dùng')] if self.user['role']=='admin' else [])+fields+([(extra,extra)] if extra else [])
        cols=[k for k,_ in headings]
        table=self.make_table(inner,headings,height=4)
        applied=['','',''];records={}
        def refresh():
            rows=sorted(self.m.list(kind,*applied),key=lambda r:(r['date'],r['id']),reverse=True)
            records.clear(); records.update({r['id']:r for r in rows})
            table.delete(*table.get_children())
            count.set(f'Danh sách  ·  {len(rows)} bản ghi' if rows else 'Chưa có bản ghi phù hợp')
            for i,r in enumerate(rows):
                data=[r[k] for k in cols if k!=extra]
                if kind=='metrics':data.append(BodyMetric(**r).bmi)
                if kind=='goals':data.append(round(self.m.progress(r)[1],1))
                if kind=='plans':data.append(round(self.m.plan_progress(r)[1],1))
                table.insert('','end',iid=r['id'],values=data,tags=('alternate',) if i%2 else ())
            update_btn.state(['disabled']);delete_btn.state(['disabled'])
        def apply_filter():
            day=dv.get().strip()
            if day:
                from models import valid_date
                valid_date(day)
            applied[:]=['' if sv.get()=='Tất cả' else sv.get(),day,kv.get().strip()]
            refresh()
        def reset_filters():
            sv.set('Tất cả');dv.set('');kv.set('');apply_filter()
        def clear_form():
            for key,v in values.items():
                if key in ('date','end'):widgets[key].set_date(date.today())
                else:v.set(SPORTS[0] if key=='sport' else '')
            table.selection_remove(table.selection());update_btn.state(['disabled']);delete_btn.state(['disabled'])
        def selected():
            if not table.selection():raise ValueError('Hãy chọn bản ghi cần thao tác.')
            return table.selection()[0]
        def select_row(event=None):
            if not table.selection():return
            r=records.get(selected())
            if not r:return
            if self.user['role']=='admin': owner.set(r['owner'])
            for key,v in values.items():
                if key in ('date','end'):widgets[key].set_date(r[key])
                else:v.set(r[key])
            update_btn.state(['!disabled']);delete_btn.state(['!disabled'])
        def save(update=False):
            self.m.save(kind,{k:v.get().strip() for k,v in values.items()},selected() if update else None,owner=owner.get() if self.user['role']=='admin' else None)
            clear_form()
            for refresh_view in self.refreshers:refresh_view()
            self.draw();messagebox.showinfo('Thành công','Đã lưu bản ghi.',parent=self.root)
        def delete():
            key=selected()
            if messagebox.askyesno('Xóa bản ghi','Bạn có chắc muốn xóa bản ghi đã chọn?',parent=self.root):
                self.m.delete(kind,key);clear_form()
                for refresh_view in self.refreshers:refresh_view()
                self.draw()
        ttk.Button(actions,text='Thêm bản ghi',command=lambda:self.guard(save),style='Accent.TButton').pack(side='left',padx=(0,6))
        update_btn=ttk.Button(actions,text='Cập nhật',command=lambda:self.guard(lambda:save(True)),style='Neutral.TButton');update_btn.pack(side='left',padx=(0,6))
        delete_btn=ttk.Button(actions,text='Xóa',command=lambda:self.guard(delete),style='Danger.TButton');delete_btn.pack(side='left',padx=(0,6))
        ttk.Button(actions,text='Bản ghi mới',command=clear_form,style='Neutral.TButton').pack(side='left')
        ttk.Button(filters,text='Lọc',command=lambda:self.guard(apply_filter),style='Accent.TButton').grid(row=1,column=3,padx=(0,6),sticky='ew')
        ttk.Button(filters,text='Đặt lại',command=lambda:self.guard(reset_filters),style='Neutral.TButton').grid(row=1,column=4,sticky='ew')
        search.bind('<Return>',lambda e:self.guard(apply_filter))
        table.bind('<<TreeviewSelect>>',lambda e:self.guard(select_row))
        self.refreshers.append(refresh);refresh()

    def make_table(self,parent,headings,height=6):
        holder=ttk.Frame(parent,style='Surface.TFrame');holder.pack(fill='both',expand=True)
        holder.columnconfigure(0,weight=1);holder.rowconfigure(0,weight=1)
        table=ttk.Treeview(holder,columns=[k for k,_ in headings],show='headings',selectmode='browse',height=height)
        table.grid(row=0,column=0,sticky='nsew')
        y=ttk.Scrollbar(holder,orient='vertical',command=table.yview);y.grid(row=0,column=1,sticky='ns')
        x=ttk.Scrollbar(holder,orient='horizontal',command=table.xview);x.grid(row=1,column=0,sticky='ew')
        def update_scroll(bar,first,last):
            bar.set(first,last)
            if float(first)<=0 and float(last)>=1:bar.grid_remove()
            else:bar.grid()
        table.configure(yscrollcommand=lambda a,b:update_scroll(y,a,b),xscrollcommand=lambda a,b:update_scroll(x,a,b))
        for key,label in headings:
            table.heading(key,text=label)
            wide=key in ('exercise','name','muscles','equipment','email','time')
            table.column(key,width=200 if wide else 112,minwidth=90 if wide else 65,anchor='w' if wide else 'center')
        table.tag_configure('alternate',background=PALETTE['panel_2'])
        return table

    def draw(self):
        for w in self.stat.winfo_children():
            w.destroy()

        total, score = self.m.summary()
        workouts = self.m.list('workouts')
        plans_today = len(self.m.list('plans', day=date.today().isoformat()))
        goals = self.m.list('goals')

        role_desc = 'Theo dõi tổng quan hoạt động, mục tiêu và thông tin luyện tập trong hệ thống.' if self.user['role'] == 'admin' else 'Theo dõi hoạt động cá nhân, mục tiêu và tiến độ luyện tập của bạn.'
        titlebar=ttk.Frame(self.stat);titlebar.pack(fill='x')
        ttk.Label(titlebar, text='Tổng quan hệ thống' if self.user['role']=='admin' else 'Tổng quan luyện tập', style='Heading.TLabel').pack(side='left')
        ttk.Button(titlebar,text='Xuất nhật ký CSV',command=lambda:self.guard(self.export),style='Accent.TButton').pack(side='right')
        ttk.Label(self.stat, text=role_desc, style='Muted.TLabel').pack(anchor='w', pady=(2, 8))

        card_row = tk.Frame(self.stat, bg=PALETTE['bg'])
        card_row.pack(fill='x', pady=(0, 8))
        stats = [
            ('Thời lượng', f'{total:g} phút', 'Tổng thời gian luyện tập', '◎'),
            ('Điểm luyện tập', f'{score:,.0f}', 'Theo cường độ luyện tập', '◆'),
            ('Buổi luyện tập', f'{len(workouts)}', 'Đã ghi nhận', '◉'),
            ('Lịch hôm nay', f'{plans_today}', 'Kế hoạch luyện tập', '◇'),
        ]
        if self.user['role']=='admin':
            stats = [('Người dùng',str(sum(a['role']=='user' for a in self.auth.store.read())),'Tài khoản trong hệ thống','◎'),
                     ('Tổng buổi tập',str(len(workouts)),'Của người dùng','◉'),
                     ('Tổng thời lượng',f'{total:g} phút','Toàn hệ thống','◆'),
                     ('Mục tiêu đạt',str(sum(self.m.progress(g)[1]>=100 for g in goals)),'Đạt từ 100%','◇')]
        for i, (title, value, note, icon) in enumerate(stats):
            card = self._stat_card(card_row, title, value, note, icon=icon)
            card.grid(row=0, column=i, sticky='nsew', padx=(0, 12 if i < len(stats) - 1 else 0))
            card_row.grid_columnconfigure(i, weight=1, uniform='kpi')

        content = tk.Frame(self.stat, bg=PALETTE['bg'])
        content.pack(fill='both', expand=True)
        content.grid_columnconfigure(0, weight=2)
        content.grid_columnconfigure(1, weight=3)
        content.grid_rowconfigure(0, weight=1)

        left_card, left_inner = self._surface_card(content, padding=12, card_bg=PALETTE['card'])
        left_card.grid(row=0, column=0, sticky='nsew', padx=(0, 14))
        ttk.Label(left_inner, text='Tiến độ mục tiêu', style='SurfaceSection.TLabel').pack(anchor='w', pady=(0, 12))


        prog_wrap=tk.Frame(left_inner,bg=PALETTE['card']);prog_wrap.pack(fill='both',expand=True)
        goal_choices=[f"{g['sport']} · {g['owner']} · {g['date']}" if self.user['role']=='admin' else f"{g['sport']} · {g['date']}" for g in goals]
        selection=tk.StringVar(master=prog_wrap,value=goal_choices[0] if goals else '')
        picker=None
        if goals:
            picker=ttk.Combobox(prog_wrap,textvariable=selection,values=goal_choices,state='readonly',width=18)
            picker._variable=selection
            picker.current(0);picker.pack(fill='x',pady=(0,4))
        detail=tk.StringVar(master=prog_wrap,value='Chưa có mục tiêu luyện tập.')
        tk.Label(prog_wrap,textvariable=detail,bg=PALETTE['card'],fg=PALETTE['text_muted'],font=('Segoe UI',11),justify='center',wraplength=300).pack(side='bottom',pady=(0,4))
        ring=CircularProgress(prog_wrap,size=130,bg=PALETTE['card']);ring.pack(fill='both',expand=True)
        def update_goal(event=None):
            g=goals[picker.current()] if picker is not None and picker.current()>=0 else None
            if g:
                completed,percent=self.m.progress(g)
                detail.set(f"{g['sport']}  ·  {completed:g}/{g['minutes']:g} phút\n{g['date']} đến {g['end']}")
            else:percent=0;detail.set('Chưa có mục tiêu luyện tập.')
            ring.show(percent,accent=PALETTE['accent'],track=PALETTE['line_soft'],text_color=PALETTE['text'])
        if picker is not None:picker.bind('<<ComboboxSelected>>',update_goal)
        update_goal()

        right_card, right_inner = self._surface_card(content, padding=12, card_bg=PALETTE['card'])
        right_card.grid(row=0, column=1, sticky='nsew')
        ttk.Label(right_inner, text='Hoạt động luyện tập', style='SurfaceSection.TLabel').pack(anchor='w', pady=(0, 8))
        period = tk.StringVar(value='Theo môn')
        mode = ttk.Combobox(right_inner, textvariable=period, values=('Theo môn','7 ngày gần nhất','Theo người dùng') if self.user['role']=='admin' else ('Theo môn','7 ngày gần nhất'), state='readonly', width=18)
        mode.pack(anchor='w', pady=(0,6))

        canvas = tk.Canvas(right_inner, bg=PALETTE['card'], height=100, highlightthickness=0)
        canvas.pack(fill='both', expand=True)
        rows = self.m.list('workouts')
        by_sport = {sport: sum(r['minutes'] for r in rows if r['sport'] == sport) for sport in SPORTS}
        days = [date.today()-timedelta(days=i) for i in range(6,-1,-1)]
        by_day = {d.strftime('%d/%m'):sum(r['minutes'] for r in rows if r['date']==d.isoformat()) for d in days}
        by_user = {a:sum(r['minutes'] for r in rows if r['owner']==a) for a in sorted({r['owner'] for r in rows})}
        bar_colors = [PALETTE['chart'], PALETTE['chart_2'], '#16835C', '#4186C7', '#7867C2']

        def chart(_event=None):
            canvas.delete('all')
            width = canvas.winfo_width()
            height = canvas.winfo_height()
            if width < 120 or height < 100: return
            left_pad, right_pad, top_pad, bottom_pad = 42, 14, 20, 34
            plot_w = width - left_pad - right_pad
            plot_h = height - top_pad - bottom_pad
            totals = by_sport if period.get()=='Theo môn' else by_user if period.get()=='Theo người dùng' else by_day
            if not any(totals.values()):
                canvas.create_text(width/2,height/2,text='Chưa có hoạt động luyện tập',font=('Segoe UI',12),fill=PALETTE['text_muted'])
                return
            import math
            peak = max(4, math.ceil(max(totals.values())/4)*4)

            for step in range(5):
                y = top_pad + plot_h * step / 4
                canvas.create_line(left_pad, y, width - right_pad, y, fill=PALETTE['line'])
                label_value = round(peak * (1 - step / 4))
                canvas.create_text(left_pad - 12, y, text=str(label_value), anchor='e', fill=PALETTE['text_muted'], font=('Segoe UI', 9))

            bar_area = plot_w / max(1, len(totals))
            bar_width = min(72, bar_area * 0.55)

            for i, (sport, value) in enumerate(totals.items()):
                center_x = left_pad + bar_area * i + bar_area / 2
                x0 = center_x - bar_width / 2
                x1 = center_x + bar_width / 2
                bar_h = (value / peak) * plot_h
                y1 = top_pad + plot_h
                y0 = y1 - bar_h
                color = bar_colors[i % len(bar_colors)]
                canvas.create_rectangle(x0, y0, x1, y1, fill=color, outline='')
                canvas.create_text(center_x, y0 - 14, text=f'{value:g}', fill=PALETTE['text'], font=('Segoe UI', 10))
                canvas.create_text(center_x, y1 + 18, text=sport, fill=PALETTE['text'], font=('Segoe UI', 10))

        canvas.bind('<Configure>', chart)
        mode.bind('<<ComboboxSelected>>', chart)

    def export(self):
        path = filedialog.asksaveasfilename(defaultextension='.csv', filetypes=[('CSV', '*.csv')])
        if path:
            self.m.export(path)
            messagebox.showinfo('Xuất dữ liệu', 'Đã xuất nhật ký ra file CSV.')

    def api_tab(self):
        tab = ttk.Frame(self.tabs, padding=10)
        self.tabs.add(tab, text=TAB_LABELS['api'])

        card, inner = self._surface_card(tab, padding=12, card_bg=PALETTE['card'])
        card.pack(fill='both', expand=True)
        ttk.Label(inner, text='Thư viện bài tập', style='SurfaceSection.TLabel').pack(anchor='w', pady=(0, 8))

        status = tk.StringVar(value='Sẵn sàng cập nhật dữ liệu bài tập.')
        ttk.Label(inner, textvariable=status, style='SurfaceMuted.TLabel').pack(anchor='w', pady=(0, 10))

        query = tk.StringVar()
        ttk.Label(inner, text='Tìm bài tập, nhóm cơ hoặc dụng cụ', style='SurfaceMuted.TLabel').pack(anchor='w', pady=(0,4))
        self._make_entry(inner, query, width=30).pack(anchor='w', fill='x', ipady=5, pady=(0,8))
        tree = self.make_table(inner,[('id','STT'),('name','Tên bài tập'),('muscles','Nhóm cơ'),('equipment','Dụng cụ')])

        def show(rows):
            tree.delete(*tree.get_children())
            match=[r for r in rows if query.get().casefold() in ' '.join(str(r.get(k,'')) for k in ('name','muscles','equipment')).casefold()]
            status.set(f'{len(match)} / {len(rows)} bài tập' if rows else 'Thư viện chưa có dữ liệu. Chọn Cập nhật dữ liệu để tải danh sách.')
            for i,r in enumerate(match,1):
                tree.insert('', 'end', values=(i,r['name'],r.get('muscles','—'),r.get('equipment','—')), tags=('alternate',) if i%2==0 else ())
        query.trace_add('write', lambda *_: self.guard(lambda: show(JsonStore(self.auth.store.path.parent / 'exercises_api.json').read())) if inner.winfo_exists() else None)

        def start_sync():
            q = Queue()
            folder = self.auth.store.path.parent
            sync_btn.config(state='disabled')
            status.set('Đang cập nhật thư viện...')

            def worker():
                try:
                    q.put((True, fetch(folder)))
                except (ValueError, OSError, TypeError, AttributeError) as e:
                    q.put((False, str(e)))

            def poll():
                if not tab.winfo_exists():
                    return
                try:
                    ok, result = q.get_nowait()
                except Empty:
                    self.root.after(150, poll)
                    return
                sync_btn.config(state='normal')
                if ok:
                    show(result)
                else:
                    status.set('Không thể cập nhật. Kiểm tra kết nối và thử lại.')

            Thread(target=worker, daemon=True).start()
            poll()

        btn_wrap = ttk.Frame(inner, style='Surface.TFrame')
        btn_wrap.pack(fill='x', pady=(12, 0))
        sync_btn = ttk.Button(btn_wrap, text='Cập nhật dữ liệu', command=start_sync, style='Accent.TButton')
        if self.user['role']=='admin': sync_btn.pack(side='left')
        else: status.set('Tra cứu dữ liệu do quản trị viên cập nhật.')
        ttk.Button(btn_wrap, text='Làm mới danh sách', command=lambda: self.guard(lambda: show(JsonStore(self.auth.store.path.parent / 'exercises_api.json').read())), style='Neutral.TButton').pack(side='left', padx=(8, 0))

        self.guard(lambda: show(JsonStore(self.auth.store.path.parent / 'exercises_api.json').read()))
