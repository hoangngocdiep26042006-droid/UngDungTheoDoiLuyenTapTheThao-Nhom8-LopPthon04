import hashlib, secrets, hmac, re
from datetime import datetime
from storage import JsonStore
class AuthManager:
    def __init__(self, folder):
        self.store=JsonStore(folder/'accounts.json'); self.audit=JsonStore(folder/'audit.json')
    @staticmethod
    def digest(password,salt): return hashlib.pbkdf2_hmac('sha256',password.encode(),bytes.fromhex(salt),210000).hex()
    def register(self, username,email,password,role='user'):
        if not re.fullmatch(r'[A-Za-z0-9_]{3,24}',username): raise ValueError('Tên tài khoản 3–24 ký tự chữ, số, _')
        if not re.fullmatch(r'[^\s@]+@[^\s@]+\.[^\s@]+',email): raise ValueError('Email không hợp lệ')
        if len(password)<8: raise ValueError('Mật khẩu tối thiểu 8 ký tự')
        rows=self.store.read()
        if any(r['username'].lower()==username.lower() for r in rows): raise ValueError('Trùng tài khoản')
        if role not in ('admin','user') or (role=='admin' and rows): raise ValueError('Không được tự cấp quyền admin')
        salt=secrets.token_hex(16); rows.append(dict(username=username,email=email,role=role,salt=salt,hash=self.digest(password,salt))); self.store.write(rows)
    def record_event(self,user,event):
        logs=self.audit.read(); logs.append(dict(user=user,time=datetime.now().isoformat(timespec='seconds'),event=event)); self.audit.write(logs)
    def _verify(self,username,password):
        for r in self.store.read():
            if r['username']==username and r.get('active',True) and hmac.compare_digest(r['hash'],self.digest(password,r['salt'])):
                return {k:r[k] for k in ('username','email','role')}
        raise ValueError('Sai tài khoản hoặc mật khẩu')
    def login(self,username,password):
        user=self._verify(username,password); self.record_event(username,'login'); return user
    def change(self,user,old,new):
        self._verify(user,old)
        if len(new)<8: raise ValueError('Mật khẩu mới tối thiểu 8 ký tự')
        rows=self.store.read()
        for r in rows:
            if r['username']==user:
                r['salt']=secrets.token_hex(16); r['hash']=self.digest(new,r['salt'])
        self.store.write(rows)
        self.record_event(user,'password_change')

    def set_active(self, actor, username, active):
        rows = self.store.read()
        if not any(r['username']==actor and r['role']=='admin' and r.get('active',True) for r in rows):
            raise ValueError('Chỉ quản trị viên có quyền thay đổi trạng thái.')
        for row in rows:
            if row['username']==username and row['role']=='user':
                row['active']=bool(active)
                self.store.write(rows)
                self.record_event(actor, 'unlock' if active else 'lock')
                return
        raise ValueError('Không thể thay đổi trạng thái tài khoản quản trị.')
