from PyQt6.QtCore import QRect, Qt
from PyQt6.QtGui import QColor, QFont, QMouseEvent, QPainter, QPaintEvent, QPen, QPixmap
from PyQt6.QtWidgets import QWidget

from statuses import MISSING, Status

DEFAULT_SPLIT_RATIO = 0.5
HANDLE_RADIUS = 16
MIN_WIDGET_WIDTH = 480
MIN_WIDGET_HEIGHT = 320


class SplitImageWidget(QWidget):
    def __init__(self) -> None:
        super().__init__()
        self._before_pixmap: QPixmap | Status = MISSING
        self._after_pixmap: QPixmap | Status = MISSING
        self._split_ratio = DEFAULT_SPLIT_RATIO
        self._is_dragging = False

        self.setMinimumSize(MIN_WIDGET_WIDTH, MIN_WIDGET_HEIGHT)
        self.setCursor(Qt.CursorShape.SplitHCursor)

    def set_images(self, before_bytes: bytes, after_bytes: bytes) -> None:
        before = QPixmap()
        before.loadFromData(before_bytes)

        after = QPixmap()
        after.loadFromData(after_bytes)

        self._before_pixmap = before
        self._after_pixmap = after
        self.update()

    def paintEvent(self, event: QPaintEvent | None) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)

        painter.fillRect(self.rect(), QColor(24, 26, 32))

        if not isinstance(self._before_pixmap, QPixmap) or not isinstance(self._after_pixmap, QPixmap):
            painter.setPen(QColor(180, 180, 180))
            painter.drawText(self.rect(), Qt.AlignmentFlag.AlignCenter, "Загрузка предпросмотра...")
            return

        if self._before_pixmap.isNull() or self._after_pixmap.isNull():
            return

        target_rect = self._calculate_fit_rect(self._before_pixmap.width(), self._before_pixmap.height())
        split_x = target_rect.left() + round(target_rect.width() * self._split_ratio)

        painter.save()
        left_clip = QRect(target_rect.left(), target_rect.top(), split_x - target_rect.left(), target_rect.height())
        painter.setClipRect(left_clip)
        painter.drawPixmap(target_rect, self._before_pixmap)
        painter.restore()

        painter.save()
        right_clip = QRect(split_x, target_rect.top(), target_rect.right() - split_x + 1, target_rect.height())
        painter.setClipRect(right_clip)
        painter.drawPixmap(target_rect, self._after_pixmap)
        painter.restore()

        self._draw_badges(painter, target_rect)
        self._draw_divider(painter, target_rect, split_x)

    def mousePressEvent(self, event: QMouseEvent | None) -> None:
        if event is None or event.button() != Qt.MouseButton.LeftButton:
            return
        self._is_dragging = True
        self._update_split_from_x(int(event.position().x()))

    def mouseMoveEvent(self, event: QMouseEvent | None) -> None:
        if event is None or not self._is_dragging:
            return
        self._update_split_from_x(int(event.position().x()))

    def mouseReleaseEvent(self, event: QMouseEvent | None) -> None:
        if event is not None and event.button() == Qt.MouseButton.LeftButton:
            self._is_dragging = False

    def _calculate_fit_rect(self, img_w: int, img_h: int) -> QRect:
        margin = 12
        avail_w = max(1, self.width() - margin * 2)
        avail_h = max(1, self.height() - margin * 2)

        scale = min(avail_w / img_w, avail_h / img_h)
        draw_w = max(1, round(img_w * scale))
        draw_h = max(1, round(img_h * scale))

        left = (self.width() - draw_w) // 2
        top = (self.height() - draw_h) // 2
        return QRect(left, top, draw_w, draw_h)

    def _update_split_from_x(self, mouse_x: int) -> None:
        if not isinstance(self._before_pixmap, QPixmap) or self._before_pixmap.isNull():
            return

        target_rect = self._calculate_fit_rect(self._before_pixmap.width(), self._before_pixmap.height())
        if target_rect.width() <= 0:
            return

        ratio = (mouse_x - target_rect.left()) / target_rect.width()
        self._split_ratio = max(0.0, min(1.0, ratio))
        self.update()

    @staticmethod
    def _draw_badges(painter: QPainter, target_rect: QRect) -> None:
        font = QFont()
        font.setBold(True)
        font.setPointSize(9)
        painter.setFont(font)

        badge_w = 64
        badge_h = 24
        pad = 10

        before_rect = QRect(target_rect.left() + pad, target_rect.top() + pad, badge_w, badge_h)
        painter.fillRect(before_rect, QColor(0, 0, 0, 160))
        painter.setPen(QColor(255, 255, 255))
        painter.drawText(before_rect, Qt.AlignmentFlag.AlignCenter, "ДО")

        after_rect = QRect(target_rect.right() - badge_w - pad, target_rect.top() + pad, badge_w, badge_h)
        painter.fillRect(after_rect, QColor(0, 0, 0, 160))
        painter.setPen(QColor(136, 192, 208))
        painter.drawText(after_rect, Qt.AlignmentFlag.AlignCenter, "ПОСЛЕ")

    @staticmethod
    def _draw_divider(painter: QPainter, target_rect: QRect, split_x: int) -> None:
        pen = QPen(QColor(255, 255, 255, 230), 2)
        painter.setPen(pen)
        painter.drawLine(split_x, target_rect.top(), split_x, target_rect.bottom())

        center_y = target_rect.center().y()
        painter.setBrush(QColor(30, 34, 42, 235))
        painter.drawEllipse(split_x - HANDLE_RADIUS, center_y - HANDLE_RADIUS, HANDLE_RADIUS * 2, HANDLE_RADIUS * 2)

        painter.setPen(QColor(255, 255, 255))
        handle_rect = QRect(split_x - HANDLE_RADIUS, center_y - HANDLE_RADIUS, HANDLE_RADIUS * 2, HANDLE_RADIUS * 2)
        painter.drawText(handle_rect, Qt.AlignmentFlag.AlignCenter, "⇄")
