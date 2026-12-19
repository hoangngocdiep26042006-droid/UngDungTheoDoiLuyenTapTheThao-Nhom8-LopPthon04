import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import date, timedelta, datetime
from threading import Thread
from queue import Queue, Empty
from config import DATA, SPORTS, APP_NAME, APP_SUBTITLE
from manager import FitnessManager
from models import BodyMetric
from storage import JsonStore
from widgets import CircularProgress
from rounded import RoundedButton, RoundedProgress, RoundedPanel, capsule
from api import fetch, fetch_free, catalog, search_catalog, suggestions
from weight_goal import WeightCoach
from planner import AutoPlanner, EQUIPMENT
from date_widget import DateEntry, display_date, iso_date, display_timestamp
from navigation import PageTabs
SCHEMAS = {'plans': [('date', 'Ngày'), ('sport', 'Môn'), ('exercise', 'Bài tập'), ('minutes', 'Thời lượng (phút)')], 'workouts': [('date', 'Ngày'), ('sport', 'Môn'), ('exercise', 'Bài tập'), ('minutes', 'Thời lượng (phút)'), ('intensity', 'Cường độ (1–10)')], 'goals': [('date', 'Từ ngày'), ('end', 'Đến ngày'), ('sport', 'Môn'), ('minutes', 'Mục tiêu (phút)')], 'metrics': [('date', 'Ngày'), ('weight', 'Cân nặng (kg)'), ('height', 'Chiều cao (cm)')]}
TAB_LABELS = {'overview': 'Tổng quan', 'plans': 'Kế hoạch', 'workouts': 'Nhật ký', 'goals': 'Mục tiêu', 'metrics': 'Chỉ số cơ thể', 'api': 'Thư viện bài tập'}
PALETTE = {'bg': '#F7FAFA', 'panel': '#FFFFFF', 'panel_2': '#EAF3F5', 'card': '#FFFFFF', 'card_2': '#F7FBFF', 'card_soft': '#EEF5FF', 'primary': '#171C3D', 'primary_dark': '#0F2E52', 'secondary': '#3B82B6', 'accent': '#5895A8', 'success': '#1E8E5A', 'danger': '#C43D3D', 'warning': '#B7791F', 'text': '#101C40', 'text_muted': '#5E738B', 'line': '#D6E3F3', 'line_soft': '#EAF3F5', 'white': '#FFFFFF', 'entry_bg': '#F8FBFF', 'selected': '#101C40', 'chart': '#3B82B6', 'chart_2': '#8FB7E8', 'chart_3': '#DCEAFE'}

from personal_ui import PersonalUI
from automation import PersonalTools, backup

