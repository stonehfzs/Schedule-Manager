from PyQt6.QtWidgets import QDialog, QVBoxLayout, QLabel, QLineEdit, QPushButton, QHBoxLayout
from PyQt6.QtGui import QColor, QPainter, QConicalGradient
from PyQt6.QtCore import Qt, QRectF, pyqtSignal, QPointF
import math
from .components import AnimatedComboBox

class ColorWheel(QPushButton):
    colorSelected = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedSize(150, 150)
        self.setCursor(Qt.CursorShape.CrossCursor)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        rect = QRectF(self.rect()).adjusted(5, 5, -5, -5)
        center = rect.center()
        radius = rect.width() / 2

        gradient = QConicalGradient(center, 0)
        for i in range(361):
            color = QColor.fromHsv(i, 255, 255)
            gradient.setColorAt(i / 360.0, color)
        
        painter.setBrush(gradient)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawEllipse(center, radius, radius)
        
        # 黑色蒙版形成环形
        painter.setBrush(QColor(30, 30, 50))
        painter.drawEllipse(center, radius * 0.7, radius * 0.7)

    def mousePressEvent(self, event):
        self.pickColor(event.position())

    def mouseMoveEvent(self, event):
        if event.buttons() & Qt.MouseButton.LeftButton:
            self.pickColor(event.position())

    def pickColor(self, pos):
        center = QPointF(self.width() / 2, self.height() / 2)
        diff = pos - center
        angle = math.degrees(math.atan2(-diff.y(), diff.x()))
        if angle < 0: angle += 360
        
        # 确保 Hue 在 0-359 范围内
        hue = int(angle) % 360
        color = QColor.fromHsv(hue, 200, 255)
        self.colorSelected.emit(color.name())

class ConfigDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("设置")
        self.setFixedSize(380, 550)
        if parent:
            self.setStyleSheet(parent.styleSheet())
        layout = QVBoxLayout(self)
        
        layout.addWidget(QLabel("GitHub Access Token:"))
        self.token_input = QLineEdit()
        self.token_input.setPlaceholderText("ghp_xxxxxxxxxxxx")
        layout.addWidget(self.token_input)
        
        layout.addWidget(QLabel("Gist ID (可选):"))
        self.gist_id_input = QLineEdit()
        self.gist_id_input.setPlaceholderText("留空则自动创建")
        layout.addWidget(self.gist_id_input)
        
        layout.addWidget(QLabel("全局主题:"))
        self.theme_combo = AnimatedComboBox(["暗夜蓝 (默认)", "霓虹粉", "荧光绿", "黑客帝国"])
        layout.addWidget(self.theme_combo)
        
        layout.addWidget(QLabel("窗口置顶:"))
        self.ontop_check = AnimatedComboBox(["正常模式", "总在最前"])
        layout.addWidget(self.ontop_check)

        layout.addWidget(QLabel("日期字体预览色 (Hex):"))
        color_layout = QHBoxLayout()
        self.title_color_input = QLineEdit()
        self.title_color_input.setPlaceholderText("点击取色环或手动输入")
        color_layout.addWidget(self.title_color_input)
        
        self.wheel = ColorWheel()
        self.wheel.colorSelected.connect(self.title_color_input.setText)
        
        wheel_container = QVBoxLayout()
        wheel_container.setAlignment(Qt.AlignmentFlag.AlignCenter)
        wheel_container.addWidget(self.wheel)
        
        layout.addLayout(color_layout)
        layout.addLayout(wheel_container)
        
        self.save_btn = QPushButton("保存配置")
        self.save_btn.setObjectName("ActionBtn")
        self.save_btn.clicked.connect(self.accept)
        layout.addStretch()
        layout.addWidget(self.save_btn)
