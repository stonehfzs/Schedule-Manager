import sys
import os
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
    QLineEdit, QPushButton, QListWidget, QListWidgetItem, QTextEdit, 
    QLabel, QMessageBox, QFrame, QTimeEdit, QTabWidget, QSystemTrayIcon, QMenu,
    QGraphicsOpacityEffect
)
from PyQt6.QtGui import QIcon, QAction, QColor
from PyQt6.QtCore import Qt, QPoint, QPropertyAnimation, QEasingCurve

from ui.components import AnimatedComboBox, AnimatedColorPicker, TimeRangeSelector, DDLTimeSelector
from ui.calendar import TaskCalendar
from ui.dialogs import ConfigDialog
from models.data_models import ConfigManager, DataManager
from utils.gist_service import GistService
from utils.recurrence import get_tasks_for_date_logic

class ScheduleManager(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.resize(1000, 700)
        
        # 数据路径
        self.app_data_path = os.path.join(os.environ.get('APPDATA', '.'), 'ScheduleManager')
        if not os.path.exists(self.app_data_path): os.makedirs(self.app_data_path)
        
        self.config_mgr = ConfigManager(os.path.join(self.app_data_path, "config.json"))
        self.data_mgr = DataManager(os.path.join(self.app_data_path, "schedules.json"))
        
        self.config = self.config_mgr.config
        self.all_data = self.data_mgr.all_data
        self.old_pos = None
        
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
        icon_path = os.path.join(os.path.dirname(__file__), "icon.png")
        self.tray.setIcon(QIcon(icon_path) if os.path.exists(icon_path) else QApplication.style().standardIcon(QApplication.style().StandardPixmap.SP_ComputerIcon))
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
            "霓虹粉": ("#2b1b2e", "#ff006e"),
            "荧光绿": ("#1b2e1b", "#38b000"),
            "黑客帝国": ("#0d0208", "#00ff41")
        }
        bg, accent = colors.get(theme_name, ("#1a1b2e", "#ef233c"))
        
        # 允许标题颜色独立于主题色
        title_color = self.config.get("title_color", accent)
        
        # 同步更新时间选择器的颜色
        self.time_selector.picker.accent_color = accent
        self.time_selector.update_styles()
        self.ddl_selector.picker.accent_color = accent
        self.ddl_selector.update_styles()
        
        style = f"""
            * {{ font-family: 'Microsoft YaHei', sans-serif; }}
            QWidget#MainCard {{ 
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 {bg}, stop:1 #16213e); 
                border: 1px solid rgba(255, 255, 255, 0.1); 
                border-radius: 24px; 
            }}
            QLabel {{ color: {title_color}; opacity: 0.9; }}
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
                color: white; 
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
            QTextEdit {{
                background: rgba(0, 0, 0, 0.3); 
                border: 1px solid rgba(255, 255, 255, 0.1); 
                border-radius: 10px; 
                padding: 10px; 
                color: white; 
                font-size: 13px;
            }}
            QLineEdit:focus {{ border: 1px solid {accent}; background: rgba(0, 0, 0, 0.5); }}
            QLineEdit#DatePickerLabel {{
                font-size: 18px; 
                color: {title_color}; 
                font-weight: bold; 
                background: rgba(255,255,255,0.05); 
                border: none;
            }}
            #Panel QLabel {{
                color: white;
            }}
            QLabel {{
                color: white;
            }}
            QTabWidget::pane {{ border: none; top: -1px; }}
            QTabBar::tab {{ 
                background: transparent; 
                color: white; 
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
                color: white;
                selection-background-color: {accent};
                selection-color: white;
                border: none;
                border-radius: 10px;
            }}
            /* 日历星期标题颜色，包括周六日 */
            QCalendarWidget QWidget {{
                alternate-background-color: transparent;
            }}
            QCalendarWidget #qt_calendar_navigationbar {{
                background-color: {bg}44;
            }}
            QCalendarWidget #qt_calendar_monthbutton, #qt_calendar_yearbutton {{
                color: white;
                font-weight: bold;
            }}
            /* 强制覆盖周六周日的特殊颜色 */
            QCalendarWidget QAbstractItemView:disabled {{
                color: rgba(255, 255, 255, 0.5);
            }}
            QCalendarWidget QAbstractItemView::item {{
                color: white;
            }}
            #NavBtn {{
                background: rgba(255, 255, 255, 0.05);
                border-radius: 8px;
                color: white;
                padding: 8px;
                border: 1px solid rgba(255, 255, 255, 0.05);
            }}
            #NavBtn:hover {{ background: rgba(255, 255, 255, 0.1); color: white; }}
            #StatsLabel {{
                font-size: 16px; 
                color: white; 
                padding: 10px; 
                background: rgba(255,255,255,0.05); 
                border-radius: 10px; 
                margin-bottom: 10px;
            }}
            #CloseBtn {{
                background: rgba(239, 35, 60, 0.1);
                color: white;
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
        self.calendar = TaskCalendar()
        self.calendar.set_tasks(self.all_data)
        self.calendar.selectionChanged.connect(self.on_date_selected)
        left_panel.addWidget(self.calendar)
        
        self.stats_label = QLabel("今日任务数: 0")
        self.stats_label.setObjectName("StatsLabel")
        left_panel.addWidget(self.stats_label)

        nav_layout = QHBoxLayout()
        self.config_btn = QPushButton("⚙ 设置"); self.config_btn.setObjectName("NavBtn")
        self.min_btn = QPushButton("最小化"); self.min_btn.setObjectName("NavBtn")
        self.close_btn = QPushButton("✕ 退出程序"); self.close_btn.setObjectName("CloseBtn")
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
        self.date_picker.setObjectName("DatePickerLabel")
        self.sync_date_btn = QPushButton("📅 同步左侧")
        self.sync_date_btn.setObjectName("NavBtn")
        date_pick_layout.addWidget(self.date_picker)
        date_pick_layout.addWidget(self.sync_date_btn)
        card_layout.addLayout(date_pick_layout)

        self.tabs = QTabWidget()
        
        # Tab 1: 时间段
        self.tab_range = QWidget(); range_layout = QVBoxLayout(self.tab_range)
        self.range_title = QLineEdit(); self.range_title.setPlaceholderText("事项主题...")
        self.range_content = QTextEdit(); self.range_content.setPlaceholderText("具体内容 (可选)...")
        self.range_content.setMaximumHeight(80)
        range_layout.addWidget(self.range_title)
        range_layout.addWidget(self.range_content)
        
        self.time_selector = TimeRangeSelector()
        range_layout.addWidget(self.time_selector)
        
        self.repeat_check = AnimatedComboBox(["不重复", "每周重复", "每隔一周", "每月重复"])
        range_layout.addWidget(self.repeat_check)
        
        self.add_range_btn = QPushButton("✚ 添加时间段日程"); self.add_range_btn.setObjectName("ActionBtn")
        self.color_range_btn = QPushButton("🎨 颜色")
        self.color_range_btn.setObjectName("NavBtn")
        self.current_range_color = "#ef233c"
        self.color_range_btn.clicked.connect(lambda: self.pick_color('range'))
        
        btn_box1 = QHBoxLayout()
        btn_box1.addWidget(self.color_range_btn)
        btn_box1.addWidget(self.add_range_btn)
        range_layout.addLayout(btn_box1)
        self.tabs.addTab(self.tab_range, "⌛ 时间段")

        # Tab 2: DDL
        self.tab_ddl = QWidget(); ddl_layout = QVBoxLayout(self.tab_ddl)
        self.ddl_title = QLineEdit(); self.ddl_title.setPlaceholderText("截止主题...")
        self.ddl_content = QTextEdit(); self.ddl_content.setPlaceholderText("具体内容 (可选)...")
        self.ddl_content.setMaximumHeight(80)
        ddl_layout.addWidget(self.ddl_title)
        ddl_layout.addWidget(self.ddl_content)
        d_layout = QHBoxLayout()
        self.ddl_selector = DDLTimeSelector()
        self.ddl_level = AnimatedComboBox(["🟡 普通", "🟠 重要", "🔴 紧急"])
        d_layout.addWidget(self.ddl_selector, 1)
        d_layout.addWidget(self.ddl_level, 1)
        ddl_layout.addLayout(d_layout)
        
        self.add_ddl_btn = QPushButton("✚ 添加 DDL 任务"); self.add_ddl_btn.setObjectName("ActionBtn")
        self.color_ddl_btn = QPushButton("🎨 颜色")
        self.color_ddl_btn.setObjectName("NavBtn")
        self.current_ddl_color = "#ef233c"
        self.color_ddl_btn.clicked.connect(lambda: self.pick_color('ddl'))

        btn_box2 = QHBoxLayout()
        btn_box2.addWidget(self.color_ddl_btn)
        btn_box2.addWidget(self.add_ddl_btn)
        ddl_layout.addLayout(btn_box2)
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
        self.tabs.currentChanged.connect(self.animate_tab_change)
        self.min_btn.clicked.connect(self.showMinimized)
        self.close_btn.clicked.connect(self.close)
        self.config_btn.clicked.connect(self.show_config)
        self.add_range_btn.clicked.connect(self.add_range_task)
        self.add_ddl_btn.clicked.connect(self.add_ddl_task)
        self.pull_btn.clicked.connect(self.sync_down)
        self.push_btn.clicked.connect(self.sync_up)
        self.task_list.itemDoubleClicked.connect(self.delete_task)
        self.task_list.itemClicked.connect(self.on_task_clicked)
        self.sync_date_btn.clicked.connect(self.sync_from_calendar)
        self.on_date_selected()

    def animate_tab_change(self, index):
        if hasattr(self, 'tab_fade_anim'):
            self.tab_fade_anim.stop()
            
        target = self.tabs.widget(index)
        self.tab_opacity = QGraphicsOpacityEffect(target)
        target.setGraphicsEffect(self.tab_opacity)
        
        self.tab_fade_anim = QPropertyAnimation(self.tab_opacity, b"opacity")
        self.tab_fade_anim.setDuration(300)
        self.tab_fade_anim.setStartValue(0.2)
        self.tab_fade_anim.setEndValue(1.0)
        self.tab_fade_anim.setEasingCurve(QEasingCurve.Type.OutQuad)
        self.tab_fade_anim.start()

    def sync_from_calendar(self):
        self.date_picker.setText(self.calendar.selectedDate().toString("yyyy-MM-dd"))
        self.refresh_list()

    def pick_color(self, task_type):
        if not hasattr(self, 'picker'):
            self.picker = AnimatedColorPicker(self)
        
        try: self.picker.color_selected.disconnect()
        except: pass
        
        self.picker.color_selected.connect(lambda c: self.apply_picked_color(task_type, c))
        
        btn = self.color_range_btn if task_type == 'range' else self.color_ddl_btn
        self.picker.show_at(btn.mapToGlobal(QPoint(btn.width()//2, btn.height()//2)))

    def apply_picked_color(self, task_type, hex_color):
        if task_type == 'range':
            self.current_range_color = hex_color
            self.color_range_btn.setStyleSheet(f"border-left: 5px solid {hex_color}; background: rgba(255,255,255,0.05);")
        else:
            self.current_ddl_color = hex_color
            self.color_ddl_btn.setStyleSheet(f"border-left: 5px solid {hex_color}; background: rgba(255,255,255,0.05);")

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
        selected_date = self.calendar.selectedDate()
        tasks = get_tasks_for_date_logic(self.all_data, selected_date)
        
        self.stats_label.setText(f"任务总数: {len(tasks)}")
        self.calendar.set_tasks(self.all_data) 
        
        for t in tasks:
            c = t.get('color', '#ef233c')
            prefix = "🔄 " if t.get("repeat") != "不重复" else ""
            if t['type'] == 'range': 
                title_txt = f"{prefix}[{t['start']} - {t['end']}] {t['title']}"
            else: 
                title_txt = f"DDL: {t['time']} | {t['level']} | {t['title']}"
            
            item = QListWidgetItem()
            item.setData(Qt.ItemDataRole.UserRole, t)
            item.setText(title_txt)
            item.setForeground(QColor(c))
            self.task_list.addItem(item)

    def on_task_clicked(self, item):
        current_row = self.task_list.row(item)
        selected_date = self.calendar.selectedDate()
        tasks = get_tasks_for_date_logic(self.all_data, selected_date)
        
        for i in range(self.task_list.count()):
            it = self.task_list.item(i)
            task_data = tasks[i]
            
            prefix = "🔄 " if task_data.get("repeat") != "不重复" else ""
            if task_data['type'] == 'range': 
                base_txt = f"{prefix}[{task_data['start']} - {task_data['end']}] {task_data['title']}"
            else: 
                base_txt = f"DDL: {task_data['time']} | {task_data['level']} | {task_data['title']}"
            
            if i == current_row:
                self.show_task_editor(it, task_data, base_txt, i)
            else:
                self.task_list.setItemWidget(it, None)
                it.setText(base_txt)

    def show_task_editor(self, item, task_data, base_txt, index):
        editor_widget = QWidget()
        editor_layout = QVBoxLayout(editor_widget)
        editor_layout.setContentsMargins(10, 5, 10, 5)
        
        title_label = QLabel(base_txt)
        title_label.setStyleSheet("font-weight: bold; color: white;")
        editor_layout.addWidget(title_label)
        
        content_edit = QTextEdit()
        content_edit.setPlainText(task_data.get('content', ''))
        content_edit.setPlaceholderText("在此修改具体内容...")
        content_edit.setMaximumHeight(100)
        content_edit.setStyleSheet("background: rgba(0,0,0,0.4); border: 1px solid rgba(255,255,255,0.2); border-radius: 8px; color: #edf2f4;")
        editor_layout.addWidget(content_edit)
        
        save_btn = QPushButton("保存修改")
        save_btn.setObjectName("NavBtn")
        
        def save_changes():
            new_content = content_edit.toPlainText().strip()
            if task_data.get("repeat") != "不重复":
                for rt in self.all_data.get("recurring", []):
                    if rt["title"] == task_data["title"] and rt["start"] == task_data["start"]:
                        rt['content'] = new_content
                        break
            else:
                date_str = self.calendar.selectedDate().toString("yyyy-MM-dd")
                date_tasks = self.all_data.get(date_str, [])
                for dt in date_tasks:
                    if dt["title"] == task_data["title"] and dt.get("start") == task_data.get("start"):
                        dt['content'] = new_content
                        break
            
            self.data_mgr.save_local(self.all_data)
            self.refresh_list()
            
        save_btn.clicked.connect(save_changes)
        editor_layout.addWidget(save_btn, alignment=Qt.AlignmentFlag.AlignRight)
        
        item.setSizeHint(editor_widget.sizeHint())
        self.task_list.setItemWidget(item, editor_widget)

    def add_range_task(self):
        title = self.range_title.text().strip()
        if not title: return
        content = self.range_content.toPlainText().strip()
        rep_type = self.repeat_check.currentText()
        selected_date = self.calendar.selectedDate()
        
        start_t, end_t = self.time_selector.get_times()
        task_obj = {
            "type": "range", "title": title, "content": content,
            "start": start_t, 
            "end": end_t, 
            "color": self.current_range_color,
            "repeat": rep_type,
            "start_date": selected_date.toString("yyyy-MM-dd")
        }

        if rep_type != "不重复":
            task_obj["day_of_week"] = selected_date.dayOfWeek()
            task_obj["day_of_month"] = selected_date.day()
            if "recurring" not in self.all_data: self.all_data["recurring"] = []
            self.all_data["recurring"].append(task_obj)
        else:
            date_str = selected_date.toString("yyyy-MM-dd")
            if date_str not in self.all_data: self.all_data[date_str] = []
            self.all_data[date_str].append(task_obj)

        self.data_mgr.save_local(self.all_data); self.refresh_list(); self.range_title.clear(); self.range_content.clear()

    def add_ddl_task(self):
        title = self.ddl_title.text().strip()
        if not title: return
        content = self.ddl_content.toPlainText().strip()
        date_str = self.calendar.selectedDate().toString("yyyy-MM-dd")
        if date_str not in self.all_data: self.all_data[date_str] = []
        self.all_data[date_str].append({
            "type": "ddl", "title": title, "content": content,
            "time": self.ddl_selector.get_time(), 
            "level": self.ddl_level.currentText(), "color": self.current_ddl_color,
            "repeat": "不重复"
        })
        self.data_mgr.save_local(self.all_data); self.refresh_list(); self.ddl_title.clear(); self.ddl_content.clear()

    def delete_task(self, item):
        selected_date = self.calendar.selectedDate()
        date_str = selected_date.toString("yyyy-MM-dd")
        task_data = item.data(Qt.ItemDataRole.UserRole)
        
        if task_data.get("repeat") != "不重复":
            if "recurring" in self.all_data:
                self.all_data["recurring"] = [rt for rt in self.all_data["recurring"] if rt is not task_data]
        else:
            if date_str in self.all_data:
                self.all_data[date_str] = [t for t in self.all_data[date_str] if t is not task_data]
        
        self.data_mgr.save_local(self.all_data); self.refresh_list()

    def sync_up(self):
        try:
            gist_id = GistService(self.config['token']).update_schedules(self.config['gist_id'], self.all_data)
            if not self.config['gist_id'] and gist_id:
                self.config['gist_id'] = gist_id
                self.config_mgr.save_config(self.config)
            QMessageBox.information(self, "完成", "上传数据成功")
        except: QMessageBox.critical(self, "错误", "上传失败")

    def sync_down(self):
        try:
            self.all_data = GistService(self.config['token']).get_schedules(self.config['gist_id'])
            self.data_mgr.save_local(self.all_data); self.refresh_list(); QMessageBox.information(self, "完成", "同步下载成功")
        except: QMessageBox.critical(self, "错误", "同步失败")

    def show_config(self):
        dialog = ConfigDialog(self)
        dialog.token_input.setText(self.config.get('token', ''))
        dialog.gist_id_input.setText(self.config.get('gist_id', ''))
        dialog.title_color_input.setText(self.config.get('title_color', ''))
        
        theme = self.config.get('theme', '暗夜蓝 (默认)')
        for i, t in enumerate(dialog.theme_combo.items):
            if t == theme:
                dialog.theme_combo.set_index(i)
                break
                
        ontop = self.config.get('ontop', '总在最前')
        for i, o in enumerate(dialog.ontop_check.items):
            if o == ontop:
                dialog.ontop_check.set_index(i)
                break

        if dialog.exec():
            self.config = {
                "token": dialog.token_input.text(),
                "gist_id": dialog.gist_id_input.text(),
                "theme": dialog.theme_combo.currentText(),
                "ontop": dialog.ontop_check.currentText(),
                "title_color": dialog.title_color_input.text()
            }
            self.config_mgr.save_config(self.config)
            self.apply_theme_and_ontop()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = ScheduleManager()
    window.show()
    sys.exit(app.exec())
