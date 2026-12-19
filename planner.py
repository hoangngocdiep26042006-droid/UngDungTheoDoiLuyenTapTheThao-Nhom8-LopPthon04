"""Đề xuất lịch tham khảo, không phải chỉ định y tế; không ghi đè lịch cũ."""
from datetime import date,timedelta
from dataclasses import asdict
from uuid import uuid4
from collections import Counter
from models import Plan, number
from weight_goal import WeightCoach
from api import basic_catalog
from planner_catalog import EXTRA
from config import SPORTS

EQUIPMENT=('Cơ bản tại nhà','Có tạ đơn','Có xe đạp','Có hồ bơi','Tất cả dụng cụ')
GROUP={r[1]:r[4] for r in EXTRA}
GROUP.update({'Squat':'lower','Glute Bridge':'lower','Bodyweight Squat':'lower','Chống đẩy tường':'upper','Wall Push-up':'upper','Pilates Bridge':'lower','Single Leg Stretch':'core','Pelvic Curl':'core'})
def group(r):
    return GROUP.get(r.get('name',r.get('exercise')), 'mobility' if r['sport']=='Yoga' else 'core' if r['sport']=='Pilates' else 'cardio')

class AutoPlanner:
    def __init__(self, manager): self.m=manager
    def preview(self,start=None,cleared=False,minutes=25,equipment=EQUIPMENT[0],available=None,phases=False):
        start=start or date.today()
        if start<date.today(): raise ValueError('Ngày bắt đầu không được ở quá khứ.')
        minutes=int(number(minutes,5,45))
        if equipment not in EQUIPMENT: raise ValueError('Dụng cụ không hợp lệ.')
        available=set(range(7) if available is None else available)
        if not available or not available<=set(range(7)): raise ValueError('Chọn ít nhất một ngày rảnh.')
        state=WeightCoach(self.m).status();current=state['current'];goal=state['goal']
        if not current or not goal or not goal.get('adult'): raise ValueError('Hãy ghi chỉ số cơ thể và lưu mục tiêu cân nặng (từ 18 tuổi).')
        low=current.bmi<18.5
        if state['mode']=='unsafe' and not (low and goal['target']>current.weight and cleared and 18.5<=state['target_bmi']<25): raise ValueError('Chưa phù hợp để tự tạo lịch. Nếu BMI thấp, chỉ tiếp tục sau khi chuyên gia xác nhận có thể vận động nhẹ.')
        mode='gain' if low else state['mode']; preferred=goal.get('sport','');level=goal.get('level','Mới bắt đầu')
        cap=min(minutes,10 if low else 20 if level=='Mới bắt đầu' else 30 if level=='Trung cấp' else 35)
        workouts=self.m.list('workouts');plans=self.m.list('plans');occupied={r['date'] for r in plans}
        # History influences variety and duration, never automatic escalation.
        recent=[r for r in workouts if (start-timedelta(days=28)).isoformat()<=r['date']<start.isoformat()]
        if recent and not low: cap=min(cap,max(5,int(sum(r['minutes'] for r in recent)/len(recent))))
        permitted={'Không','Thảm','Tường','Ghế','Không / tùy biến'}
        permitted.update({'Có tạ đơn':{'Tạ đơn'},'Có xe đạp':{'Xe đạp'},'Có hồ bơi':{'Hồ bơi'}}.get(equipment,set()))
        pool=[r for r in basic_catalog() if (equipment=='Tất cả dụng cụ' or r['equipment'] in permitted) and group(r) not in ('warmup','cooldown')]
        if low: pool=[r for r in pool if r['name'] in ('Đi bộ nhẹ','Đi bộ thư giãn','Tư thế em bé','Tư thế núi','Xoay vai nhẹ')]
        else:
            # HIIT and unknown API difficulty are deliberately excluded from automatic schedules.
            allowed={'Gym','Calisthenics','Pilates','Yoga','Đi bộ'}
            if mode!='gain': allowed.update(('Đạp xe','Bơi lội','Chạy bộ'))
            if level=='Mới bắt đầu': allowed.discard('Chạy bộ')
            pool=[r for r in pool if r['sport'] in allowed]
        if not pool: raise ValueError('Không có bài phù hợp với dụng cụ đã chọn.')
        counts=Counter(r['exercise'].casefold() for r in recent+plans if (start-timedelta(days=28)).isoformat()<=r['date']<=(start+timedelta(days=6)).isoformat())
        result=[]; used=set(); previous_group=None; scheduled=set(); sessions=0
        for i in range(7):
            day=start+timedelta(days=i); ds=day.isoformat()
            if ds in occupied: result.append(dict(date=ds,sport='',exercise='Đã có lịch',minutes=0));continue
            adjacent=any((day+timedelta(days=j)).isoformat() in occupied|scheduled for j in (-1,1))
            if i not in available or adjacent or sessions>=3:
                result.append(dict(date=ds,sport='',exercise='Không rảnh' if i not in available else 'Nghỉ',minutes=0));continue
            def rank(r):
                g=group(r);name=r['name'].casefold()
                focus=(g in ('upper','lower','core')) if mode=='gain' else (g=='cardio')
                return (name in used, g==previous_group, r['sport']!=preferred if sessions!=1 else not focus, counts[name], not focus, r['name'])
            r=min(pool,key=rank);g=group(r);used.add(r['name'].casefold());previous_group=g;scheduled.add(ds);sessions+=1
            # Warmup/cooldown are real timed tasks, included in the daily cap.
            extra=min(3,cap//4) if phases and not low and cap>=12 else 0
            if extra: result.append(dict(date=ds,sport='Đi bộ',exercise='Khởi động nhẹ',minutes=extra))
            result.append(dict(date=ds,sport=r['sport'],exercise=r['name'],minutes=cap-2*extra))
            if extra: result.append(dict(date=ds,sport='Đi bộ',exercise='Thả lỏng nhẹ',minutes=extra))
        return result
    def save(self,rows):
        store=self.m.store('plans');existing=store.read();owner=self.m.user['username'];occupied={r['date'] for r in existing if r['owner']==owner};new=[];keys=set();totals=Counter()
        for r in rows:
            if not r.get('sport'): continue
            if r['date']<date.today().isoformat() or r['date'] in occupied: raise ValueError('Ngày đã có lịch hoặc đã qua; hãy tạo lại đề xuất.')
            p=Plan(id=uuid4().hex,owner=owner,**{k:r[k] for k in ('date','sport','exercise','minutes')});key=(p.date,p.sport,p.exercise.casefold())
            if key in keys: raise ValueError('Bài tập trùng trong đề xuất.')
            keys.add(key);totals[p.date]+=p.minutes
            if totals[p.date]>45: raise ValueError('Thời lượng đề xuất vượt giới hạn.')
            new.append(asdict(p))
        if not new: raise ValueError('Không có buổi mới để lưu.')
        store.write(existing+new);return len(new)
