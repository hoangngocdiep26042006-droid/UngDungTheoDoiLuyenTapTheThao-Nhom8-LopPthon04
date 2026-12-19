import unittest, tempfile
from pathlib import Path
from auth import AuthManager
from manager import FitnessManager
from storage import JsonStore
from api import clean, fetch
from unittest.mock import patch
from urllib.error import URLError
import io, json, csv
from models import BodyMetric
class Tests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.p=Path(self.tmp.name);self.a=AuthManager(self.p);self.a.register('otheruser','a@b.vn','Password1');self.a.register('student','s@b.vn','Password1');self.m=FitnessManager(self.p,dict(username='student',role='user'));self.f=dict(date='2026-12-01',sport='Gym',exercise='Squat',minutes=30,intensity=5)
    def test_login(self):self.assertEqual(self.a.login('student','Password1')['username'],'student');self.assertNotIn('role',self.a.login('student','Password1'))
    def test_wrong_password(self):
        with self.assertRaises(ValueError):self.a.login('student','wrong')
    def test_duplicate(self):
        with self.assertRaises(ValueError):self.a.register('student','s@b.vn','Password1')
    def test_email(self):
        with self.assertRaises(ValueError):self.a.register('new','wrong','Password1')
    def test_create_read(self):self.m.save('workouts',self.f);self.assertEqual(len(self.m.list('workouts')),1)
    def test_update(self):
        k=self.m.save('workouts',self.f);self.m.save('workouts',dict(self.f,minutes=45),k);self.assertEqual(self.m.summary()[0],45)
    def test_delete(self):
        k=self.m.save('workouts',self.f);self.m.delete('workouts',k);self.assertEqual(self.m.list('workouts'),[])
    def test_filter(self):self.m.save('workouts',self.f);self.assertEqual(len(self.m.list('workouts','Gym','2026-12-01')),1);self.assertEqual(self.m.list('workouts','Yoga'),[])
    def test_invalid_date(self):
        with self.assertRaises(ValueError):self.m.save('workouts',dict(self.f,date='2026-02-30'))
    def test_boundary(self):
        self.m.save('workouts',dict(self.f,minutes=1,intensity=10));self.assertEqual(self.m.summary()[0],1)
        with self.assertRaises(ValueError):self.m.save('workouts',dict(self.f,minutes=0))
    def test_permission(self):
        k=self.m.save('workouts',self.f);other=FitnessManager(self.p,dict(username='other',role='user'));self.assertEqual(other.list('workouts'),[])
        with self.assertRaises(ValueError):other.delete('workouts',k)
    def test_statistics(self):self.m.save('workouts',self.f);self.assertAlmostEqual(self.m.summary()[1],165)
    def test_goal(self):self.m.save('workouts',self.f);self.m.save('goals',dict(date='2026-12-01',end='2026-12-02',sport='Gym',minutes=60));self.assertEqual(self.m.progress(self.m.list('goals')[0]),(30,50))
    def test_corrupt_file(self):
        s=JsonStore(self.p/'bad.json');s.path.write_text('bad');
        with self.assertRaises(ValueError):s.write([])
        self.assertEqual(s.path.read_text(),'bad')
    def test_backup(self):
        s=JsonStore(self.p/'x.json');s.write([{'x':1}]);s.write([{'x':2}]);self.assertEqual(JsonStore(s.path.with_suffix('.bak')).read(),[{'x':1}])
    def test_api_clean(self):self.assertEqual(len(clean({'results':[{'id':1,'translations':[{'language':2,'name':'Squat'}]},{'id':2}]})),1)
    def test_change_password(self):self.a.change('student','Password1','Password2');self.assertEqual(self.a.login('student','Password2')['username'],'student')
    def test_username_regex(self):
        with self.assertRaises(ValueError):self.a.register('a b','a@b.vn','Password1')
    def test_short_password(self):
        with self.assertRaises(ValueError):self.a.register('new','a@b.vn','short')
    def test_plan_progress(self):
        self.m.save('plans',{k:v for k,v in self.f.items() if k!='intensity'});self.m.save('workouts',dict(self.f,minutes=15));self.assertEqual(self.m.plan_progress(self.m.list('plans')[0]),(15,50))
    def test_duplicate_plan(self):
        fields={k:v for k,v in self.f.items() if k!='intensity'};self.m.save('plans',fields)
        with self.assertRaises(ValueError):self.m.save('plans',dict(fields,exercise=' squat '))
    def test_unicode_roundtrip(self):
        self.m.save('workouts',dict(self.f,exercise='Tập luyện thể thao'));self.assertEqual(self.m.list('workouts',keyword='thể thao')[0]['exercise'],'Tập luyện thể thao');self.assertIn('Tập luyện',self.m.store('workouts').path.read_text(encoding='utf-8'))
    def test_metric(self):
        self.m.save('metrics',dict(date='2026-12-01',weight=65,height=170));self.assertEqual(BodyMetric(**self.m.list('metrics')[0]).bmi,22.49)
        with self.assertRaises(ValueError):self.m.save('metrics',dict(date='2026-12-01',weight=65,height=0))
    def test_goal_range(self):
        with self.assertRaises(ValueError):self.m.save('goals',dict(date='2026-12-02',end='2026-12-01',sport='Gym',minutes=60))
    def test_nonfinite(self):
        for v in ('NaN','inf','abc',True):
            with self.assertRaises(ValueError):self.m.save('workouts',dict(self.f,minutes=v))
    def test_empty_file(self):
        store=JsonStore(self.p/'empty.json');store.path.write_text('')
        with self.assertRaises(ValueError):store.write([])
        self.assertEqual(store.path.read_text(),'')
    def test_csv_unicode(self):
        self.m.save('workouts',dict(self.f,exercise='Tập ngực'));path=self.p/'out.csv';self.m.export(path)
        with path.open(encoding='utf-8-sig',newline='') as f:self.assertEqual(next(csv.DictReader(f))['exercise'],'Tập ngực')
    def test_api_fields(self):
        fixture={'results':[{'id':1,'translations':[{'language':2,'name':'Squat'}],'muscles':[{'name_en':'Quadriceps'}],'equipment':[{'name':'Barbell'}]}]}
        self.assertEqual(clean(fixture)[0]['muscles'],'Quadriceps');self.assertEqual(clean(fixture)[0]['equipment'],'Barbell')
        with patch('api.urlopen',return_value=io.BytesIO(json.dumps(fixture).encode())):self.assertEqual(len(fetch(self.p)),1)
        self.assertEqual(JsonStore(self.p/'exercises_api.json').read()[0]['name'],'Squat')
    def test_api_failure_preserves_cache(self):
        store=JsonStore(self.p/'exercises_api.json');store.write([{'id':1,'name':'Squat'}])
        with patch('api.urlopen',side_effect=URLError('offline')):
            with self.assertRaises(URLError):fetch(self.p)
        self.assertEqual(store.read(),[{'id':1,'name':'Squat'}])
    def test_user_cannot_choose_owner(self):
        with self.assertRaises(ValueError): self.m.save('workouts',self.f,owner='admin')
    def test_user_cannot_update_other(self):
        key=self.m.save('workouts',self.f)
        other=FitnessManager(self.p,dict(username='other',role='user'))
        with self.assertRaises(ValueError): other.save('workouts',self.f,key)
    def test_password_hash(self):
        rows=self.a.store.read()
        self.assertNotEqual(rows[0]['hash'],rows[1]['hash'])
        self.assertNotIn('Password1',str(rows))

    def test_no_elevated_access(self):
        key=self.m.save('workouts',self.f)
        other=FitnessManager(self.p,dict(username='otheruser',role='admin'))
        self.assertEqual(other.list('workouts'),[])
        with self.assertRaises(ValueError):other.delete('workouts',key)
        with self.assertRaises(ValueError):other.save('workouts',self.f,key)
        with self.assertRaises(ValueError):other.save('workouts',self.f,owner='student')
    def test_seed_four_members(self):
        from seed import seed,MEMBERS
        folder=self.p/'sample';seed(folder=folder);auth=AuthManager(folder)
        self.assertEqual({r['username'] for r in auth.accounts()},{'ngocdiep','thuydung','huyenny','kimphung'});self.assertTrue(all('user_id' not in r for r in auth.accounts()))
        total=0;done=0
        for name,email_prefix,pass_prefix,*_ in MEMBERS:
            user=auth.login(name,pass_prefix+'12345');self.assertEqual(user['email'],email_prefix+'@gmail.com')
            m=FitnessManager(folder,user)
            for kind,count in [('workouts',5),('plans',7),('goals',1),('metrics',5)]:self.assertEqual(len(m.list(kind)),count)
            total+=m.summary()[0];done+=sum(m.progress(r)[1]>=100 for r in m.list('goals'))
        self.assertEqual((total,done),(550,2))
        with self.assertRaises(ValueError):auth.login('admin','admin12345')
if __name__=='__main__':unittest.main()
