import tkinter as tk
from tkinter import font as tkfont

def capsule(c,x,y,w,h,fill,r=None):
    r=min(h/2,w/2, r if r is not None else h/2)
    if w<=0 or h<=0:return
    # Four circular corners and two connecting rectangles: true rounded ends.
    c.create_rectangle(x+r,y,x+w-r,y+h,fill=fill,outline='')
    c.create_rectangle(x,y+r,x+w,y+h-r,fill=fill,outline='')
    for cx,cy in ((x+r,y+r),(x+w-r,y+r),(x+r,y+h-r),(x+w-r,y+h-r)):
        c.create_oval(cx-r,cy-r,cx+r,cy+r,fill=fill,outline='')


class RoundedButton(tk.Canvas):
    def __init__(self,parent,text,command,fill='#EAF3F5',fg='#101C40',bg='#FAFCFC',height=54,font=('Segoe UI',12,'bold'),radius=16,hover_fill=None):
        f=tkfont.Font(root=parent,font=font)
        super().__init__(parent,height=max(height, f.metrics('linespace')+24),width=max(120,f.measure(text)+36),bg=bg,highlightthickness=0,bd=0,takefocus=True,cursor='hand2')
        self.minimum_height=max(height, f.metrics('linespace')+24);self.minimum_width=max(120,f.measure(text)+36)
        self.text=text;self.command=command;self.fill=fill;self.fg=fg;self.hover=False;self.focused=False;self.font=font;self.radius=radius;self.hover_fill=hover_fill
        self.bind('<Configure>',self.paint);self.bind('<Enter>',lambda e:self.state(True));self.bind('<Leave>',lambda e:self.state(False));self.bind('<FocusIn>',lambda e:self.focus(True));self.bind('<FocusOut>',lambda e:self.focus(False));self.bind('<Button-1>',lambda e:self.focus_set());self.bind('<ButtonRelease-1>',self.click);self.bind('<Return>',lambda e:self.invoke());self.bind('<space>',lambda e:self.invoke())
    def appearance(self,fill,fg,hover_fill=None):
        self.fill=fill;self.fg=fg;self.hover_fill=hover_fill;self.paint()
    def state(self,v):self.hover=v;self.paint()
    def focus(self,v):self.focused=v;self.paint()
    def invoke(self):return self.command()
    def click(self,e):
        if 0<=e.x<self.winfo_width() and 0<=e.y<self.winfo_height():self.invoke()
    def paint(self,e=None):
        self.delete('all');w=self.winfo_width();h=self.winfo_height()
        if w<5:return
        capsule(self,1,1,w-2,h-2,(self.hover_fill or '#D5E7F0') if self.hover else self.fill,self.radius)
        if self.focused:self.create_rectangle(6,6,w-6,h-6,outline='#5895A8',dash=(3,3))
        self.create_text(w/2,h/2,text=self.text,fill=self.fg,font=self.font, )

class RoundedProgress(tk.Canvas):
    def __init__(self,parent,maximum=100,value=0,bg='#FFFFFF',height=14):
        super().__init__(parent,height=height,width=100,bg=bg,highlightthickness=0,bd=0)
        self.maximum=maximum;self.value=value;self.bind('<Configure>',self.paint)
    def set(self,value):self.value=value;self.paint()
    def paint(self,e=None):
        self.delete('all');w=self.winfo_width()-2;h=self.winfo_height()-2
        if w<1:return
        capsule(self,1,1,w,h,'#E3E5E5');fill=w*min(1,max(0,self.value/max(1,self.maximum)))
        if fill>0:capsule(self,1,1,fill,h,'#5895A8')

class RoundedPanel(tk.Frame):
    """Rounded Canvas background with a real widget container in front."""
    def __init__(self,parent,fill='#FFFFFF',bg='#FAFCFC',border=None,radius=14,padding=12):
        super().__init__(parent,bg=bg,bd=0,highlightthickness=0)
        self.fill=fill;self.border=border;self.radius=radius
        self.canvas=tk.Canvas(self,bg=bg,bd=0,highlightthickness=0,takefocus=False)
        self.canvas.place(x=0,y=0,relwidth=1,relheight=1)
        self.inner=tk.Frame(self,bg=fill,bd=0,highlightthickness=0)
        inset=max(radius//2+2,padding)
        self.inner.pack(fill='both',expand=True,padx=inset,pady=inset)
        self.canvas.tk.call('lower',self.canvas._w)
        self.bind('<Configure>',self.paint)
    def paint(self,event=None):
        c=self.canvas;c.delete('all');w=self.winfo_width();h=self.winfo_height()
        if min(w,h)<4:return
        if self.border:
            capsule(c,0,0,w,h,self.border,self.radius)
            capsule(c,1,1,w-2,h-2,self.fill,max(1,self.radius-1))
        else:capsule(c,0,0,w,h,self.fill,self.radius)
