"""Tạo dữ liệu giả lập cho 5 người dùng; không sinh buổi tập cho admin."""
import argparse
import random
from datetime import date, timedelta
from config import BASE, SPORTS
from auth import AuthManager
from manager import FitnessManager
from storage import JsonStore


def seed(reset=False, folder=None):
    folder = folder or BASE / 'sample_data'
    folder.mkdir(parents=True, exist_ok=True)
    if reset:
        for name in ('accounts','audit','workouts','plans','goals','metrics','exercises_api'):
            for suffix in ('.json','.bak','.tmp'):
                (folder / (name+suffix)).unlink(missing_ok=True)
    auth = AuthManager(folder)
    if auth.store.read():
        raise ValueError('Đã có tài khoản. Chỉ dùng --reset để đặt lại sample_data.')
    auth.register('admin','admin@example.com','Demo12345','admin')
    rng = random.Random(16)
    exercises = dict(zip(SPORTS, ('Chạy nhẹ','Đạp xe đường bằng','Squat','Bơi tự do','Yoga cơ bản')))
    today = date.today()
    for i, count in enumerate((20,15,18,25,12),1):
        name = f'user{i:02d}'
        auth.register(name,name+'@example.com','Demo12345')
        m = FitnessManager(folder,{'username':name,'role':'user'})
        for j in range(count):
            sport = SPORTS[(j+i)%len(SPORTS)]
            m.save('workouts',dict(date=(today-timedelta(days=j)).isoformat(),sport=sport,exercise=exercises[sport],minutes=rng.randint(25,75),intensity=rng.randint(3,8)))
        for j,sport in enumerate(SPORTS[:3]):
            m.save('plans',dict(date=(today+timedelta(days=j)).isoformat(),sport=sport,exercise=exercises[sport],minutes=45))
            m.save('goals',dict(date=(today-timedelta(days=14)).isoformat(),end=(today+timedelta(days=7)).isoformat(),sport=sport,minutes=100+j*50))
        for j in range(3):
            m.save('metrics',dict(date=(today-timedelta(days=j*7)).isoformat(),weight=55+i*3+j/2,height=160+i*3))
    JsonStore(folder/'exercises_api.json').write([])
    JsonStore(folder/'audit.json').write([])
    FitnessManager(folder,{'username':'admin','role':'admin'}).export(folder/'sample.csv')
    for p in folder.glob('*.bak'): p.unlink()

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--reset',action='store_true')
    seed(parser.parse_args().reset)
    print('Đã tạo dữ liệu mẫu trong sample_data.')
