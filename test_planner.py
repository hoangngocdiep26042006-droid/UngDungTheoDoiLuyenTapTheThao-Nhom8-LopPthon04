import unittest,tempfile
from pathlib import Path
from datetime import date,timedelta
from manager import FitnessManager
from planner import AutoPlanner
from weight_goal import WeightCoach
class PlannerTests(unittest.TestCase):
    def setUp(self):
        t=tempfile.TemporaryDirectory();self.addCleanup(t.cleanup);self.m=FitnessManager(Path(t.name),{'username':'student'});self.p=AutoPlanner(self.m)
    def setup_goal(self,w=58,target=55):
        self.m.save('metrics',dict(date=date.today().isoformat(),weight=w,height=157));WeightCoach(self.m).set(target,True)
    def test_preview_and_save(self):
        self.setup_goal();r=self.p.preview();self.assertEqual(len(r),7);self.assertEqual(self.m.list('plans'),[]);self.assertEqual(self.p.save(r),3);self.assertEqual(len(self.m.list('plans')),3)
    def test_duplicate_no_overwrite(self):
        self.setup_goal();r=self.p.preview();self.p.save(r);self.assertRaises(ValueError,self.p.save,r);self.assertEqual(len(self.m.list('plans')),3);self.assertEqual(self.p.preview()[0]['exercise'],'Đã có lịch')
    def test_missing_goal(self):self.assertRaises(ValueError,self.p.preview)
    def test_underweight(self):
        self.setup_goal(45,50);self.assertRaises(ValueError,self.p.preview);r=self.p.preview(cleared=True);self.assertTrue(all(x['minutes']<=10 for x in r))
    def test_isolation(self):
        self.setup_goal();self.p.save(self.p.preview());other=FitnessManager(self.m.folder,{'username':'other'});self.assertEqual(other.list('plans'),[])
    def test_options_phases_and_rotation(self):
        self.setup_goal(); rows=self.p.preview(minutes=18,available=[0,2,4],phases=True)
        active=[r for r in rows if r['sport']];self.assertEqual(len(active),9)
        for d in {r['date'] for r in active}:self.assertLessEqual(sum(r['minutes'] for r in active if r['date']==d),18)
        main=[r['exercise'] for r in active if r['exercise'] not in ('Khởi động nhẹ','Thả lỏng nhẹ')];self.assertEqual(len(set(main)),3);self.assertEqual(self.p.save(rows),9)
    def test_existing_adjacent_and_equipment(self):
        self.setup_goal();self.m.save('plans',dict(date=date.today().isoformat(),sport='Đi bộ',exercise='Đi bộ nhẹ',minutes=10));rows=self.p.preview(minutes=15,equipment='Cơ bản tại nhà');self.assertEqual(rows[0]['exercise'],'Đã có lịch');self.assertFalse(rows[1]['sport']);self.assertTrue(all(r['sport'] not in ('Đạp xe','Bơi lội') for r in rows))
    def test_low_no_phases(self):
        self.setup_goal(45,50);rows=self.p.preview(cleared=True,minutes=45,phases=True);self.assertEqual(len(rows),7);self.assertTrue(all(r['minutes']<=10 for r in rows))
