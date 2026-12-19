import hashlib, secrets, hmac, re
from storage import JsonStore
class AuthManager:
    def __init__(self, folder):
        self.store=JsonStore(folder/'accounts.json')
        self.accounts()
    def accounts(self):
        rows=self.store.read()
        if any('user_id' in r for r in rows):
            for r in rows: r.pop('user_id',None)
            self.store.write(rows)
        return rows

    @staticmethod
    def digest(password,salt): return hashlib.pbkdf2_hmac('sha256',password.encode(),bytes.fromhex(salt),210000).hex()
    def register(self, username,email,password,full_name=None):
        if not re.fullmatch(r'[A-Za-z0-9_]{3,24}',username): raise ValueError('Tên tài khoản 3–24 ký tự chữ, số, _')
        if not re.fullmatch(r'[^\s@]+@[^\s@]+\.[^\s@]+',email): raise ValueError('Email không hợp lệ')
        if len(password)<8: raise ValueError('Mật khẩu tối thiểu 8 ký tự')
        rows=self.accounts()
        if any(r['username'].lower()==username.lower() for r in rows): raise ValueError('Trùng tài khoản')
        full_name=(full_name or username).strip()
        if not full_name or len(full_name)>100: raise ValueError('Họ tên không hợp lệ')
        salt=secrets.token_hex(16); rows.append(dict(full_name=full_name,username=username,email=email,salt=salt,hash=self.digest(password,salt))); self.store.write(rows)
    def _verify(self,username,password):
        for r in self.accounts():
            if r['username']==username and hmac.compare_digest(r['hash'],self.digest(password,r['salt'])):
                return dict(username=r['username'],email=r['email'],full_name=r.get('full_name',r['username']))
        raise ValueError('Sai tài khoản hoặc mật khẩu')
    def login(self,username,password):
        return self._verify(username,password)
    def change(self,user,old,new):
        self._verify(user,old)
        if len(new)<8: raise ValueError('Mật khẩu mới tối thiểu 8 ký tự')
        rows=self.accounts()
        for r in rows:
            if r['username']==user:
                r['salt']=secrets.token_hex(16); r['hash']=self.digest(new,r['salt'])
        self.store.write(rows)

