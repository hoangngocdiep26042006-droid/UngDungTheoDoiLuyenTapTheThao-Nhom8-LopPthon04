import unittest,tempfile
from pathlib import Path
from datetime import date
from automation import SessionClock,PersonalTools
from manager import FitnessManager
class TimerLimitTests(unittest.TestCase):
    def test_limit_and_resume(self):
        now=[0]; c=SessionClock(lambda:now[0],limit_seconds=300);c.start();now[0]=120;c.pause();now[0]=180;c.start();now[0]=500;c.pause();self.assertEqual(c.seconds,300);c.start();self.assertIsNone(c.started);self.assertEqual(c.minutes(),5)
    def test_fractional_limit(self):
        now=[0];c=SessionClock(lambda:now[0],limit_seconds=30);c.start();now[0]=40;self.assertEqual(c.minutes(),.5)
    def test_capped_progress_preserves_actual(self):
        with tempfile.TemporaryDirectory() as d:
            m=FitnessManager(Path(d),{'username':'demo'});day=date.today().isoformat();f=dict(date=day,sport='Đi bộ',exercise='Đi bộ nhanh',minutes=40);m.save('plans',f);m.save('workouts',dict(f,minutes=45,intensity=4));m.save('goals',dict(date=day,end=day,sport='Đi bộ',minutes=40));self.assertEqual(m.plan_progress(m.list('plans')[0]),(45,100));self.assertEqual(m.progress(m.list('goals')[0]),(45,100));self.assertEqual(m.pending_today(),[]);self.assertEqual(PersonalTools(m).report(day,day)['completion'],100)
