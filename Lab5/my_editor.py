import csv
from functools import cache

from shape import RUBBER_TAG, Shape

N = 126
HEADER = ("Назва", "x1", "y1", "x2", "y2")
HIGHLIGHT_COLOR = "red"


class MyEditor:
    @staticmethod
    @cache
    def instance():
        return MyEditor()

    def __init__(self):
        self.shapes = [None] * N
        self.count = 0
        self.current = None
        self.selected = None
        self.listeners = []
        self.x0 = 0
        self.y0 = 0
        self.pressed = False

    def add_listener(self, listener):
        self.listeners.append(listener)

    def notify(self):
        rows = self.rows()
        for listener in self.listeners:
            listener(rows)

    def rows(self):
        result = []
        for i in range(self.count):
            shape = self.shapes[i]
            result.append((shape.name, shape.x1, shape.y1, shape.x2, shape.y2))
        return result

    def start(self, shape):
        self.current = shape
        self.pressed = False

    def on_lb_down(self, canvas, x, y):
        if self.current is None:
            return
        self.x0 = x
        self.y0 = y
        self.pressed = True

    def on_mouse_move(self, canvas, x, y):
        if not self.pressed:
            return
        canvas.delete(RUBBER_TAG)
        self.current.set_by_drag(self.x0, self.y0, x, y)
        self.current.show(canvas, rubber=True)

    def on_lb_up(self, canvas, x, y):
        if not self.pressed:
            return
        self.pressed = False
        canvas.delete(RUBBER_TAG)
        if self.count < N:
            self.current.set_by_drag(self.x0, self.y0, x, y)
            self.add(self.current)
            self.current = self.current.new()
            self.notify()
        self.on_paint(canvas)

    def on_paint(self, canvas):
        canvas.delete("all")
        for i in range(self.count):
            self.shapes[i].show(canvas)
        if self.selected is not None:
            x1, y1, x2, y2 = self.shapes[self.selected].bounds()
            canvas.create_rectangle(x1 - 5, y1 - 5, x2 + 5, y2 + 5, outline=HIGHLIGHT_COLOR, width=2, dash=(6, 3))

    def add(self, shape):
        if self.count >= N:
            return False
        self.shapes[self.count] = shape
        self.count += 1
        return True

    def select(self, index):
        if index is not None and 0 <= index < self.count:
            self.selected = index
        else:
            self.selected = None

    def delete(self, index):
        if not 0 <= index < self.count:
            return
        for i in range(index, self.count - 1):
            self.shapes[i] = self.shapes[i + 1]
        self.count -= 1
        self.shapes[self.count] = None
        self.selected = None
        self.notify()

    def clear(self):
        self.shapes = [None] * N
        self.count = 0
        self.selected = None
        self.notify()

    def save(self, path):
        with open(path, "w", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)
            writer.writerow(HEADER)
            writer.writerows(self.rows())

    def load(self, path):
        loaded = []
        with open(path, newline="", encoding="utf-8") as file:
            reader = csv.reader(file)
            next(reader, None)
            for row in reader:
                if not row:
                    continue
                if len(row) != len(HEADER):
                    raise ValueError(f"неправильний рядок: {row}")
                shape = Shape.create(row[0])
                shape.set(*(int(value) for value in row[1:]))
                loaded.append(shape)
        self.shapes = [None] * N
        self.count = 0
        self.selected = None
        for shape in loaded[:N]:
            self.add(shape)
        self.notify()
