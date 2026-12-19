"""Tạo bộ dữ liệu DEMO giả lập của nhóm 4 người, không phải dữ liệu sức khỏe thật.
Mặc định chỉ tạo trong sample_data; --reset chỉ xóa dữ liệu mẫu sau khi được chỉ định.
"""
import argparse
from datetime import date, timedelta
from config import BASE
from auth import AuthManager
from manager import FitnessManager
from storage import JsonStore
from weight_goal import WeightCoach

# Tài khoản minh họa theo yêu cầu nhóm; mật khẩu khởi tạo chỉ dùng để demo offline.
MEMBERS = [
    ('ngocdiep','diep0062','diep','Đi bộ',157,[59,58.8,58.5,58.2,58],55,'Trung cấp',180,
     ['Đi bộ nhanh']*5,[30,40,30,40,40],[30,35,30,40,45],[4,5,5,6,6]),
    ('thuydung','dung0070','dung','Gym',157,[44,44.2,44.5,44.8,45],50,'Mới bắt đầu',150,
     ['Squat','Glute Bridge','Chống đẩy tường','Squat','Glute Bridge'],[30]*5,[25,30,20,25,30],[5,5,4,6,5]),
    ('huyenny','ny0254','huyenny','Yoga',157,[44,44.2,44.5,44.8,45],49,'Mới bắt đầu',120,
     ['Yoga cơ bản','Tư thế cây','Tư thế em bé','Yoga cơ bản','Yoga cơ bản'],[25,20,20,30,25],[25,20,15,30,30],[3,3,2,4,4]),
    ('kimphung','phung0270','phung','Pilates',143,[39,39.3,39.5,39.8,40],43,'Mới bắt đầu',150,
     ['Pilates Bridge','Single Leg Stretch','Pelvic Curl','Pilates Bridge','Single Leg Stretch'],[30]*5,[25,20,25,25,25],[4,4,5,5,4]),
]
FILES=('accounts','workouts','plans','goals','metrics','exercises_api','exercises_free','weight_goals')

def seed(reset=False, folder=None, today=None):
    folder = folder or BASE/'sample_data'
    folder.mkdir(parents=True, exist_ok=True)
    if reset:
        for name in FILES:
            for suffix in ('.json','.bak','.tmp'):
                (folder/(name+suffix)).unlink(missing_ok=True)
    if any(JsonStore(folder/(name+'.json')).read() for name in FILES):
        raise ValueError('Thư mục đã có dữ liệu; không ghi đè. Chỉ đặt lại sample_data nếu cần.')
    today=today or date.today()
    auth=AuthManager(folder)
    for username,email_prefix,pass_prefix,sport,height,weights,target,level,goal,exercises,planned,actual,intensities in MEMBERS:
        auth.register(username,email_prefix+'@gmail.com',pass_prefix+'12345',{'ngocdiep': 'Hoàng Ngọc Diệp', 'thuydung': 'Nguyễn Thị Thùy Dung', 'huyenny': 'Nguyễn Ánh Huyền Ny', 'kimphung': 'Võ Thị Kim Phụng'}[username])
        m=FitnessManager(folder,dict(username=username))
        # 5 lần đo giả lập, rồi mục tiêu cân nặng và 5 nhật ký có kế hoạch khớp.
        for offset,weight in zip((30,23,16,9,0),weights):
            m.save('metrics',dict(date=(today-timedelta(days=offset)).isoformat(),weight=weight,height=height))
        WeightCoach(m).set(target,True,sport=sport,level=level)
        m.save('goals',dict(date=(today-timedelta(days=6)).isoformat(),end=(today+timedelta(days=14)).isoformat(),sport=sport,minutes=goal))
        for offset,exercise,p,a,intensity in zip((6,5,3,2,0),exercises,planned,actual,intensities):
            day=(today-timedelta(days=offset)).isoformat()
            m.save('plans',dict(date=day,sport=sport,exercise=exercise,minutes=p))
            m.save('workouts',dict(date=day,sport=sport,exercise=exercise,minutes=a,intensity=intensity))
        for offset,exercise,p in zip((2,4),exercises[:2],planned[:2]):
            m.save('plans',dict(date=(today+timedelta(days=offset)).isoformat(),sport=sport,exercise=exercise,minutes=p))
    for name in ('exercises_api','exercises_free'):
        JsonStore(folder/(name+'.json')).write([])
    import csv
    from models import Workout
    with (folder/'sample.csv').open('w',encoding='utf-8-sig',newline='') as file:
        writer=csv.DictWriter(file,fieldnames=list(Workout.__dataclass_fields__))
        writer.writeheader();writer.writerows(JsonStore(folder/'workouts.json').read())
    for p in folder.glob('*.bak'):p.unlink()

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--reset',action='store_true',help='Đặt lại riêng sample_data; không sửa data')
    seed(parser.parse_args().reset)
    print('Đã tạo dữ liệu demo trong sample_data.')
