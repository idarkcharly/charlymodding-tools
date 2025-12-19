import sys
import os
import json

from PyQt6.QtWidgets import (
    QApplication,
    QWidget,
    QLabel,
    QVBoxLayout,
    QHBoxLayout,
    QSpinBox,
    QPushButton,
    QFileDialog,
    QLineEdit,
)
from PyQt6.QtGui import QPixmap, QImage
from PyQt6.QtCore import QTimer, Qt


class ItemAnimator(QWidget):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Minecraft Item Animator (.mcmeta)")
        self.resize(320, 380)

        # Estado
        self.image = None
        self.png_path = None
        self.frame_width = 0
        self.frame_height = 0
        self.total_frames = 0
        self.current_frame = 0
        self.frametime = 2  # ticks

        # Preview
        self.label = QLabel("Cargar un PNG vertical")
        self.label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Frametime
        self.spin = QSpinBox()
        self.spin.setRange(1, 20)
        self.spin.setValue(self.frametime)
        self.spin.valueChanged.connect(self.update_frametime)

        # Item name
        self.item_name_input = QLineEdit("item_name")
        self.item_name_input.setPlaceholderText("Nombre del item (sin .png)")

        # Botones
        self.btn_load = QPushButton("Cargar PNG")
        self.btn_load.clicked.connect(self.load_png)

        self.btn_export = QPushButton("Exportar .png.mcmeta")
        self.btn_export.clicked.connect(self.export_mcmeta)

        # Layout
        h = QHBoxLayout()
        h.addWidget(QLabel("Frametime (ticks):"))
        h.addWidget(self.spin)

        layout = QVBoxLayout()
        layout.addWidget(self.label)
        layout.addLayout(h)
        layout.addWidget(QLabel("Nombre del item:"))
        layout.addWidget(self.item_name_input)
        layout.addWidget(self.btn_load)
        layout.addWidget(self.btn_export)

        self.setLayout(layout)

        # Timer animación
        self.timer = QTimer()
        self.timer.timeout.connect(self.next_frame)

    # ----------------------------
    # Cargar PNG
    # ----------------------------
    def load_png(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Seleccionar PNG", "", "PNG Files (*.png)"
        )

        if not path:
            return

        image = QImage(path)
        if image.isNull():
            self.label.setText("Error al cargar la imagen")
            return

        width = image.width()
        height = image.height()

        # Reglas de validación:
        # ancho = tamaño del frame
        # alto = ancho * número de frames
        if height % width != 0:
            self.image = None
            self.label.setText(
                "PNG inválido\n"
                "El alto debe ser múltiplo del ancho\n"
                f"{width} x {height}"
            )
            return

        self.png_path = path
        self.image = image
        self.frame_width = width
        self.frame_height = width
        self.total_frames = height // width
        self.current_frame = 0

        self.update_display()
        self.timer.start(self.frametime * 50)

    # ----------------------------
    # Animación
    # ----------------------------
    def update_frametime(self, value):
        self.frametime = value
        if self.timer.isActive():
            self.timer.setInterval(self.frametime * 50)

    def get_frame_pixmap(self):
        y = self.current_frame * self.frame_height
        frame = self.image.copy(0, y, self.frame_width, self.frame_height)
        pixmap = QPixmap.fromImage(frame)

        # Escalar para caber dentro del preview fijo
        return pixmap.scaled(
            self.label.width(),
            self.label.height(),
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.FastTransformation,
        )

    def update_display(self):
        if self.image:
            self.label.setPixmap(self.get_frame_pixmap())

    def next_frame(self):
        if not self.image:
            return

        self.current_frame = (self.current_frame + 1) % self.total_frames
        self.update_display()

    # ----------------------------
    # Exportar mcmeta
    # ----------------------------
    def export_mcmeta(self):
        if not self.png_path or not self.image:
            self.label.setText("Primero carga un PNG válido")
            return

        item_name = self.item_name_input.text().strip() or "item_name"

        mcmeta = {
            "animation": {
                "frametime": self.frametime,
                "frames": list(range(self.total_frames)),
            }
        }

        folder = os.path.dirname(self.png_path)
        save_path = os.path.join(folder, f"{item_name}.png.mcmeta")

        with open(save_path, "w", encoding="utf-8") as f:
            json.dump(mcmeta, f, indent=2)

        self.label.setText("Exportado:\n" f"{os.path.basename(save_path)}")


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = ItemAnimator()
    window.show()
    sys.exit(app.exec())
