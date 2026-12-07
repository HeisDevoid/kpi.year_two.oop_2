import tkinter as tk
from tkinter import messagebox

from shape_editor import ShapeObjectsEditor
from toolbar import Toolbar


class MainWindow:
    def __init__(self, root):
        self.root = root
        self.root.title("Lab3")
        self.root.geometry("800x560")
        self.editor = ShapeObjectsEditor()
        self.current = None
        self.marks = {}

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
        file_menu.add_command(label="Вихід", command=self.root.destroy)
        menu.add_cascade(label="Файл", menu=file_menu)

        objects_menu = tk.Menu(menu, tearoff=0, postcommand=self.on_init_menu_popup)
        for key, label, command in (
            ("point", "Крапка", self.on_point),
            ("line", "Лінія", self.on_line),
            ("rect", "Прямокутник", self.on_rect),
            ("ellipse", "Еліпс", self.on_ellipse),
        ):
            self.marks[key] = tk.BooleanVar(value=False)
            objects_menu.add_checkbutton(label=label, variable=self.marks[key], command=command)
        menu.add_cascade(label="Об'єкти", menu=objects_menu)

        help_menu = tk.Menu(menu, tearoff=0)
        help_menu.add_command(label="Про програму", command=self.on_about)
        menu.add_cascade(label="Довідка", menu=help_menu)

        self.root.config(menu=menu)

    def _create_toolbar(self):
        self.toolbar = Toolbar(self.root)
        self.toolbar.add_button("point", "point.png", "Крапка", self.on_point)
        self.toolbar.add_button("line", "line.png", "Лінія", self.on_line)
        self.toolbar.add_button("rect", "rect.png", "Прямокутник", self.on_rect)
        self.toolbar.add_button("ellipse", "ellipse.png", "Еліпс", self.on_ellipse)

    def on_init_menu_popup(self):
        for key, mark in self.marks.items():
            mark.set(key == self.current)

    def select(self, key):
        self.current = key
        self.toolbar.press(key)

    def on_point(self):
        self.editor.start_point_editor()
        self.select("point")

    def on_line(self):
        self.editor.start_line_editor()
        self.select("line")

    def on_rect(self):
        self.editor.start_rect_editor()
        self.select("rect")

    def on_ellipse(self):
        self.editor.start_ellipse_editor()
        self.select("ellipse")

    def on_about(self):
        messagebox.showinfo("Про програму", "Lab3\nГрафічний редактор об'єктів з Toolbar\nСпано А. О., ІМ-52")

    def on_lb_down(self, event):
        self.editor.on_lb_down(self.canvas, event.x, event.y)

    def on_lb_up(self, event):
        self.editor.on_lb_up(self.canvas, event.x, event.y)

    def on_mouse_move(self, event):
        self.editor.on_mouse_move(self.canvas, event.x, event.y)

    def on_paint(self, event=None):
        self.editor.on_paint(self.canvas)


def main():
    root = tk.Tk()
    MainWindow(root)
    root.mainloop()


if __name__ == "__main__":
    main()
