"""Mục tiêu cân nặng cá nhân, liên kết nhật ký/kế hoạch qua chủ sở hữu và ngày.
Không dự đoán tốc độ thay đổi cân nặng, không kê đơn tập hoặc ăn kiêng.
"""
from datetime import date, timedelta
from models import BodyMetric, number
from storage import JsonStore
from api import suggestions
from config import SPORTS

class WeightCoach:
    def __init__(self, manager):
        self.m=manager
        self.store=JsonStore(manager.folder/'weight_goals.json')
    def owner(self, owner=None):
        if owner and owner!=self.m.user['username']: raise ValueError('Không có quyền truy cập mục tiêu của người khác.')
        return self.m.user['username']
    def metrics(self, owner=None):
        owner=self.owner(owner)
        return sorted([r for r in self.m.list('metrics') if r['owner']==owner and r['date']<=date.today().isoformat()],key=lambda r:r['date'])
    def get(self, owner=None):
        owner=self.owner(owner)
        return next((r for r in self.store.read() if r['owner']==owner),None)
    def set(self, target, adult, owner=None, sport="", level="Mới bắt đầu"):
        owner=self.owner(owner)
        if adult is not True: raise ValueError('Tính năng gợi ý BMI này chỉ dành cho người từ 18 tuổi trở lên.')
        metrics=self.metrics(owner)
        if not metrics: raise ValueError('Hãy lưu chỉ số cơ thể hiện tại trước (ngày không ở tương lai).')
        current=BodyMetric(**metrics[-1]); target=number(target,20,350)
        target_bmi=target/(current.height/100)**2
        if target_bmi<18.5 or (current.bmi<18.5 and target<current.weight):
            raise ValueError('Mục tiêu cân nặng thấp có thể không an toàn. BMI mục tiêu dưới 18,5 không được hỗ trợ; hãy trao đổi với chuyên gia y tế.')
        if sport and sport not in SPORTS:raise ValueError('Môn yêu thích không hợp lệ.')
        if level not in ('Mới bắt đầu','Trung cấp','Nâng cao'):raise ValueError('Trình độ không hợp lệ.')
        old=self.get(owner)
        if old and old['target']==target:
            goal=dict(old,sport=sport,level=level)
            self.store.write([r for r in self.store.read() if r['owner']!=owner]+[goal]);return goal
        goal=dict(owner=owner,target=target,start=current.weight,start_date=date.today().isoformat(),baseline_metric_id=current.id,adult=True,sport=sport,level=level)
        rows=[r for r in self.store.read() if r['owner']!=owner]+[goal];self.store.write(rows);return goal
    def remove(self, owner=None):
        owner=self.owner(owner);self.store.write([r for r in self.store.read() if r['owner']!=owner])
    def status(self, owner=None):
        owner=self.owner(owner); metrics=self.metrics(owner); goal=self.get(owner)
        if not metrics: return dict(metrics=[],goal=goal,current=None,mode='unsafe',percent=None,remaining=None,recommendations=[])
        current=BodyMetric(**metrics[-1]);mode='maintain';percent=None;remaining=None;target_bmi=None;notice=''
        if goal:
            target_bmi=goal['target']/(current.height/100)**2
            delta=goal['target']-goal['start']; remaining=goal['target']-current.weight
            percent=(current.weight-goal['start'])/delta*100 if delta else None
            mode='loss' if delta<0 and remaining < -0.05 else 'gain' if delta>0 and remaining > 0.05 else 'maintain'
            # Không đề xuất giảm tiếp khi BMI hiện tại hoặc mục tiêu thấp.
            if target_bmi<18.5 or current.bmi<18.5 and mode=='loss':mode='unsafe';notice='BMI hiện tại hoặc BMI mục tiêu thấp; không đề xuất giảm cân.'
            elif current.bmi<18.5:mode='unsafe';notice='BMI hiện tại thấp; nên tham khảo chuyên gia trước khi chọn bài tập.'
            elif mode=='gain' and target_bmi>=30:mode='unsafe';notice='Mục tiêu tăng cân có BMI cao; nên trao đổi với chuyên gia trước khi lựa chọn bài tập.'
        else: mode='unsafe';notice='Nhập mục tiêu và xác nhận độ tuổi để xem gợi ý.'
        return dict(metrics=metrics,goal=goal,current=current,mode=mode,percent=percent,remaining=remaining,target_bmi=target_bmi,
                    notice=notice,recommendations=suggestions(self.m.folder,mode,goal.get('sport',''),goal.get('level','Mới bắt đầu')) if goal and goal.get('adult') is True else [])
    def activity(self,owner=None,days=7):
        owner=self.owner(owner); dates=[(date.today()-timedelta(days=i)).isoformat() for i in range(days-1,-1,-1)]
        plans=self.m.list('plans'); workouts=self.m.list('workouts')
        return [(d,sum(r['minutes'] for r in plans if r['owner']==owner and r['date']==d),sum(r['minutes'] for r in workouts if r['owner']==owner and r['date']==d)) for d in dates]
