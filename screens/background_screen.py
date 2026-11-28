from pathlib import Path

from PyQt6.QtCore import Qt, pyqtSignal, QSize
from PyQt6.QtGui import QFont, QIcon, QPixmap
from PyQt6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QPushButton,
    QLabel,
    QRadioButton,
    QButtonGroup,
    QFileDialog,
    QDialog,
    QDialogButtonBox
)

ICONS_DIR = Path(__file__).resolve().parent.parent / 'icons'
BACKGROUNDS_DIR = Path(__file__).resolve().parent.parent / 'backgrounds'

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


class BackgroundScreen(QWidget):
    back_requested = pyqtSignal()

    def __init__(self):
        super().__init__()

        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(30,10,30,30)

        self.header_layout = QHBoxLayout()
        self.layout.addLayout(self.header_layout)

        self.back_button = QPushButton()
        self.configure_back_button()

        self.screen_title = QLabel('BACKGROUNDS')
        self.configure_screen_title()

        self.background_group = QButtonGroup(self)
        self.configure_background_choices()

        self.layout.addStretch()

        self.import_button = QPushButton('+ Import')
        self.import_button.clicked.connect(self.import_background)
        self.layout.addWidget(self.import_button)

    def configure_back_button(self):
        self.back_button.setIcon(QIcon(str(ICONS_DIR / 'back.svg')))
        self.back_button.setIconSize(QSize(28,28))
        self.back_button.setFixedSize(40,40)
        self.back_button.setStyleSheet(
            'QPushButton { border: none; background: transparent; padding: 0px; }'
        )

        self.back_button.setToolTip('Back')
        self.back_button.setAccessibleName('Back')
        self.back_button.clicked.connect(self.back_requested.emit)

        self.header_layout.addWidget(self.back_button)

    def configure_screen_title(self):
        title_font = QFont()
        title_font.setPointSize(12)
        title_font.setBold(True)

        self.screen_title.setFont(title_font)
        self.screen_title.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.header_layout.addWidget(self.screen_title, 1)
        self.header_layout.addSpacing(40)

    def configure_background_choices(self):
        for filename in ('default.jpg', 'smoking.jpg', 'spiral.jpg'):
            self.add_background_choice(filename)

        self.set_selected_background('default.jpg')

    def add_background_choice(self, filename):
        display_name = Path(filename).stem.capitalize()
        button = QRadioButton(display_name)
        button.setProperty('background', filename)

        self.background_group.addButton(button)
        self.layout.insertWidget(len(self.background_group.buttons()), button)


    def get_selected_background(self):
        return self.background_group.checkedButton().property('background')

    def set_selected_background(self, filename):
        for button in self.background_group.buttons():
            if button.property('background') == filename:
                button.setChecked(True)
                break

    def import_background(self):
        filename = self.choose_image_file()
        if filename:
            self.crop_image(filename)

    def choose_image_file(self):
        filename, _ = QFileDialog.getOpenFileName(
            self, 'Import background', '', 'Images (*.png *.jpeg *.jpg)'
        )
        return filename

    def crop_image(self, filename):
        image = QPixmap(filename)

        if image.isNull():
            return

        width, height = 240, 420
        scaled = image.scaled(
            width, height,
            Qt.AspectRatioMode.KeepAspectRatioByExpanding,
            Qt.TransformationMode.SmoothTransformation
        )

        dialog = QDialog(self)
        dialog.setWindowTitle('Crop background')
        layout = QVBoxLayout(dialog)
        preview = CropPreview(scaled, width, height)
        layout.addWidget(preview)
        layout.addLayout(self.create_crop_buttons(dialog))
        dialog.setFixedSize(dialog.sizeHint())
        dialog.exec()

    def create_crop_buttons(self, dialog):
        row = QHBoxLayout()

        cancel_button = QPushButton('Cancel')
        cancel_button.clicked.connect(dialog.reject)
        row.addWidget(cancel_button)

        row.addStretch()

        ok_button = QPushButton('OK')
        ok_button.setDefault(True)
        ok_button.clicked.connect(dialog.accept)
        row.addWidget(ok_button)

        return row


