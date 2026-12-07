"""Native side view of the approved Android orientation-guide.js animation."""
import math
from PySide6.QtCore import QElapsedTimer, QPointF, QRectF, QTimer, Qt
from PySide6.QtGui import QColor, QPainter, QPen, QPolygonF
from PySide6.QtWidgets import QWidget


class OrientationGuide(QWidget):
    """Pitch about the tail, then hold the nose upright beside the fixed target."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedHeight(154)
        self.clock = QElapsedTimer()
        self.timer = QTimer(self)
        self.timer.setInterval(32)
        self.timer.timeout.connect(self.update)
        self.hide()

    def guide(self, requested):
        if not requested:
            self.timer.stop()
            self.hide()
        elif self.isHidden():
            self.clock.start()
            self.show()
            self.timer.start()

    @staticmethod
    def draw_aircraft(painter, origin, angle):
        theta = math.radians(angle)
        cosine, sine = math.cos(theta), math.sin(theta)
        faces = []

        def project(x, y, z):
            along = (x + 76) * cosine - y * sine
            up = (x + 76) * sine + y * cosine + 12
            return QPointF(origin + along * .91 + z * .39, 207 - up * .92 - along * .12 + z * .16), z - along * .16 + up * .1

        def face(points, color):
            vertices = [project(*point) for point in points]
            faces.append((sum(depth for _, depth in vertices) / len(vertices),
                          QPolygonF([point for point, _ in vertices]), color))

        def box(x, end, y, top, z, back, lid, side):
            face([(x,y,z),(end,y,z),(end,top,z),(x,top,z)], "#8d9aac")
            face([(x,y,back),(end,y,back),(end,top,back),(x,top,back)], side)
            face([(x,top,z),(end,top,z),(end,top,back),(x,top,back)], lid)
            face([(end,y,z),(end,y,back),(end,top,back),(end,top,z)], "#a4b0c0")
            face([(x,y,z),(x,y,back),(x,top,back),(x,top,z)], "#b7c1cd")

        for x in (-58, 58):
            for z in (-54, 54):
                box(x-6,x+6,2,9,min(z,z/3),max(z,z/3),"#bdc8d4","#8799af")
                box(x-9,x+9,6,20,z-9,z+9,"#647b96","#50657f")
                face([(x-29,22,z-3),(x+28,22,z-3),(x+31,22,z+3),(x-29,22,z+3)], "#344a66")
        box(-68,52,3,32,-20,20,"#edf1f5","#b8c4d2")
        box(-39,33,32,35,-17,17,"#d7e0e9","#a8b5c6")
        box(53,74,-3,17,-12,12,"#6a7d95","#314761")
        face([(74,1,-8),(74,13,-8),(74,13,8),(74,1,8)], "#3178c4")
        box(-51,-44,-8,3,12,22,"#9caec2","#71849c")
        painter.setPen(QPen(QColor("#60728a"), .6))
        for _, polygon, color in sorted(faces, key=lambda f: f[0]):
            painter.setBrush(QColor(color))
            painter.drawPolygon(polygon)
        painter.setBrush(QColor("#9dd0ed"))
        painter.drawEllipse(project(75,7,0)[0], 3, 3)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.fillRect(self.rect(), QColor("#f0f5f4"))
        scale = min(self.width() / 640, self.height() / 225)
        painter.translate((self.width() - 640*scale) / 2, (self.height() - 225*scale) / 2)
        painter.scale(scale, scale)
        painter.setPen(QPen(QColor("#b1c5c3"), 2))
        for x in (0, 320):
            painter.setBrush(QColor("#c0cad6"))
            painter.drawPolygon(QPolygonF([QPointF(x+24,195), QPointF(x+247,195),
                                           QPointF(x+294,218), QPointF(x+65,218)]))
            painter.drawLine(QPointF(x+36,204), QPointF(x+265,204))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawLine(QPointF(320,20), QPointF(320,208))
        painter.setPen(QPen(QColor("#3477c8"), 2))
        painter.drawArc(QRectF(19,94,200,200), 3*16, 85*16)
        painter.drawText(QPointF(194,95), "90°")
        elapsed = self.clock.elapsed() if self.clock.isValid() else 0
        t = min(1.0, max(0.0, (elapsed - 700) / 2500))
        self.draw_aircraft(painter,119,90*t*t*(3-2*t))
        self.draw_aircraft(painter,439,90)
        if t == 1:
            self.timer.stop()
