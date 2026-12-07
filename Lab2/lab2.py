import tkinter as tk
from tkinter import messagebox

from shape_editor import ShapeObjectsEditor


class MainWindow:
    def __init__(self, root):
        self.root = root
        self.root.geometry("800x560")
        self.editor = ShapeObjectsEditor()

        self.canvas = tk.Canvas(self.root, bg="white", highlightthickness=0)
        self.canvas.pack(fill=tk.BOTH, expand=True)
        self.canvas.bind("<ButtonPress-1>", self.on_lb_down)
        self.canvas.bind("<ButtonRelease-1>", self.on_lb_up)
        self.canvas.bind("<Motion>", self.on_mouse_move)
        self.canvas.bind("<Configure>", self.on_paint)

        self._create_menu()
        self.set_title(None)

    def _create_menu(self):
        menu = tk.Menu(self.root)

        file_menu = tk.Menu(menu, tearoff=0)
        file_menu.add_command(label="Вихід", command=self.root.destroy)
        menu.add_cascade(label="Файл", menu=file_menu)

        objects_menu = tk.Menu(menu, tearoff=0)
        objects_menu.add_command(label="Крапка", command=self.on_point)
        objects_menu.add_command(label="Лінія", command=self.on_line)
        objects_menu.add_command(label="Прямокутник", command=self.on_rect)
        objects_menu.add_command(label="Еліпс", command=self.on_ellipse)
        menu.add_cascade(label="Об'єкти", menu=objects_menu)

        help_menu = tk.Menu(menu, tearoff=0)
        help_menu.add_command(label="Про програму", command=self.on_about)
        menu.add_cascade(label="Довідка", menu=help_menu)

        self.root.config(menu=menu)

    def set_title(self, shape_name):
        if shape_name:
            self.root.title(f"Lab2 - {shape_name}")
        else:
            self.root.title("Lab2")

    def on_point(self):
        self.editor.start_point_editor()
        self.set_title("Крапка")

    def on_line(self):
        self.editor.start_line_editor()
        self.set_title("Лінія")

    def on_rect(self):
        self.editor.start_rect_editor()
        self.set_title("Прямокутник")

    def on_ellipse(self):
        self.editor.start_ellipse_editor()
        self.set_title("Еліпс")

    def on_about(self):
        messagebox.showinfo("Про програму", "Lab2\nГрафічний редактор об'єктів\nСпано А. О., ІМ-52")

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
