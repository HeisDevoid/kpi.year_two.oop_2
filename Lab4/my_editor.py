from shape import RUBBER_TAG

N = 126


class MyEditor:
    def __init__(self):
        self.shapes = [None] * N
        self.count = 0
        self.current = None
        self.x0 = 0
        self.y0 = 0
        self.pressed = False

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
            self.shapes[self.count] = self.current
            self.count += 1
            self.current = self.current.new()
        self.on_paint(canvas)

    def on_paint(self, canvas):
        canvas.delete("all")
        for i in range(self.count):
            self.shapes[i].show(canvas)
