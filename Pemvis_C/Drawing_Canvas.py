import sys
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QPushButton,
    QVBoxLayout, QHBoxLayout, QLabel, QSlider, QMessageBox
)
from PySide6.QtCore import Qt, QPoint
from PySide6.QtGui import QPainter, QPen, QColor


# ===== CANVAS =====
class Canvas(QWidget):
    def __init__(self):
        super().__init__()
        self.setMinimumHeight(250)

        # BACKGROUND PUTIH 
        self.setAutoFillBackground(True)
        palette = self.palette()
        palette.setColor(self.backgroundRole(), QColor("white"))
        self.setPalette(palette)

        self.lines = []
        self.current_line = []
        self.drawing = False
        self.brush_size = 5
        self.color = QColor("black")

    def set_color(self, color):
        self.color = color

    def set_brush_size(self, size):
        self.brush_size = size

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.drawing = True
            self.current_line = [(event.position().toPoint(), self.color, self.brush_size)]

    def mouseMoveEvent(self, event):
        if self.drawing:
            point = event.position().toPoint()
            self.current_line.append((point, self.color, self.brush_size))
            self.update()

            parent = self.parent()
            if parent and hasattr(parent, "update_status"):
                parent.update_status(point)

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.drawing = False
            self.lines.append(self.current_line)

    def mouseDoubleClickEvent(self, event):
        self.clear_canvas()

    def clear_canvas(self):
        self.lines = []
        self.current_line = []
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        for line in self.lines:
            for i in range(len(line) - 1):
                p1, color, size = line[i]
                p2, _, _ = line[i + 1]
                pen = QPen(color, size, Qt.SolidLine, Qt.RoundCap)
                painter.setPen(pen)
                painter.drawLine(p1, p2)

        for i in range(len(self.current_line) - 1):
            p1, color, size = self.current_line[i]
            p2, _, _ = self.current_line[i + 1]
            pen = QPen(color, size, Qt.SolidLine, Qt.RoundCap)
            painter.setPen(pen)
            painter.drawLine(p1, p2)


# ===== MAIN WINDOW =====
class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Drawing Canvas")
        self.setGeometry(100, 100, 700, 400)

        # canvas
        self.canvas = Canvas()

        # ===== WARNA =====
        color_layout = QHBoxLayout()
        label_color = QLabel("Warna:")

        colors = [
            QColor("black"),
            QColor("red"),
            QColor("green"),
            QColor("blue")
        ]

        for c in colors:
            btn = QPushButton()
            btn.setFixedSize(25, 25)
            btn.setStyleSheet(f"""
                background-color: {c.name()};
                border-radius: 12px;
                border: 1px solid black;
            """)
            btn.clicked.connect(lambda _, col=c: self.canvas.set_color(col))
            color_layout.addWidget(btn)

        # ===== SLIDER =====
        self.slider = QSlider(Qt.Horizontal)
        self.slider.setRange(1, 20)
        self.slider.setValue(5)
        self.slider.valueChanged.connect(self.change_brush)

        self.label_size = QLabel("5px")

        # ===== BUTTON CLEAR =====
        self.btn_clear = QPushButton("Clear")
        self.btn_clear.clicked.connect(self.confirm_clear)

        # ===== STATUS =====
        self.status = QLabel("X: 0 | Y: 0")

        # ===== LAYOUT =====
        top_layout = QHBoxLayout()
        top_layout.addWidget(label_color)
        top_layout.addLayout(color_layout)
        top_layout.addWidget(QLabel("Ukuran:"))
        top_layout.addWidget(self.slider)
        top_layout.addWidget(self.label_size)
        top_layout.addStretch()
        top_layout.addWidget(self.btn_clear)

        main_layout = QVBoxLayout()
        main_layout.addLayout(top_layout)
        main_layout.addWidget(self.canvas)
        main_layout.addWidget(self.status)

        container = QWidget()
        container.setLayout(main_layout)
        self.setCentralWidget(container)

    def change_brush(self, value):
        self.canvas.set_brush_size(value)
        self.label_size.setText(f"{value}px")

    def confirm_clear(self):
        reply = QMessageBox.question(
            self,
            "Konfirmasi",
            "Yakin ingin menghapus gambar?",
            QMessageBox.Yes | QMessageBox.No
        )

        if reply == QMessageBox.Yes:
            self.canvas.clear_canvas()

    def update_status(self, point: QPoint):
        self.status.setText(f"X: {point.x()} | Y: {point.y()}")


# ===== RUN =====
if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())