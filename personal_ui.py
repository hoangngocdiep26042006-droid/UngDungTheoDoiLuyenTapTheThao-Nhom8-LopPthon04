"""Dialogs for the personal automation features, using the existing FITORA theme."""
import tkinter as tk
from tkinter import ttk,messagebox,filedialog
from datetime import date,timedelta
from automation import PersonalTools,SessionClock,EXPORTS,backup
from date_widget import DateEntry,display_date,iso_date
from models import number
from rounded import RoundedProgress
from weight_goal import WeightCoach

class PersonalUI:
    def _personal_dialog(self,title,size='720x520'):
        d=tk.Toplevel(self.root);d.title(title);d.transient(self.root);d.geometry(size);d.grab_set()
        f=ttk.Frame(d,padding=18);f.pack(fill='both',expand=True)
        ttk.Label(f,text=title,style='Heading.TLabel').pack(anchor='w',pady=(0,12))
        return d,f
    def _refresh_personal(self):
        for fn in self.refreshers:fn()
        self.draw()
    def start_session(self,plan=None):
        if plan is None:
            plans=self.m.pending_today()
            if not plans:
                messagebox.showinfo('Luyện tập', 'Bạn đã hoàn thành toàn bộ kế hoạch hôm nay.' if self.m.list('plans',day=date.today().isoformat()) else 'Hôm nay bạn chưa có kế hoạch luyện tập.', parent=self.root);return
            d,f=self._personal_dialog('Chọn buổi tập','640x380')
            table=self.make_table(f,[('exercise','Bài tập'),('sport','Môn'),('minutes','Còn lại (phút)')],height=5)
            for i,p in enumerate(plans):table.insert('','end',iid=str(i),values=(p['exercise'],p['sport'],f"{p['minutes']-self.m.plan_progress(p)[0]:g}"))
            def choose():
                if not table.selection():raise ValueError('Chọn một buổi tập.')
                p=plans[int(table.selection()[0])];d.destroy();self.start_session(p)
            ttk.Button(f,text='Tiếp tục',command=lambda:self.guard(choose),style='Accent.TButton').pack(pady=8);return
        if plan['date']!=date.today().isoformat():
            messagebox.showinfo('Luyện tập','Chỉ bắt đầu buổi tập được lên lịch hôm nay.',parent=self.root);return
        if not any(p['id']==plan['id'] for p in self.m.pending_today()):
            messagebox.showinfo('Luyện tập','Buổi này đã hoàn thành.',parent=self.root);return
        d,f=self._personal_dialog('Kiểm tra trước khi tập','610x440')
        ttk.Label(f,text=plan['exercise'],style='Section.TLabel').pack(anchor='w')
        feeling=tk.StringVar(value='Bình thường'); advice=tk.StringVar(); cleared=tk.BooleanVar(value=False)
        state=WeightCoach(self.m).status(); current=state['current']; low=bool(current and current.bmi<18.5)
        for label in ('Khỏe khoắn','Bình thường','Mệt mỏi','Đau hoặc khó chịu'):
            ttk.Radiobutton(f,text=label,variable=feeling,value=label).pack(anchor='w',pady=5)
        if low:ttk.Checkbutton(f,text='Đã được chuyên gia xác nhận có thể vận động nhẹ',variable=cleared).pack(anchor='w',pady=6)
        ttk.Label(f,textvariable=advice,style='Muted.TLabel',wraplength=530).pack(anchor='w',pady=10)
        def update(*_):
            blocked=feeling.get() in ('Mệt mỏi','Đau hoặc khó chịu') or (low and (not cleared.get() or plan['sport'] not in ('Đi bộ','Yoga') or plan['exercise'] not in ('Đi bộ nhẹ','Tư thế em bé')))
            advice.set('Cân nhắc nghỉ ngơi; không bắt đầu buổi tập này.' if blocked else 'Chỉ tập trong khả năng; dừng nếu thấy khó chịu.')
            go.configure(state='disabled' if blocked else 'normal')
        def start():
            d.destroy();self._session_timer(plan,low)
        go=ttk.Button(f,text='Bắt đầu luyện tập',command=start,style='Accent.TButton');go.pack(fill='x',pady=8)
        feeling.trace_add('write',update);cleared.trace_add('write',update);update()
    def _session_timer(self,plan,low=False):
        remaining=max(0,plan['minutes']-self.m.plan_progress(plan)[0]);target=min(10,remaining) if low else remaining
        if target<=0:return
        d,f=self._personal_dialog('Đang luyện tập','580x480');clock=SessionClock(limit_seconds=target*60);clock.start();job=[None]
        ttk.Label(f,text=plan['exercise'],style='Section.TLabel').pack(anchor='center')
        ttk.Label(f,text=f'Thời lượng còn lại: {target:g} phút').pack(pady=8)
        elapsed=tk.StringVar();ttk.Label(f,textvariable=elapsed,font=('Segoe UI',42,'bold'),foreground='#101C40').pack(pady=18)
        progress=RoundedProgress(f,maximum=max(1,target*60),bg='#FAFCFC');progress.pack(fill='x',pady=12)
        intensity=tk.StringVar(value='2' if low else '4');ttk.Label(f,text='Cường độ cảm nhận (1–10)').pack(anchor='w');ttk.Combobox(f,textvariable=intensity,values=tuple(str(i) for i in range(1,4 if low else 11)),state='readonly').pack(fill='x')
        def tick():
            seconds=int(clock.seconds);elapsed.set(f'{seconds//60:02d}:{seconds%60:02d}');progress.set(min(seconds,target*60))
            if clock.seconds>=target*60:
                clock.pause();pause.configure(text='Đã đủ thời lượng',state='disabled');job[0]=None
                return
            job[0]=d.after(200,tick)
        def toggle():
            if clock.seconds>=target*60:return
            if clock.started is None:clock.start();pause.configure(text='Tạm dừng')
            else:clock.pause();pause.configure(text='Tiếp tục')
        def close():
            if messagebox.askyesno('Hủy buổi tập','Thoát mà không lưu nhật ký?',parent=d):destroy()
        def destroy():
            if job[0] is not None:d.after_cancel(job[0])
            d.destroy()
        def finish():
            clock.pause();pause.configure(text='Đã đủ thời lượng' if clock.seconds>=target*60 else 'Tiếp tục',state='disabled' if clock.seconds>=target*60 else 'normal');minutes=min(clock.minutes(),target,max(0,plan['minutes']-self.m.plan_progress(plan)[0]))
            if minutes<=0:raise ValueError('Kế hoạch đã hoàn thành.')
            if not messagebox.askyesno('Lưu nhật ký',f"{plan['exercise']}\n{minutes:g} phút thực tế\nCường độ: {intensity.get()}/10\nLưu kết quả?",parent=d):return
            self.m.save('workouts',dict(date=date.today().isoformat(),sport=plan['sport'],exercise=plan['exercise'],minutes=minutes,intensity=intensity.get()));destroy();self._refresh_personal();self.tabs.select(self.form_vars['workouts'][0])
        bar=ttk.Frame(f);bar.pack(fill='x',pady=14);pause=ttk.Button(bar,text='Tạm dừng',command=toggle,style='Neutral.TButton');pause.pack(side='left',expand=True,fill='x',padx=4);ttk.Button(bar,text='Kết thúc và lưu',command=lambda:self.guard(finish),style='Accent.TButton').pack(side='left',expand=True,fill='x',padx=4)
        d.protocol('WM_DELETE_WINDOW',close);tick()
    def reschedule_dialog(self):
        tools=PersonalTools(self.m);missed=tools.missed();proposals=tools.propose()
        if not missed:
            messagebox.showinfo('Điều chỉnh lịch','Bạn không có kế hoạch quá hạn cần điều chỉnh.',parent=self.root);return
        d,f=self._personal_dialog('Điều chỉnh lịch bỏ lỡ','900x440')
        self._summary_tiles(f,[('Chưa hoàn thành',f'{len(missed)} bài'),('Thời lượng còn thiếu',f"{sum(max(0,p['minutes']-self.m.plan_progress(p)[0]) for p in missed):g} phút")])
        table=self.make_table(f,[('exercise','Bài tập'),('old','Ngày cũ'),('new','Ngày đề xuất'),('minutes','Còn thiếu (phút)')],height=5)
        by_id={p['id']:(p,new) for p,new in proposals}
        for p in missed:
            new=by_id.get(p['id'],(None,None))[1]
            table.insert('','end',iid=p['id'],values=(p['exercise'],display_date(p['date']),display_date(new) if new else 'Chưa có ngày phù hợp',f"{max(0,p['minutes']-self.m.plan_progress(p)[0]):g}"))
        table.configure(selectmode='extended')
        if proposals:table.selection_set(tuple(by_id))
        ttk.Label(f,text='Chỉ chuyển phần còn thiếu; giữ nguyên nhật ký đã tập.',wraplength=760).pack(anchor='w',pady=8)
        def apply():
            selected=[by_id[i] for i in table.selection() if i in by_id];n=tools.apply(selected);d.destroy();self._refresh_personal();messagebox.showinfo('Kế hoạch',f'Đã chuyển {n} bài tập.')
        ttk.Button(f,text='Áp dụng lịch mới',command=lambda:self.guard(apply),style='Accent.TButton',state='normal' if proposals else 'disabled').pack(pady=6)
    def weekly_dialog(self):
        d,f=self._personal_dialog('Báo cáo 7 ngày','850x560');current,previous=PersonalTools(self.m).weekly()
        table=self.make_table(f,[('metric','Chỉ số'),('now','7 ngày gần nhất'),('previous','7 ngày trước')],height=8)
        def fmt(v):return '—' if v is None else f'{v:.1f}'.rstrip('0').rstrip('.') if isinstance(v,float) else str(v)
        for key,label in [('sessions','Số buổi ghi nhận'),('minutes','Phút thực tế'),('planned','Phút dự kiến'),('matched','Phút khớp kế hoạch'),('completion','Hoàn thành (%)'),('completed','Kế hoạch hoàn thành'),('favorite','Môn tập nhiều nhất'),('weight_change','Thay đổi cân nặng (kg)')]:table.insert('','end',values=(label,fmt(current[key]),fmt(previous[key])))
        delta=current['minutes']-previous['minutes'];ttk.Label(f,text=f'Thay đổi thời lượng: {delta:+g} phút',style='Section.TLabel').pack(anchor='w',pady=8)
        ttk.Button(f,text='Xuất báo cáo CSV',command=lambda:self.export_dialog('Báo cáo tổng hợp'),style='Accent.TButton').pack(anchor='e')
    def achievements_dialog(self):
        d,f=self._personal_dialog('Thành tích cá nhân','650x450');current,best,badges=PersonalTools(self.m).achievements();self._summary_tiles(f,[('Chuỗi hiện tại',f'{current} ngày'),('Kỷ lục',f'{best} ngày')])
        for title,unlocked in badges:
            outer,inner=self._surface_card(f,padding=8);outer.pack(fill='x',pady=4);ttk.Label(inner,text=title,style='SurfaceSection.TLabel').pack(side='left');ttk.Label(inner,text='Đã đạt' if unlocked else 'Chưa đạt',style='SurfaceMuted.TLabel').pack(side='right')
    def export_dialog(self,default='Nhật ký luyện tập'):
        previous_grab=self.root.grab_current();d,f=self._personal_dialog('Xuất dữ liệu cá nhân','620x470');kind=tk.StringVar(value=default);period=tk.StringVar(value='7 ngày gần nhất')
        ttk.Label(f,text='Loại dữ liệu').pack(anchor='w');ttk.Combobox(f,textvariable=kind,values=tuple(EXPORTS),state='readonly').pack(fill='x',pady=(4,12))
        ttk.Label(f,text='Khoảng thời gian').pack(anchor='w');ttk.Combobox(f,textvariable=period,values=('7 ngày gần nhất','30 ngày gần nhất','Toàn bộ dữ liệu','Tùy chọn ngày'),state='readonly').pack(fill='x',pady=(4,12))
        row=ttk.Frame(f);row.pack(fill='x');start=tk.StringVar(value=display_date(date.today()-timedelta(days=6)));end=tk.StringVar(value=display_date(date.today()))
        for label,var in [('Từ ngày',start),('Đến ngày',end)]:
            col=ttk.Frame(row);col.pack(side='left',fill='x',expand=True,padx=4);ttk.Label(col,text=label).pack(anchor='w');DateEntry(col,textvariable=var,date_pattern='dd/mm/yyyy').pack(fill='x')
        def toggle(*_):
            if period.get()=='Tùy chọn ngày':row.pack(fill='x',before=submit)
            else:row.pack_forget()
        def close_export():
            d.destroy()
            if previous_grab and previous_grab.winfo_exists():previous_grab.grab_set()
        d.protocol('WM_DELETE_WINDOW',close_export)
        def save():
            today=date.today();p=period.get();s,e=('0001-01-01','9999-12-31') if p=='Toàn bộ dữ liệu' else (iso_date(start.get()),iso_date(end.get())) if p=='Tùy chọn ngày' else ((today-timedelta(days=6 if p.startswith('7') else 29)).isoformat(),today.isoformat())
            path=filedialog.asksaveasfilename(parent=d,defaultextension='.csv',initialfile='FITORA_'+EXPORTS[kind.get()]+'.csv',filetypes=[('CSV','*.csv')]);
            if path:PersonalTools(self.m).export(path,EXPORTS[kind.get()],s,e);close_export();messagebox.showinfo('Xuất CSV','Đã xuất dữ liệu cá nhân.')
        submit=ttk.Button(f,text='Xuất CSV',command=lambda:self.guard(save),style='Accent.TButton');submit.pack(fill='x',pady=16);period.trace_add('write',toggle);toggle()
    def backup_now(self):
        path=backup(self.m.folder,force=True);messagebox.showinfo('Sao lưu',f'Bản sao lưu cục bộ:\n{path}',parent=self.root)
