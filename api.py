"""Fetch and normalize the public wger exercise catalog, without inventing data."""
import json
from urllib.request import urlopen, Request
from datetime import datetime
from config import API_URL
from storage import JsonStore


def field_names(items):
    if not isinstance(items, list):
        return '—'
    return ', '.join(str(x.get('name_en') or x.get('name')) for x in items
                     if isinstance(x, dict) and (x.get('name_en') or x.get('name'))) or '—'


def clean(payload):
    if not isinstance(payload, dict) or not isinstance(payload.get('results'), list):
        raise ValueError('Dữ liệu thư viện không đúng định dạng.')
    rows, seen = [], set()
    for item in payload['results']:
        if not isinstance(item, dict):
            continue
        translations = item.get('translations') or []
        if not isinstance(translations, list):
            continue
        tr = next((t for t in translations if isinstance(t, dict) and t.get('language') == 2
                   and isinstance(t.get('name'), str) and t['name'].strip()), None)
        key = item.get('id')
        if tr is None or type(key) is not int or key in seen:
            continue
        rows.append({'id': key, 'name': tr['name'].strip(), 'muscles': field_names(item.get('muscles')),
                     'equipment': field_names(item.get('equipment')), 'source': 'wger',
                     'category': (item.get('category') or {}).get('name','') if isinstance(item.get('category'),dict) else '',
                     'license': tr.get('license', item.get('license')), 'authors': tr.get('authors', []),
                     'url': f'https://wger.de/en/exercise/{key}/view/'})
        seen.add(key)
    if not rows:
        raise ValueError('Không có bài tập tiếng Anh hợp lệ trong phản hồi.')
    return rows


def fetch(folder):
    url=API_URL; rows=[]; seen=set(); pages=0
    while url and pages<5:
        if urlsplit(url).scheme!='https' or urlsplit(url).netloc!='wger.de' or urlsplit(url).path!='/api/v2/exerciseinfo/':
            raise ValueError('Địa chỉ trang API không hợp lệ.')
        payload=_request_json(url); pages+=1
        # Trang có thể không có bản dịch tiếng Anh; chỉ bỏ qua nếu cấu trúc hợp lệ.
        try: current=clean(payload)
        except ValueError:
            if isinstance(payload,dict) and isinstance(payload.get('results'),list): current=[]
            else: raise
        for r in current:
            if r['id'] not in seen: rows.append(r);seen.add(r['id'])
        url=payload.get('next')
        if url is not None and not isinstance(url,str): raise ValueError('Phân trang API không hợp lệ.')
    if not rows: raise ValueError('Không có bài tập tiếng Anh hợp lệ.')
    for r in rows:r['origin']='Đồng bộ trực tiếp';r['synced_at']=datetime.now().isoformat(timespec='seconds')
    JsonStore(folder/'exercises_api.json').write(rows)
    return rows

# Các bài cơ bản do nhóm biên soạn; không gắn nhãn là dữ liệu API.
from config import FREE_DB_URL, SPORTS
from urllib.parse import urlsplit

BASIC = [
    ('Chạy bộ', 'Chạy nhẹ', 'Chân', 'Không'),
    ('Đi bộ', 'Đi bộ nhanh', 'Chân', 'Không'),
    ('Đạp xe', 'Đạp xe đường bằng', 'Chân', 'Xe đạp'),
    ('Bơi lội', 'Bơi tự do', 'Toàn thân', 'Hồ bơi'),
    ('Gym', 'Squat', 'Đùi, mông', 'Không / tùy biến'),
    ('Gym', 'Chống đẩy tường', 'Ngực, tay', 'Tường'),
    ('Gym', 'Glute Bridge', 'Mông', 'Thảm'),
    ('Yoga', 'Yoga cơ bản', 'Toàn thân', 'Thảm'),
    ('Yoga', 'Tư thế em bé', 'Lưng', 'Thảm'),
    ('Yoga', 'Tư thế cây', 'Toàn thân', 'Thảm'),
    ('Pilates', 'Pilates Bridge', 'Mông, cơ lõi', 'Thảm'),
    ('Pilates', 'Single Leg Stretch', 'Cơ lõi', 'Thảm'),
    ('Pilates', 'Pelvic Curl', 'Cơ lõi', 'Thảm'),
    ('HIIT', 'Step Jack nhẹ', 'Toàn thân', 'Không'),
    ('HIIT', 'March in Place', 'Chân', 'Không'),
    ('Calisthenics', 'Wall Push-up', 'Ngực, tay', 'Tường'),
    ('Calisthenics', 'Bodyweight Squat', 'Chân', 'Không'),
    ('Đi bộ', 'Đi bộ nhẹ', 'Chân', 'Không'),
]

from planner_catalog import EXTRA
BASIC += [row[:4] for row in EXTRA]

def basic_catalog():
    return [dict(id=f'local-{i}', name=n, sport=s, muscles=m, equipment=e,
                 source='FITORA cơ bản', level='beginner', category='cardio' if s in ('Chạy bộ','Đạp xe','Bơi lội','Đi bộ','HIIT') else 'strength' if s in ('Gym','Calisthenics') else 'stretching',
                 license='Nhóm FITORA', url='') for i,(s,n,m,e) in enumerate(BASIC,1)]

