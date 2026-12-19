import tempfile, unittest
from pathlib import Path
from auth import AuthManager
from manager import FitnessManager
class AccountTests(unittest.TestCase):
    def setUp(self):
        t=tempfile.TemporaryDirectory();self.addCleanup(t.cleanup);self.p=Path(t.name);self.a=AuthManager(self.p);self.a.register('student','s@example.com','Password1')
    def test_no_code(self):self.assertNotIn('user_id',self.a.login('student','Password1'))
    def test_migration(self):
        rows=self.a.accounts();rows[0]['user_id']='F001';self.a.store.write(rows);self.assertNotIn('user_id',AuthManager(self.p).accounts()[0])
    def test_new_empty(self):
        self.a.register('other','o@example.com','Password1');self.assertEqual(FitnessManager(self.p,self.a.login('other','Password1')).summary(),(0,0))
