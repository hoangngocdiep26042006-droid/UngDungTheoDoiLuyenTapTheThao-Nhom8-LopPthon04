from dataclasses import dataclass, asdict
from datetime import date
import re, math
from config import SPORTS

def valid_date(s):
    if not re.fullmatch(r'\d{4}-\d{2}-\d{2}', s): raise ValueError('Ngày phải có dạng YYYY-MM-DD')
    try:
        date.fromisoformat(s)
    except ValueError as exc:
        raise ValueError('Ngày không tồn tại trong lịch.') from exc
    return s

def number(s, low, high):
    try:
        if isinstance(s,bool): raise ValueError
        v = float(s)
    except (ValueError,TypeError) as exc:
        raise ValueError('Vui lòng nhập giá trị số hợp lệ (dùng dấu chấm cho số thập phân).') from exc
    if not math.isfinite(v) or not low <= v <= high: raise ValueError(f'Giá trị phải từ {low} đến {high}')
    return v
@dataclass
class Workout:
    id: str
    owner: str
    date: str
    sport: str
    exercise: str
    minutes: float
    intensity: float
    def __post_init__(self):
        valid_date(self.date)
        if self.sport not in SPORTS or not self.exercise.strip(): raise ValueError('Chọn môn và nhập bài tập')
        self.minutes = number(self.minutes,0.01,1440); self.intensity = number(self.intensity,1,10)
    def score(self): return self.minutes * self.intensity
class CardioWorkout(Workout):
    def score(self): return super().score()*1.2
class StrengthWorkout(Workout):
    def score(self): return super().score()*1.1
@dataclass
class Plan:
    id: str
    owner: str
    date: str
    sport: str
    exercise: str
    minutes: float
    def __post_init__(self):
        valid_date(self.date)
        if self.sport not in SPORTS or not self.exercise.strip(): raise ValueError('Chọn môn và nhập bài tập')
        self.minutes = number(self.minutes,0.01,1440)
@dataclass
class BodyMetric:
    id: str
    owner: str
    date: str
    weight: float
    height: float
    def __post_init__(self):
        valid_date(self.date); self.weight=number(self.weight,20,350); self.height=number(self.height,50,250)
    @property
    def bmi(self): return round(self.weight/(self.height/100)**2,2)
@dataclass
class Goal:
    id: str
    owner: str
    date: str
    end: str
    sport: str
    minutes: float
    def __post_init__(self):
        valid_date(self.date); valid_date(self.end)
        if self.end<self.date or self.sport not in SPORTS: raise ValueError('Khoảng ngày hoặc môn không hợp lệ')
        self.minutes=number(self.minutes,1,100000)
