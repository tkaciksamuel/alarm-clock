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
    QDialog
)

ICONS_DIR = Path(__file__).resolve().parent.parent / 'icons'
BACKGROUNDS_DIR = Path(__file__).resolve().parent.parent / 'backgrounds'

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
            Qt.TransformationMode.SmoothTransformation,
        )

        x = (scaled.width() - width) // 2
        y = (scaled.height() - height) // 2

        dialog = QDialog(self)
        dialog.setWindowTitle('Crop background')
        layout = QVBoxLayout(dialog)
        preview = QLabel()
        preview.setPixmap(scaled.copy(x, y, width, height))
        layout.addWidget(preview)
        dialog.exec()

