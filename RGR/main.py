"""РГР з ООП, варіант 5: програма для обробки растрових зображень (BMP 24 біти на піксел).

Запуск: python main.py [файл.bmp]
"""
import os
import sys
import tkinter as tk
from tkinter import filedialog, messagebox

from document import ImageDocument
from files import ImageFileError, ImageFiles
from panels import BrightnessPanel, ColorPanel, ContrastPanel
from toolbar import Toolbar
from viewer import Viewer

APP_TITLE = "Растровий редактор"
REFRESH_DELAY = 40


class MainWindow:
    MODES = (
        ("brightness", BrightnessPanel, "brightness.png", "Світлота"),
        ("contrast", ContrastPanel, "contrast.png", "Контраст"),
        ("color", ColorPanel, "color.png", "Корекція компонент R, G, B"),
    )

    def __init__(self, root):
        self.root = root
        self.root.geometry("1000x680")
        self.root.minsize(560, 380)
        self.document = ImageDocument()
        self.document.add_listener(self.on_document_changed)
        self.mode = None
        self.panels = {}
        self._refresh_job = None
        self.mode_var = tk.StringVar(value="")

        self._create_menu()
        self._create_toolbar()
        self.status = tk.StringVar()
        tk.Label(self.root, textvariable=self.status, anchor=tk.W, bd=1, relief=tk.SUNKEN,
                 padx=6).pack(side=tk.BOTTOM, fill=tk.X)
        body = tk.Frame(self.root)
        body.pack(fill=tk.BOTH, expand=True)
        self.side = tk.Frame(body, width=260, padx=6, pady=6)
        self.side.pack(side=tk.RIGHT, fill=tk.Y)
        self.side.pack_propagate(False)
        self.viewer = Viewer(body)
        self.viewer.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        for key, panel_class, icon, tip in self.MODES:
            self.panels[key] = panel_class(self.side, self.document.pipeline, self.on_adjustment)

        self.root.protocol("WM_DELETE_WINDOW", self.on_exit)
        self.root.bind("<Control-o>", lambda e: self.on_open())
        self.root.bind("<Control-s>", lambda e: self.on_save())
        self.root.bind("<Control-S>", lambda e: self.on_save_as())
        self.on_document_changed(self.document)
        self.set_mode("brightness")

    def _create_menu(self):
        menu = tk.Menu(self.root)
        file_menu = tk.Menu(menu, tearoff=0)
        file_menu.add_command(label="Відкрити...", accelerator="Ctrl+O", command=self.on_open)
        file_menu.add_command(label="Записати", accelerator="Ctrl+S", command=self.on_save)
        file_menu.add_command(label="Записати як...", accelerator="Ctrl+Shift+S", command=self.on_save_as)
        file_menu.add_separator()
        file_menu.add_command(label="Вихід", command=self.on_exit)
        menu.add_cascade(label="Файл", menu=file_menu)

        mode_menu = tk.Menu(menu, tearoff=0)
        for key, panel_class, icon, tip in self.MODES:
            mode_menu.add_radiobutton(label=tip, value=key, variable=self.mode_var,
                                      command=lambda k=key: self.set_mode(k))
        mode_menu.add_separator()
        mode_menu.add_command(label="Скинути всі корекції", command=self.on_reset)
        menu.add_cascade(label="Режим", menu=mode_menu)

        help_menu = tk.Menu(menu, tearoff=0)
        help_menu.add_command(label="Про програму", command=self.on_about)
        menu.add_cascade(label="Довідка", menu=help_menu)
        self.root.config(menu=menu)

    def _create_toolbar(self):
        self.toolbar = Toolbar(self.root)
        self.toolbar.pack(side=tk.TOP, fill=tk.X)
        self.toolbar.add_button("open", "open.png", "Відкрити файл BMP (Ctrl+O)", self.on_open)
        self.toolbar.add_button("save", "save.png", "Записати (Ctrl+S)", self.on_save)
        self.toolbar.add_separator()
        for key, panel_class, icon, tip in self.MODES:
            self.toolbar.add_button(key, icon, f"Режим: {tip}", lambda k=key: self.set_mode(k))
        self.toolbar.add_separator()
        self.toolbar.add_button("reset", "reset.png", "Скинути всі корекції", self.on_reset)

    # ---- режими та корекції ----
    def set_mode(self, key):
        if self.mode:
            self.panels[self.mode].pack_forget()
        self.mode = key
        self.mode_var.set(key)
        self.panels[key].load()
        self.panels[key].pack(fill=tk.X, anchor=tk.N)
        self.toolbar.set_active(key)

    def on_adjustment(self):
        if self._refresh_job:
            self.root.after_cancel(self._refresh_job)
        self._refresh_job = self.root.after(REFRESH_DELAY, self._apply_adjustments)

    def _apply_adjustments(self):
        self._refresh_job = None
        self.document.adjustments_changed()

    def on_reset(self):
        self.document.reset()
        self.panels[self.mode].load()

    # ---- файли ----
    def confirm_discard(self):
        if not self.document.modified:
            return True
        answer = messagebox.askyesnocancel(APP_TITLE, f"Зберегти зміни у файлі «{self.document.name}»?",
                                           parent=self.root)
        if answer is None:
            return False
        if answer:
            return self.on_save()
        return True

    def open_path(self, path):
        try:
            self.document.open(path)
        except (OSError, ImageFileError) as error:
            messagebox.showerror(APP_TITLE, f"Не вдалося відкрити файл:\n{error}", parent=self.root)
            return False
        self.viewer.scroll_home()
        self.panels[self.mode].load()
        return True

    def on_open(self):
        if not self.confirm_discard():
            return
        path = filedialog.askopenfilename(parent=self.root, title="Відкрити зображення",
                                          filetypes=ImageFiles.file_types())
        if path:
            self.open_path(path)

    def on_save(self):
        if not self.document.has_image:
            return False
        if not self.document.path:
            return self.on_save_as()
        return self._write(None)

    def on_save_as(self):
        if not self.document.has_image:
            return False
        initial = os.path.splitext(self.document.name)[0] + "_edited.bmp"
        path = filedialog.asksaveasfilename(parent=self.root, title="Записати як", initialfile=initial,
                                            defaultextension=".bmp", filetypes=ImageFiles.file_types())
        if not path:
            return False
        return self._write(path)

    def _write(self, path):
        try:
            self.document.save(path)
        except (OSError, ImageFileError) as error:
            messagebox.showerror(APP_TITLE, f"Не вдалося записати файл:\n{error}", parent=self.root)
            return False
        self.panels[self.mode].load()
        return True

    # ---- оновлення вікна ----
    def on_document_changed(self, document):
        self.viewer.show(document.result())
        mark = "*" if document.modified else ""
        self.root.title(f"{mark}{document.name} – {APP_TITLE}" if document.has_image else APP_TITLE)
        for key in ("save", "reset"):
            self.toolbar.set_enabled(key, document.has_image)
        if document.has_image:
            image = document.original
            self.status.set(f"{document.name}   {image.width}×{image.height}, 24 біти   |   "
                            f"{document.pipeline.describe()}")
        else:
            self.status.set("Файл не відкрито")

    def on_about(self):
        messagebox.showinfo("Про програму", "Растровий редактор BMP 24 біти\n"
                                            "РГР з ООП, варіант 5\nСпано А. О., ІМ-52, 2026", parent=self.root)

    def on_exit(self):
        if self.confirm_discard():
            self.root.destroy()


def main():
    root = tk.Tk()
    window = MainWindow(root)
    if len(sys.argv) > 1:
        window.open_path(sys.argv[1])
    root.mainloop()


if __name__ == "__main__":
    main()
