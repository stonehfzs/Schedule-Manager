from PyQt6.QtWidgets import QWidget, QPushButton, QMenu, QHBoxLayout, QTimeEdit, QLabel, QVBoxLayout, QLineEdit
from PyQt6.QtGui import QPainter, QColor, QAction, QFont, QPen, QBrush
from PyQt6.QtCore import Qt, QPoint, pyqtProperty, pyqtSignal, QPropertyAnimation, QEasingCurve, QTime, QRectF, QPointF
import math

class AnalogTimePicker(QWidget):
    timeChanged = pyqtSignal(QTime)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowFlags(Qt.WindowType.Popup | Qt.WindowType.FramelessWindowHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setFixedSize(280, 420)
        self.current_time = QTime.currentTime()
        self.picking_hour = True
        self._anim_value = 0
        self.is_dragging = False
        self.accent_color = "#ef233c" # 默认颜色

        # 底部输入布局
        self.root_layout = QVBoxLayout(self)
        self.root_layout.setContentsMargins(15, 120, 15, 20)
        self.root_layout.addStretch()
        
        self.input_box = QLineEdit()
        self.input_box.setPlaceholderText("HH:mm")
        self.input_box.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.input_box.setStyleSheet("""
            QLineEdit {
                background: rgba(0, 0, 0, 0.5);
                border: 1px solid rgba(255, 255, 255, 0.2);
                border-radius: 12px;
                padding: 10px;
                color: #ffffff;
                font-family: 'Consolas';
                font-size: 18px;
                font-weight: bold;
            }
            QLineEdit:focus { border: 1px solid #ef233c; }
        """)
        self.input_box.setText(self.current_time.toString("HH:mm"))
        self.input_box.textChanged.connect(self.on_text_input)
        
        confirm_btn = QPushButton("确定时间")
        confirm_btn.setObjectName("ActionBtn")
        confirm_btn.clicked.connect(self.final_confirm)
        confirm_btn.setStyleSheet("""
            QPushButton {
                background: #ef233c;
                color: white;
                border-radius: 10px;
                padding: 8px;
                font-weight: bold;
                margin-top: 10px;
            }
            QPushButton:hover { background: #d90429; }
        """)
        
        self.root_layout.addWidget(self.input_box)
        self.root_layout.addWidget(confirm_btn)
        
    def on_text_input(self, text):
        t = QTime.fromString(text, "HH:mm")
        if t.isValid():
            self.current_time = t
            self.update()

    def final_confirm(self):
        self.timeChanged.emit(self.current_time)
        self.hide()

    @pyqtProperty(float)
    def anim_value(self): return self._anim_value
    @anim_value.setter
    def anim_value(self, v):
        self._anim_value = v
        self.update()

    def show_at(self, pos):
        self.move(pos)
        self.show()
        self.input_box.setText(self.current_time.toString("HH:mm"))
        self.picking_hour = True
        self.ani = QPropertyAnimation(self, b"anim_value")
        self.ani.setDuration(300)
        self.ani.setStartValue(0.0)
        self.ani.setEndValue(1.0)
        self.ani.start()

    def paintEvent(self, e):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        rect = self.rect().adjusted(5, 5, -5, -5)
        painter.setBrush(QColor(22, 23, 40, int(255 * self._anim_value)))
        painter.setPen(QPen(QColor(255, 255, 255, 30), 1))
        painter.drawRoundedRect(QRectF(rect), 24, 24)
        
        # 表盘位置
        center = QPointF(self.width()/2, 175)
        radius = 90
        
        # 顶部视图切换按钮
        painter.setFont(QFont("Microsoft YaHei", 12, QFont.Weight.Bold))
        h_col = QColor(self.accent_color) if self.picking_hour else QColor(255,255,255,100)
        m_col = QColor(self.accent_color) if not self.picking_hour else QColor(255,255,255,100)
        
        painter.setPen(h_col)
        painter.drawText(QRectF(50, 25, 80, 40), Qt.AlignmentFlag.AlignCenter, self.current_time.toString("HH"))
        painter.setPen(QColor(255,255,255,100))
        painter.drawText(QRectF(130, 25, 20, 40), Qt.AlignmentFlag.AlignCenter, ":")
        painter.setPen(m_col)
        painter.drawText(QRectF(150, 25, 80, 40), Qt.AlignmentFlag.AlignCenter, self.current_time.toString("mm"))

        # 绘制视图提示
        hint_text = "● 小时选择" if self.picking_hour else "● 分钟选择"
        painter.setFont(QFont("Microsoft YaHei", 9))
        painter.setPen(QColor(141, 153, 174, 180))
        painter.drawText(QRectF(0, 55, self.width(), 20), Qt.AlignmentFlag.AlignCenter, hint_text)

        # 绘制表盘内部阴影/圆环
        painter.setBrush(QColor(0, 0, 0, 60))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawEllipse(center, radius + 15, radius + 15)

        # 绘制刻度
        max_val = 12 if self.picking_hour else 60
        for i in range(12):
            val = i * (max_val // 12)
            if self.picking_hour and val == 0: val = 12
            angle = i * 30 - 90
            rad = math.radians(angle)
            tx = center.x() + radius * math.cos(rad)
            ty = center.y() + radius * math.sin(rad)
            
            is_active = False
            if self.picking_hour: is_active = (self.current_time.hour() % 12 == val % 12)
            else: is_active = (abs(self.current_time.minute() - val) < 3)

            if is_active:
                painter.setBrush(QColor(self.accent_color))
                painter.setPen(Qt.PenStyle.NoPen)
                painter.drawEllipse(QPointF(tx, ty), 14, 14)
                painter.setPen(QColor(255, 255, 255))
                painter.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
            else:
                painter.setPen(QColor(255, 255, 255, 120))
                painter.setFont(QFont("Segoe UI", 8))

            painter.drawText(QRectF(tx-15, ty-15, 30, 30), Qt.AlignmentFlag.AlignCenter, str(val))

        # 绘制指针
        angle = (self.current_time.hour() % 12 * 30) if self.picking_hour else (self.current_time.minute() * 6)
        rad = math.radians(angle - 90)
        px = center.x() + (radius - 10) * math.cos(rad)
        py = center.y() + (radius - 10) * math.sin(rad)
        
        painter.setPen(QPen(QColor(self.accent_color), 2))
        painter.drawLine(center, QPointF(px, py))
        painter.setBrush(QColor(self.accent_color))
        painter.drawEllipse(center, 4, 4)
        painter.drawEllipse(QPointF(px, py), 12, 12)

    def handle_input(self, pos):
        center = QPointF(self.width()/2, 175)
        diff = pos - center
        angle = math.degrees(math.atan2(diff.y(), diff.x())) + 90
        if angle < 0: angle += 360
        
        if self.picking_hour:
            hour = int((angle + 15) // 30) % 12
            if hour == 0: hour = 12
            # 简单逻辑：点击上部代表上午，下部代表下午，或根据当前时间保持AM/PM
            is_pm = self.current_time.hour() >= 12
            new_hour = hour + (12 if is_pm and hour != 12 else 0)
            if not is_pm and hour == 12: new_hour = 0
            self.current_time = QTime(new_hour, self.current_time.minute())
        else:
            minute = int((angle + 3) // 6) % 60
            self.current_time = QTime(self.current_time.hour(), minute)
            
        self.input_box.blockSignals(True)
        self.input_box.setText(self.current_time.toString("HH:mm"))
        self.input_box.blockSignals(False)
        self.update()

    def mousePressEvent(self, e):
        # 统一使用 QPointF 进行计算，避免类型不匹配
        pos_f = QPointF(e.position()) if hasattr(e, 'position') else QPointF(e.pos())
        center = QPointF(self.width()/2, 175)
        
        if (pos_f - center).manhattanLength() < 120:
            self.is_dragging = True
            self.handle_input(pos_f)
            
        # 切换小时/分钟视图的区域点击
        if QRectF(50, 25, 80, 40).contains(pos_f): 
            self.picking_hour = True
            self.update()
        if QRectF(150, 25, 80, 40).contains(pos_f): 
            self.picking_hour = False
            self.update()

    def mouseMoveEvent(self, e):
        if self.is_dragging:
            pos_f = QPointF(e.position()) if hasattr(e, 'position') else QPointF(e.pos())
            self.handle_input(pos_f)

    def mouseReleaseEvent(self, e):
        self.is_dragging = False

class TimeRangeSelector(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(10)

        self.start_btn = QPushButton()
        self.end_btn = QPushButton()
        
        now = QTime.currentTime()
        self.start_time = QTime(now.hour(), now.minute())
        self.end_time = self.start_time.addSecs(3600)
        
        self.update_buttons()
        
        self.picker = AnalogTimePicker(self)
        self.update_styles()
        
        self.start_btn.clicked.connect(lambda: self.open_picker('start'))
        self.end_btn.clicked.connect(lambda: self.open_picker('end'))
        
        layout.addWidget(QLabel("🕒"), 0)
        layout.addWidget(self.start_btn, 1)
        sep = QLabel("至")
        sep.setStyleSheet("color: #8d99ae; font-weight: bold;")
        layout.addWidget(sep, 0)
        layout.addWidget(self.end_btn, 1)

    def update_styles(self):
        style = f"""
            QPushButton {{
                background: rgba(0, 0, 0, 0.3);
                border: 1px solid rgba(255, 255, 255, 0.1);
                border-radius: 8px;
                padding: 8px;
                color: #edf2f4;
                font-weight: bold;
                font-size: 14px;
                min-width: 90px;
            }}
            QPushButton:hover {{
                border: 1px solid {self.picker.accent_color};
                background: rgba(0, 0, 0, 0.5);
            }}
        """
        self.start_btn.setStyleSheet(style)
        self.end_btn.setStyleSheet(style)

    def update_buttons(self):
        self.start_btn.setText(self.start_time.toString("HH:mm"))
        self.end_btn.setText(self.end_time.toString("HH:mm"))

    def open_picker(self, mode):
        self.active_mode = mode
        initial_time = self.start_time if mode == 'start' else self.end_time
        self.picker.current_time = initial_time
        self.picker.timeChanged.disconnect() if self.picker.receivers(self.picker.timeChanged) > 0 else None
        self.picker.timeChanged.connect(self.on_time_picked)
        
        target_btn = self.start_btn if mode == 'start' else self.end_btn
        self.picker.show_at(target_btn.mapToGlobal(QPoint(0, target_btn.height() + 5)))

    def on_time_picked(self, time):
        if self.active_mode == 'start':
            self.start_time = time
            # 自动保持1小时间隔（如果结束早于开始）
            if self.end_time < self.start_time:
                self.end_time = self.start_time.addSecs(3600)
        else:
            self.end_time = time
        self.update_buttons()

    def setTime(self, start, end):
        self.start_time = QTime.fromString(start, "HH:mm")
        self.end_time = QTime.fromString(end, "HH:mm")
        self.update_buttons()

    def get_times(self):
        return self.start_time.toString("HH:mm"), self.end_time.toString("HH:mm")

class DDLTimeSelector(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        
        self.time_btn = QPushButton()
        self.current_time = QTime.currentTime()
        self.time_btn.setText(self.current_time.toString("HH:mm"))
        
        self.time_btn.setStyleSheet("""
            QPushButton {
                background: rgba(0, 0, 0, 0.3);
                border: 1px solid rgba(255, 255, 255, 0.1);
                border-radius: 8px;
                padding: 8px;
                color: #edf2f4;
                font-weight: bold;
                font-size: 14px;
                min-width: 90px;
            }
            QPushButton:hover { border: 1px solid #ef233c; }
        """)
        
        self.picker = AnalogTimePicker(self)
        self.update_styles()
        self.time_btn.clicked.connect(self.open_picker)
        
        layout.addWidget(QLabel("⏰"), 0)
        layout.addWidget(self.time_btn, 1)

    def update_styles(self):
        style = f"""
            QPushButton {{
                background: rgba(0, 0, 0, 0.3);
                border: 1px solid rgba(255, 255, 255, 0.1);
                border-radius: 8px;
                padding: 8px;
                color: #edf2f4;
                font-weight: bold;
                font-size: 14px;
                min-width: 90px;
            }}
            QPushButton:hover {{ border: 1px solid {self.picker.accent_color}; }}
        """
        self.time_btn.setStyleSheet(style)

    def open_picker(self):
        self.picker.current_time = self.current_time
        try: self.picker.timeChanged.disconnect()
        except: pass
        self.picker.timeChanged.connect(self.on_time_picked)
        self.picker.show_at(self.time_btn.mapToGlobal(QPoint(0, self.time_btn.height() + 5)))

    def on_time_picked(self, time):
        self.current_time = time
        self.time_btn.setText(self.current_time.toString("HH:mm"))

    def setTime(self, t):
        self.current_time = QTime.fromString(t, "HH:mm")
        self.time_btn.setText(self.current_time.toString("HH:mm"))

    def get_time(self):
        return self.current_time.toString("HH:mm")

class AnimatedColorPicker(QWidget):
    color_selected = pyqtSignal(str)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowFlags(Qt.WindowType.Popup | Qt.WindowType.FramelessWindowHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setFixedSize(220, 220)
        
        self.colors = [
            "#ef233c", "#ff9f1c", "#ffea00", "#00f5d4", 
            "#00bbf9", "#9b5de5", "#f15bb5", "#ffffff"
        ]
        self._anim_value = 0
        
    @pyqtProperty(float)
    def anim_value(self): return self._anim_value
    @anim_value.setter
    def anim_value(self, v):
        self._anim_value = v
        self.update()

    def show_at(self, pos):
        self.move(pos - QPoint(self.width()//2, self.height()//2))
        self.show()
        self.ani = QPropertyAnimation(self, b"anim_value")
        self.ani.setDuration(400)
        self.ani.setStartValue(0.0)
        self.ani.setEndValue(1.0)
        self.ani.setEasingCurve(QEasingCurve.Type.OutBack)
        self.ani.start()

    def paintEvent(self, e):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        center = QPoint(self.width()//2, self.height()//2)
        radius = 80 * self._anim_value
        
        painter.setBrush(QColor(20, 20, 35, int(200 * self._anim_value)))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawEllipse(center, int(radius + 25), int(radius + 25))

        for i, col in enumerate(self.colors):
            angle = i * (360 / len(self.colors))
            rad = math.radians(angle)
            lx = center.x() + radius * math.cos(rad)
            ly = center.y() + radius * math.sin(rad)
            
            painter.setBrush(QColor(col))
            painter.drawEllipse(QPoint(int(lx), int(ly)), 15, 15)

    def mousePressEvent(self, e):
        center = QPoint(self.width()//2, self.height()//2)
        for i, col in enumerate(self.colors):
            angle = i * (360 / len(self.colors))
            rad = math.radians(angle)
            radius = 80
            lx = center.x() + radius * math.cos(rad)
            ly = center.y() + radius * math.sin(rad)
            
            if (e.pos() - QPoint(int(lx), int(ly))).manhattanLength() < 20:
                self.color_selected.emit(col)
                self.hide()
                break
        else:
            self.hide()

class AnimatedComboBox(QPushButton):
    currentIndexChanged = pyqtSignal(int)
    
    def __init__(self, items, parent=None):
        super().__init__(parent)
        self.items = items
        self.curr_index = 0
        self.setText(items[0])
        self.setObjectName("NavBtn")
        
        self.menu = QMenu(self)
        self.menu.setWindowFlags(Qt.WindowType.Popup | Qt.WindowType.FramelessWindowHint)
        self.menu.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        
        for i, text in enumerate(items):
            action = QAction(text, self)
            action.triggered.connect(lambda chk, idx=i: self.set_index(idx))
            self.menu.addAction(action)
            
        self.clicked.connect(self.show_menu)
        
    def set_index(self, idx):
        self.curr_index = idx
        self.setText(self.items[idx])
        self.currentIndexChanged.emit(idx)
        
    def currentText(self): return self.items[self.curr_index]
    
    def show_menu(self):
        self.menu.setStyleSheet("""
            QMenu {
                background: rgba(26, 27, 46, 230);
                border: 1px solid rgba(255, 255, 255, 0.1);
                border-radius: 12px;
                padding: 5px;
            }
            QMenu::item {
                padding: 10px 30px;
                color: #8d99ae;
                border-radius: 8px;
            }
            QMenu::item:selected {
                background: rgba(255, 255, 255, 0.1);
                color: white;
            }
        """)
        pos = self.mapToGlobal(QPoint(0, self.height() + 5))
        self.menu.exec(pos)
