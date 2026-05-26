"""
ui/widgets.py — Single responsibility: reusable animated widgets.
"""
import math
from PyQt6.QtWidgets import QWidget, QLabel, QPushButton, QGraphicsDropShadowEffect
from PyQt6.QtCore import (Qt, QTimer, QPropertyAnimation, QEasingCurve,
                           pyqtProperty, QPointF, QRectF)
from PyQt6.QtGui import (QPainter, QColor, QPen, QFont, QLinearGradient,
                          QRadialGradient, QPainterPath, QBrush)


# ── Animated glow effect helper ──────────────────────────────────────────────
def glow(widget, color="#00D4FF", radius=20):
    fx = QGraphicsDropShadowEffect()
    fx.setBlurRadius(radius)
    fx.setColor(QColor(color))
    fx.setOffset(0, 0)
    widget.setGraphicsEffect(fx)


# ── Heartbeat / ECG line widget ───────────────────────────────────────────────
class HeartbeatWidget(QWidget):
    """Animated ECG pulse line drawn with QPainter."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumHeight(80)
        self._offset = 0.0
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._tick)
        self._timer.start(16)  # ~60 fps

    def _tick(self):
        self._offset = (self._offset + 2.0) % self.width()
        self.update()

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        w, h = self.width(), self.height()
        mid = h / 2

        # gradient pen
        grad = QLinearGradient(0, 0, w, 0)
        grad.setColorAt(0.0, QColor(255, 105, 180, 0))
        grad.setColorAt(0.4, QColor(255, 105, 180, 200))
        grad.setColorAt(0.6, QColor(255, 20, 147, 255))
        grad.setColorAt(1.0, QColor(255, 105, 180, 0))
        pen = QPen(QBrush(grad), 2)
        p.setPen(pen)

        # Real ECG shape: flat-flat-up-sharp-down-up-flat repeated
        # One cycle = 120px wide
        cycle = 120
        amp   = h * 0.38

        def ecg_y(rx):
            pos = rx % cycle
            if pos < 30:                    # flat baseline
                return mid
            elif pos < 38:                  # small P wave (gentle bump)
                t = (pos - 30) / 8
                return mid - math.sin(t * math.pi) * amp * 0.15
            elif pos < 46:                  # return to baseline
                return mid
            elif pos < 50:                  # sharp Q dip
                t = (pos - 46) / 4
                return mid + t * amp * 0.25
            elif pos < 54:                  # sharp R spike up
                t = (pos - 50) / 4
                return mid + amp * 0.25 - t * amp * 1.25
            elif pos < 58:                  # sharp S dip
                t = (pos - 54) / 4
                return mid - amp + t * amp * 1.1
            elif pos < 64:                  # return to baseline
                t = (pos - 58) / 6
                return mid + amp * 0.1 - t * amp * 0.1
            elif pos < 90:                  # T wave (smooth bump)
                t = (pos - 64) / 26
                return mid - math.sin(t * math.pi) * amp * 0.3
            else:                           # flat
                return mid

        path = QPainterPath()
        path.moveTo(0, mid)
        for x in range(0, w, 2):
            rx = (x + int(self._offset)) % (cycle * 3)
            y  = ecg_y(rx)
            path.lineTo(x, y)
        p.drawPath(path)
        p.end()


# ── Particle background ───────────────────────────────────────────────────────
class ParticleWidget(QWidget):
    """Floating connected-dot particle background."""

    def __init__(self, parent=None, n=60):
        super().__init__(parent)
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        import random
        self._particles = [
            [random.random(), random.random(),
             (random.random() - 0.5) * 0.0008,
             (random.random() - 0.5) * 0.0008]
            for _ in range(n)
        ]
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._tick)
        self._timer.start(16)

    def _tick(self):
        for p in self._particles:
            p[0] = (p[0] + p[2]) % 1.0
            p[1] = (p[1] + p[3]) % 1.0
        self.update()

    def paintEvent(self, _):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        w, h = self.width(), self.height()
        pts = [(p[0] * w, p[1] * h) for p in self._particles]

        # draw connections
        pen = QPen(QColor(255, 105, 180, 30))
        pen.setWidth(1)
        painter.setPen(pen)
        for i, (x1, y1) in enumerate(pts):
            for x2, y2 in pts[i+1:]:
                dist = math.hypot(x2 - x1, y2 - y1)
                if dist < 120:
                    alpha = int(60 * (1 - dist / 120))
                    painter.setPen(QPen(QColor(255, 105, 180, alpha), 1))
                    painter.drawLine(int(x1), int(y1), int(x2), int(y2))

        # draw dots
        painter.setPen(Qt.PenStyle.NoPen)
        for x, y in pts:
            painter.setBrush(QColor(255, 105, 180, 160))
            painter.drawEllipse(QPointF(x, y), 2, 2)
        painter.end()


# ── Radial progress ring ──────────────────────────────────────────────────────
class RadialRing(QWidget):
    """Animated arc ring showing a confidence percentage."""

    def __init__(self, label: str, color: str, parent=None):
        super().__init__(parent)
        self.setFixedSize(130, 130)
        self._label = label
        self._color = QColor(color)
        self._value = 0.0      # 0.0 – 1.0
        self._display = 0.0    # animated display value

        self._anim_timer = QTimer(self)
        self._anim_timer.timeout.connect(self._animate)

    def set_value(self, v: float):
        self._value = max(0.0, min(1.0, v))
        self._display = 0.0
        self._anim_timer.start(16)

    def _animate(self):
        self._display += (self._value - self._display) * 0.08
        if abs(self._display - self._value) < 0.002:
            self._display = self._value
            self._anim_timer.stop()
        self.update()

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        rect = QRectF(10, 10, 110, 110)

        # background ring
        p.setPen(QPen(QColor(30, 58, 110), 10, Qt.PenStyle.SolidLine,
                      Qt.PenCapStyle.RoundCap))
        p.drawArc(rect, 0, 360 * 16)

        # value arc
        pen = QPen(self._color, 10, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap)
        p.setPen(pen)
        span = int(self._display * 360 * 16)
        p.drawArc(rect, 90 * 16, -span)

        # percentage text
        p.setPen(QPen(QColor(255, 255, 255)))
        p.setFont(QFont('Segoe UI', 14, QFont.Weight.Bold))
        p.drawText(rect, Qt.AlignmentFlag.AlignCenter,
                   f"{int(self._display * 100)}%")

        # label below
        label_rect = QRectF(0, 115, 130, 20)
        p.setFont(QFont('Segoe UI', 9))
        p.setPen(QPen(QColor(160, 180, 220)))
        p.drawText(label_rect, Qt.AlignmentFlag.AlignCenter, self._label)
        p.end()


# ── Glowing modality card ─────────────────────────────────────────────────────
class ModalityCard(QWidget):
    """Clickable card with hover glow animation."""

    clicked = __import__('PyQt6.QtCore', fromlist=['pyqtSignal']).pyqtSignal(str)

    def __init__(self, title: str, icon: str, desc: str, color: str, parent=None):
        super().__init__(parent)
        self.setObjectName('card')
        self.setFixedSize(200, 220)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self._title = title
        self._icon  = icon
        self._desc  = desc
        self._color = QColor(color)
        self._glow  = 0.0
        self._hover = False

        self._timer = QTimer(self)
        self._timer.timeout.connect(self._animate_glow)

        # shadow
        fx = QGraphicsDropShadowEffect()
        fx.setBlurRadius(0)
        fx.setColor(QColor(color))
        fx.setOffset(0, 0)
        self._fx = fx
        self.setGraphicsEffect(fx)

    def enterEvent(self, _):
        self._hover = True
        self._timer.start(16)

    def leaveEvent(self, _):
        self._hover = False
        self._timer.start(16)

    def _animate_glow(self):
        target = 30.0 if self._hover else 0.0
        self._glow += (target - self._glow) * 0.15
        self._fx.setBlurRadius(self._glow)
        self.update()
        if abs(self._glow - target) < 0.5:
            self._glow = target
            self._timer.stop()

    def mousePressEvent(self, _):
        self.clicked.emit(self._title)

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        w, h = self.width(), self.height()

        # background
        p.setBrush(QBrush(QColor(10, 22, 40)))
        border_color = self._color if self._hover else QColor(30, 58, 110)
        p.setPen(QPen(border_color, 1.5))
        p.drawRoundedRect(1, 1, w - 2, h - 2, 14, 14)

        # icon — top 45% of card
        icon_size = max(20, int(h * 0.22))
        p.setFont(QFont('Segoe UI', icon_size))
        p.setPen(QPen(self._color))
        p.drawText(QRectF(0, h * 0.08, w, h * 0.40),
                   Qt.AlignmentFlag.AlignCenter, self._icon)

        # title — middle band
        p.setFont(QFont('Segoe UI', max(9, int(h * 0.09)), QFont.Weight.Bold))
        p.setPen(QPen(QColor(224, 232, 255)))
        p.drawText(QRectF(0, h * 0.52, w, h * 0.22),
                   Qt.AlignmentFlag.AlignCenter, self._title)

        # desc — bottom band
        p.setFont(QFont('Segoe UI', max(7, int(h * 0.07))))
        p.setPen(QPen(QColor(90, 122, 181)))
        p.drawText(QRectF(6, h * 0.72, w - 12, h * 0.24),
                   Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignTop |
                   Qt.TextFlag.TextWordWrap, self._desc)
        p.end()


# ── Drop zone widget ──────────────────────────────────────────────────────────
class DropZone(QWidget):
    """Drag-and-drop image zone with animated border."""

    file_dropped = __import__('PyQt6.QtCore', fromlist=['pyqtSignal']).pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName('dropzone')
        self.setAcceptDrops(True)
        self.setMinimumSize(340, 260)
        self._active = False
        self._dash_offset = 0
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._tick)
        self._timer.start(40)

    def _tick(self):
        self._dash_offset = (self._dash_offset + 1) % 20
        self.update()

    def dragEnterEvent(self, e):
        if e.mimeData().hasUrls():
            self._active = True
            e.acceptProposedAction()

    def dragLeaveEvent(self, _):
        self._active = False

    def dropEvent(self, e):
        self._active = False
        urls = e.mimeData().urls()
        if urls:
            path = urls[0].toLocalFile()
            if path.lower().endswith(('.png', '.jpg', '.jpeg', '.bmp')):
                self.file_dropped.emit(path)

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        w, h = self.width(), self.height()

        p.setBrush(QBrush(QColor(8, 15, 34)))
        color = QColor(255, 105, 180) if self._active else QColor(74, 16, 64)
        pen = QPen(color, 2, Qt.PenStyle.DashLine)
        pen.setDashOffset(self._dash_offset)
        p.setPen(pen)
        p.drawRoundedRect(2, 2, w - 4, h - 4, 16, 16)

        # icon + text
        p.setFont(QFont('Segoe UI', 32))
        p.setPen(QPen(QColor(255, 105, 180, 180)))
        p.drawText(QRectF(0, h * 0.2, w, 60), Qt.AlignmentFlag.AlignCenter, '📂')

        p.setFont(QFont('Segoe UI', 13, QFont.Weight.Bold))
        p.setPen(QPen(QColor(224, 232, 255)))
        p.drawText(QRectF(0, h * 0.52, w, 30), Qt.AlignmentFlag.AlignCenter,
                   'Drop image here')

        p.setFont(QFont('Segoe UI', 10))
        p.setPen(QPen(QColor(90, 122, 181)))
        p.drawText(QRectF(0, h * 0.64, w, 24), Qt.AlignmentFlag.AlignCenter,
                   'or use the Upload button below')
        p.end()

    def _reset(self):
        self._active = False
        self.update()


# ── Fade-in page transition ───────────────────────────────────────────────────
class FadeWidget(QWidget):
    """Wraps any widget with a fade-in animation on show."""

    def __init__(self, child: QWidget, parent=None):
        super().__init__(parent)
        self._opacity = 0.0
        child.setParent(self)
        self._child = child
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._fade)

    def show_animated(self):
        self._opacity = 0.0
        self._timer.start(16)
        self.show()

    def _fade(self):
        self._opacity = min(1.0, self._opacity + 0.06)
        self.setWindowOpacity(self._opacity)
        if self._opacity >= 1.0:
            self._timer.stop()

    def resizeEvent(self, e):
        self._child.resize(self.size())
        super().resizeEvent(e)
