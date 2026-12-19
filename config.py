from pathlib import Path
import sys

BASE = Path(sys.executable).parent if getattr(sys, 'frozen', False) else Path(__file__).resolve().parent
DATA = BASE / ('sample_data' if '--sample' in sys.argv else 'data')
SPORTS = ('Chạy bộ', 'Đạp xe', 'Gym', 'Bơi lội', 'Yoga', 'Pilates', 'HIIT', 'Calisthenics', 'Đi bộ')
API_URL = 'https://wger.de/api/v2/exerciseinfo/?language=2&limit=50'
APP_NAME = 'FITORA'
APP_SUBTITLE = 'Trợ lý theo dõi luyện tập cá nhân'
# Nguồn danh mục JSON công khai thứ hai (không yêu cầu API key).
FREE_DB_URL = 'https://raw.githubusercontent.com/yuhonas/free-exercise-db/main/dist/exercises.json'
