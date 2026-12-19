"""Keep the native IME composition aligned with the focused Tk entry."""
import tkinter as tk
from tkinter import ttk, font

def install(root):
    def schedule(event):
        w = event.widget
        if not isinstance(w, (tk.Entry, ttk.Entry)):
            return
        def update():
            try:
                if not w.winfo_exists() or w.focus_get() != w:
                    return
                x,y,_,h = w.bbox('insert')
                if h <= 0:
                    f = font.Font(root=root, font=w.cget('font') or 'TkDefaultFont')
                    h = f.metrics('linespace')
                    y = max(0,(w.winfo_height()-h)//2)
                w.tk.call('tk','caret',w._w,'-x',max(2,x),'-y',max(0,y),'-height',max(1,h))
            except (tk.TclError, TypeError, ValueError):
                return
        w.after_idle(update)
    for event in ('<FocusIn>','<KeyRelease>','<ButtonRelease-1>','<Configure>'):
        root.bind_all(event,schedule,add='+')
