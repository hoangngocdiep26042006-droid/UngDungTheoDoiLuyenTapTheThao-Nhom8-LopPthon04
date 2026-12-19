import json, shutil, os
from pathlib import Path
class JsonStore:
    def __init__(self, path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
    def read(self):
        if not self.path.exists(): return []
        try:
            with self.path.open(encoding='utf-8') as f: rows = json.load(f)
            if not isinstance(rows, list) or not all(isinstance(r, dict) for r in rows): raise ValueError('Cần danh sách đối tượng JSON')
            return rows
        except (ValueError, OSError) as e:
            raise ValueError(f'Không đọc được {self.path.name}; giữ nguyên file, kiểm tra bản .bak: {e}') from e
    def write(self, rows):
        self.read() # Không ghi đè file hỏng.
        tmp = self.path.with_suffix('.tmp')
        if self.path.exists(): shutil.copy2(self.path, self.path.with_suffix('.bak'))
        with tmp.open('w', encoding='utf-8') as f:
            json.dump(rows, f, ensure_ascii=False, indent=2); f.flush(); os.fsync(f.fileno())
        os.replace(tmp, self.path)
