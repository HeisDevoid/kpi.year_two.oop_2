from abc import ABC, abstractmethod

from shape import EllipseShape, LineShape, PointShape, RectShape

N = 126
RUBBER_COLOR = "blue"
RUBBER_TAG = "rubber"


class Editor(ABC):
    @abstractmethod
    def on_lb_down(self, canvas, x, y):
        pass

    @abstractmethod
    def on_lb_up(self, canvas, x, y):
        pass

    @abstractmethod
    def on_mouse_move(self, canvas, x, y):
        pass

    @abstractmethod
    def on_paint(self, canvas):
        pass


class ShapeEditor(Editor):
    shapes = [None] * N
    count = 0

    def __init__(self):
        self.x0 = 0
        self.y0 = 0
        self.pressed = False

    def on_lb_down(self, canvas, x, y):
        self.x0 = x
        self.y0 = y
        self.pressed = True

    def on_mouse_move(self, canvas, x, y):
        if not self.pressed:
            return
        canvas.delete(RUBBER_TAG)
        self.show_rubber(canvas, *self.get_coords(x, y))

    def on_lb_up(self, canvas, x, y):
        if not self.pressed:
            return
        self.pressed = False
        canvas.delete(RUBBER_TAG)
        if ShapeEditor.count < N:
            shape = self.create_shape()
            shape.set(*self.get_coords(x, y))
            ShapeEditor.shapes[ShapeEditor.count] = shape
            ShapeEditor.count += 1
        self.on_paint(canvas)

    def on_paint(self, canvas):
        canvas.delete("all")
        for i in range(ShapeEditor.count):
            ShapeEditor.shapes[i].show(canvas)

    def get_coords(self, x, y):
        return self.x0, self.y0, x, y

    def show_rubber(self, canvas, x1, y1, x2, y2):
        pass

    @abstractmethod
    def create_shape(self):
        pass


class PointEditor(ShapeEditor):
    def create_shape(self):
        return PointShape()

    def get_coords(self, x, y):
        return x, y, x, y


class LineEditor(ShapeEditor):
    def create_shape(self):
        return LineShape()

    def show_rubber(self, canvas, x1, y1, x2, y2):
        canvas.create_line(x1, y1, x2, y2, fill=RUBBER_COLOR, tags=RUBBER_TAG)


class RectEditor(ShapeEditor):
    def create_shape(self):
        return RectShape()

    def show_rubber(self, canvas, x1, y1, x2, y2):
        canvas.create_rectangle(x1, y1, x2, y2, outline=RUBBER_COLOR, tags=RUBBER_TAG)


class EllipseEditor(ShapeEditor):
    def create_shape(self):
        return EllipseShape()

    def get_coords(self, x, y):
        return 2 * self.x0 - x, 2 * self.y0 - y, x, y

    def show_rubber(self, canvas, x1, y1, x2, y2):
        canvas.create_oval(x1, y1, x2, y2, outline=RUBBER_COLOR, tags=RUBBER_TAG)