def sport_for(row):
    if row.get('sport') in SPORTS: return row['sport']
    name = str(row.get('name','')).casefold()
    category = str(row.get('category','')).casefold()
    if 'pilates' in name or 'pilates' in category: return 'Pilates'
    if 'yoga' in name or 'yoga' in category: return 'Yoga'
    if 'calisthenics' in name or 'calisthenics' in category: return 'Calisthenics'
    if 'hiit' in name or 'hiit' in category: return 'HIIT'
    if any(k in name for k in ('crunch','lunge','squat','press','kickback')): return 'Gym'
    if any(k in name for k in ('cycling','bicycling','bicycle','stationary bike','exercise bike')): return 'Đạp xe'
    if any(k in name for k in ('swimming','swim stroke')): return 'Bơi lội'
    if 'walking' in name and 'treadmill' not in name: return 'Đi bộ'
    if category not in ('strength','powerlifting','plyometrics') and any(k in name for k in ('walking','jogging','treadmill','running')): return 'Chạy bộ'
    if 'walking' in name and 'treadmill' not in name: return 'Đi bộ'
    return 'Gym'

def clean_free(payload):
    if not isinstance(payload,list): raise ValueError('Free Exercise DB: phản hồi không phải danh sách.')
    rows=[]; seen=set()
    for item in payload:
        if not isinstance(item,dict): continue
        key=item.get('id'); name=item.get('name')
        if not isinstance(key,str) or not key or key in seen or not isinstance(name,str) or not name.strip(): continue
        muscles=item.get('primaryMuscles',[])
        row=dict(id=key,name=name.strip(),muscles=', '.join(str(x) for x in muscles) if isinstance(muscles,list) else '—',
                 equipment=str(item.get('equipment') or '—'), source='Free Exercise DB',
                 level=str(item.get('level') or ''),category=str(item.get('category') or ''),
                 license='Public domain (xem nguồn)',authors=[],url='https://github.com/yuhonas/free-exercise-db')
        row['sport']=sport_for(row); rows.append(row);seen.add(key)
    if not rows: raise ValueError('Free Exercise DB: không có bài tập hợp lệ.')
    return rows

def _request_json(url):
    with urlopen(Request(url, headers={'User-Agent':'FITORA/2.0 (student project)','Accept':'application/json'}),timeout=15) as response:
        raw=response.read(12*1024*1024+1)
        if len(raw)>12*1024*1024: raise ValueError('Dữ liệu nguồn quá lớn.')
        return json.loads(raw)

def fetch_free(folder):
    rows=clean_free(_request_json(FREE_DB_URL))
    for r in rows:r['origin']='Đồng bộ trực tiếp';r['synced_at']=datetime.now().isoformat(timespec='seconds')
    JsonStore(folder/'exercises_free.json').write(rows)
    return rows

def catalog(folder):
    result=[]
    for filename,source in [('exercises_api.json','wger'),('exercises_free.json','Free Exercise DB')]:
        for r in JsonStore(folder/filename).read():
            if isinstance(r.get('name'),str) and r['name'].strip():
                row=dict(r,source=source);row['sport']=sport_for(row);result.append(row)
    return result+basic_catalog()

def search_catalog(folder, keyword='', sport='', source=''):
    needle=keyword.strip().casefold()
    return [r for r in catalog(folder) if (not sport or r['sport']==sport) and (not source or r['source']==source)
            and needle in ' '.join(str(r.get(k,'')) for k in ('name','muscles','equipment','source','sport')).casefold()]

def suggestions(folder, mode, sport='', level='beginner'):
    """Gợi ý hoạt động chung, không phải toa tập luyện hay dự đoán giảm cân."""
    if mode=='unsafe': return []
    rows=catalog(folder)
    # Chỉ ưu tiên tên bài cơ bản nhận diện được; không tự gán mọi bài API là bài giảm cân.
    safe_names={'walking','walking, treadmill','treadmill walking','walking on treadmill','stationary bike','cycling','bicycling, stationary','bicycling','glute kickback','bodyweight squat','body weight squat','air squat','glute bridge','wall push-up','wall push up','bird dog','bodyweight glute bridge'}
    remote=[r for r in rows if r['source']!='FITORA cơ bản' and r['name'].strip().casefold() in safe_names and r.get('level','').casefold() not in ('expert','advanced','intermediate')]
    local=[r for r in rows if r['source']=='FITORA cơ bản']
    if level=='Mới bắt đầu': remote=[r for r in remote if r.get('level','').casefold() in ('beginner','')]
    elif level in ('Trung cấp','Nâng cao'): remote.sort(key=lambda r: r.get('level','')!='beginner')
    preferred=('Gym','Calisthenics','Pilates','Yoga') if mode=='gain' else ('Đi bộ','Chạy bộ','Đạp xe','Bơi lội','Gym','Yoga','Pilates','Calisthenics')
    if sport in SPORTS: preferred=(sport,)
    # Không tự tăng độ khó chỉ vì người dùng chọn trình độ cao hơn. HIIT chỉ có bài vận động nhẹ tham khảo.
    if sport=='HIIT' and mode!='unsafe': preferred=('HIIT',)
    ordered=[];seen=set()
    # Giữ đa dạng môn, ưu tiên nguồn đã tải nếu có bài phù hợp.
    for s in preferred:
        for r in [x for x in remote+local if x['sport']==s]:
            key=(s,r['name'].casefold())
            if key not in seen: ordered.append(r);seen.add(key)
    return ordered[:18]
