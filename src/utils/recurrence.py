from PyQt6.QtCore import QDate

def get_tasks_for_date_logic(all_data, date):
    date_str = date.toString("yyyy-MM-dd")
    day_of_week = date.dayOfWeek()
    day_of_month = date.day()
    
    # 1. 获取普通任务
    tasks = list(all_data.get(date_str, []))
    
    # 2. 获取重复任务
    recurring_list = all_data.get("recurring", [])
    for rt in recurring_list:
        rep_type = rt.get("repeat")
        start_date_str = rt.get("start_date")
        if not start_date_str: continue
        
        start_date = QDate.fromString(start_date_str, "yyyy-MM-dd")
        if not start_date.isValid() or date < start_date:
            continue

        should_add = False
        if rep_type == "每周重复" and rt.get("day_of_week") == day_of_week:
            should_add = True
        elif rep_type == "每隔一周" and rt.get("day_of_week") == day_of_week:
            weeks_diff = start_date.daysTo(date) // 7
            if weeks_diff % 2 == 0:
                should_add = True
        elif rep_type == "每月重复" and rt.get("day_of_month") == day_of_month:
            should_add = True
            
        if should_add:
            tasks.append(rt.copy())
    
    tasks.sort(key=lambda x: x.get('start', x.get('time', '00:00')))
    return tasks
