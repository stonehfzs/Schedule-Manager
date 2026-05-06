from PyQt6.QtWidgets import QCalendarWidget
from PyQt6.QtGui import QPainter, QColor
from PyQt6.QtCore import Qt, QRect

class TaskCalendar(QCalendarWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.all_data = {}

    def set_tasks(self, data):
        self.all_data = data
        self.update()

    def paintCell(self, painter, rect, date):
        super().paintCell(painter, rect, date)
        date_str = date.toString("yyyy-MM-dd")
        day_of_week = date.dayOfWeek()
        
        # 获取该日期的所有任务（普通 + 重复）
        tasks = list(self.all_data.get(date_str, []))
        recurring_list = self.all_data.get("recurring", [])
        
        # 这里的逻辑在重构后的 main.py 中会更完善，目前保持现状
        for rt in recurring_list:
            rep_type = rt.get("rep_type", "每周重复")
            start_date_str = rt.get("start_date")
            if not start_date_str: continue
            
            start_date = QDate.fromString(start_date_str, "yyyy-MM-dd")
            if date < start_date: continue
            
            show = False
            if rep_type == "每周重复" and date.dayOfWeek() == start_date.dayOfWeek():
                show = True
            elif rep_type == "每隔一周" and date.dayOfWeek() == start_date.dayOfWeek():
                if (start_date.daysTo(date) // 7) % 2 == 0:
                    show = True
            elif rep_type == "每月重复" and date.day() == start_date.day():
                show = True
                
            if show:
                tasks.append(rt)
                
        if tasks:
            count = len(tasks)
            painter.save()
            painter.setRenderHint(QPainter.RenderHint.Antialiasing)
            dot_rect = QRect(rect.right() - 12, rect.top() + 2, 11, 11)
            display_color = QColor("#ef233c")
            last_color = tasks[-1].get("color")
            if last_color: display_color = QColor(last_color)
            painter.setBrush(display_color)
            painter.setPen(Qt.PenStyle.NoPen)
            painter.drawEllipse(dot_rect)
            painter.setPen(QColor("white"))
            font = painter.font()
            if font.pointSize() <= 0: font.setPointSize(10)
            font.setPointSize(7)
            font.setBold(True)
            painter.setFont(font)
            painter.drawText(dot_rect, Qt.AlignmentFlag.AlignCenter, str(count))
            painter.restore()
