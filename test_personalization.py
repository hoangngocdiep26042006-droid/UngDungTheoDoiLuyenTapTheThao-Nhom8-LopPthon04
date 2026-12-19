import tempfile,unittest
from pathlib import Path
from datetime import date
from auth import AuthManager
from manager import FitnessManager
from api import catalog,search_catalog,suggestions,sport_for
from weight_goal import WeightCoach

class PersonalizationTests(unittest.TestCase):
    def setUp(self):
        t=tempfile.TemporaryDirectory();self.addCleanup(t.cleanup);self.p=Path(t.name)
        self.auth=AuthManager(self.p);self.auth.register('otheruser','admin@example.com','Demo12345');self.auth.register('student','student@example.com','Demo12345')
        self.m=FitnessManager(self.p,dict(username='student',role='user'));self.day=date.today().isoformat()
    def test_categories(self):
        for sport in ('Pilates','HIIT','Calisthenics','Đi bộ','Yoga','Gym'):
            rows=search_catalog(self.p,sport=sport);self.assertTrue(rows);self.assertTrue(all(r['sport']==sport for r in rows))
        self.assertEqual(sport_for({'name':'Pilates Bridge'}),'Pilates')
    def test_filtered_recommendations(self):
        for sport in ('Yoga','Pilates','Gym','HIIT'):
            rows=suggestions(self.p,'loss',sport,'Mới bắt đầu');self.assertTrue(rows);self.assertTrue(all(r['sport']==sport and r in catalog(self.p) for r in rows))
        self.assertEqual(suggestions(self.p,'unsafe','Gym'),[])
    def test_preferences_persist(self):
        self.m.save('metrics',dict(date=self.day,weight=60,height=160));c=WeightCoach(self.m);c.set(50,True,sport='Pilates',level='Trung cấp')
        self.assertEqual(c.get()['sport'],'Pilates');self.assertTrue(all(r['sport']=='Pilates' for r in c.status()['recommendations']))
        c.set(50,True,sport='Yoga');self.assertEqual(c.get()['start'],60);self.assertEqual(c.get()['sport'],'Yoga')
    def test_batch_plan(self):
        self.m.save_plans(self.day,'Pilates',['Pilates Bridge','Pelvic Curl'],20)
        self.assertEqual(len(self.m.list('plans')),2)
        with self.assertRaises(ValueError):self.m.save_plans(self.day,'Pilates',['Single Leg Stretch','Pilates Bridge'],20)
        self.assertEqual(len(self.m.list('plans')),2)
    def test_batch_permissions(self):
        with self.assertRaises(ValueError):self.m.save_plans(self.day,'Yoga',['Yoga cơ bản'],20,'other')
        self.assertFalse(self.m.list('plans'))
    def test_new_sport_progress(self):
        self.m.save_plans(self.day,'Pilates',['Pilates Bridge'],60)
        self.m.save('workouts',dict(date=self.day,sport='Pilates',exercise='Pilates Bridge',minutes=30,intensity=5))
        self.assertEqual(self.m.plan_progress(self.m.list('plans')[0]),(30,50))
        self.assertEqual(self.m.summary(),(30,150))
if __name__=='__main__':unittest.main()
