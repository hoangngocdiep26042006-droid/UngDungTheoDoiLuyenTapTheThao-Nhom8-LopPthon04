"""Flat, keyboard-accessible navigation bar using Tkinter widgets."""
import tkinter as tk
from tkinter import ttk

class PageTabs(ttk.Frame):
    def __init__(self,parent):
        super().__init__(parent)
        self._pages=[];self._buttons=[];self._active=-1
        self.nav=ttk.Frame(self)
        self.nav.grid(row=0,column=0,sticky='ew',pady=(0,6))
        self.columnconfigure(0,weight=1);self.rowconfigure(1,weight=1)
    def add(self,page,text):
        index=len(self._pages);self._pages.append(page)
        b=ttk.Button(self.nav,text=text,style='Nav.TButton',command=lambda:self.select(index),takefocus=True)
        b.grid(row=0,column=index,sticky='ew',padx=(0,4))
        self.nav.columnconfigure(index,weight=1)
        self._buttons.append(b)
        if self._active<0:self.select(index,notify=False)
    def select(self,index=None,notify=True):
        if index is None:return str(self._pages[self._active]) if self._active>=0 else ''
        if not isinstance(index,int):index=self._pages.index(index)
        if self._active>=0:
            self._pages[self._active].grid_remove();self._buttons[self._active].configure(style='Nav.TButton')
        self._active=index
        self._pages[index].grid(row=1,column=0,sticky='nsew');self._buttons[index].configure(style='NavSelected.TButton')
        if notify:self.event_generate('<<NotebookTabChanged>>')
    def index(self,value):
        return self._active if value=='current' else self._pages.index(value)
    def tabs(self):return tuple(str(p) for p in self._pages)
