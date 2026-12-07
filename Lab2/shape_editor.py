from editor import EllipseEditor, LineEditor, PointEditor, RectEditor


class ShapeObjectsEditor:
    def __init__(self):
        self.editor = None

    def start_point_editor(self):
        self.editor = PointEditor()

    def start_line_editor(self):
        self.editor = LineEditor()

    def start_rect_editor(self):
        self.editor = RectEditor()

    def start_ellipse_editor(self):
        self.editor = EllipseEditor()

    def on_lb_down(self, canvas, x, y):
        if self.editor:
            self.editor.on_lb_down(canvas, x, y)

    def on_lb_up(self, canvas, x, y):
        if self.editor:
            self.editor.on_lb_up(canvas, x, y)

    def on_mouse_move(self, canvas, x, y):
        if self.editor:
            self.editor.on_mouse_move(canvas, x, y)

    def on_paint(self, canvas):
        if self.editor:
            self.editor.on_paint(canvas)
