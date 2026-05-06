import sys
import os
import json
import requests
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
    QLineEdit, QPushButton, QListWidget, QListWidgetItem, QTextEdit, 
    QLabel, QMessageBox, QDialog, QFormLayout, QCalendarWidget, 
    QComboBox, QSpinBox, QFrame, QTimeEdit, QTabWidget, QSystemTrayIcon, QMenu
)
from PyQt6.QtGui import QIcon, QAction, QFont
from PyQt6.QtCore import Qt, QDate, QTime, QPoint, QPropertyAnimation, QEasingCurve

class GistService:
    def __init__(self, token):
        self.headers = {"Authorization": f"token {token}"}
        self.base_url = "https://api.github.com/gists"

    def get_schedules(self, gist_id):
        if not gist_id: return {}
        resp = requests.get(f"{self.base_url}/{gist_id}", headers=self.headers)
        if resp.status_code == 200:
            files = resp.json().get('files', {})
            content = files.get('schedules.json', {}).get('content', '{}')
            return json.loads(content)
        return {}

    def update_schedules(self, gist_id, data):
        payload = {"files": {"schedules.json": {"content": json.dumps(data, indent=2, ensure_ascii=False)}}}
        if gist_id:
            requests.patch(f"{self.base_url}/{gist_id}", headers=self.headers, json=payload)
        else:
            resp = requests.post(self.base_url, headers=self.headers, json=payload)
            return resp.json().get('id')

class ConfigDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("系统设置")
        self.setMinimumWidth(400)
        layout = QFormLayout(self)
        
        self.token_input = QLineEdit()
        self.gist_id_input = QLineEdit()
        self.theme_combo = QComboBox()
        self.theme_combo.addItems(["暗夜蓝 (默认)", "极光绿", "瑰丽紫", "深邃灰"])
        self.ontop_check = QComboBox()
        self.ontop_check.addItems(["总在最前", "普通窗口"])
        
        layout.addRow("GitHub Token:", self.token_input)
        layout.addRow("Gist ID:", self.gist_id_input)
        layout.addRow("界面主题:", self.theme_combo)
        layout.addRow("窗口置顶:", self.ontop_check)
        
        btns = QHBoxLayout()
        save_btn = QPushButton("保存"); save_btn.clicked.connect(self.accept)
        cancel_btn = QPushButton("取消"); cancel_btn.clicked.connect(self.reject)
        btns.addWidget(save_btn); btns.addWidget(cancel_btn)
        layout.addRow(btns)

