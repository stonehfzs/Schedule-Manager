import json
import requests

class GistService:
    def __init__(self, token):
        self.headers = {"Authorization": f"token {token}"}
        self.base_url = "https://api.github.com/gists"

    def get_schedules(self, gist_id):
        if not gist_id: return {}
        try:
            resp = requests.get(f"{self.base_url}/{gist_id}", headers=self.headers, timeout=10)
            if resp.status_code == 200:
                files = resp.json().get('files', {})
                content = files.get('schedules.json', {}).get('content', '{}')
                return json.loads(content)
        except Exception:
            pass
        return {}

    def update_schedules(self, gist_id, data):
        payload = {"files": {"schedules.json": {"content": json.dumps(data, indent=2, ensure_ascii=False)}}}
        try:
            if gist_id:
                requests.patch(f"{self.base_url}/{gist_id}", headers=self.headers, json=payload, timeout=10)
            else:
                resp = requests.post(self.base_url, headers=self.headers, json=payload, timeout=10)
                return resp.json().get('id')
        except Exception:
            pass
        return gist_id
