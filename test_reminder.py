import unittest,tempfile
from pathlib import Path
from datetime import date,timedelta
from manager import FitnessManager

class ReminderTests(unittest.TestCase):
    def test_pending_and_refresh(self):
        with tempfile.TemporaryDirectory() as d:
            m=FitnessManager(Path(d),{'username':'one'}); other=FitnessManager(Path(d),{'username':'two'}); today=date.today()
            def fields(name, day=today):return dict(date=day.isoformat(),sport='Đi bộ',exercise=name,minutes=30)
            def record(name,minutes):return m.save('workouts',dict(fields(name),minutes=minutes,intensity=3))
            self.assertEqual(m.pending_today(),[])
            ids=[m.save('plans',fields(n)) for n in ('A','B','C')]
            m.save('plans',fields('D',today-timedelta(days=1)));m.save('plans',fields('E',today+timedelta(days=1)));other.save('plans',fields('F'))
            record('A',35); record('B',15)
            self.assertEqual({p['id'] for p in m.pending_today()},set(ids[1:]))
            record('B',15);record('C',30)
            self.assertEqual(m.pending_today(),[])
            self.assertEqual(len(other.pending_today()),1)
