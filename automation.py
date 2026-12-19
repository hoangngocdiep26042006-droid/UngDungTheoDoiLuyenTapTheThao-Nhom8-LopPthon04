"""Personal training automation; no automatic medical or exercise prescriptions."""
from datetime import date, timedelta
from collections import Counter
from uuid import uuid4
from pathlib import Path
import csv, os, tempfile, zipfile, time
from models import valid_date, BodyMetric, number

class SessionClock:
    def __init__(self, clock=time.monotonic, limit_seconds=None):
        self.clock=clock; self.elapsed=0.; self.started=None; self.limit_seconds=limit_seconds
    def start(self):
        if self.started is None and (self.limit_seconds is None or self.elapsed < self.limit_seconds): self.started=self.clock()
    def pause(self):
        if self.started is not None:
            self.elapsed=self.seconds; self.started=None
    @property
    def seconds(self):
        value=self.elapsed+(max(0,self.clock()-self.started) if self.started is not None else 0)
        return min(value,self.limit_seconds) if self.limit_seconds is not None else value
    def minutes(self):
        self.pause()
        if self.elapsed<60 and not (self.limit_seconds is not None and self.elapsed>=self.limit_seconds): raise ValueError('Cần ít nhất 60 giây tập thực tế để lưu nhật ký.')
        return min(round(self.elapsed/60,2),self.limit_seconds/60) if self.limit_seconds is not None else round(self.elapsed/60,2)

