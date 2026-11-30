from PyQt6.QtGui import QPainter, QPixmap
from PyQt6.QtWidgets import QStackedWidget

class WallpaperStack(QStackedWidget):
    def __init__(self):
        super().__init__()
        self.wallpaper = QPixmap()
        self.currentChanged.connect(self.update)

    def set_wallpaper(self, image_path):
        self.wallpaper = QPixmap(str(image_path))
        self.update()

    def paintEvent(self, event):
        super().paintEvent(event)

        if self.wallpaper.isNull():
            return

        painter = QPainter(self)
        painter.drawPixmap(self.rect(), self.wallpaper)
        painter.end()

