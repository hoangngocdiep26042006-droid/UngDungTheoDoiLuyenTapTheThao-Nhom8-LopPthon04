"""Flat, keyboard-accessible navigation bar using Tkinter widgets."""
import tkinter as tk
from tkinter import ttk
from rounded import RoundedButton

class PageTabs(ttk.Frame):
    def __init__(self,parent):
        super().__init__(parent)
        self._pages=[];self._buttons=[];self._active=-1
        self.nav=ttk.Frame(self)
        self.nav.grid(row=0,column=0,sticky='ew',pady=(0,14))
        self.columnconfigure(0,weight=1);self.rowconfigure(1,weight=1)
        self.nav.bind('<Configure>',self._layout)
    def add(self,page,text):
        index=len(self._pages);self._pages.append(page)
        b=RoundedButton(self.nav,text,lambda:self.select(index),fill='#EAF1F3',fg='#171D3C',bg='#F7FAFA',height=54,font=('Segoe UI',13),radius=12)
        self._buttons.append(b)
        self._layout()
        if self._active<0:self.select(index,notify=False)
    def _layout(self,event=None):
        width=self.nav.winfo_width()
        if width<=1:width=1000
        count=len(self._buttons)
        if not count:return
        required=sum(b.winfo_reqwidth()+10 for b in self._buttons)
        cols=3 if count>=3 else count
        for i in range(count):self.nav.columnconfigure(i,weight=1 if i<cols else 0,uniform='nav' if i<cols else '')
        for i,b in enumerate(self._buttons):
            self.nav.rowconfigure(i//cols,minsize=b.minimum_height+8)
            b.grid(row=i//cols,column=i%cols,sticky='nsew',padx=4,pady=4)
    def select(self,index=None,notify=True):
        if index is None:return str(self._pages[self._active]) if self._active>=0 else ''
        if not isinstance(index,int):index=self._pages.index(index)
        if self._active>=0:
            self._pages[self._active].grid_remove();self._buttons[self._active].appearance('#EAF1F3','#171D3C')
        self._active=index
        self._pages[index].grid(row=1,column=0,sticky='nsew');self._buttons[index].appearance('#385069','#FFFFFF','#47647F')
        if notify:self.event_generate('<<NotebookTabChanged>>')
    def index(self,value):
        return self._active if value=='current' else self._pages.index(value)
    def tabs(self):return tuple(str(p) for p in self._pages)
