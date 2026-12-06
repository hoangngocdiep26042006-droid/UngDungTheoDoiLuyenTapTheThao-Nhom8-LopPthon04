"""Nghiệp vụ luyện tập: phân quyền, CRUD, tìm kiếm và thống kê."""
from dataclasses import asdict
from datetime import date, timedelta
from uuid import uuid4
import csv
import random
from models import Workout, CardioWorkout, StrengthWorkout, Plan, Goal, BodyMetric, valid_date
from config import SPORTS
from storage import JsonStore


class FitnessManager:
    classes = {'workouts': Workout, 'plans': Plan, 'goals': Goal, 'metrics': BodyMetric}

    def __init__(self, folder, user):
        self.folder = folder
        self.user = user

    def store(self, kind):
        if kind not in self.classes:
            raise ValueError('Loại dữ liệu không hợp lệ')
        return JsonStore(self.folder / f'{kind}.json')

    def allowed(self, row):
        return self.user['role'] == 'admin' or row['owner'] == self.user['username']

    def list(self, kind, sport='', day='', keyword=''):
        if day:
            valid_date(day)
        result = []
        for row in self.store(kind).read():
            if not self.allowed(row):
                continue
            if sport and row.get('sport') != sport:
                continue
            if day and row['date'] != day:
                continue
            if keyword.casefold() not in str(row).casefold():
                continue
            result.append(row)
        return result

    def users(self):
        if self.user['role'] != 'admin':
            raise ValueError('Chỉ quản trị viên được xem danh sách tài khoản.')
        result = []
        for account in JsonStore(self.folder / 'accounts.json').read():
            if account['role'] == 'user' and account.get('active', True):
                result.append(account['username'])
        return result

    def save(self, kind, fields, id=None, owner=None):
        store = self.store(kind)
        rows = store.read()
        old = None
        if id:
            for row in rows:
                if row['id'] == id:
                    old = row
                    break
            if old is None or not self.allowed(old):
                raise ValueError('Không có quyền hoặc bản ghi không tồn tại')
        # Admin quản lý bản ghi thay mặt User, không tạo nhật ký cho chính mình.
        if self.user['role'] == 'admin':
            target = old['owner'] if old else owner
            if not old and target not in self.users():
                raise ValueError('Hãy chọn người dùng đang hoạt động.')
            if old and owner and owner != target:
                raise ValueError('Không thể đổi chủ sở hữu bản ghi.')
        else:
            target = self.user['username']
            if owner and owner != target:
                raise ValueError('Không thể tạo dữ liệu cho người khác.')
        obj = self.classes[kind](id=id or uuid4().hex, owner=target, **fields)
        if kind == 'plans':
            for row in rows:
                if (row['id'] != obj.id and row['owner'] == obj.owner
                        and row['date'] == obj.date and row['sport'] == obj.sport
                        and row['exercise'].strip().casefold() == obj.exercise.strip().casefold()):
                    raise ValueError('Đã có kế hoạch cho bài tập này trong ngày đã chọn.')
        if old:
            rows[rows.index(old)] = asdict(obj)
        else:
            rows.append(asdict(obj))
        store.write(rows)
        return obj.id

    def delete(self, kind, id):
        store = self.store(kind)
        rows = store.read()
        for row in rows:
            if row['id'] == id and self.allowed(row):
                rows.remove(row)
                store.write(rows)
                return
        raise ValueError('Không có quyền hoặc bản ghi không tồn tại')

    def progress(self, goal):
        total = 0
        for row in self.list('workouts', goal['sport']):
            if row['owner'] == goal['owner'] and goal['date'] <= row['date'] <= goal['end']:
                total += row['minutes']
        return total, total / goal['minutes'] * 100

    def plan_progress(self, plan):
        total = 0
        for row in self.list('workouts', plan['sport'], plan['date']):
            if row['owner'] == plan['owner'] and row['exercise'].strip().casefold() == plan['exercise'].strip().casefold():
                total += row['minutes']
        return total, total / plan['minutes'] * 100

    def summary(self):
        minutes = score = 0
        for row in self.list('workouts'):
            if row['sport'] in ('Chạy bộ', 'Đạp xe', 'Bơi lội'):
                workout = CardioWorkout(**row)
            elif row['sport'] == 'Gym':
                workout = StrengthWorkout(**row)
            else:
                workout = Workout(**row)
            minutes += workout.minutes
            score += workout.score()
        return minutes, score

    def sample(self):
        for i in range(10):
            sport = random.choice(SPORTS)
            self.save('workouts', dict(date=(date.today()-timedelta(days=i)).isoformat(),
                sport=sport, exercise=sport+' cơ bản', minutes=random.randint(20,60), intensity=random.randint(3,8)))

    def export(self, path):
        with open(path, 'w', encoding='utf-8-sig', newline='') as file:
            writer = csv.DictWriter(file, fieldnames=list(Workout.__dataclass_fields__))
            writer.writeheader()
            writer.writerows(self.list('workouts'))
