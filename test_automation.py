import unittest,tempfile,csv,zipfile
from pathlib import Path
from datetime import date,timedelta
from automation import PersonalTools,SessionClock,backup
from manager import FitnessManager
from auth import AuthManager

class AutomationTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.folder=Path(self.tmp.name);self.m=FitnessManager(self.folder,{'username':'one'});self.other=FitnessManager(self.folder,{'username':'two'});self.t=PersonalTools(self.m);self.today=date.today()
    def save(self,kind,days=0,manager=None,**kw):
        f=dict(date=(self.today+timedelta(days=days)).isoformat(),sport='Đi bộ',exercise='Đi bộ nhẹ',minutes=20);f.update(kw)
        if kind=='workouts':f['intensity']=3
        return (manager or self.m).save(kind,f)
    def test_clock_pause(self):
        now=[0];c=SessionClock(lambda:now[0]);c.start();now[0]=65;c.pause();now[0]=100;c.start();now[0]=155;self.assertEqual(c.minutes(),2)
    def test_short_clock(self):
        c=SessionClock(lambda:0);c.start();self.assertRaises(ValueError,c.minutes)
    def test_week_isolation(self):
        self.save('plans',-1);self.save('workouts',-1,minutes=15);self.save('workouts',-8,minutes=10);self.save('workouts',-1,self.other,minutes=99);a,b=self.t.weekly();self.assertEqual((a['minutes'],b['minutes'],a['completion']),(15,10,75))
    def test_missed_and_apply(self):
        ident=self.save('plans',-2);partial=self.save('plans',-3);self.save('workouts',-3,minutes=5);other=self.save('plans',-1,self.other);p=self.t.propose();self.assertEqual(len(p),2);self.assertEqual(p[0][0]['id'],ident);self.t.apply(p);rows=self.m.list('plans');self.assertEqual(next(r for r in rows if r['id']==ident)['date'],p[0][1]);self.assertEqual(next(r for r in rows if r['id']==partial)['minutes'],5);self.assertEqual(sum(r['minutes'] for r in rows),40);self.assertEqual(self.m.list('workouts')[0]['minutes'],5);self.assertEqual(self.other.list('plans')[0]['id'],other);self.assertRaises(ValueError,self.t.apply,p)
    def test_streak(self):
        for i in (-2,-1,0):self.save('workouts',i,minutes=40)
        self.save('workouts',0,self.other);c,b,badges=self.t.achievements();self.assertEqual((c,b),(3,3));self.assertTrue(dict(badges)['100 phút tích lũy'])
    def test_exports(self):
        self.save('workouts',0,exercise='=1+1');self.save('workouts',-2);self.save('workouts',0,self.other);p=self.folder/'out.csv';day=self.today.isoformat();self.assertEqual(self.t.export(p,'workouts',day,day),1)
        with p.open(encoding='utf-8-sig') as f:r=list(csv.reader(f));self.assertEqual(r[1][2],"'=1+1")
        for k in ('plans','metrics','goals','report'):self.t.export(p,k)
        self.assertRaises(ValueError,self.t.export,p,'report','2026-12-02','2026-12-01')
    def test_backup(self):
        self.save('workouts');p=backup(self.folder);self.assertEqual(backup(self.folder),p)
        with zipfile.ZipFile(p) as z:self.assertIn('workouts.json',z.namelist());self.assertIsNone(z.testzip())
