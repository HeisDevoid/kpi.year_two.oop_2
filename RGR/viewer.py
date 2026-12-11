"""Модуль Viewer: показ зображення у головному вікні зі скролінгом по горизонталі та вертикалі."""
import tkinter as tk

BACKGROUND = "#5f6368"
HINT = "Відкрийте зображення BMP 24 біти: Файл → Відкрити... (Ctrl+O)"


class Viewer(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent)
        self.canvas = tk.Canvas(self, bg=BACKGROUND, highlightthickness=0)
        self.h_scroll = tk.Scrollbar(self, orient=tk.HORIZONTAL, command=self.canvas.xview)
        self.v_scroll = tk.Scrollbar(self, orient=tk.VERTICAL, command=self.canvas.yview)
        self.canvas.configure(xscrollcommand=self.h_scroll.set, yscrollcommand=self.v_scroll.set)
        self.canvas.grid(row=0, column=0, sticky="nsew")
        self.v_scroll.grid(row=0, column=1, sticky="ns")
        self.h_scroll.grid(row=1, column=0, sticky="ew")
        self.rowconfigure(0, weight=1)
        self.columnconfigure(0, weight=1)

        self._photo = None
        self._size = (0, 0)
        self._item = self.canvas.create_image(0, 0, anchor=tk.NW)
        self._hint = self.canvas.create_text(0, 0, text=HINT, fill="white", font=("Segoe UI", 12))

        self.canvas.bind("<Configure>", self._on_resize)
        self.canvas.bind("<MouseWheel>", self._on_wheel)
        self.canvas.bind("<Shift-MouseWheel>", self._on_shift_wheel)
        self.canvas.bind("<ButtonPress-1>", lambda e: self.canvas.scan_mark(e.x, e.y))
        self.canvas.bind("<B1-Motion>", lambda e: self.canvas.scan_dragto(e.x, e.y, gain=1))

    def show(self, image):
        if image is None:
            self._photo = None
            self._size = (0, 0)
            self.canvas.itemconfigure(self._item, image="")
            self.canvas.itemconfigure(self._hint, state=tk.NORMAL)
        else:
            self._photo = tk.PhotoImage(data=image.to_ppm(), format="PPM")
            self._size = (image.width, image.height)
            self.canvas.itemconfigure(self._item, image=self._photo)
            self.canvas.itemconfigure(self._hint, state=tk.HIDDEN)
        self._layout()

    def scroll_home(self):
        self.canvas.xview_moveto(0)
        self.canvas.yview_moveto(0)

    def _on_resize(self, event=None):
        self._layout()

    def _layout(self):
        view_w = max(self.canvas.winfo_width(), 1)
        view_h = max(self.canvas.winfo_height(), 1)
        width, height = self._size
        # картинку, меншу за вікно, показуємо по центру; більшу - з лівого верхнього кута зі скролінгом
        x = max((view_w - width) // 2, 0)
        y = max((view_h - height) // 2, 0)
        self.canvas.coords(self._item, x, y)
        self.canvas.coords(self._hint, view_w // 2, view_h // 2)
        self.canvas.configure(scrollregion=(0, 0, max(width, view_w), max(height, view_h)))

    def _on_wheel(self, event):
        self.canvas.yview_scroll(-1 * (event.delta // 120), "units")

    def _on_shift_wheel(self, event):
        self.canvas.xview_scroll(-1 * (event.delta // 120), "units")
