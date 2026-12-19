"""Reusable Canvas widget for a responsive, anti-aliased progress ring."""
import math
import tkinter as tk
try:
    from PIL import Image, ImageDraw, ImageTk
except ImportError:
    Image = ImageDraw = ImageTk = None


class CircularProgress(tk.Canvas):
    def __init__(self, parent, size=140, bg='white'):
        super().__init__(parent, width=size, height=size, bg=bg, highlightthickness=0, bd=0)
        self.value = 0.0
        self.colors = ('#2563EB', '#E2E8F0', '#0F172A')
        self._image = None
        self.bind('<Configure>', self.redraw)

    def show(self, value, accent='#2563EB', track='#E2E8F0', text_color='#0F172A'):
        self.value = max(0.0, float(value))
        self.colors = (accent, track, text_color)
        self.redraw()

    def redraw(self, event=None):
        self.delete('all')
        w, h = self.winfo_width(), self.winfo_height()
        if min(w, h) < 36:
            return
        size = min(w, h, 240) - 8
        x, y = w/2, h/2
        stroke = max(5, round(size*.075))
        accent, track, fg = self.colors
        extent = min(100, self.value)*3.6
        if Image is not None:
            # Supersampling renders a smooth ring while retaining the required Canvas widget.
            k = 4
            im = Image.new('RGB',(size*k,size*k),self.cget('background'))
            d = ImageDraw.Draw(im)
            pad = stroke*k//2 + 2*k
            bounds = (pad,pad,size*k-pad-1,size*k-pad-1)
            d.ellipse(bounds,outline=track,width=stroke*k)
            if extent >= 360:
                d.ellipse(bounds,outline=accent,width=stroke*k)
            elif extent > 0:
                d.arc(bounds,start=-90,end=-90+extent,fill=accent,width=stroke*k)
                radius=(size*k-1)/2-pad-(stroke*k-1)/2
                center=(size*k-1)/2
                for angle in (-90,-90+extent):
                    cx=center+radius*math.cos(math.radians(angle)); cy=center+radius*math.sin(math.radians(angle))
                    rr=stroke*k/2
                    d.ellipse((cx-rr,cy-rr,cx+rr,cy+rr),fill=accent)
            self._image=ImageTk.PhotoImage(im.resize((size,size),Image.Resampling.LANCZOS),master=self)
            self.create_image(x,y,image=self._image)
        else:
            diameter=size-2*stroke
            bounds=(x-diameter/2,y-diameter/2,x+diameter/2,y+diameter/2)
            self.create_oval(*bounds,outline=track,width=stroke)
            if extent >= 360: self.create_oval(*bounds,outline=accent,width=stroke)
            elif extent > 0: self.create_arc(*bounds,start=90,extent=-extent,style='arc',outline=accent,width=stroke)
        self.create_text(x,y,text=f'{self.value:.0f}%',font=('Segoe UI',max(10,min(26,int(size/8))),'bold'),fill=fg)
