import tkinter as tk
from tkinter import filedialog, messagebox

from my_editor import MyEditor
from my_table import MyTable
from shape import Shape
from toolbar import Toolbar

FILE_TYPES = [("CSV", "*.csv"), ("Усі файли", "*.*")]


class MainWindow:
    def __init__(self, root):
        self.root = root
        self.root.title("Lab5")
        self.root.geometry("800x560")
        self.current = None
        self.marks = {}
        self.table_visible = tk.BooleanVar(value=False)
        self.table = MyTable(self.root, on_select=self.on_table_select,
                             on_delete=self.on_table_delete, on_close=self.on_table_close)
        MyEditor.instance().add_listener(self.table.set_rows)

        self._create_menu()
        self._create_toolbar()

        self.canvas = tk.Canvas(self.root, bg="white", highlightthickness=0)
        self.canvas.pack(fill=tk.BOTH, expand=True)
        self.canvas.bind("<ButtonPress-1>", self.on_lb_down)
        self.canvas.bind("<ButtonRelease-1>", self.on_lb_up)
        self.canvas.bind("<Motion>", self.on_mouse_move)
        self.canvas.bind("<Configure>", self.on_paint)

    def _create_menu(self):
        menu = tk.Menu(self.root)

        file_menu = tk.Menu(menu, tearoff=0)
        file_menu.add_command(label="Новий", command=self.on_new)
        file_menu.add_command(label="Відкрити...", command=self.on_open)
        file_menu.add_command(label="Зберегти як...", command=self.on_save)
        file_menu.add_separator()
        file_menu.add_command(label="Вихід", command=self.root.destroy)
        menu.add_cascade(label="Файл", menu=file_menu)

        objects_menu = tk.Menu(menu, tearoff=0, postcommand=self.on_init_menu_popup)
        for shape_class in Shape.types.values():
            self.marks[shape_class.name] = tk.BooleanVar(value=False)
            objects_menu.add_checkbutton(label=shape_class.name, variable=self.marks[shape_class.name],
                                         command=lambda c=shape_class: self.on_tool(c))
        menu.add_cascade(label="Об'єкти", menu=objects_menu)

        table_menu = tk.Menu(menu, tearoff=0)
        table_menu.add_checkbutton(label="Таблиця об'єктів", variable=self.table_visible,
                                   command=self.on_table_toggle)
        menu.add_cascade(label="Таблиця", menu=table_menu)

        help_menu = tk.Menu(menu, tearoff=0)
        help_menu.add_command(label="Про програму", command=self.on_about)
        menu.add_cascade(label="Довідка", menu=help_menu)

        self.root.config(menu=menu)

    def _create_toolbar(self):
        self.toolbar = Toolbar(self.root)
        for shape_class in Shape.types.values():
            self.toolbar.add_button(shape_class.name, shape_class.icon, shape_class.name,
                                    lambda c=shape_class: self.on_tool(c))

    def on_init_menu_popup(self):
        for name, mark in self.marks.items():
            mark.set(name == self.current)

    def on_tool(self, shape_class):
        MyEditor.instance().start(shape_class())
        self.current = shape_class.name
        self.toolbar.press(shape_class.name)

    def on_new(self):
        MyEditor.instance().clear()
        self.on_paint()

    def on_open(self):
        path = filedialog.askopenfilename(parent=self.root, title="Відкрити", filetypes=FILE_TYPES)
        if not path:
            return
        try:
            MyEditor.instance().load(path)
        except (OSError, ValueError) as error:
            messagebox.showerror("Помилка", f"Не вдалося відкрити файл:\n{error}", parent=self.root)
        self.on_paint()

    def on_save(self):
        path = filedialog.asksaveasfilename(parent=self.root, title="Зберегти як",
                                            defaultextension=".csv", filetypes=FILE_TYPES)
        if not path:
            return
        try:
            MyEditor.instance().save(path)
        except OSError as error:
            messagebox.showerror("Помилка", f"Не вдалося зберегти файл:\n{error}", parent=self.root)

    def on_table_toggle(self):
        if self.table.is_open():
            self.table.close()
        else:
            self.table.open()
        self.table_visible.set(self.table.is_open())

    def on_table_select(self, index):
        MyEditor.instance().select(index)
        self.on_paint()

    def on_table_delete(self, index):
        MyEditor.instance().delete(index)
        self.on_paint()

    def on_table_close(self):
        self.table_visible.set(False)
        MyEditor.instance().select(None)
        self.on_paint()

    def on_about(self):
        messagebox.showinfo("Про програму", "Lab5\nГрафічний редактор об'єктів з таблицею\nСпано А. О., ІМ-52")

    def on_lb_down(self, event):
        MyEditor.instance().on_lb_down(self.canvas, event.x, event.y)

    def on_lb_up(self, event):
        MyEditor.instance().on_lb_up(self.canvas, event.x, event.y)

    def on_mouse_move(self, event):
        MyEditor.instance().on_mouse_move(self.canvas, event.x, event.y)

    def on_paint(self, event=None):
        MyEditor.instance().on_paint(self.canvas)


def main():
    root = tk.Tk()
    MainWindow(root)
    root.mainloop()


if __name__ == "__main__":
    main()