class ScheduleManager(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.resize(1000, 700)
        
        # 数据路径
        self.app_data_path = os.path.join(os.environ.get('APPDATA', '.'), 'ScheduleManager')
        if not os.path.exists(self.app_data_path): os.makedirs(self.app_data_path)
        
        # 必须先执行路径赋值，才能调用 load_config
        self.schedules_file = os.path.join(self.app_data_path, "schedules.json")
        self.config_file = os.path.join(self.app_data_path, "config.json")
        
        self.config = {"theme": "暗夜蓝 (默认)", "ontop": "总在最前", "token": "", "gist_id": ""}
        self.load_config()
        
        self.all_data = {}
        self.old_pos = None
        self.load_local()
        
        self.init_ui()
        self.init_tray()
        self.apply_theme_and_ontop()
        self.start_fade_in()

    def start_fade_in(self):
        self.setWindowOpacity(0)
        self.fade_anim = QPropertyAnimation(self, b"windowOpacity")
        self.fade_anim.setDuration(500)
        self.fade_anim.setStartValue(0)
        self.fade_anim.setEndValue(1)
        self.fade_anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        self.fade_anim.start()

    def init_tray(self):
        self.tray = QSystemTrayIcon(self)
        self.tray.setIcon(QIcon("icon.png") if os.path.exists("icon.png") else QApplication.style().standardIcon(QApplication.style().StandardPixmap.SP_ComputerIcon))
        menu = QMenu()
        show_action = QAction("显示主界面", self); show_action.triggered.connect(self.show)
        quit_action = QAction("完全退出", self); quit_action.triggered.connect(QApplication.quit)
        menu.addAction(show_action); menu.addSeparator(); menu.addAction(quit_action)
        self.tray.setContextMenu(menu)
        self.tray.show()

    def apply_theme_and_ontop(self):
        theme_name = self.config.get("theme", "暗夜蓝 (默认)")
        ontop = self.config.get("ontop", "总在最前")
        
        flags = Qt.WindowType.FramelessWindowHint
        if ontop == "总在最前":
            flags |= Qt.WindowType.WindowStaysOnTopHint
        self.setWindowFlags(flags)
        self.show()

        colors = {
            "暗夜蓝 (默认)": ("#1a1b2e", "#ef233c"),
            "极光绿": ("#004d40", "#00c853"),
            "瑰丽紫": ("#311b92", "#d500f9"),
            "深邃灰": ("#212121", "#757575")
        }
        bg, accent = colors.get(theme_name, ("#1a1b2e", "#ef233c"))
        
        style = f"""
            * {{ font-family: 'Microsoft YaHei', sans-serif; }}
            QWidget#MainCard {{ 
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 {bg}, stop:1 #16213e); 
                border: 1px solid rgba(255, 255, 255, 0.1); 
                border-radius: 24px; 
            }}
            QLabel {{ color: #8d99ae; }}
            #Panel {{ 
                background: rgba(255, 255, 255, 0.05); 
                border: 1px solid rgba(255, 255, 255, 0.08);
                border-radius: 20px; 
            }}
            QPushButton#ActionBtn {{ 
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 {accent}, stop:1 #d90429); 
                color: white; 
                border-radius: 12px; 
                padding: 12px; 
                font-weight: bold;
                font-size: 14px;
                border: none;
            }}
            QPushButton#ActionBtn:hover {{ 
                background: {accent}; 
                border: 1px solid rgba(255, 255, 255, 0.3);
            }}
            QListWidget {{ background: transparent; border: none; outline: none; }}
            QListWidget::item {{ 
                background: rgba(255, 255, 255, 0.03); 
                border-radius: 12px; 
                margin-bottom: 8px; 
                padding: 15px; 
                color: #edf2f4; 
                border: 1px solid rgba(255, 255, 255, 0.05);
            }}
            QListWidget::item:hover {{
                background: rgba(255, 255, 255, 0.08);
                border: 1px solid {accent}88;
            }}
            QLineEdit, QTimeEdit, QComboBox {{ 
                background: rgba(0, 0, 0, 0.3); 
                border: 1px solid rgba(255, 255, 255, 0.1); 
                border-radius: 10px; 
                padding: 10px; 
                color: white; 
                font-size: 13px;
            }}
            QLineEdit:focus {{ border: 1px solid {accent}; background: rgba(0, 0, 0, 0.5); }}
            QTabWidget::pane {{ border: none; top: -1px; }}
            QTabBar::tab {{ 
                background: transparent; 
                color: #8d99ae; 
                padding: 12px 25px; 
                font-weight: bold;
                border-bottom: 2px solid transparent;
            }}
            QTabBar::tab:selected {{ 
                color: {accent}; 
                border-bottom: 2px solid {accent}; 
            }}
            QCalendarWidget QAbstractItemView {{
                background-color: {bg};
                color: #edf2f4;
                selection-background-color: {accent};
                selection-color: white;
                border: none;
                border-radius: 10px;
            }}
            QCalendarWidget QWidget#qt_calendar_navigationbar {{ background-color: #16213e; border-radius: 10px; }}
            #NavBtn {{
                background: rgba(255, 255, 255, 0.05);
                border-radius: 8px;
                color: #8d99ae;
                padding: 8px;
                border: 1px solid rgba(255, 255, 255, 0.05);
            }}
            #NavBtn:hover {{ background: rgba(255, 255, 255, 0.1); color: white; }}
            #CloseBtn {{
                background: rgba(239, 35, 60, 0.1);
                color: #ef233c;
                border-radius: 8px;
                padding: 8px;
            }}
            #CloseBtn:hover {{ background: #ef233c; color: white; }}
        """
        self.setStyleSheet(style)

    def init_ui(self):
        self.main_container = QWidget()
        self.main_container.setObjectName("MainCard")
        self.setCentralWidget(self.main_container)
        
        main_layout = QHBoxLayout(self.main_container)
        
        # 左侧
        left_panel = QVBoxLayout()
        self.calendar = QCalendarWidget()
        self.calendar.selectionChanged.connect(self.on_date_selected)
        left_panel.addWidget(self.calendar)
        
        self.stats_label = QLabel("今日任务数: 0")
        self.stats_label.setStyleSheet("font-size: 16px; color: #8d99ae; padding: 10px; background: rgba(255,255,255,0.05); border-radius: 10px; margin-bottom: 10px;")
        left_panel.addWidget(self.stats_label)

        nav_layout = QHBoxLayout()
        self.config_btn = QPushButton("⚙ 设置"); self.config_btn.setObjectName("NavBtn")
        self.min_btn = QPushButton("—"); self.min_btn.setObjectName("NavBtn")
        self.close_btn = QPushButton("✕ 退出"); self.close_btn.setObjectName("CloseBtn")
        nav_layout.addWidget(self.config_btn); nav_layout.addWidget(self.min_btn); nav_layout.addWidget(self.close_btn)
        left_panel.addLayout(nav_layout)
        main_layout.addLayout(left_panel, 3)

        # 右侧
        right_panel = QVBoxLayout()
        self.detail_card = QFrame(); self.detail_card.setObjectName("Panel")
        card_layout = QVBoxLayout(self.detail_card)
        
        date_pick_layout = QHBoxLayout()
        self.date_picker = QLineEdit()
        self.date_picker.setReadOnly(True)
        self.date_picker.setPlaceholderText("选择日期")
        self.date_picker.setStyleSheet("font-size: 18px; color: #ef233c; font-weight: bold; background: rgba(255,255,255,0.05); border: none;")
        self.sync_date_btn = QPushButton("📅 同步左侧")
        self.sync_date_btn.setObjectName("NavBtn")
        date_pick_layout.addWidget(self.date_picker)
        date_pick_layout.addWidget(self.sync_date_btn)
        card_layout.addLayout(date_pick_layout)

        self.tabs = QTabWidget()
        
        # Tab 1: 时间段
        self.tab_range = QWidget(); range_layout = QVBoxLayout(self.tab_range)
        self.range_title = QLineEdit(); self.range_title.setPlaceholderText("任务内容...")
        range_layout.addWidget(self.range_title)
        t_layout = QHBoxLayout()
        self.start_t = QTimeEdit(); self.end_t = QTimeEdit()
        t_layout.addWidget(QLabel("开始:")); t_layout.addWidget(self.start_t)
        t_layout.addWidget(QLabel("结束:")); t_layout.addWidget(self.end_t)
        range_layout.addLayout(t_layout)
        self.add_range_btn = QPushButton("✚ 添加时间段日程"); self.add_range_btn.setObjectName("ActionBtn")
        range_layout.addWidget(self.add_range_btn)
        self.tabs.addTab(self.tab_range, "⌛ 时间段")

        # Tab 2: DDL
        self.tab_ddl = QWidget(); ddl_layout = QVBoxLayout(self.tab_ddl)
        self.ddl_title = QLineEdit(); self.ddl_title.setPlaceholderText("截止事项...")
        ddl_layout.addWidget(self.ddl_title)
        d_layout = QHBoxLayout()
        self.ddl_t = QTimeEdit(); self.ddl_level = QComboBox(); self.ddl_level.addItems(["🟡 普通", "🟠 重要", "🔴 紧急"])
        d_layout.addWidget(QLabel("截止时刻:")); d_layout.addWidget(self.ddl_t)
        d_layout.addWidget(QLabel("优先级:")); d_layout.addWidget(self.ddl_level)
        ddl_layout.addLayout(d_layout)
        self.add_ddl_btn = QPushButton("✚ 添加 DDL 任务"); self.add_ddl_btn.setObjectName("ActionBtn")
        ddl_layout.addWidget(self.add_ddl_btn)
        self.tabs.addTab(self.tab_ddl, "🚨 DDL模式")
        
        card_layout.addWidget(self.tabs)
        self.task_list = QListWidget(); card_layout.addWidget(self.task_list)
        
        s_layout = QHBoxLayout()
        self.pull_btn = QPushButton("☁ 下载"); self.push_btn = QPushButton("🚀 上传")
        s_layout.addWidget(self.pull_btn); s_layout.addWidget(self.push_btn)
        card_layout.addLayout(s_layout)

        right_panel.addWidget(self.detail_card)
        main_layout.addLayout(right_panel, 4)

        # 逻辑
        self.min_btn.clicked.connect(self.showMinimized)
        self.close_btn.clicked.connect(self.close)
        self.config_btn.clicked.connect(self.show_config)
        self.add_range_btn.clicked.connect(self.add_range_task)
        self.add_ddl_btn.clicked.connect(self.add_ddl_task)
        self.pull_btn.clicked.connect(self.sync_down)
        self.push_btn.clicked.connect(self.sync_up)
        self.task_list.itemDoubleClicked.connect(self.delete_task)
        self.sync_date_btn.clicked.connect(self.sync_from_calendar)
        self.on_date_selected()

    def sync_from_calendar(self):
        self.date_picker.setText(self.calendar.selectedDate().toString("yyyy-MM-dd"))
        self.refresh_list()

    def mousePressEvent(self, e):
        if e.button() == Qt.MouseButton.LeftButton: self.old_pos = e.globalPosition().toPoint()
    def mouseMoveEvent(self, e):
        if self.old_pos:
            delta = e.globalPosition().toPoint() - self.old_pos
            self.move(self.x() + delta.x(), self.y() + delta.y())
            self.old_pos = e.globalPosition().toPoint()
    def mouseReleaseEvent(self, e): self.old_pos = None

    def on_date_selected(self):
        selected_date = self.calendar.selectedDate().toString("yyyy-MM-dd")
        self.date_picker.setText(selected_date)
        self.refresh_list()

    def refresh_list(self):
        self.task_list.clear()
        date_str = self.calendar.selectedDate().toString("yyyy-MM-dd")
        tasks = self.all_data.get(date_str, [])
        self.stats_label.setText(f"任务总数: {len(tasks)}")
        tasks.sort(key=lambda x: x.get('start', x.get('time', '00:00')))
        for t in tasks:
            if t['type'] == 'range': txt = f"[{t['start']} - {t['end']}] {t['title']}"
            else: txt = f"DDL: {t['time']} | {t['level']} | {t['title']}"
            self.task_list.addItem(txt)

    def add_range_task(self):
        title = self.range_title.text().strip()
        if not title: return
        date_str = self.calendar.selectedDate().toString("yyyy-MM-dd")
        if date_str not in self.all_data: self.all_data[date_str] = []
        self.all_data[date_str].append({
            "type": "range", "title": title, "start": self.start_t.time().toString("HH:mm"), "end": self.end_t.time().toString("HH:mm")
        })
        self.save_local(); self.refresh_list(); self.range_title.clear()

    def add_ddl_task(self):
        title = self.ddl_title.text().strip()
        if not title: return
        date_str = self.calendar.selectedDate().toString("yyyy-MM-dd")
        if date_str not in self.all_data: self.all_data[date_str] = []
        self.all_data[date_str].append({
            "type": "ddl", "title": title, "time": self.ddl_t.time().toString("HH:mm"), "level": self.ddl_level.currentText()
        })
        self.save_local(); self.refresh_list(); self.ddl_title.clear()

    def delete_task(self, item):
        date_str = self.calendar.selectedDate().toString("yyyy-MM-dd")
        idx = self.task_list.row(item)
        if date_str in self.all_data:
            del self.all_data[date_str][idx]
            self.save_local(); self.refresh_list()

    def load_local(self):
        if os.path.exists(self.schedules_file):
            try:
                with open(self.schedules_file, "r", encoding="utf-8") as f: self.all_data = json.load(f)
            except: self.all_data = {}

    def save_local(self):
        with open(self.schedules_file, "w", encoding="utf-8") as f:
            json.dump(self.all_data, f, indent=2, ensure_ascii=False)

    def show_config(self):
        dialog = ConfigDialog(self)
        dialog.token_input.setText(self.config.get('token', ''))
        dialog.gist_id_input.setText(self.config.get('gist_id', ''))
        dialog.theme_combo.setCurrentText(self.config.get('theme', '暗夜蓝 (默认)'))
        dialog.ontop_check.setCurrentText(self.config.get('ontop', '总在最前'))

        if dialog.exec():
            self.config = {
                "token": dialog.token_input.text(),
                "gist_id": dialog.gist_id_input.text(),
                "theme": dialog.theme_combo.currentText(),
                "ontop": dialog.ontop_check.currentText()
            }
            self.save_config()
            self.apply_theme_and_ontop()

    def load_config(self):
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, "r") as f:
                    self.config = json.load(f)
            except: pass

    def save_config(self):
        with open(self.config_file, "w") as f:
            json.dump(self.config, f)

    def sync_down(self):
        try:
            self.all_data = GistService(self.config['token']).get_schedules(self.config['gist_id'])
            self.save_local(); self.refresh_list(); QMessageBox.information(self, "完成", "同步下载成功")
        except: QMessageBox.critical(self, "错误", "同步失败")

    def sync_up(self):
        try:
            gist_id = GistService(self.config['token']).update_schedules(self.config['gist_id'], self.all_data)
            if not self.config['gist_id'] and gist_id:
                self.config['gist_id'] = gist_id
                self.save_config()
            QMessageBox.information(self, "完成", "上传数据成功")
        except: QMessageBox.critical(self, "错误", "上传失败")

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = ScheduleManager()
    window.show()
    sys.exit(app.exec())
