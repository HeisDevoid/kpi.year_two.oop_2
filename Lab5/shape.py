from abc import ABC, abstractmethod

POINT_RADIUS = 2
RECT_FILL = "#80d0ff"
RUBBER_COLOR = "black"
RUBBER_DASH = (4, 4)
RUBBER_TAG = "rubber"


class Shape(ABC):
    types = {}
    name = ""
    icon = ""
    outline = "black"
    fill = ""

    def __init_subclass__(cls, **kwargs):
        super().__init_subclass__(**kwargs)
        if "name" in cls.__dict__:
            Shape.types[cls.name] = cls

    @staticmethod
    def create(name):
        if name not in Shape.types:
            raise ValueError(f"невідомий тип об'єкта: {name}")
        return Shape.types[name]()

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

    def set_by_drag(self, x0, y0, x, y):
        self.set(x0, y0, x, y)

    def bounds(self):
        return min(self.x1, self.x2), min(self.y1, self.y2), max(self.x1, self.x2), max(self.y1, self.y2)

    def new(self):
        return type(self)()

    def pen(self, rubber):
        if rubber:
            return {"outline": RUBBER_COLOR, "fill": "", "dash": RUBBER_DASH, "tags": RUBBER_TAG}
        return {"outline": self.outline, "fill": self.fill}

    @abstractmethod
    def show(self, canvas, rubber=False):
        pass


class PointShape(Shape):
    name = "Крапка"
    icon = "point.png"
    fill = "black"

    def set_by_drag(self, x0, y0, x, y):
        self.set(x, y, x, y)

    def show(self, canvas, rubber=False):
        if rubber:
            return
        r = POINT_RADIUS
        canvas.create_oval(self.x1 - r, self.y1 - r, self.x1 + r, self.y1 + r, **self.pen(rubber))


class LineShape(Shape):
    name = "Лінія"
    icon = "line.png"

    def show(self, canvas, rubber=False):
        pen = self.pen(rubber)
        canvas.create_line(self.x1, self.y1, self.x2, self.y2,
                           fill=pen["outline"], dash=pen.get("dash"), tags=pen.get("tags"))


class RectShape(Shape):
    name = "Прямокутник"
    icon = "rect.png"
    fill = RECT_FILL

    def show(self, canvas, rubber=False):
        canvas.create_rectangle(self.x1, self.y1, self.x2, self.y2, **self.pen(rubber))


class EllipseShape(Shape):
    name = "Еліпс"
    icon = "ellipse.png"
    fill = "white"

    def set_by_drag(self, x0, y0, x, y):
        self.set(2 * x0 - x, 2 * y0 - y, x, y)

    def show(self, canvas, rubber=False):
        canvas.create_oval(self.x1, self.y1, self.x2, self.y2, **self.pen(rubber))


class LineOOShape(LineShape, EllipseShape):
    name = "Лінія з кружечками"
    icon = "lineoo.png"
    outline = "#1a237e"
    fill = "#ffca28"
    radius = 7

    def set_by_drag(self, x0, y0, x, y):
        self.set(x0, y0, x, y)

    def show(self, canvas, rubber=False):
        x1, y1, x2, y2 = self.x1, self.y1, self.x2, self.y2
        LineShape.show(self, canvas, rubber)
        r = self.radius
        for x, y in ((x1, y1), (x2, y2)):
            self.set(x - r, y - r, x + r, y + r)
            EllipseShape.show(self, canvas, rubber)
        self.set(x1, y1, x2, y2)


class CubeShape(LineShape, RectShape):
    name = "Куб"
    icon = "cube.png"
    outline = "#2e7d32"
    fill = ""

    def show(self, canvas, rubber=False):
        x1, y1, x2, y2 = self.x1, self.y1, self.x2, self.y2
        left, top, right, bottom = self.bounds()
        d = min(right - left, bottom - top) // 3
        front = (left, top + d, right - d, bottom)
        back = (left + d, top, right, bottom - d)

        self.set(*back)
        RectShape.show(self, canvas, rubber)
        for x, y in ((front[0], front[1]), (front[2], front[1]), (front[0], front[3]), (front[2], front[3])):
            self.set(x, y, x + d, y - d)
            LineShape.show(self, canvas, rubber)
        self.set(*front)
        RectShape.show(self, canvas, rubber)

        self.set(x1, y1, x2, y2)
