import tkinter as tk
from tkinter import messagebox

from my_editor import MyEditor
from shape import CubeShape, EllipseShape, LineOOShape, LineShape, PointShape, RectShape
from toolbar import Toolbar

TOOLS = (
    ("point", "Крапка", "point.png", PointShape),
    ("line", "Лінія", "line.png", LineShape),
    ("rect", "Прямокутник", "rect.png", RectShape),
    ("ellipse", "Еліпс", "ellipse.png", EllipseShape),
    ("lineoo", "Лінія з кружечками", "lineoo.png", LineOOShape),
    ("cube", "Куб", "cube.png", CubeShape),
)

editor = MyEditor()


class MainWindow:
    def __init__(self, root):
        self.root = root
        self.root.title("Lab4")
        self.root.geometry("800x560")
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
        for key, label, icon, shape_class in TOOLS:
            self.marks[key] = tk.BooleanVar(value=False)
            objects_menu.add_checkbutton(label=label, variable=self.marks[key],
                                         command=lambda k=key, c=shape_class: self.on_tool(k, c))
        menu.add_cascade(label="Об'єкти", menu=objects_menu)

        help_menu = tk.Menu(menu, tearoff=0)
        help_menu.add_command(label="Про програму", command=self.on_about)
        menu.add_cascade(label="Довідка", menu=help_menu)

        self.root.config(menu=menu)

    def _create_toolbar(self):
        self.toolbar = Toolbar(self.root)
        for key, label, icon, shape_class in TOOLS:
            self.toolbar.add_button(key, icon, label, lambda k=key, c=shape_class: self.on_tool(k, c))

    def on_init_menu_popup(self):
        for key, mark in self.marks.items():
            mark.set(key == self.current)

    def on_tool(self, key, shape_class):
        editor.start(shape_class())
        self.current = key
        self.toolbar.press(key)

    def on_about(self):
        messagebox.showinfo("Про програму", "Lab4\nГрафічний редактор об'єктів\nСпано А. О., ІМ-52")

    def on_lb_down(self, event):
        editor.on_lb_down(self.canvas, event.x, event.y)

    def on_lb_up(self, event):
        editor.on_lb_up(self.canvas, event.x, event.y)

    def on_mouse_move(self, event):
        editor.on_mouse_move(self.canvas, event.x, event.y)

    def on_paint(self, event=None):
        editor.on_paint(self.canvas)


def main():
    root = tk.Tk()
    MainWindow(root)
    root.mainloop()


if __name__ == "__main__":
    main()
