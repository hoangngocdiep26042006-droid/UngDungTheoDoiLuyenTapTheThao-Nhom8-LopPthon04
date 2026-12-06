from pathlib import Path
import sys

BASE = Path(sys.executable).parent if getattr(sys, 'frozen', False) else Path(__file__).resolve().parent
DATA = BASE / ('sample_data' if '--sample' in sys.argv else 'data')
SPORTS = ('Chạy bộ', 'Đạp xe', 'Gym', 'Bơi lội', 'Yoga')
API_URL = 'https://wger.de/api/v2/exerciseinfo/?language=2&limit=50'
APP_NAME = 'FITORA'
APP_SUBTITLE = 'Quản lý luyện tập thể thao'
