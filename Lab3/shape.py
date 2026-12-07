from abc import ABC, abstractmethod

POINT_RADIUS = 2
RECT_FILL = "#80d0ff"


class Shape(ABC):
    def __init__(self):
        self.x1 = 0
        self.y1 = 0
        self.x2 = 0
        self.y2 = 0

    def set(self, x1, y1, x2, y2):
        self.x1 = x1
        self.y1 = y1
        self.x2 = x2
        self.y2 = y2

    @abstractmethod
    def show(self, canvas):
        pass


class PointShape(Shape):
    def show(self, canvas):
        r = POINT_RADIUS
        canvas.create_oval(self.x1 - r, self.y1 - r, self.x1 + r, self.y1 + r, outline="black", fill="black")


class LineShape(Shape):
    def show(self, canvas):
        canvas.create_line(self.x1, self.y1, self.x2, self.y2, fill="black")


class RectShape(Shape):
    def show(self, canvas):
        canvas.create_rectangle(self.x1, self.y1, self.x2, self.y2, outline="black", fill=RECT_FILL)


class EllipseShape(Shape):
    def show(self, canvas):
        canvas.create_oval(self.x1, self.y1, self.x2, self.y2, outline="black", fill="white")
