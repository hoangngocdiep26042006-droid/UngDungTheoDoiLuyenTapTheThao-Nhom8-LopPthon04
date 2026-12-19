"""Kiểm thử tính năng mới FITORA — mạng giả lập, dữ liệu tạm."""
import unittest, tempfile, json, io
from pathlib import Path
from datetime import date, timedelta
from unittest.mock import patch
from urllib.error import URLError
from api import fetch, fetch_free, catalog, search_catalog, suggestions
from auth import AuthManager
from manager import FitnessManager
from weight_goal import WeightCoach
from storage import JsonStore

class UpgradeTests(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory();self.addCleanup(tmp.cleanup);self.p=Path(tmp.name)
        a=AuthManager(self.p);a.register('otheruser','admin@example.com','Demo12345');a.register('student','student@example.com','Demo12345');a.register('other','other@example.com','Demo12345')
        self.m=FitnessManager(self.p,dict(username='student',role='user'));self.coach=WeightCoach(self.m)
        self.today=date.today().isoformat();self.m.save('metrics',dict(date=self.today,weight=60,height=160))
    def fixture(self):
        return [dict(id='walk',name='Walking, Treadmill',primaryMuscles=['quadriceps'],equipment='machine',level='beginner',category='cardio'),dict(id='danger',name='Advanced Jump',level='expert',category='plyometrics')]
    def test_second_source(self):
        with patch('api.urlopen',return_value=io.BytesIO(json.dumps(self.fixture()).encode())): self.assertEqual(len(fetch_free(self.p)),2)
        self.assertEqual(len(search_catalog(self.p,source='Free Exercise DB')),2)
        self.assertEqual(search_catalog(self.p,'treadmill',sport='Chạy bộ')[0]['source'],'Free Exercise DB')
    def test_source_failure(self):
        with patch('api.urlopen',return_value=io.BytesIO(json.dumps(self.fixture()).encode())): fetch_free(self.p)
        old=JsonStore(self.p/'exercises_free.json').read()
        with patch('api.urlopen',side_effect=URLError('offline')):
            with self.assertRaises(URLError):fetch_free(self.p)
        self.assertEqual(old,JsonStore(self.p/'exercises_free.json').read())
    def test_wger_pagination(self):
        def payload(key,next_url):return io.BytesIO(json.dumps(dict(results=[dict(id=key,translations=[dict(language=2,name=f'Squat {key}')])],next=next_url)).encode())
        with patch('api.urlopen',side_effect=[payload(1,'https://wger.de/api/v2/exerciseinfo/?page=2'),payload(2,None)]):self.assertEqual(len(fetch(self.p)),2)
    def test_wger_external_next_rejected(self):
        old=[{'id':1,'name':'Squat'}];JsonStore(self.p/'exercises_api.json').write(old)
        with patch('api.urlopen',return_value=io.BytesIO(json.dumps(dict(results=[dict(id=2,translations=[dict(language=2,name='Walk')])],next='https://example.com')).encode())):
            with self.assertRaises(ValueError):fetch(self.p)
        self.assertEqual(JsonStore(self.p/'exercises_api.json').read(),old)
    def test_weight_goal_loss(self):
        goal=self.coach.set(50,True);self.assertEqual(goal['start'],60);status=self.coach.status();self.assertEqual(status['mode'],'loss');self.assertEqual(status['percent'],0);self.assertEqual(status['remaining'],-10);self.assertAlmostEqual(status['target_bmi'],19.53125)
        self.m.save('metrics',dict(date=self.today,weight=55,height=160));self.assertEqual(self.coach.status()['percent'],50)
    def test_gain_and_maintain(self):
        self.coach.set(65,True);self.assertEqual(self.coach.status()['mode'],'gain')
        self.coach.set(60,True);self.assertEqual(self.coach.status()['mode'],'maintain');self.assertIsNone(self.coach.status()['percent'])
    def test_no_underweight_target(self):
        with self.assertRaises(ValueError):self.coach.set(45,True)
        self.assertIsNone(self.coach.get())
    def test_adult_confirmation(self):
        with self.assertRaises(ValueError):self.coach.set(50,False)
    def test_no_loss_if_current_underweight(self):
        self.m.save('metrics',dict(date=self.today,weight=45,height=160))
        with self.assertRaises(ValueError):self.coach.set(40,True)
        self.coach.set(50,True);self.assertEqual(self.coach.status()['recommendations'],[])
    def test_owner_isolation(self):
        self.coach.set(50,True)
        with self.assertRaises(ValueError):self.coach.get('other')
        other=WeightCoach(FitnessManager(self.p,dict(username='other',role='user')));self.assertIsNone(other.get());self.assertIsNone(other.status()['current'])
        with self.assertRaises(ValueError):other.get('student')
    def test_activity_owner_date(self):
        fields=dict(date=self.today,sport='Gym',exercise='Squat',minutes=60)
        self.m.save('plans',fields);self.m.save('workouts',dict(fields,minutes=30,intensity=5));other=FitnessManager(self.p,dict(username='other',role='user'));other.save('workouts',dict(fields,intensity=5))
        self.assertEqual(self.coach.activity()[-1],(self.today,60,30))
        self.assertEqual(self.m.plan_progress(self.m.list('plans')[0]),(30,50))
    def test_recommendations_use_catalog(self):
        with patch('api.urlopen',return_value=io.BytesIO(json.dumps(self.fixture()).encode())):fetch_free(self.p)
        self.coach.set(50,True);recs=self.coach.status()['recommendations'];self.assertTrue(any(r['name']=='Walking, Treadmill' for r in recs));self.assertFalse(any(r['name']=='Advanced Jump' for r in recs));self.assertTrue(all(r in catalog(self.p) for r in recs))
    def test_preserve_goal_baseline(self):
        self.coach.set(50,True);self.m.save('metrics',dict(date=self.today,weight=55,height=160));self.coach.set(50,True);self.assertEqual(self.coach.get()['start'],60)
        self.coach.remove();self.assertIsNone(self.coach.get());self.assertEqual(len(self.coach.metrics()),2)
    def test_future_metric_not_used(self):
        self.m.save('metrics',dict(date=(date.today()+timedelta(days=1)).isoformat(),weight=90,height=160));self.assertEqual(self.coach.set(50,True)['start'],60)
if __name__=='__main__':unittest.main()
