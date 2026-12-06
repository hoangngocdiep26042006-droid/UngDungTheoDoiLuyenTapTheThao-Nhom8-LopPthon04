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
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.p=Path(self.tmp.name);self.a=AuthManager(self.p);self.a.register('admin','a@b.vn','Password1','admin');self.a.register('student','s@b.vn','Password1');self.m=FitnessManager(self.p,dict(username='student',role='user'));self.f=dict(date='2026-12-01',sport='Gym',exercise='Squat',minutes=30,intensity=5)
    def test_login(self):self.assertEqual(self.a.login('admin','Password1')['role'],'admin');self.assertEqual(self.a.login('student','Password1')['role'],'user')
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
    def test_role_escalation(self):
        with self.assertRaises(ValueError):self.a.register('new','a@b.vn','Password1','admin')
    def test_plan_progress(self):
        self.m.save('plans',{k:v for k,v in self.f.items() if k!='intensity'});self.m.save('workouts',dict(self.f,minutes=15));self.assertEqual(self.m.plan_progress(self.m.list('plans')[0]),(15,50))
    def test_duplicate_plan(self):
        fields={k:v for k,v in self.f.items() if k!='intensity'};self.m.save('plans',fields)
        with self.assertRaises(ValueError):self.m.save('plans',dict(fields,exercise=' squat '))
    def test_unicode_roundtrip(self):
        self.m.save('workouts',dict(self.f,exercise='Tập luyện thể thao'));self.assertEqual(self.m.list('workouts',keyword='thể thao')[0]['exercise'],'Tập luyện thể thao');self.assertIn('Tập luyện',self.m.store('workouts').path.read_text(encoding='utf-8'))
    def test_admin_scope(self):
        k=self.m.save('workouts',self.f);admin=FitnessManager(self.p,dict(username='admin',role='admin'));admin.save('workouts',dict(self.f,minutes=50),k);self.assertEqual(self.m.summary()[0],50);self.assertEqual(admin.list('workouts')[0]['owner'],'student')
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
    def test_audit(self):
        self.a.login('student','Password1');self.a.record_event('student','logout');self.assertEqual([r['event'] for r in self.a.audit.read()],['login','logout'])
    def test_admin_creates_for_user(self):
        admin=FitnessManager(self.p,self.a.login('admin','Password1'))
        admin.save('workouts',self.f,owner='student')
        self.assertEqual(self.m.list('workouts')[0]['owner'],'student')
    def test_admin_cannot_train(self):
        admin=FitnessManager(self.p,self.a.login('admin','Password1'))
        for owner in (None,'admin','missing'):
            with self.assertRaises(ValueError): admin.save('workouts',self.f,owner=owner)
    def test_user_cannot_choose_owner(self):
        with self.assertRaises(ValueError): self.m.save('workouts',self.f,owner='admin')
    def test_user_cannot_update_other(self):
        key=self.m.save('workouts',self.f)
        other=FitnessManager(self.p,dict(username='other',role='user'))
        with self.assertRaises(ValueError): other.save('workouts',self.f,key)
    def test_admin_cannot_transfer_owner(self):
        key=self.m.save('workouts',self.f)
        self.a.register('other','o@b.vn','Password1')
        admin=FitnessManager(self.p,self.a.login('admin','Password1'))
        with self.assertRaises(ValueError): admin.save('workouts',self.f,key,owner='other')
    def test_lock_and_unlock(self):
        self.a.set_active('admin','student',False)
        with self.assertRaises(ValueError): self.a.login('student','Password1')
        self.a.set_active('admin','student',True)
        self.assertEqual(self.a.login('student','Password1')['role'],'user')
    def test_user_cannot_lock(self):
        with self.assertRaises(ValueError): self.a.set_active('student','student',False)
    def test_admin_cannot_lock_admin(self):
        with self.assertRaises(ValueError): self.a.set_active('admin','admin',False)
    def test_locked_user_new_record(self):
        self.a.set_active('admin','student',False)
        admin=FitnessManager(self.p,self.a.login('admin','Password1'))
        with self.assertRaises(ValueError): admin.save('workouts',self.f,owner='student')
    def test_password_hash(self):
        rows=self.a.store.read()
        self.assertNotEqual(rows[0]['hash'],rows[1]['hash'])
        self.assertNotIn('Password1',str(rows))
    def test_seed_five_users(self):
        from seed import seed
        folder=self.p/'sample'
        seed(folder=folder)
        admin=FitnessManager(folder,dict(username='admin',role='admin'))
        self.assertEqual(len(admin.users()),5)
        for kind,count in [('workouts',90),('plans',15),('goals',15),('metrics',15)]:
            rows=admin.list(kind)
            self.assertEqual(len(rows),count)
            self.assertTrue(all(r['owner'] in admin.users() for r in rows))
        user=FitnessManager(folder,dict(username='user01',role='user'))
        self.assertEqual(len(user.list('workouts')),20)
if __name__=='__main__':unittest.main()
