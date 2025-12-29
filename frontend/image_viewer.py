# from PyQt5.QtWidgets import QLabel
# from PyQt5.QtCore import Qt
# from PyQt5.QtGui import QPixmap, QImage

# class ImageViewer(QLabel):
#     def __init__(self):
#         super().__init__()
#         self.setAlignment(Qt.AlignCenter)

#         self.base_pixmap = None
#         self.zoom_factor = 1.0
#         self.fit_factor = 1.0   # new

#         self.setFixedSize(600, 600)
#         self.setStyleSheet("border: 1px solid gray")

#     def set_image(self, image):
#         h, w = image.shape
#         qimg = QImage(image.data, w, h, w, QImage.Format_Grayscale8)
#         self.base_pixmap = QPixmap.fromImage(qimg)

#         # FIT IMAGE TO VIEWER FIRST
#         self.fit_factor = min(
#             self.width() / self.base_pixmap.width(),
#             self.height() / self.base_pixmap.height()
#         )

#         self.zoom_factor = 1.0
#         self.update_view()

#     def set_zoom(self, value):
#         self.zoom_factor = value / 100.0
#         self.update_view()

#     def update_view(self):
#         if not self.base_pixmap:
#             return

#         scale = self.fit_factor * self.zoom_factor

#         scaled = self.base_pixmap.scaled(
#             self.base_pixmap.size() * scale,
#             Qt.KeepAspectRatio,
#             Qt.SmoothTransformation
#         )

#         self.setPixmap(scaled)


















from PyQt5.QtWidgets import QLabel
from PyQt5.QtCore import Qt, QPoint, pyqtSignal
from PyQt5.QtGui import QPixmap, QImage, QPainter, QPen


class ImageViewer(QLabel):

    # 🔴 Signal to send two points to MainWindow
    points_selected = pyqtSignal(QPoint, QPoint)

    def __init__(self):
        super().__init__()
        self.setAlignment(Qt.AlignCenter)

        self.base_pixmap = None
        self.display_pixmap = None

        self.zoom_factor = 1.0
        self.fit_factor = 1.0

        self.points = []

        self.setFixedSize(600, 600)
        self.setStyleSheet("border: 1px solid gray")

    # -----------------------------
    # SET IMAGE
    # -----------------------------
    def set_image(self, image):
        h, w = image.shape
        qimg = QImage(image.data, w, h, w, QImage.Format_Grayscale8)
        self.base_pixmap = QPixmap.fromImage(qimg)

        # Fit image to viewer
        self.fit_factor = min(
            self.width() / self.base_pixmap.width(),
            self.height() / self.base_pixmap.height()
        )

        self.zoom_factor = 1.0
        self.points.clear()
        self.update_view()

    # -----------------------------
    # ZOOM
    # -----------------------------
    def set_zoom(self, value):
        self.zoom_factor = value / 100.0
        self.update_view()

    # -----------------------------
    # UPDATE VIEW
    # -----------------------------
    def update_view(self):
        if not self.base_pixmap:
            return

        scale = self.fit_factor * self.zoom_factor

        self.display_pixmap = self.base_pixmap.scaled(
            self.base_pixmap.size() * scale,
            Qt.KeepAspectRatio,
            Qt.SmoothTransformation
        )

        self.setPixmap(self.display_pixmap)

    # -----------------------------
    # MOUSE CLICK HANDLING
    # -----------------------------
    def mousePressEvent(self, event):
        if not self.display_pixmap:
            return

        if event.button() == Qt.LeftButton:
            self.points.append(event.pos())

            if len(self.points) == 2:
                self.draw_line(self.points[0], self.points[1])

                # 🔴 send points to MainWindow
                self.points_selected.emit(self.points[0], self.points[1])

                self.points.clear()

    # -----------------------------
    # DRAW MEASUREMENT LINE
    # -----------------------------
    def draw_line(self, p1, p2):
        pix = self.display_pixmap.copy()
        painter = QPainter(pix)
        pen = QPen(Qt.red, 2)
        painter.setPen(pen)
        painter.drawLine(p1, p2)
        painter.end()

        self.setPixmap(pix)
