from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QLabel

class CropPreview(QLabel):
    def __init__(self, image, width, height):
        super().__init__()
        self.image = image
        self.setFixedSize(width, height)
        self.crop_x = (image.width() - width) // 2
        self.crop_y = (image.height() - height) // 2
        self.update_preview()

    def update_preview(self):
        self.setPixmap(self.image.copy(
            self.crop_x, self.crop_y, self.width(), self.height()
        ))

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.last_position = event.position().toPoint()

    def mouseMoveEvent(self, event):
        if event.buttons() & Qt.MouseButton.LeftButton:
            position = event.position().toPoint()
            delta = position - self.last_position
            self.last_position = position

            max_x = self.image.width() - self.width()
            max_y = self.image.height() - self.height()
            self.crop_x = max(0, min(self.crop_x - delta.x(), max_x))
            self.crop_y = max(0, min(self.crop_y - delta.y(), max_y))
            self.update_preview()