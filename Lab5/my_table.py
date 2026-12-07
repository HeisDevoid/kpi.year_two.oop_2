import tkinter as tk
from tkinter import ttk

HEADERS = ("Назва", "x1", "y1", "x2", "y2")
WIDTHS = (170, 60, 60, 60, 60)


class MyTable:
    def __init__(self, parent, on_select=None, on_delete=None, on_close=None):
        self.parent = parent
        self.on_select = on_select
        self.on_delete = on_delete
        self.on_close = on_close
        self.rows = []
        self.window = None
        self.tree = None

    def is_open(self):
        return self.window is not None

    def open(self):
        if self.window:
            self.window.lift()
            return
        self.window = tk.Toplevel(self.parent)
        self.window.title("Таблиця об'єктів")
        x = self.parent.winfo_rootx() + self.parent.winfo_width() + 12
        y = self.parent.winfo_rooty()
        self.window.geometry(f"460x400+{x}+{y}")
        self.window.protocol("WM_DELETE_WINDOW", self.close)

        frame = tk.Frame(self.window)
        frame.pack(fill=tk.BOTH, expand=True, padx=6, pady=6)
        self.tree = ttk.Treeview(frame, columns=HEADERS, show="headings", selectmode="browse")
        for header, width in zip(HEADERS, WIDTHS):
            self.tree.heading(header, text=header)
            self.tree.column(header, width=width, anchor=tk.W if header == HEADERS[0] else tk.CENTER)
        scroll = ttk.Scrollbar(frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scroll.set)
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scroll.pack(side=tk.RIGHT, fill=tk.Y)
        self.tree.bind("<<TreeviewSelect>>", self._on_tree_select)
        self.tree.bind("<Delete>", self._on_delete)

        buttons = tk.Frame(self.window)
        buttons.pack(fill=tk.X, padx=6, pady=(0, 6))
        tk.Button(buttons, text="Видалити", width=12, command=self._on_delete).pack(side=tk.LEFT)
        tk.Button(buttons, text="Зняти виділення", width=16, command=self._on_unselect).pack(side=tk.LEFT, padx=6)

        self._fill()

    def close(self):
        if self.window is None:
            return
        self.window.destroy()
        self.window = None
        self.tree = None
        if self.on_close:
            self.on_close()

    def set_rows(self, rows):
        self.rows = list(rows)
        if self.tree:
            self._fill()

    def _fill(self):
        self.tree.delete(*self.tree.get_children())
        for index, row in enumerate(self.rows):
            self.tree.insert("", tk.END, iid=str(index), values=row)

    def _selected_index(self):
        selection = self.tree.selection()
        if not selection:
            return None
        return int(selection[0])

    def _on_tree_select(self, event=None):
        if self.on_select:
            self.on_select(self._selected_index())

    def _on_delete(self, event=None):
        index = self._selected_index()
        if index is not None and self.on_delete:
            self.on_delete(index)

    def _on_unselect(self):
        self.tree.selection_remove(*self.tree.selection())