class App(PersonalUI):

    def __init__(self, root, auth):
        self.root = root
        self.auth = auth
        self.user = None
        self.m = None
        self.refreshers = []
        self.sync_busy = False
        self.root.after(60000, self._backup_tick)
        self.form_vars = {}
        self.root.bind_class('TButton', '<Return>', lambda e: (e.widget.invoke(), 'break')[1])
        self.root.bind_class('Checkbutton', '<Return>', lambda e: (e.widget.invoke(), 'break')[1])
        root.title(f'{APP_NAME} | {APP_SUBTITLE}' + (' • Dữ liệu kiểm thử' if DATA.name == 'sample_data' else ''))
        root.geometry(f'{min(1280, root.winfo_screenwidth() - 80)}x{min(800, root.winfo_screenheight() - 100)}')
        root.minsize(900, 620)
        root.configure(bg=PALETTE['bg'])
        root.protocol('WM_DELETE_WINDOW', self.close)
        self.style = ttk.Style()
        self.style.theme_use('clam')
        self._setup_theme()
        self._install_scroll_router()
        self.login_page()

    def _setup_theme(self):
        s = self.style
        default_font = ('Segoe UI', 11)
        semibold11 = ('Segoe UI', 11, 'bold')
        semibold12 = ('Segoe UI', 12, 'bold')
        root_font = __import__('tkinter.font', fromlist=['nametofont'])
        for name in ('TkDefaultFont', 'TkTextFont', 'TkMenuFont', 'TkHeadingFont'):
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
        s.configure('TButton', padding=(15, 9), relief='flat', borderwidth=0, focuscolor=PALETTE['accent'])
        s.configure('TEntry', padding=(11, 10))
        s.configure('TCombobox', padding=(10, 10), arrowsize=18, background=PALETTE['card_soft'])
        s.configure('Accent.TButton', background=PALETTE['primary'], foreground='white')
        s.map('Accent.TButton', background=[('active', PALETTE['primary_dark'])])
        s.configure('Neutral.TButton', background=PALETTE['card_soft'], foreground=PALETTE['text'])
        s.map('Neutral.TButton', background=[('active', '#BCFEFE')])
        s.configure('Danger.TButton', background=PALETTE['danger'], foreground='white')
        s.map('Danger.TButton', background=[('disabled', PALETTE['card_soft']), ('active', '#DC2626')], foreground=[('disabled', PALETTE['text_muted'])])
        s.map('Neutral.TButton', background=[('disabled', PALETTE['panel_2']), ('active', '#BCFEFE')], foreground=[('disabled', '#777875')])
        s.configure('Nav.TButton', background=PALETTE['panel_2'], foreground=PALETTE['text_muted'], font=semibold11, padding=(12, 12), borderwidth=0)
        s.map('Nav.TButton', background=[('active', PALETTE['card_soft'])], foreground=[('active', PALETTE['text'])])
        s.configure('NavSelected.TButton', background='#2B526C', foreground=PALETTE['white'], font=semibold11, padding=(12, 12), borderwidth=0)
        s.map('NavSelected.TButton', background=[('active', PALETTE['primary_dark'])])
        s.configure('TNotebook', background=PALETTE['bg'], bordercolor=PALETTE['bg'], lightcolor=PALETTE['bg'], darkcolor=PALETTE['bg'], borderwidth=0, tabmargins=(0, 0, 0, 0))
        s.configure('TNotebook.Tab', padding=(12, 7), background=PALETTE['panel_2'], foreground=PALETTE['text_muted'], font=semibold11, borderwidth=0, lightcolor=PALETTE['panel_2'], darkcolor=PALETTE['panel_2'], bordercolor=PALETTE['panel_2'])
        s.map('TNotebook.Tab', background=[('selected', PALETTE['primary']), ('active', PALETTE['card_soft'])], foreground=[('selected', PALETTE['white'])], expand=[('selected', [0, 0, 0, 0])])
        s.configure('Treeview', background=PALETTE['card'], fieldbackground=PALETTE['card'], foreground=PALETTE['text'], bordercolor=PALETTE['line'], rowheight=max(40, root_font.nametofont('TkDefaultFont').metrics('linespace') + 20))
        s.configure('Treeview', padding=4)
        s.configure('Treeview.Heading', background=PALETTE['panel_2'], foreground=PALETTE['text'], font=semibold11, relief='flat', padding=10)
        s.map('Treeview.Heading', background=[('active', PALETTE['card_soft'])])
        self.root.option_add('*TCombobox*Listbox.background', PALETTE['entry_bg'])
        self.root.option_add('*TCombobox*Listbox.foreground', PALETTE['text'])
        self.root.option_add('*TCombobox*Listbox.selectBackground', PALETTE['primary'])
        self.root.option_add('*TCombobox*Listbox.selectForeground', 'white')
        s.map('Treeview', background=[('selected', PALETTE['selected'])], foreground=[('selected', 'white')])
        s.configure('TEntry', fieldbackground=PALETTE['entry_bg'], foreground=PALETTE['text'], insertcolor=PALETTE['text'], bordercolor=PALETTE['line'], lightcolor=PALETTE['line'], darkcolor=PALETTE['line'])
        s.configure('TCombobox', fieldbackground=PALETTE['entry_bg'], foreground=PALETTE['text'], arrowcolor=PALETTE['text'], bordercolor=PALETTE['line'], lightcolor=PALETTE['line'], darkcolor=PALETTE['line'])
        s.map('TCombobox', fieldbackground=[('disabled', '#E5F4F5'), ('readonly', PALETTE['entry_bg'])], foreground=[('readonly', PALETTE['text'])])
        s.map('TEntry', bordercolor=[('focus', PALETTE['primary'])])
        s.configure('TCheckbutton', background=PALETTE['card'], foreground=PALETTE['text'])
        for name in ('Vertical.TScrollbar', 'Horizontal.TScrollbar'):
            s.configure(name, background=PALETTE['card_soft'], troughcolor=PALETTE['entry_bg'], arrowcolor=PALETTE['text'], bordercolor=PALETTE['line'], lightcolor=PALETTE['line'], darkcolor=PALETTE['line'], arrowsize=12)
        s.configure('TLabelframe', background=PALETTE['card'], bordercolor=PALETTE['line'], relief='solid')
        s.configure('TLabelframe.Label', background=PALETTE['card'], foreground=PALETTE['text'], font=semibold12)

    def _backup_tick(self):
        if self.user and self.m:
            try: backup(self.m.folder)
            except (ValueError,OSError): pass  # manual backup reports errors explicitly
        self.root.after(60000,self._backup_tick)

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
        return (outer, inner)

    def _summary_tiles(self, parent, items, padding=8):
        row = tk.Frame(parent, bg=parent.cget('bg') if isinstance(parent, tk.Frame) else PALETTE['bg'])
        row.pack(fill='x', pady=(5,5))
        variables=[]
        for i,(label,value) in enumerate(items):
            row.columnconfigure(i,weight=1,uniform='summary')
            tile=tk.Frame(row,bg='#EAF3F5',padx=10,pady=padding)
            tile.grid(row=0,column=i,sticky='nsew',padx=(0,6 if i<len(items)-1 else 0))
            tk.Label(tile,text=label,bg='#EAF3F5',fg=PALETTE['text_muted'],font=('Segoe UI',10)).pack(anchor='w')
            var=tk.StringVar(master=tile,value=value);variables.append(var)
            tk.Label(tile,textvariable=var,bg='#EAF3F5',fg=PALETTE['primary'],font=('Segoe UI',15,'bold')).pack(anchor='w',pady=(2,0))
        return variables

    def scroll_panel(self, parent, min_height=0):
        host = ttk.Frame(parent)
        host.pack(fill='both', expand=True)
        canvas = tk.Canvas(host, bg=PALETTE['bg'], highlightthickness=0, takefocus=True)
        bar = ttk.Scrollbar(host, orient='vertical', command=canvas.yview)
        bar.pack(side='right', fill='y')
        canvas.pack(side='left', fill='both', expand=True)
        canvas.configure(yscrollcommand=bar.set)
        body = ttk.Frame(canvas)
        win = canvas.create_window((0, 0), window=body, anchor='nw')

        def resize(event=None):
            canvas.itemconfigure(win, width=max(1, canvas.winfo_width()), height=max(min_height, body.winfo_reqheight(), canvas.winfo_height()))
            canvas.configure(scrollregion=canvas.bbox('all'))
        body.bind('<Configure>', resize)
        canvas.bind('<Configure>', resize)
        canvas.bind('<Down>', lambda e: canvas.yview_scroll(1, 'units'))
        canvas.bind('<Up>', lambda e: canvas.yview_scroll(-1, 'units'))

        def reveal(event):
            w = event.widget
            if not str(w).startswith(str(body) + '.'):
                return
            try:
                top = w.winfo_rooty() - body.winfo_rooty()
                bottom = top + w.winfo_height()
                visible = canvas.canvasy(0)
                h = canvas.winfo_height()
                total = body.winfo_height()
                if top < visible:
                    canvas.yview_moveto(max(0, top - 8) / max(1, total))
                elif bottom > visible + h:
                    canvas.yview_moveto(max(0, bottom - h + 8) / max(1, total))
            except tk.TclError:
                pass
        host.bind('<FocusIn>', reveal, add='+')

        host._fitora_scroll_canvas = canvas
        return body

    def _install_scroll_router(self):
        # A dedicated bindtag runs before widget-class bindings (including Combobox).
        tag = 'FitoraPageWheel'
        def attach(event):
            w = event.widget
            if not isinstance(w, tk.Misc):
                return
            tags = w.bindtags()
            if tag not in tags:
                w.bindtags((tag, *tags))
        self.root.bind('<Map>', attach, add='+')
        def wheel(event):
            delta = getattr(event, 'delta', 0)
            num = getattr(event, 'num', 0)
            if num == 4:
                step = -1
            elif num == 5:
                step = 1
            elif delta:
                step = (-1 if delta > 0 else 1) * max(1, abs(delta) // 120)
            else:
                return
            def can_scroll(view):
                first, last = view.yview()
                return first > 0.0001 if step < 0 else last < 0.9999
            w = event.widget
            panels = []
            current = w
            while current is not None:
                canvas = getattr(current, '_fitora_scroll_canvas', None)
                if canvas is not None:
                    panels.append(canvas)
                current = getattr(current, 'master', None)
            if not panels:
                return
            # Scroll a table first; at its boundary continue scrolling the page.
            if isinstance(w, (ttk.Treeview, tk.Listbox, tk.Text)) and can_scroll(w):
                w.yview_scroll(step, 'units')
                return 'break'
            for canvas in panels:
                if can_scroll(canvas):
                    canvas.yview_scroll(step, 'units')
                    return 'break'
            return 'break'
        for sequence in ('<MouseWheel>', '<Button-4>', '<Button-5>'):
            self.root.bind_class(tag, sequence, wheel)

    def _make_entry(self, parent, textvariable, show='', font=('Segoe UI', 11), width=12):
        entry = tk.Entry(parent, textvariable=textvariable, show=show, font=font, width=width, bg=PALETTE['entry_bg'], fg=PALETTE['text'], insertbackground=PALETTE['text'], relief='flat', bd=0, highlightthickness=1, highlightbackground=PALETTE['line'], highlightcolor=PALETTE['secondary'], selectbackground=PALETTE['primary'], selectforeground=PALETTE['white'])
        return entry

    def _stat_card(self, parent, title, value, note='', icon='◈'):
        card, inner = self._surface_card(parent, padding=14, card_bg=PALETTE['card'])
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
        shell = tk.Frame(self.root, bg=PALETTE['primary'])
        shell.pack(fill='both', expand=True)
        shell.columnconfigure(0, weight=1)
        shell.rowconfigure(0, weight=1)
        card = tk.Frame(shell, bg=PALETTE['card'], padx=40, pady=24, highlightbackground=PALETTE['line'], highlightthickness=1)
        card.grid(row=0, column=0, padx=20, pady=12)
        tk.Label(card, text='FITORA', bg=PALETTE['card'], fg=PALETTE['primary'], font=('Segoe UI', 34, 'bold')).pack(pady=(0, 4))
        tk.Label(card, text='Chào mừng bạn đã đến với FITORA', bg=PALETTE['card'], fg=PALETTE['text_muted'], font=('Segoe UI', 12)).pack(pady=(0, 16))
        tk.Label(card, text='Đăng nhập', bg=PALETTE['card'], fg=PALETTE['text'], font=('Segoe UI', 23, 'bold')).pack(pady=(0, 18))
        u, p = (tk.StringVar(master=card), tk.StringVar(master=card))
        entries = []
        for label, var, secret in [('Tên tài khoản', u, False), ('Mật khẩu', p, True)]:
            tk.Label(card, text=label, bg=PALETTE['card'], fg=PALETTE['text'], font=('Segoe UI', 12, 'bold')).pack(anchor='w', pady=(0, 6))
            entry = self._make_entry(card, var, show='*' if secret else '', font=('Segoe UI', 14), width=28)
            entry.pack(fill='x', ipady=10, pady=(0, 12))
            entries.append(entry)
        username_entry, password_entry = entries
        visible = tk.BooleanVar(master=card, value=False)
        tk.Checkbutton(card, text='Hiện mật khẩu', variable=visible, command=lambda: password_entry.configure(show='' if visible.get() else '*'), bg=PALETTE['card'], fg=PALETTE['text'], selectcolor=PALETTE['entry_bg'], activebackground=PALETTE['card'], activeforeground=PALETTE['text'], font=('Segoe UI', 11), highlightthickness=0, bd=0).pack(anchor='w', pady=(0, 10))

        def login():
            self.user = self.auth.login(u.get().strip(), p.get())
            self.dashboard()

        self.style.configure('Login.Accent.TButton', font=('Segoe UI', 13, 'bold'), padding=(14, 12))
        self.style.configure('Login.Neutral.TButton', font=('Segoe UI', 12), padding=(14, 10))
        ttk.Button(card, text='Đăng nhập', command=lambda: self.guard(login), style='Login.Accent.TButton').pack(fill='x', pady=(6, 10))
        ttk.Button(card, text='Tạo tài khoản mới', command=self.register, style='Login.Neutral.TButton').pack(fill='x')
        for entry in entries:
            entry.bind('<Return>', lambda event: self.guard(login))
        self.root.after_idle(lambda: username_entry.focus_set() if username_entry.winfo_exists() else None)

    def account_dialog(self, title, fields, action):
        dialog = tk.Toplevel(self.root)
        dialog.title(title)
        dialog.transient(self.root)
        dialog.configure(bg=PALETTE['bg'])
        dialog.resizable(False, False)
        card, inner = self._surface_card(dialog, padding=22)
        card.pack(fill='both', expand=True, padx=12, pady=12)
        ttk.Label(inner, text=title, style='SurfaceSection.TLabel').pack(anchor='w', pady=(0, 14))
        values = []
        entries = []
        for label, secret in fields:
            v = tk.StringVar(master=dialog)
            values.append(v)
            ttk.Label(inner, text=label, style='Surface.TLabel').pack(anchor='w', pady=(0, 4))
            entry = self._make_entry(inner, v, show='*' if secret else '', font=('Segoe UI', 12), width=32)
            entry.pack(fill='x', ipady=6, pady=(0, 4))
            entries.append(entry)
            if secret:
                visible = tk.BooleanVar(master=dialog, value=False)
                ttk.Checkbutton(inner, text='Hiện ' + label.lower(), variable=visible, command=lambda e=entry, v=visible: e.configure(show='' if v.get() else '*'), takefocus=True).pack(anchor='w', pady=(0, 5))
            else:
                ttk.Frame(inner, height=5, style='Surface.TFrame').pack()
        error = tk.StringVar(master=dialog)
        tk.Label(inner, textvariable=error, bg=PALETTE['card'], fg='#B42318', wraplength=330, justify='left').pack(anchor='w')

        def submit():
            try:
                action(*[v.get() for v in values])
            except (ValueError, OSError, KeyError, TypeError) as exc:
                error.set(str(exc))
                return
            dialog.destroy()
            messagebox.showinfo('Thành công', 'Thông tin tài khoản đã được lưu.', parent=self.root)
        buttons = ttk.Frame(inner, style='Surface.TFrame')
        buttons.pack(fill='x', pady=(10, 0))
        ttk.Button(buttons, text='Lưu thay đổi', command=submit, style='Accent.TButton').pack(side='left', fill='x', expand=True)
        ttk.Button(buttons, text='Hủy', command=dialog.destroy, style='Neutral.TButton').pack(side='right', padx=(8, 0))
        dialog.update_idletasks()
        x = self.root.winfo_rootx() + max(0, (self.root.winfo_width() - dialog.winfo_reqwidth()) // 2)
        y = self.root.winfo_rooty() + max(0, (self.root.winfo_height() - dialog.winfo_reqheight()) // 2)
        dialog.geometry(f'+{x}+{y}')
        dialog.grab_set()
        entries[0].focus_set()
        dialog.bind('<Escape>', lambda e: dialog.destroy())
        for e in entries:
            e.bind('<Return>', lambda event: submit())

    def register(self):

        def action(full_name, username, email, password, confirm):
            if password != confirm:
                raise ValueError('Hai mật khẩu chưa trùng khớp.')
            self.auth.register(username.strip(), email.strip(), password, full_name.strip())
        self.account_dialog('Tạo tài khoản', [('Họ và tên', False), ('Tên tài khoản', False), ('Email', False), ('Mật khẩu (ít nhất 8 ký tự)', True), ('Xác nhận mật khẩu', True)], action)

    def change(self):

        def action(old, new, confirm):
            if new != confirm:
                raise ValueError('Hai mật khẩu chưa trùng khớp.')
            self.auth.change(self.user['username'], old, new)
        self.account_dialog('Đổi mật khẩu', [('Mật khẩu hiện tại', True), ('Mật khẩu mới', True), ('Xác nhận mật khẩu mới', True)], action)

    def logout(self):
        if messagebox.askyesno('Đăng xuất', 'Bạn muốn kết thúc phiên đăng nhập?', parent=self.root):
            self.login_page()

    def dashboard(self):
        self.clear()
        self.m = FitnessManager(self.auth.store.path.parent, self.user)
        self.guard(lambda: backup(self.m.folder))
        self.refreshers = []
        self.form_vars = {}
        self.form_clear = {}
        header = RoundedPanel(self.root,fill=PALETTE['primary'],bg=PALETTE['bg'],radius=14,padding=12)
        header.pack(fill='x', padx=16, pady=(12,0))
        top=header.inner
        menu = tk.Menubutton(top, text='☰  FITORA', bg=PALETTE['primary'], fg='white', activebackground='#2B526C', activeforeground='white', font=('Segoe UI',22,'bold'), relief='flat')
        menu.pack(side='left')
        popup = tk.Menu(menu, tearoff=0)
        popup.add_command(label='Xuất CSV', command=lambda: self.guard(self.export))
        popup.add_command(label='Sao lưu dữ liệu', command=lambda: self.guard(self.backup_now))
        popup.add_separator()
        popup.add_command(label='Thoát', command=self.close)
        menu.configure(menu=popup)
        self.profile_button = tk.Button(top, text=self.user.get('full_name', self.user['username']), command=self.profile_dialog, bg=PALETTE['primary'], fg='white', activebackground='#2B526C', activeforeground='white', font=('Segoe UI',13), relief='flat', bd=0, padx=8, pady=6, cursor='hand2', takefocus=True)
        self.profile_button.pack(side='right', padx=6)
        self.profile_button.bind('<Return>', lambda e: (self.profile_button.invoke(), 'break')[1])
        body = ttk.Frame(self.root)
        body.pack(fill='both', expand=True, padx=12, pady=12)
        self.tabs = PageTabs(body)
        self.tabs.pack(fill='both', expand=True)
        self.stat = ttk.Frame(self.tabs, padding=4)
        self.tabs.add(self.stat, text=TAB_LABELS['overview'])
        for kind, name, key in [('plans', 'Kế hoạch', 'plans'), ('workouts', 'Nhật ký', 'workouts'), ('goals', 'Mục tiêu', 'goals'), ('metrics', 'Chỉ số cơ thể', 'metrics')]:
            self.build_tab(kind, name, TAB_LABELS[key])
        self.api_tab()
        self.weight_tab()
        self.draw()

        def tab_changed(e):
            current = self.tabs.select()
            if current == str(self.stat):
                self.guard(self.draw)
            elif current == str(self.api_page):
                self.guard(self.library_refresh)
            elif current == str(self.metrics_page):
                self.guard(self.weight_refresh)
        self.tabs.bind('<<NotebookTabChanged>>', tab_changed)
        name = self.user['username']
        self.root.after_idle(lambda: self.remind_today() if self.user and self.user['username'] == name else None)

    def profile_dialog(self):
        if not self.user:
            return
        existing = getattr(self, '_profile_window', None)
        if existing is not None and existing.winfo_exists():
            existing.lift()
            existing.focus_set()
            return
        d = tk.Toplevel(self.root)
        self._profile_window = d
        d.title('Hồ sơ cá nhân')
        d.transient(self.root)
        d.configure(bg=PALETTE['bg'])
        card, f = self._surface_card(d, padding=30)
        card.pack(fill='both', expand=True, padx=16, pady=16)
        avatar = tk.Canvas(f, width=124, height=124, bg=PALETTE['card'], highlightthickness=0)
        avatar.pack(pady=(0, 12))
        avatar.create_oval(2, 2, 122, 122, fill='#EAF3F5', outline='')
        avatar.create_oval(43, 24, 81, 62, fill=PALETTE['primary'], outline='')
        avatar.create_oval(27, 67, 97, 113, fill=PALETTE['primary'], outline='')
        ttk.Label(f, text=self.user.get('full_name', self.user['username']), style='CardValue.TLabel', wraplength=480, justify='center').pack(pady=(0, 18))
        for label, value in [('Tên đăng nhập', self.user['username']), ('Email', self.user['email'])]:
            ttk.Label(f, text=label, style='SurfaceMuted.TLabel').pack(anchor='w')
            ttk.Label(f, text=value, style='Surface.TLabel', wraplength=480).pack(anchor='w', pady=(4, 14))
        ttk.Separator(f, orient='horizontal').pack(fill='x', pady=(4, 12))
        ttk.Button(f, text='Đổi mật khẩu', command=lambda: (d.destroy(), self.change()), style='Accent.TButton').pack(fill='x', pady=5, ipady=5)
        ttk.Button(f, text='Đăng xuất', command=lambda: (d.destroy(), self.logout()), style='Danger.TButton').pack(fill='x', pady=5, ipady=5)
        close = ttk.Button(f, text='Đóng', command=d.destroy, style='Neutral.TButton')
        close.pack(fill='x', pady=5, ipady=5)
        d.update_idletasks()
        w, h = max(620, d.winfo_reqwidth()), max(540, d.winfo_reqheight())
        w, h = min(w, d.winfo_screenwidth()-40), min(h, d.winfo_screenheight()-80)
        d.minsize(w, h)
        x = max(0, self.root.winfo_rootx() + (self.root.winfo_width()-w)//2)
        y = max(0, self.root.winfo_rooty() + (self.root.winfo_height()-h)//2)
        d.geometry(f'{w}x{h}+{x}+{y}')
        d.bind('<Escape>', lambda e: d.destroy())
        d.grab_set()
        close.focus_set()

    def remind_today(self):
        due = self.m.pending_today()
        if due:
            messagebox.showinfo('Nhắc lịch', f'Hôm nay bạn còn {len(due)} bài tập chưa hoàn thành.', parent=self.root)

    def build_tab(self, kind, name, tab_label):
        tab = ttk.Frame(self.tabs, padding=4)
        if kind == 'metrics':
            self.metrics_page = tab
            self.tabs.add(tab, text=tab_label)
            self.body_tabs = ttk.Notebook(tab)
            self.body_tabs.pack(fill='both', expand=True)
            tab = ttk.Frame(self.body_tabs, padding=6)
            self.body_tabs.add(tab, text='Ghi nhận chỉ số')
        else:
            self.tabs.add(tab, text=tab_label)
        page = tab
        if kind in ('goals', 'workouts', 'metrics'):
            tab = self.scroll_panel(tab, min_height=570)
        titles = {'plans': ('Lịch luyện tập', 'Lên lịch các buổi tập sắp tới để chủ động duy trì thói quen.'), 'workouts': ('Nhật ký hoạt động', 'Ghi lại kết quả sau mỗi buổi tập để theo dõi quá trình thực hiện.'), 'goals': ('Mục tiêu luyện tập', 'Đặt mục tiêu theo thời gian và xem mức độ hoàn thành thực tế.'), 'metrics': ('Chỉ số cơ thể', 'Theo dõi cân nặng, chiều cao, BMI và liên kết với mục tiêu cá nhân.')}
        title, subtitle = titles[kind]
        ttk.Label(tab, text=title, style='Heading.TLabel').pack(anchor='w', pady=(0, 2))
        ttk.Frame(tab, height=4).pack(fill='x')
        stats = ttk.Frame(tab)
        stats.pack(fill='x', pady=(0, 14))
        stat_specs = {'plans': (('Lịch sắp tới', 'Bài tập', '#BCFEFE'), ('Thời lượng dự kiến', 'Phút', '#EAF5F7'), ('Đã hoàn thành', 'Kế hoạch', '#F8DAD0')), 'workouts': (('Buổi tập', 'Buổi', '#BCFEFE'), ('Tổng thời lượng', 'Phút', '#EAF5F7'), ('Cường độ TB', '/10', '#F8DAD0')), 'goals': (('Tổng mục tiêu', 'Mục tiêu', '#BCFEFE'), ('Đã hoàn thành', 'Mục tiêu', '#EAF5F7'), ('Tiến độ TB', '%', '#F8DAD0')), 'metrics': (('Lần ghi nhận', 'Lần đo', '#BCFEFE'), ('Cân nặng gần nhất', 'kg', '#EAF5F7'), ('BMI gần nhất', 'kg/m²', '#F8DAD0'))}[kind]
        stat_vars = [tk.StringVar(value='0') for _ in range(3)]
        for i, (label, unit, bg) in enumerate(stat_specs):
            stats.columnconfigure(i, weight=1, uniform=f'{kind}_stats')
            card = tk.Frame(stats, bg=bg, padx=12, pady=8)
            card.grid(row=0, column=i, sticky='nsew', padx=(0, 8 if i < 2 else 0))
            tk.Label(card, text=label, bg=bg, fg='#001C44', font=('Segoe UI', 10, 'bold'), anchor='w').pack(fill='x')
            tk.Label(card, textvariable=stat_vars[i], bg=bg, fg='#001C44', font=('Segoe UI', 20, 'bold'), anchor='w').pack(fill='x')
            tk.Label(card, text=unit, bg=bg, fg='#0C5776', font=('Segoe UI', 10), anchor='w').pack(fill='x')
        if kind == 'plans':
            layout = ttk.Frame(tab)
            layout.pack(fill='both', expand=True)
            layout.columnconfigure(0, weight=1)
            layout.columnconfigure(1, weight=2)
            layout.rowconfigure(0, weight=1)
            form_holder = ttk.Frame(layout)
            form_holder.grid(row=0, column=0, sticky='nsew', padx=(0, 12))
            form_parent = self.scroll_panel(form_holder)
            data_parent = ttk.Frame(layout)
            data_parent.grid(row=0, column=1, sticky='nsew')
        else:
            form_parent = data_parent = tab
        form_card, form_inner = self._surface_card(form_parent, padding=16)
        form_card.pack(fill='x', pady=(0, 14))
        ttk.Label(form_inner, text={'plans': 'Lập lịch mới', 'workouts': 'Ghi nhận buổi tập', 'goals': 'Tạo mục tiêu', 'metrics': 'Thêm lần đo'}[kind], style='SurfaceSection.TLabel').pack(anchor='w', pady=(0, 8))
        form = ttk.Frame(form_inner, style='Surface.TFrame')
        form.pack(fill='x')
        fields = SCHEMAS[kind]
        values = {}
        widgets = {}
        labels = []
        owner = tk.StringVar(master=form_inner)
        for key, label in fields:
            labels.append(ttk.Label(form, text=label, style='Surface.TLabel'))
            v = tk.StringVar(master=form, value=display_date(date.today()) if key in ('date', 'end') else SPORTS[0] if key == 'sport' else '')
            values[key] = v
            if key in ('date', 'end'):
                w = DateEntry(form, textvariable=v, date_pattern='dd/mm/yyyy', width=12, borderwidth=1, background=PALETTE['primary'], foreground='white', headersbackground=PALETTE['panel_2'], headersforeground=PALETTE['text'], normalbackground=PALETTE['card'], normalforeground=PALETTE['text'], weekendbackground=PALETTE['card'], weekendforeground=PALETTE['text'], selectbackground=PALETTE['primary'], selectforeground='white', othermonthbackground=PALETTE['entry_bg'], othermonthforeground=PALETTE['text_muted'])
            elif key == 'sport':
                w = ttk.Combobox(form, textvariable=v, values=SPORTS, state='readonly', width=12)
            elif key == 'exercise':
                w = ttk.Combobox(form, textvariable=v, width=22, state='normal', takefocus=True)
            else:
                w = self._make_entry(form, v, width=10, font=('Segoe UI', 12))
            widgets[key] = w
        last_cols = [0]

        def place_fields(event=None):
            width = form.winfo_width()
            required = sum((max(labels[i].winfo_reqwidth(), widgets[k].winfo_reqwidth()) + 12 for i, (k, _) in enumerate(fields)))
            n = 1 if kind == 'plans' else len(fields) if width <= 1 or width >= required else min(3, len(fields))
            if n == last_cols[0]:
                return
            last_cols[0] = n
            for col in range(len(fields)):
                form.columnconfigure(col, weight=0)
            for i, (k, label) in enumerate(fields):
                col = i % n
                row = i // n * 2
                labels[i].grid(row=row, column=col, sticky='w', padx=(0, 12), pady=(4, 5))
                widgets[k].grid(row=row + 1, column=col, sticky='ew', padx=(0, 12), pady=(0, 8), ipady=8 if isinstance(widgets[k], tk.Entry) else 0)
                form.columnconfigure(col, weight=2 if k == 'exercise' else 1)
        place_fields()
        form.bind('<Configure>', place_fields)
        # Keep plan actions across the full page, not inside the narrow form.
        if kind == 'plans':
            actions = ttk.Frame(layout, style='Surface.TFrame', padding=(8, 8))
            actions.grid(row=1, column=0, columnspan=2, sticky='ew', pady=(8, 0))
        else:
            actions = ttk.Frame(form_inner, style='Surface.TFrame')
            actions.pack(fill='x', pady=(9, 0))
        data_card, inner = self._surface_card(data_parent, padding=16)
        data_card.pack(fill='both', expand=True)
        if kind == 'workouts':
            form_card.pack_forget()
            form_card.pack(side='bottom', fill='x', pady=(12, 0))
        bar = ttk.Frame(inner, style='Surface.TFrame')
        bar.pack(fill='x', pady=(0, 8))
        count = tk.StringVar(master=inner, value='Danh sách')
        ttk.Label(bar, textvariable=count, style='SurfaceSection.TLabel').pack(side='left')
        filters = ttk.Frame(inner, style='Surface.TFrame')
        filters.pack(fill='x', pady=(0, 8))
        sv, dv, kv = (tk.StringVar(master=inner, value=v) for v in ('Tất cả', '', ''))
        if kind != 'metrics':
            ttk.Label(filters, text='Môn', style='Surface.TLabel').grid(row=0, column=0, sticky='w', padx=(0, 6))
            ttk.Combobox(filters, textvariable=sv, values=('Tất cả', *SPORTS), state='readonly', width=10).grid(row=1, column=0, sticky='ew', padx=(0, 6))
        ttk.Label(filters, text='Ngày (DD/MM/YYYY)', style='Surface.TLabel').grid(row=0, column=1, sticky='w', padx=(0, 6))
        self._make_entry(filters, dv, width=12).grid(row=1, column=1, sticky='ew', padx=(0, 6), ipady=5)
        ttk.Label(filters, text='Từ khóa', style='Surface.TLabel').grid(row=0, column=2, sticky='w', padx=(0, 6))
        search = self._make_entry(filters, kv, width=16)
        search.grid(row=1, column=2, sticky='ew', padx=(0, 6), ipady=5)
        filters.columnconfigure(2, weight=1)
        extra = 'BMI' if kind == 'metrics' else 'Hoàn thành (%)' if kind in ('goals', 'plans') else ''
        headings = [] + fields + ([(extra, 'BMI (kg/m²)' if kind == 'metrics' else extra)] if extra else [])
        cols = [k for k, _ in headings]
        table = self.make_table(inner, headings, height=4)
        self.form_vars[kind] = (page, values, widgets, owner)
        if kind == 'goals':
            goal_panel = ttk.Frame(inner, style='Surface.TFrame')
            goal_panel.pack(side='right', fill='y', before=table.master, padx=(12, 0))
            table.master.pack_configure(side='left', fill='both', expand=True)
            goal_ring = CircularProgress(goal_panel, size=130, bg=PALETTE['card'])
            goal_ring.pack(pady=5)
            goal_detail = tk.StringVar(value='Chọn một mục tiêu để xem tiến độ.')
            ttk.Label(goal_panel, textvariable=goal_detail, style='Surface.TLabel', wraplength=210).pack(padx=5, pady=8)
            goal_ring.show(0, accent=PALETTE['accent'], track=PALETTE['line_soft'], text_color=PALETTE['text'])
        if 'exercise' in widgets:

            def choices(*_):
                widgets['exercise'].configure(values=tuple(dict.fromkeys((r['name'] for r in search_catalog(self.m.folder, sport=values['sport'].get())))))
            values['sport'].trace_add('write', lambda *_: self.guard(choices))
            widgets['exercise'].configure(postcommand=lambda: self.guard(choices))
            self.guard(choices)
        applied = ['', '', '']
        records = {}

        def refresh():
            rows = sorted(self.m.list(kind, *applied), key=lambda r: (r['date'], r['id']), reverse=True)
            records.clear()
            records.update({r['id']: r for r in rows})
            table.delete(*table.get_children())
            if kind == 'plans':
                today = date.today().isoformat()
                upcoming = [r for r in rows if r['date'] >= today]
                for var, value in zip(stat_vars, (len(upcoming), sum((r['minutes'] for r in upcoming)), sum((self.m.plan_progress(r)[1] >= 100 for r in rows)))):
                    var.set(f'{value:g}')
            elif kind == 'workouts':
                total_minutes = sum((r['minutes'] for r in rows))
                avg_intensity = sum((r['intensity'] for r in rows)) / len(rows) if rows else 0
                for var, value in zip(stat_vars, (len(rows), total_minutes, avg_intensity)):
                    var.set(f'{value:.1f}' if isinstance(value, float) and value != int(value) else f'{value:g}')
            elif kind == 'goals':
                done = sum((self.m.progress(r)[1] >= 100 for r in rows))
                avg_progress = sum((self.m.progress(r)[1] for r in rows)) / len(rows) if rows else 0
                for var, value in zip(stat_vars, (len(rows), done, avg_progress)):
                    var.set(f'{value:.1f}' if isinstance(value, float) and value != int(value) else f'{value:g}')
                goal_ring.show(0, accent=PALETTE['accent'], track=PALETTE['line_soft'], text_color=PALETTE['text'])
                goal_detail.set('Chọn mục tiêu trong danh sách để phân tích tiến độ.')
            else:
                measurements = self.m.list(kind, *applied)
                latest = max(enumerate(measurements), key=lambda pair: (pair[1]['date'], pair[0]))[1] if measurements else None
                figures = (len(rows), f"{latest['weight']:g}" if latest else '—', f'{BodyMetric(**latest).bmi:.2f}' if latest else '—')
                for var, value in zip(stat_vars, figures):
                    var.set(str(value))
            count.set({'plans': 'Lịch luyện tập', 'workouts': 'Lịch sử luyện tập', 'goals': 'Các mục tiêu', 'metrics': 'Lịch sử chỉ số'}[kind] + f' ({len(rows)})')
            for i, r in enumerate(rows):
                data = [display_date(r[k]) if k in ('date', 'end') else r[k] for k in cols if k != extra]
                if kind == 'metrics':
                    data.append(BodyMetric(**r).bmi)
                if kind == 'goals':
                    data.append(round(self.m.progress(r)[1], 1))
                if kind == 'plans':
                    data.append(round(self.m.plan_progress(r)[1], 1))
                table.insert('', 'end', iid=r['id'], values=data, tags=('alternate',) if i % 2 else ())
            update_btn.state(['disabled'])
            delete_btn.state(['disabled'])

        def apply_filter():
            day = dv.get().strip()
            if day:
                from models import valid_date
                day = iso_date(day)
                valid_date(day)
            applied[:] = ['' if sv.get() == 'Tất cả' else sv.get(), day, kv.get().strip()]
            refresh()

        def reset_filters():
            sv.set('Tất cả')
            dv.set('')
            kv.set('')
            apply_filter()

        def clear_form():
            for key, v in values.items():
                if key in ('date', 'end'):
                    widgets[key].set_date(date.today())
                else:
                    v.set(SPORTS[0] if key == 'sport' else '')
            table.selection_remove(table.selection())
            update_btn.state(['disabled'])
            delete_btn.state(['disabled'])

        def selected():
            if not table.selection():
                raise ValueError('Hãy chọn bản ghi cần thao tác.')
            return table.selection()[0]

        def select_row(event=None):
            if not table.selection():
                return
            r = records.get(selected())
            if not r:
                return
            for key, v in values.items():
                if key in ('date', 'end'):
                    widgets[key].set_date(r[key])
                else:
                    v.set(r[key])
            if kind == 'goals':
                actual, pct = self.m.progress(r)
                goal_ring.show(pct, accent=PALETTE['accent'], track=PALETTE['line_soft'], text_color=PALETTE['text'])
                goal_detail.set(f"{r['sport']}: {actual:g}/{r['minutes']:g} phút ({pct:.1f}%)\nCòn {max(0, r['minutes'] - actual):g} phút. " + ('Đã hoàn thành.' if pct >= 100 else 'Chưa hoàn thành.'))
            update_btn.state(['!disabled'])
            delete_btn.state(['!disabled'])

        def save(update=False):
            self.m.save(kind, {k: iso_date(v.get()) if k in ('date', 'end') else v.get().strip() for k, v in values.items()}, selected() if update else None, owner=None)
            clear_form()
            for refresh_view in self.refreshers:
                refresh_view()
            self.draw()
            messagebox.showinfo('Thành công', 'Đã lưu bản ghi.', parent=self.root)

        def delete():
            key = selected()
            if messagebox.askyesno('Xóa bản ghi', 'Bạn có chắc muốn xóa bản ghi đã chọn?', parent=self.root):
                self.m.delete(kind, key)
                clear_form()
                for refresh_view in self.refreshers:
                    refresh_view()
                self.draw()
        ttk.Button(actions, text='Thêm bản ghi', command=lambda: self.guard(save), style='Accent.TButton').pack(side='left', padx=(0, 6))
        update_btn = ttk.Button(actions, text='Cập nhật', command=lambda: self.guard(lambda: save(True)), style='Neutral.TButton')
        update_btn.pack(side='left', padx=(0, 6))
        delete_btn = ttk.Button(actions, text='Xóa', command=lambda: self.guard(delete), style='Danger.TButton')
        delete_btn.pack(side='left', padx=(0, 6))
        self.form_clear[kind] = clear_form
        ttk.Button(actions, text='Bản ghi mới', command=clear_form, style='Neutral.TButton').pack(side='left')
        if kind in ('plans', 'workouts'):
            ttk.Button(actions, text='Chọn từ thư viện', command=lambda: self.open_library(kind), style='Neutral.TButton').pack(side='left', padx=6)
        if kind == 'plans':
            ttk.Button(actions,text='Tạo kế hoạch tự động',command=self.auto_plan,style='Accent.TButton').pack(side='left',padx=4)

            def batch_plan():
                day = iso_date(values['date'].get())
                sport = values['sport'].get()
                own = None
                names = list(dict.fromkeys((r['name'] for r in search_catalog(self.m.folder, sport=sport))))
                if not names:
                    raise ValueError('Chưa có bài tập trong môn này.')
                d = tk.Toplevel(self.root)
                d.title('Chọn nhiều bài tập')
                d.transient(self.root)
                d.geometry('500x460')
                d.grab_set()
                f = ttk.Frame(d, padding=18)
                f.pack(fill='both', expand=True)
                ttk.Label(f, text=f'{sport} ({display_date(day)})', style='Heading.TLabel').pack(anchor='w')
                ttk.Label(f, text='Chọn nhiều bài bằng Ctrl hoặc Shift. Thời lượng áp dụng cho mỗi bài.').pack(anchor='w', pady=8)
                box = tk.Listbox(f, selectmode='extended', exportselection=False)
                box.pack(fill='both', expand=True)
                for n in names:
                    box.insert('end', n)
                minutes = tk.StringVar(value=values['minutes'].get() or '30')
                ttk.Label(f, text='Số phút mỗi bài').pack(anchor='w', pady=(8, 0))
                ttk.Entry(f, textvariable=minutes).pack(fill='x')

                def submit():
                    selected_names = [names[i] for i in box.curselection()]
                    self.m.save_plans(day, sport, selected_names, minutes.get(), own)
                    d.destroy()
                    clear_form()
                    for fn in self.refreshers:
                        fn()
                    self.draw()
                ttk.Button(f, text='Lưu các bài đã chọn', command=lambda: self.guard(submit), style='Accent.TButton').pack(fill='x', pady=8)
                d.bind('<Escape>', lambda e: d.destroy())
                box.focus_set()
            ttk.Button(actions, text='Chọn nhiều bài', command=lambda: self.guard(batch_plan), style='Neutral.TButton').pack(side='left', padx=4)

            ttk.Button(actions,text='Bắt đầu tập',command=lambda:self.guard(lambda:self.start_session(records[selected()])),style='Accent.TButton').pack(side='left',padx=4)
            ttk.Button(actions,text='Điều chỉnh lịch',command=self.reschedule_dialog,style='Neutral.TButton').pack(side='left',padx=4)
            def record_plan():
                row = records.get(selected())
                if not row:
                    raise ValueError('Chọn một kế hoạch trước.')
                self.use_exercise(row, 'workouts', None)
                self.form_vars['workouts'][2]['date'].set_date(row['date'])
            ttk.Button(actions, text='Ghi nhật ký từ kế hoạch', command=lambda: self.guard(record_plan), style='Neutral.TButton').pack(side='left', padx=4)
        if kind == 'metrics':
            ttk.Button(actions, text='Mục tiêu cân nặng & gợi ý', command=lambda: self.open_weight(None), style='Accent.TButton').pack(side='left', padx=6)
        ttk.Button(filters, text='Lọc', command=lambda: self.guard(apply_filter), style='Accent.TButton').grid(row=1, column=3, padx=(0, 6), sticky='ew')
        ttk.Button(filters, text='Đặt lại', command=lambda: self.guard(reset_filters), style='Neutral.TButton').grid(row=1, column=4, sticky='ew')
        self._wrap_buttons(actions)
        search.bind('<Return>', lambda e: self.guard(apply_filter))
        table.bind('<<TreeviewSelect>>', lambda e: self.guard(select_row))
        self.refreshers.append(refresh)
        refresh()

    def _wrap_buttons(self, frame):
        buttons = list(frame.winfo_children())
        for button in buttons:
            button.pack_forget()
        state = {'cols': None}

        def arrange(event=None):
            available = frame.winfo_width()
            if available <= 1:
                available = 500
            # Grid columns share their widest item across ALL rows. Size using
            # the widest requested button, not the sum of each individual row.
            widest = max((button.winfo_reqwidth() for button in buttons), default=1)
            cols = max(1, min(len(buttons), available // (widest + 12)))
            if cols == state['cols']:
                return
            state['cols'] = cols
            for i in range(len(buttons)):
                frame.columnconfigure(i, weight=0, uniform='')
            for i in range(cols):
                frame.columnconfigure(i, weight=1, uniform='actions')
            for i, button in enumerate(buttons):
                button.grid(row=i // cols, column=i % cols, sticky='ew', padx=4, pady=4)
        frame.bind('<Configure>', arrange, add='+')
        arrange()
        frame.after_idle(arrange)

    def make_table(self, parent, headings, height=6, expand=True):
        holder = ttk.Frame(parent, style='Surface.TFrame')
        holder.pack(fill='both', expand=expand)
        holder.columnconfigure(0, weight=1)
        holder.rowconfigure(0, weight=1)
        table = ttk.Treeview(holder, columns=[k for k, _ in headings], show='headings', selectmode='browse', height=height)
        table.grid(row=0, column=0, sticky='nsew')
        y = ttk.Scrollbar(holder, orient='vertical', command=table.yview)
        y.grid(row=0, column=1, sticky='ns')
        x = ttk.Scrollbar(holder, orient='horizontal', command=table.xview)
        x.grid(row=1, column=0, sticky='ew')

        def update_scroll(bar, first, last):
            bar.set(first, last)
            if float(first) <= 0 and float(last) >= 1:
                bar.grid_remove()
            else:
                bar.grid()
        table.configure(yscrollcommand=lambda a, b: update_scroll(y, a, b), xscrollcommand=lambda a, b: update_scroll(x, a, b))
        for key, label in headings:
            wide = key in ('exercise', 'name', 'muscles', 'equipment', 'email', 'time')
            from tkinter.font import Font
            heading_font = Font(root=self.root, font=self.style.lookup('Treeview.Heading', 'font') or 'TkHeadingFont')
            min_width = max(220 if wide else 105, heading_font.measure(label) + 24)
            anchor = 'w' if wide else 'center'
            table.heading(key, text=label, anchor=anchor)
            table.column(key, width=max(300 if wide else 145, min_width), minwidth=min_width, anchor=anchor)
        table.tag_configure('alternate', background=PALETTE['card_2'])
        return table

    def draw(self):
        for w in self.stat.winfo_children():
            w.destroy()
        view = self.scroll_panel(self.stat)
        total, score = self.m.summary()
        workouts = self.m.list('workouts')
        pending = self.m.pending_today()
        plans_today = len(pending)
        goals = self.m.list('goals')
        titlebar = ttk.Frame(view); titlebar.pack(fill='x',pady=(4,12))
        titlebar.columnconfigure(0,weight=1)
        ttk.Label(titlebar,text='Tổng quan luyện tập',style='Heading.TLabel').grid(row=0,column=0,sticky='w')
        auto=RoundedButton(titlebar,'Tạo lịch tự động',self.auto_plan,fill=PALETTE['primary'],fg='white',bg=PALETTE['bg'],height=48,font=('Segoe UI',11),radius=10,hover_fill='#385069');auto.grid(row=0,column=1,sticky='e',padx=(16,0));titlebar.columnconfigure(1,minsize=auto.minimum_width+16);titlebar.rowconfigure(0,minsize=auto.minimum_height)
        tools=PersonalTools(self.m)
        shortcuts=ttk.Frame(view);shortcuts.pack(fill='x',pady=(0,18))
        missed_count=len(tools.missed())
        for i,(label,fn) in enumerate([('Bắt đầu luyện tập',self.start_session),(f'Điều chỉnh lịch ({missed_count})',self.reschedule_dialog),('Báo cáo tuần',self.weekly_dialog),('Thành tích',self.achievements_dialog)]):
            shortcuts.columnconfigure(i%2,weight=1,uniform='shortcuts')
            button=RoundedButton(shortcuts,label,lambda f=fn:self.guard(f),fill='#D4F4F6' if i==1 and missed_count else '#EAF1F3',bg=PALETTE['bg'],height=66,radius=16,font=('Segoe UI',13,'bold'))
            shortcuts.rowconfigure(i//2,minsize=button.minimum_height+10)
            button.grid(row=i//2,column=i%2,sticky='nsew',padx=5,pady=5)
        card_row=tk.Frame(view,bg=PALETTE['bg']);card_row.pack(fill='x',pady=(0,16))
        for i,(v,t) in enumerate(((f'{total:g} phút','Đã luyện tập'),(str(len(workouts)),'Buổi tập'),(f'{plans_today} bài','Còn phải tập hôm nay'))):
            card_row.columnconfigure(i,weight=1,uniform='kpi'); tile=RoundedPanel(card_row,fill='#EAF1F3',bg=PALETTE['bg'],radius=14,padding=16);tile.grid(row=0,column=i,sticky='nsew',padx=(0,10 if i<2 else 0));c=tile.inner;tk.Label(c,text=v,bg='#EAF1F3',fg=PALETTE['primary'],font=('Segoe UI',21,'bold')).pack(anchor='w');tk.Label(c,text=t,bg='#EAF1F3',fg=PALETTE['text_muted'],font=('Segoe UI',11)).pack(anchor='w',pady=(12,0))
        self.style.configure('Goal.Horizontal.TProgressbar',background='#5895A8',troughcolor='#E3E5E5',bordercolor='#E3E5E5',thickness=12)
        today = date.today()
        day = today.isoformat()
        daily = tools.report(day, day)
        weekly, _ = tools.weekly(today)
        progress_row = ttk.Frame(view)
        progress_row.pack(fill='x', pady=(0, 12))
        for i, (heading, report, empty) in enumerate((
                ('Tiến độ hôm nay', daily, 'Hôm nay không có kế hoạch luyện tập'),
                ('Tiến độ 7 ngày', weekly, 'Chưa có kế hoạch trong 7 ngày gần nhất'))):
            progress_row.columnconfigure(i, weight=1, uniform='period_progress')
            card = RoundedPanel(progress_row, bg=PALETTE['bg'],border='#DFE4E5',radius=14,padding=14); inside=card.inner
            card.grid(row=0, column=i, sticky='nsew', padx=(0, 6) if i == 0 else (6, 0))
            head=ttk.Frame(inside,style='Surface.TFrame');head.pack(fill='x');ttk.Label(head,text=heading,style='SurfaceSection.TLabel').pack(side='left')
            if not report['planned']:
                ttk.Label(inside, text=empty, style='SurfaceMuted.TLabel', wraplength=320).pack(anchor='w', pady=18)
                continue
            pct = min(100, report['completion'])
            ttk.Label(head, text=f'{pct:g}%' if pct==100 else f'{pct:.1f}%', style='SurfaceSection.TLabel').pack(side='right')
            RoundedProgress(inside, maximum=100, value=pct,height=12).pack(fill='x', pady=(14, 10))
            footer = ttk.Frame(inside, style='Surface.TFrame'); footer.pack(fill='x')
            ttk.Label(footer, text=f"Đã hoàn thành: {report['matched']:g} phút", style='SurfaceMuted.TLabel').pack(side='left')
            ttk.Label(footer, text=f"Dự kiến: {report['planned']:g} phút", style='SurfaceMuted.TLabel').pack(side='right')
        if pending:
            p=pending[0]
            line=ttk.Frame(view);line.pack(fill='x',pady=(0,5))
            ttk.Label(line,text=f"Hôm nay: {p['exercise']} (còn {max(0,p['minutes']-self.m.plan_progress(p)[0]):g} phút)",style='Muted.TLabel').pack(side='left')
            ttk.Button(line,text='Ghi nhật ký',command=lambda:self.use_exercise(p,'workouts'),style='Neutral.TButton').pack(side='right')
        content = tk.Frame(view, bg=PALETTE['bg'])
        content.pack(fill='both', expand=True, pady=(0,18))
        right_card=RoundedPanel(content,bg=PALETTE['bg'],border='#DFE4E5',radius=14,padding=18);right_inner=right_card.inner
        right_card.pack(fill='both', expand=True)
        ttk.Label(right_inner, text='Hoạt động luyện tập', style='SurfaceSection.TLabel').pack(anchor='w', pady=(0, 8))
        period = tk.StringVar(value='7 ngày gần nhất')
        mode = ttk.Combobox(right_inner, textvariable=period, values=('Theo môn', '7 ngày gần nhất'), state='readonly', width=18)
        mode.pack(anchor='w', pady=(0, 6))
        canvas = tk.Canvas(right_inner, bg=PALETTE['card'], height=330, highlightthickness=0)
        canvas.pack(fill='both', expand=True)
        rows = self.m.list('workouts')
        by_sport = {sport: sum((r['minutes'] for r in rows if r['sport'] == sport)) for sport in SPORTS}
        days = [date.today() - timedelta(days=i) for i in range(6, -1, -1)]
        by_day = {d.strftime('%d/%m'): sum((r['minutes'] for r in rows if r['date'] == d.isoformat())) for d in days}
        bar_colors = ['#394F87']

        def chart(_event=None):
            canvas.delete('all')
            width = canvas.winfo_width()
            height = canvas.winfo_height()
            if width < 120 or height < 100:
                return
            left_pad, right_pad, top_pad, bottom_pad = (42, 14, 20, 50)
            plot_w = width - left_pad - right_pad
            plot_h = height - top_pad - bottom_pad
            totals = {k:v for k,v in by_sport.items() if v>0} if period.get() == 'Theo môn' else by_day
            if not any(totals.values()):
                canvas.create_text(width / 2, height / 2, text='Chưa có hoạt động luyện tập', font=('Segoe UI', 12), fill=PALETTE['text_muted'])
                return
            import math
            peak = max(4, math.ceil(max(totals.values()) / 4) * 4)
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
                bar_h = value / peak * plot_h
                y1 = top_pad + plot_h
                y0 = y1 - bar_h
                color = bar_colors[i % len(bar_colors)]
                if bar_h>0: capsule(canvas,x0,y0,bar_width,bar_h,color,8)
                canvas.create_text(center_x, y0 - 14, text=f'{value:g}', fill=PALETTE['text'], font=('Segoe UI', 10))
                canvas.create_text(center_x, y1 + 16, text=sport, width=max(30, int(bar_area - 4)), fill=PALETTE['text'], font=('Segoe UI', 9))
        assessment = tk.StringVar()

        def assess(event=None):
            totals = {k:v for k,v in by_sport.items() if v>0} if period.get() == 'Theo môn' else by_day
            n = sum(totals.values())
            assessment.set('Chưa có hoạt động' if not n else f'Tổng thời lượng: {n:g} phút')
        tk.Label(right_inner, textvariable=assessment, bg=PALETTE['card'], fg=PALETTE['primary'], wraplength=650, justify='left', anchor='w').pack(fill='x', pady=(6, 0))
        assess()
        mode.bind('<<ComboboxSelected>>', assess, add='+')
        canvas.bind('<Configure>', chart)
        mode.bind('<<ComboboxSelected>>', chart, add='+')

    def auto_plan(self):
        d=tk.Toplevel(self.root);d.title('Tạo kế hoạch tự động');d.transient(self.root);d.geometry('920x680');d.grab_set()
        frame=ttk.Frame(d,padding=16);frame.pack(fill='both',expand=True)
        ttk.Label(frame,text='Lịch tập 7 ngày',style='Heading.TLabel').pack(anchor='w')
        start=tk.StringVar(value=display_date(date.today()));clear=tk.BooleanVar(value=False)
        bar=ttk.Frame(frame);bar.pack(fill='x',pady=8);ttk.Label(bar,text='Ngày bắt đầu').pack(side='left');DateEntry(bar,textvariable=start,date_pattern='dd/mm/yyyy').pack(side='left',padx=6)
        ttk.Checkbutton(frame,text='Nếu BMI thấp: đã được chuyên gia xác nhận có thể vận động nhẹ',variable=clear).pack(anchor='w')
        options=ttk.Frame(frame);options.pack(fill='x',pady=6)
        budget=tk.StringVar(value='25');equipment=tk.StringVar(value=EQUIPMENT[0]);phases=tk.BooleanVar(value=True)
        ttk.Label(options,text='Phút mỗi ngày').pack(side='left');ttk.Spinbox(options,from_=5,to=45,textvariable=budget,width=5).pack(side='left',padx=6)
        ttk.Label(options,text='Dụng cụ').pack(side='left',padx=(12,0));ttk.Combobox(options,textvariable=equipment,values=EQUIPMENT,state='readonly',width=22).pack(side='left',padx=6)
        ttk.Checkbutton(frame,text='Thêm khởi động và thả lỏng trong thời lượng đã chọn',variable=phases).pack(anchor='w')
        days=ttk.Frame(frame);days.pack(fill='x',pady=6);ttk.Label(days,text='Ngày rảnh tính từ ngày bắt đầu:').pack(side='left')
        available=[tk.BooleanVar(value=True) for _ in range(7)]
        for i,v in enumerate(available):ttk.Checkbutton(days,text=str(i+1),variable=v).pack(side='left',padx=3)
        table=self.make_table(frame,[('date','Ngày'),('sport','Môn'),('exercise','Bài tập'),('minutes','Phút')],height=7);rows=[]
        def preview():
            rows[:]=AutoPlanner(self.m).preview(date.fromisoformat(iso_date(start.get())),clear.get(),budget.get(),equipment.get(),[i for i,v in enumerate(available) if v.get()],phases.get());table.delete(*table.get_children());
            for i,r in enumerate(rows):table.insert('', 'end',iid=str(i),values=(display_date(r['date']),r['sport'],r['exercise'],r['minutes']))
        def save():
            n=AutoPlanner(self.m).save(rows);d.destroy();[fn() for fn in self.refreshers];self.draw();self.tabs.select(self.form_vars['plans'][0]);messagebox.showinfo('Thành công',f'Đã thêm {n} bài tập.')
        def edit():
            if not table.selection():raise ValueError('Chọn một buổi tập.')
            i=int(table.selection()[0]);r=rows[i]
            if not r['sport']:raise ValueError('Không thể chỉnh ngày nghỉ hoặc ngày đã có lịch.')
            from tkinter.simpledialog import askinteger
            n=askinteger('Thời lượng','Số phút (1–'+str(r['minutes'])+')',initialvalue=int(r['minutes']),minvalue=1,maxvalue=int(r['minutes']),parent=d)
            if n is not None:r['minutes']=n;table.item(str(i),values=(display_date(r['date']),r['sport'],r['exercise'],n))
        bar=ttk.Frame(frame);bar.pack(fill='x',pady=8)
        for label,fn in [('Tạo đề xuất',preview),('Chỉnh thời lượng',edit),('Lưu kế hoạch',save)]:ttk.Button(bar,text=label,command=lambda f=fn:self.guard(f),style='Accent.TButton' if label=='Lưu kế hoạch' else 'Neutral.TButton').pack(side='left',padx=4)

    def export(self):
        self.export_dialog()

    def open_library(self, kind):
        tab, values, widgets, owner = self.form_vars[kind]
        self.library_sport.set(values['sport'].get())
        self.library_source.set('Tất cả')
        self.library_query.set('')
        self.library_destination = kind
        self.library_owner = None
        self.tabs.select(self.api_page)
        self.library_refresh()

    def use_exercise(self, row, kind='plans', owner=None):
        tab, values, widgets, own = self.form_vars[kind]
        self.form_clear[kind]()
        values['sport'].set(row['sport'])
        values['exercise'].set(row.get('name') or row['exercise'])
        self.tabs.select(tab)
        widgets['minutes'].focus_set()

    def api_tab(self):
        tab = ttk.Frame(self.tabs, padding=4)
        self.tabs.add(tab, text=TAB_LABELS['api'])
        self.api_page = tab
        self.library_destination = 'plans'
        self.library_owner = None
        card, inner = self._surface_card(tab, padding=12)
        card.pack(fill='both', expand=True)
        ttk.Label(inner, text='Thư viện bài tập', style='SurfaceSection.TLabel').pack(anchor='w')
        status = tk.StringVar(value='')
        sync_status = tk.StringVar(value='')
        ttk.Label(inner, textvariable=status, style='SurfaceMuted.TLabel').pack(anchor='w', pady=(4, 2))
        tk.Label(inner, textvariable=sync_status, bg=PALETTE['card'], fg=PALETTE['text_muted'], justify='left', wraplength=820).pack(anchor='w', pady=(0, 5))
        controls = ttk.Frame(inner, style='Surface.TFrame')
        controls.pack(fill='x', pady=(8, 12))
        query = tk.StringVar()
        sport = tk.StringVar(value='Tất cả')
        source = tk.StringVar(value='Tất cả')
        self.library_query = query
        self.library_sport = sport
        self.library_source = source
        ttk.Label(controls, text='Tìm bài tập:', style='Surface.TLabel').pack(side='left')
        search = self._make_entry(controls, query, width=26)
        search.pack(side='left', fill='x', expand=True, padx=5, ipady=5)
        ttk.Combobox(controls, textvariable=sport, values=('Tất cả', *SPORTS), state='readonly', width=16).pack(side='left', padx=8)
        tree = self.make_table(inner, [('name', 'Tên bài tập'), ('sport', 'Môn'), ('muscles', 'Nhóm cơ'), ('equipment', 'Dụng cụ')], height=5)
        for key, width, minimum in (('name', 350, 220), ('sport', 125, 105), ('muscles', 280, 190), ('equipment', 260, 170)):
            tree.column(key, width=width, minwidth=minimum, stretch=True)

        def initial_upper(value):
            value = str(value or '—')
            return value[:1].upper() + value[1:]
        visible = []

        def show():
            rows = search_catalog(self.m.folder, query.get(), '' if sport.get() == 'Tất cả' else sport.get(), '' if source.get() == 'Tất cả' else source.get())
            visible[:] = rows
            tree.delete(*tree.get_children())
            status.set(f'{len(rows)} bài tập')
            for i, r in enumerate(rows):
                tree.insert('', 'end', iid=str(i), values=tuple((initial_upper(r.get(k, '—')) for k in ('name', 'sport', 'muscles', 'equipment'))), tags=('alternate',) if i % 2 else ())
        self.library_refresh = show
        for v in (query, sport, source):
            v.trace_add('write', lambda *_: self.guard(show) if tab.winfo_exists() else None)

        def selected():
            if not tree.selection():
                raise ValueError('Hãy chọn một bài tập trong bảng.')
            return visible[int(tree.selection()[0])]

        def choose(kind):
            self.use_exercise(selected(), kind, self.library_owner)

        btn_wrap = ttk.Frame(inner, style='Surface.TFrame')
        btn_wrap.pack(fill='x', pady=(12, 0))
        ttk.Button(btn_wrap, text='Đưa vào kế hoạch', command=lambda: self.guard(lambda: choose('plans')), style='Accent.TButton').pack(side='left', padx=(0, 5))
        ttk.Button(btn_wrap, text='Đưa vào nhật ký', command=lambda: self.guard(lambda: choose('workouts'))).pack(side='left', padx=(0, 5))

        def exercise_detail(event=None):
            if not tree.selection():
                return
            r = selected()
            messagebox.showinfo('Chi tiết bài tập', f"{r['name']}\n\nMôn: {r['sport']}\nNhóm cơ: {r.get('muscles', '—')}\nDụng cụ: {r.get('equipment', '—')}\nMức độ: {r.get('level') or 'Chưa có thông tin'}", parent=self.root)
        tree.bind('<Double-1>', exercise_detail)
        tree.bind('<Return>', lambda e: self.guard(lambda: choose(self.library_destination)))
        syncbar = ttk.Frame(inner, style='Surface.TFrame')
        syncbar.pack(fill='x', before=controls, pady=(4, 10))

        def start_sync(which):
            if self.sync_busy:
                sync_status.set('Một lần cập nhật đang chạy.')
                return
            self.sync_busy = True
            folder = self.m.folder
            q = Queue()
            sync_status.set('Đang cập nhật thư viện…')

            def worker():
                result = []
                for label, fn in which:
                    try:
                        fn(folder)
                        result.append(True)
                    except Exception:
                        result.append(False)
                q.put(result)

            def poll():
                try:
                    result = q.get_nowait()
                except Empty:
                    self.root.after(200, poll)
                    return
                self.sync_busy = False
                if tab.winfo_exists():
                    sync_status.set('' if all(result) else 'Cập nhật chưa hoàn tất.')
                    self.guard(show)
                if self.user and hasattr(self, 'weight_refresh'):
                    self.guard(self.weight_refresh)
            Thread(target=worker, daemon=True).start()
            poll()
        ttk.Button(syncbar, text='Cập nhật thư viện', command=lambda: start_sync([('wger', fetch), ('Free Exercise DB', fetch_free)]), style='Accent.TButton').pack(side='left')
        self.guard(show)

    def open_weight(self, owner=None):
        self.tabs.select(self.metrics_page)
        self.body_tabs.select(self.weight_page)
        self.guard(self.weight_refresh)

    def weight_tab(self):
        tab = ttk.Frame(self.body_tabs, padding=4)
        self.body_tabs.add(tab, text='Mục tiêu cân nặng & phân tích')
        self.weight_page = tab
        tab = self.scroll_panel(tab, min_height=620)
        coach = WeightCoach(self.m)
        header, head = self._surface_card(tab, padding=16)
        header.pack(fill='x', pady=(0, 14))
        line = ttk.Frame(head, style='Surface.TFrame')
        line.pack(fill='x')
        ttk.Label(line, text='Mục tiêu cân nặng & gợi ý luyện tập', style='SurfaceSection.TLabel').pack(side='left')
        owner = tk.StringVar(value=self.user['username'])
        self.weight_owner = owner
        target = tk.StringVar()
        adult = tk.BooleanVar(value=False)
        preferred = tk.StringVar(value='Tất cả')
        level = tk.StringVar(value='Mới bắt đầu')
        form = ttk.Frame(head, style='Surface.TFrame')
        form.pack(fill='x', pady=(18, 12))
        for col in range(2):
            form.columnconfigure(col, weight=1, uniform='weight_fields')
        c_left, f_left = self._surface_card(form, padding=16)
        c_left.grid(row=0, column=0, sticky='nsew', padx=(0, 8))
        c_right, f_right = self._surface_card(form, padding=16)
        c_right.grid(row=0, column=1, sticky='nsew', padx=(8, 0))
        ttk.Label(f_left, text='Mục tiêu cá nhân', style='SurfaceSection.TLabel').pack(anchor='w', pady=(0, 16))
        ttk.Label(f_left, text='Cân nặng mong muốn (kg)', style='Surface.TLabel').pack(anchor='w', pady=(0, 7))
        entry = self._make_entry(f_left, target, width=12, font=('Segoe UI', 13))
        entry.pack(fill='x', ipady=10, pady=(0, 14))
        check = ttk.Checkbutton(f_left, text='Từ 18 tuổi trở lên', variable=adult, takefocus=True)
        check.pack(anchor='w', pady=(0, 10))
        ttk.Label(f_right, text='Sở thích luyện tập', style='SurfaceSection.TLabel').pack(anchor='w', pady=(0, 16))
        ttk.Label(f_right, text='Môn yêu thích', style='Surface.TLabel').pack(anchor='w', pady=(0, 7))
        sport_box = ttk.Combobox(f_right, textvariable=preferred, values=('Tất cả', *SPORTS), state='readonly', width=14)
        sport_box.pack(fill='x', pady=(0, 14))
        ttk.Label(f_right, text='Trình độ', style='Surface.TLabel').pack(anchor='w', pady=(0, 7))
        level_box = ttk.Combobox(f_right, textvariable=level, values=('Mới bắt đầu', 'Trung cấp', 'Nâng cao'), state='readonly', width=14)
        level_box.pack(fill='x')

        def save():
            existing = coach.get(owner.get())
            n = float(target.get())
            if existing and n != existing['target'] and (not messagebox.askyesno('Đổi mục tiêu', 'Đặt lại mốc cân nặng ban đầu cho mục tiêu mới?', parent=self.root)):
                return
            coach.set(target.get(), bool(adult.get()), owner.get(), sport='' if preferred.get() == 'Tất cả' else preferred.get(), level=level.get())
            refresh(True)
            self.draw()

        def remove():
            if messagebox.askyesno('Bỏ mục tiêu', 'Bỏ mục tiêu cân nặng hiện tại? Không xóa lịch sử.', parent=self.root):
                coach.remove(owner.get())
                refresh(True)
                self.draw()
        actions = ttk.Frame(head, style='Surface.TFrame')
        actions.pack(fill='x', pady=(0, 14))
        save_btn = ttk.Button(actions, text='Lưu mục tiêu', command=lambda: self.guard(save), style='Accent.TButton')
        save_btn.pack(side='left', padx=(0, 12))
        remove_btn = ttk.Button(actions, text='Bỏ mục tiêu', command=lambda: self.guard(remove), style='Neutral.TButton')
        remove_btn.pack(side='left')
        entry.bind('<Return>', lambda e: self.guard(save))
        body_values=self._summary_tiles(head,[(k,'—') for k in ('Cân nặng','Chiều cao','BMI','Mục tiêu')])
        goal_values=self._summary_tiles(head,[(k,'—') for k in ('Mốc ban đầu','BMI mục tiêu','Tiến độ','Chênh lệch')])
        activity_values=self._summary_tiles(head,[(k,'—') for k in ('Dự kiến 7 ngày','Thực tế 7 ngày','Tỷ lệ thời lượng','Thay đổi từ lần đo đầu')])
        notice = tk.StringVar()
        tk.Label(head,textvariable=notice,bg=PALETTE['card_soft'],fg=PALETTE['text'],anchor='w',justify='left',wraplength=840,padx=10,pady=7).pack(fill='x',pady=(4,0))
        middle = ttk.Frame(tab)
        middle.pack(fill='both', expand=True, pady=(0, 14))
        middle.columnconfigure(0, weight=1, uniform='charts')
        middle.columnconfigure(1, weight=1, uniform='charts')
        middle.rowconfigure(0, weight=1)
        c1, f1 = self._surface_card(middle, padding=14)
        c1.grid(row=0, column=0, sticky='nsew', padx=(0, 14))
        ttk.Label(f1, text='Cân nặng thực tế và mục tiêu (kg)', style='Surface.TLabel').pack(anchor='w')
        weight_canvas = tk.Canvas(f1, bg='white', height=155, highlightthickness=0)
        weight_canvas.pack(fill='both', expand=True)
        c2, f2 = self._surface_card(middle, padding=14)
        c2.grid(row=0, column=1, sticky='nsew')
        ttk.Label(f2, text='Kế hoạch và nhật ký trong 7 ngày (phút)', style='Surface.TLabel').pack(anchor='w')
        activity_canvas = tk.Canvas(f2, bg='white', height=155, highlightthickness=0)
        activity_canvas.pack(fill='both', expand=True)
        bottom, body = self._surface_card(tab, padding=14)
        toolbar = ttk.Frame(body, style='Surface.TFrame')
        toolbar.pack(fill='x', pady=(0, 8))
        ttk.Label(toolbar, text='Bài tập đề xuất', style='Surface.TLabel').pack(side='left')
        rows = []
        state = {}
        activity = []
        tree = self.make_table(body, [('name', 'Bài tập'), ('sport', 'Môn')], height=3, expand=False)

        def choose():
            if not tree.selection():
                raise ValueError('Chọn bài tập gợi ý trong bảng.')
            self.use_exercise(rows[int(tree.selection()[0])], 'plans', None)
        ttk.Button(toolbar, text='Thêm vào kế hoạch', command=lambda: self.guard(choose), style='Accent.TButton').pack(side='right')
        tree.bind('<Return>', lambda e: self.guard(choose))

        def plot_weight(event=None):
            c = weight_canvas
            c.delete('all')
            w = c.winfo_width()
            h = c.winfo_height()
            if w < 100 or h < 70:
                return
            history = list({r['date']: r for r in state.get('metrics', [])}.values())[-10:]
            goal = state.get('goal')
            if not history:
                c.create_text(w / 2, h / 2, text='Chưa có chỉ số cơ thể', fill=PALETTE['text_muted'])
                return
            weights = [r['weight'] for r in history]
            vals = weights + ([goal['target']] if goal else [])
            lo = min(vals) - 0.5
            hi = max(vals) + 0.5
            left = 38
            right = w - 14
            top = 10
            bottom = h - 28

            def y(v):
                return bottom - (v - lo) / (hi - lo) * (bottom - top)
            for n in (lo, (lo + hi) / 2, hi):
                c.create_line(left, y(n), right, y(n), fill=PALETTE['line'])
                c.create_text(left - 3, y(n), text=f'{n:.1f}', anchor='e', font=('Segoe UI', 8), fill=PALETTE['text_muted'])
            if goal:
                c.create_line(left, y(goal['target']), right, y(goal['target']), fill=PALETTE['success'], dash=(4, 3), width=2)
            start = date.fromisoformat(history[0]['date'])
            span = (date.fromisoformat(history[-1]['date']) - start).days
            pts = [(left + (right - left) * ((date.fromisoformat(r['date']) - start).days / span if span else 0.5), y(r['weight'])) for r in history]
            if len(pts) > 1:
                c.create_line(*[v for pt in pts for v in pt], fill=PALETTE['primary'], width=2)
            for i, (x, yy) in enumerate(pts):
                c.create_oval(x - 3, yy - 3, x + 3, yy + 3, fill=PALETTE['primary'], outline='white')
                if i in (0, len(pts) - 1):
                    c.create_text(x, h - 15, text=display_date(history[i]['date']), font=('Segoe UI', 8), fill=PALETTE['text_muted'], anchor='w' if i == 0 else 'e')
            c.create_text(w - 8, 5, text='— Thực tế   - - Mục tiêu', anchor='ne', font=('Segoe UI', 8), fill=PALETTE['text_muted'])

        def plot_activity(event=None):
            c = activity_canvas
            c.delete('all')
            w = c.winfo_width()
            h = c.winfo_height()
            if w < 100 or h < 70:
                return
            if not activity or not any((p or a for _, p, a in activity)):
                c.create_text(w / 2, h / 2, text='Chưa có hoạt động trong 7 ngày', fill=PALETTE['text_muted'])
                return
            left = 30
            right = w - 8
            top = 18
            bottom = h - 24
            peak = max(1, max((max(p, a) for _, p, a in activity)))
            slot = (right - left) / len(activity)
            c.create_line(left, bottom, right, bottom, fill=PALETTE['line'])
            c.create_text(left - 3, top, text=f'{peak:g}', anchor='e', font=('Segoe UI', 8), fill=PALETTE['text_muted'])
            c.create_text(w - 5, 2, text=f'Dự kiến: {sum((p for _, p, a in activity)):g} phút     Thực tế: {sum((a for _, p, a in activity)):g} phút', anchor='ne', font=('Segoe UI', 8), fill=PALETTE['text_muted'])
            for i, (d, p, a) in enumerate(activity):
                x = left + slot * (i + 0.5)
                bw = min(slot * 0.27, 17)
                for x0, val, color in ((x - bw - 1, p, '#2D99AE'), (x + 1, a, PALETTE['primary'])):
                    c.create_rectangle(x0, bottom - (bottom - top) * val / peak, x0 + bw, bottom, fill=color, outline='')
                c.create_text(x, h - 12, text=date.fromisoformat(d).strftime('%d/%m'), font=('Segoe UI', 8), fill=PALETTE['text_muted'])

        def refresh(load_form=False):
            if not tab.winfo_exists():
                return
            state.clear()
            state.update(coach.status(owner.get()))
            activity[:] = coach.activity(owner.get())
            current = state['current']
            goal = state['goal']
            if load_form:
                target.set(f"{goal['target']:g}" if goal else '')
                adult.set(bool(goal and goal.get('adult')))
                preferred.set(goal.get('sport') or 'Tất cả' if goal else 'Tất cả')
                level.set(goal.get('level', 'Mới bắt đầu') if goal else 'Mới bắt đầu')
            vals=[f'{current.weight:g} kg',f'{current.height:g} cm',f'{current.bmi:.2f}',f"{goal['target']:g} kg" if goal else '—'] if current else ['—']*4
            for var,val in zip(body_values,vals): var.set(val)
            pct=state.get('percent')
            vals=[f"{goal['start']:g} kg",f"{state['target_bmi']:.2f}",f'{0.0 if abs(pct)<0.05 else pct:.1f}%' if pct is not None else 'Giữ cân',f"{abs(state['remaining']):.1f} kg"] if current and goal else ['—']*4
            for var,val in zip(goal_values,vals): var.set(val)
            notice.set('Chưa có chỉ số cơ thể.' if not current else state.get('notice') or {'loss':'Giảm cân: vận động vừa sức.','gain':'Tăng cân: tham khảo bài sức mạnh cơ bản.','maintain':'Duy trì: kết hợp các hình thức vận động.','unsafe':'Không có gợi ý phù hợp.'}[state['mode']]+' Gợi ý tham khảo.')
            p=sum(x[1] for x in activity); a=sum(x[2] for x in activity)
            history=state['metrics']; delta=current.weight-history[0]['weight'] if current and len(history)>1 else None
            for var,val in zip(activity_values,[f'{p:g} phút',f'{a:g} phút',f'{a/p*100:.1f}%' if p else '—',f'{delta:+.1f} kg' if delta is not None else '—']):var.set(val)
            rows[:] = suggestions(self.m.folder, state['mode'], '' if preferred.get() == 'Tất cả' else preferred.get(), level.get()) if state['recommendations'] else []
            tree.delete(*tree.get_children())
            if state['recommendations'] and (not rows):
                notice.set(notice.get() + ' Chưa có gợi ý an toàn phù hợp môn đã chọn.')
            if rows:
                bottom.pack(fill='x', side='top', pady=(0, 0))
            else:
                bottom.pack_forget()
            for i, r in enumerate(rows):
                tree.insert('', 'end', iid=str(i), values=(r['name'], r['sport']), tags=('alternate',) if i % 2 else ())
            plot_weight()
            plot_activity()
        self.weight_refresh = refresh
        self.refreshers.append(refresh)
        preferred.trace_add('write', lambda *_: self.guard(refresh))
        level.trace_add('write', lambda *_: self.guard(refresh))
        owner.trace_add('write', lambda *_: self.guard(lambda: refresh(True)))
        weight_canvas.bind('<Configure>', plot_weight)
        activity_canvas.bind('<Configure>', plot_activity)
        self.guard(lambda: refresh(True))
        self.body_tabs.bind('<<NotebookTabChanged>>', lambda e: self.guard(lambda: refresh(True)) if self.body_tabs.select() == str(self.weight_page) else None)
