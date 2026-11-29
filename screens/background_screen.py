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
    QDialogButtonBox, QInputDialog, QMessageBox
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

        for path in sorted(BACKGROUNDS_DIR.glob('*.png')):
            if path.is_file():
                self.add_background_choice(path.name)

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

        if not filename:
            return

        cropped_image = self.crop_image(filename)

        if cropped_image is None:
            return

        destination = self.request_background_name(filename)

        if destination is None:
            return

        if self.save_background(cropped_image, destination):
            self.add_background_choice(destination.name)

    def save_background(self, cropped_image, destination):
        if cropped_image.save(str(destination), 'PNG'):
            return True

        QMessageBox.warning(self, 'Import failed', 'Could not save background')
        return False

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

        if dialog.exec() == QDialog.DialogCode.Accepted:
            return preview.pixmap()

        return None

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

    def request_background_name(self, source):
        suggested_name = Path(source).stem

        while True:
            name, accepted = QInputDialog.getText(
                self, 'Name your background', 'Background name:', text=suggested_name
            )
            if not accepted:
                return None

            name = name.strip().removesuffix('.png').strip()
            suggested_name = name

            if not self.is_valid_background_name(name):
                QMessageBox.warning(self, 'Invalid name', 'Enter a valid filename.')
                continue

            destination = BACKGROUNDS_DIR / f'{name}.png'

            if self.background_name_exists(destination):
                QMessageBox.warning(
                    self, 'Name already exists', 'Choose different name'
                )
                continue

            return destination

    def is_valid_background_name(self, name):
        invalid_characters = '<>:"/\\|?'

        reserved_names = {
            'CON', 'PRN', 'AUX', 'NUL',
            *(f'COM{number}' for number in range(1, 10)),
            *(f'LPT{number}' for number in range(1, 10)),
        }

        return (
            bool(name)
            and not name.endswith('.')
            and name.split('.')[0].upper() not in reserved_names
            and not any(character in invalid_characters for character in name)
            and not any(ord(character) < 32 for character in name)
        )

    def background_name_exists(self, destination):
        return any(
            path.stem.casefold() == destination.stem.casefold()
            for path in destination.parent.iterdir()
        )



