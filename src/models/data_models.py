import os
import json

class ConfigManager:
    def __init__(self, config_file):
        self.config_file = config_file
        self.config = {"theme": "暗夜蓝 (默认)", "ontop": "总在最前", "token": "", "gist_id": ""}
        self.load_config()

    def load_config(self):
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, "r") as f:
                    self.config.update(json.load(f))
            except:
                pass

    def save_config(self, config_data):
        self.config.update(config_data)
        with open(self.config_file, "w") as f:
            json.dump(self.config, f)

class DataManager:
    def __init__(self, schedules_file):
        self.schedules_file = schedules_file
        self.all_data = {}
        self.load_local()

    def load_local(self):
        if os.path.exists(self.schedules_file):
            try:
                with open(self.schedules_file, "r", encoding="utf-8") as f:
                    self.all_data = json.load(f)
            except:
                self.all_data = {}
        return self.all_data

    def save_local(self, data):
        self.all_data = data
        with open(self.schedules_file, "w", encoding="utf-8") as f:
            json.dump(self.all_data, f, indent=2, ensure_ascii=False)