EXPORTS={'Nhật ký luyện tập':'workouts','Kế hoạch luyện tập':'plans','Chỉ số cơ thể':'metrics','Tiến độ mục tiêu':'goals','Báo cáo tổng hợp':'report'}
class PersonalTools:
    def __init__(self, manager): self.m=manager
    def report(self,start,end):
        valid_date(start);valid_date(end)
        if start>end: raise ValueError('Ngày bắt đầu phải trước hoặc bằng ngày kết thúc.')
        rows=lambda k:[r for r in self.m.list(k) if start<=r['date']<=end]
        w=rows('workouts');p=rows('plans');metrics=sorted(rows('metrics'),key=lambda r:r['date'])
        sports=Counter()
        for r in w:sports[r['sport']]+=r['minutes']
        planned=sum(r['minutes'] for r in p); actual=sum(r['minutes'] for r in w)
        matched=sum(min(r['minutes'],self.m.plan_progress(r)[0]) for r in p)
        return dict(sessions=len(w),minutes=actual,planned=planned,matched=matched,completion=matched/planned*100 if planned else None,completed=sum(self.m.plan_progress(r)[1]>=100 for r in p),plans=len(p),favorite=sports.most_common(1)[0][0] if sports else '—',weight_change=metrics[-1]['weight']-metrics[0]['weight'] if len(metrics)>=2 else None)
    def weekly(self,today=None):
        today=today or date.today(); start=today-timedelta(days=6)
        return self.report(start.isoformat(),today.isoformat()),self.report((start-timedelta(days=7)).isoformat(),(start-timedelta(days=1)).isoformat())
    def achievements(self,today=None):
        today=today or date.today(); w=[r for r in self.m.list('workouts') if r['date']<=today.isoformat()];days={date.fromisoformat(r['date']) for r in w};best=run=0;last=None
        for d in sorted(days):
            run=run+1 if last and d-last==timedelta(days=1) else 1;best=max(best,run);last=d
        d=today if today in days else today-timedelta(days=1);current=0
        while d in days:current+=1;d-=timedelta(days=1)
        total=sum(r['minutes'] for r in w); goals=self.m.list('goals');done=any(self.m.progress(g)[1]>=100 for g in goals)
        return current,best,[('Buổi tập đầu tiên',bool(w)),('100 phút tích lũy',total>=100),('3 ngày hoạt động',len(days)>=3),('Đạt mục tiêu',done)]
    def missed(self,today=None):
        today=today or date.today();return sorted([r for r in self.m.list('plans') if r['date']<today.isoformat() and self.m.plan_progress(r)[1]<100],key=lambda r:r['date'],reverse=True)
    def propose(self,today=None):
        today=today or date.today();occupied={r['date'] for r in self.m.list('plans')};result=[]
        for r in self.missed(today):
            # Keep rest days and look farther ahead if the next week is occupied.
            for i in range(1,31):
                d=today+timedelta(days=i);s=d.isoformat()
                if all((d+timedelta(days=j)).isoformat() not in occupied for j in (-1,0,1)):
                    result.append((r,s));occupied.add(s);break
            if len(result)>=3:break
        return result
    def apply(self,proposals,today=None):
        today=today or date.today(); allowed={(r['id'],d) for r,d in self.propose(today)}; changes={r['id']:d for r,d in proposals}
        if not changes or any((i,d) not in allowed for i,d in changes.items()):raise ValueError('Đề xuất đã thay đổi. Hãy mở lại cửa sổ.')
        store=self.m.store('plans');rows=store.read()
        extra=[]
        for r in rows:
            if self.m.allowed(r) and r['id'] in changes:
                actual=min(r['minutes'],self.m.plan_progress(r)[0]);remaining=round(r['minutes']-actual,2)
                if actual>0:
                    extra.append(dict(r,id=uuid4().hex,date=changes[r['id']],minutes=remaining))
                    r['minutes']=actual
                else:r['date']=changes[r['id']]
        store.write(rows+extra);return len(changes)
    def export(self,path,kind,start='0001-01-01',end='9999-12-31'):
        valid_date(start);valid_date(end)
        if start>end:raise ValueError('Khoảng ngày không hợp lệ.')
        if kind=='report':
            r=self.report(start,end);headers=['Chỉ số','Giá trị']; rows=[('Từ ngày',start),('Đến ngày',end),('Số bản ghi buổi tập',r['sessions']),('Thời lượng thực tế (phút)',r['minutes']),('Thời lượng dự kiến (phút)',r['planned']),('Thời lượng khớp kế hoạch (phút)',r['matched']),('Hoàn thành kế hoạch (%)',r['completion']),('Kế hoạch hoàn thành',r['completed']),('Tổng kế hoạch',r['plans']),('Môn tập nhiều nhất',r['favorite']),('Thay đổi cân nặng (kg)',r['weight_change'])]
            rows.append(('Nhận xét', 'Chưa có kế hoạch để đối chiếu' if r['completion'] is None else 'Đã hoàn thành thời lượng kế hoạch' if r['completion']>=100 else 'Còn '+format(r['planned']-r['matched'],'.1f')+' phút theo kế hoạch'))
            for g in self.m.list('goals'):
                if g['date']<=end and g['end']>=start:
                    actual=sum(w['minutes'] for w in self.m.list('workouts',g['sport']) if max(start,g['date'])<=w['date']<=min(end,g['end']))
                    rows.append((f"Mục tiêu {g['sport']} ({g['date']} đến {g['end']})",f"{actual:g}/{g['minutes']:g} phút trong kỳ xuất ({min(100,actual/g['minutes']*100):.1f}%)"))
        else:
            fields={'workouts':['date','sport','exercise','minutes','intensity'],'plans':['date','sport','exercise','minutes'],'metrics':['date','weight','height'],'goals':['date','end','sport','minutes']}[kind]
            names={'date':'Ngày','end':'Đến ngày','sport':'Môn','exercise':'Bài tập','minutes':'Phút','intensity':'Cường độ','weight':'Cân nặng (kg)','height':'Chiều cao (cm)'};headers=[names[k] for k in fields];rows=[]
            if kind=='metrics':headers+=['BMI']
            if kind in ('plans','goals'):headers+=['Thực tế (phút)','Tiến độ (%)']
            for r in sorted(self.m.list(kind),key=lambda r:r['date']):
                if not (start<=r['date']<=end):continue
                row=[r[k] for k in fields]
                if kind=='metrics':row+=[BodyMetric(**r).bmi]
                if kind in ('plans','goals'):row+=list(self.m.plan_progress(r) if kind=='plans' else self.m.progress(r))
                rows.append(row)
        def safe(v):
            return "'"+v if isinstance(v,str) and v.lstrip().startswith(('=','+','-','@')) else v
        with open(path,'w',encoding='utf-8-sig',newline='') as f:
            w=csv.writer(f);w.writerow(headers);w.writerows([safe(v) for v in row] for row in rows)
        return len(rows)

def backup(folder,today=None,force=False):
    """Daily local snapshot, all local profiles. No external transfer."""
    folder=Path(folder);today=today or date.today();dest=folder/'backups';dest.mkdir(exist_ok=True)
    target=dest/f'FITORA_{today.isoformat()}.zip'
    if target.exists() and not force:return target
    from storage import JsonStore
    files=list(folder.glob('*.json'))
    for f in files:JsonStore(f).read()
    fd,tmp=tempfile.mkstemp(dir=dest,suffix='.tmp');os.close(fd)
    try:
        with zipfile.ZipFile(tmp,'w',zipfile.ZIP_DEFLATED) as z:
            for f in files:z.write(f,f.name)
        os.replace(tmp,target)
    finally:
        if os.path.exists(tmp):os.unlink(tmp)
    return target
