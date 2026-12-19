"""Offline date picker fallback; tkcalendar.DateEntry is preferred when installed."""
import calendar
from datetime import date, datetime
import tkinter as tk
from tkinter import ttk

def iso_date(value):
    if isinstance(value,date):return value.isoformat()
    value=str(value).strip()
    try:return datetime.strptime(value,'%d/%m/%Y').date().isoformat()
    except ValueError:
        try:return date.fromisoformat(value).isoformat()
        except ValueError:raise ValueError('Ngày không hợp lệ. Hãy nhập DD/MM/YYYY.') from None

def display_date(value):
    return date.fromisoformat(iso_date(value)).strftime('%d/%m/%Y')

def display_timestamp(value):
    try:return datetime.fromisoformat(value).strftime('%d/%m/%Y %H:%M:%S')
    except (ValueError,TypeError):return str(value)

try:
    from tkcalendar import DateEntry as _DateEntry
    class DateEntry(_DateEntry):
        def set_date(self,value):
            return super().set_date(date.fromisoformat(iso_date(value)))
except ImportError:
    class DateEntry(ttk.Frame):
        def __init__(self, master, textvariable=None, width=12, **kwargs):
            super().__init__(master, style='Surface.TFrame')
            self.variable = textvariable or tk.StringVar(master=self, value=display_date(date.today()))
            self.entry = ttk.Entry(self, textvariable=self.variable, width=width)
            self.entry.pack(side='left', fill='x', expand=True)
            self.button = ttk.Button(self, text='▾', width=2, command=self.popup, style='Neutral.TButton')
            self.button.pack(side='right')
        def get(self):
            return self.variable.get()
        def set_date(self, value):
            self.variable.set(display_date(value))
        def popup(self):
            try:
                current=date.fromisoformat(iso_date(self.variable.get()))
            except ValueError:
                current=date.today()
            popup=tk.Toplevel(self); popup.title('Chọn ngày'); popup.transient(self.winfo_toplevel()); popup.resizable(False,False)
            popup.configure(bg='#FFFFFF'); popup.geometry(f'+{self.winfo_rootx()}+{self.winfo_rooty()+self.winfo_height()}')
            frame=ttk.Frame(popup,padding=10,style='Surface.TFrame'); frame.pack(fill='both',expand=True)
            state=[current.year,current.month]
            def step(delta):
                index=state[0]*12+state[1]-1+delta
                state[:]=[index//12,index%12+1]; draw()
            def choose(d):
                self.set_date(date(state[0],state[1],d));popup.destroy()
            def draw():
                for child in frame.winfo_children(): child.destroy()
                ttk.Button(frame,text='‹',width=2,command=lambda:step(-1),style='Neutral.TButton').grid(row=0,column=0)
                ttk.Label(frame,text=f'Tháng {state[1]} / {state[0]}',style='Surface.TLabel').grid(row=0,column=1,columnspan=5)
                ttk.Button(frame,text='›',width=2,command=lambda:step(1),style='Neutral.TButton').grid(row=0,column=6)
                for i,name in enumerate(('T2','T3','T4','T5','T6','T7','CN')): ttk.Label(frame,text=name,style='Surface.TLabel').grid(row=1,column=i,pady=4)
                for i,week in enumerate(calendar.monthcalendar(*state),2):
                    for j,d in enumerate(week):
                        if d: ttk.Button(frame,text=str(d),width=3,style='Accent.TButton' if date(*state,d)==current else 'Neutral.TButton',command=lambda d=d:choose(d)).grid(row=i,column=j,padx=1,pady=1)
            draw(); popup.bind('<Escape>',lambda e:popup.destroy());popup.grab_set();popup.focus_set()
