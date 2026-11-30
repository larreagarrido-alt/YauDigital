"""Persistencia MySQL/MariaDB; SQLite únicamente para pruebas aisladas."""
import os, sqlite3, random, hashlib, hmac, secrets
from datetime import datetime
from contextlib import contextmanager
from .config import BASE,TYPES,AREAS,STATES
from ml.predict import predict

def now(): return datetime.now().isoformat(timespec='seconds')

def hash_password(password):
 salt=secrets.token_hex(16); digest=hashlib.pbkdf2_hmac('sha256',password.encode(),bytes.fromhex(salt),250000).hex();return salt+':'+digest

def verify_password(password,encoded):
 try:
  salt,digest=encoded.split(':'); actual=hashlib.pbkdf2_hmac('sha256',password.encode(),bytes.fromhex(salt),250000).hex();return hmac.compare_digest(actual,digest)
 except (ValueError,TypeError,AttributeError):return False

class Row(dict):
 def __getitem__(self,key): return list(self.values())[key] if isinstance(key,int) else super().__getitem__(key)
class Cursor:
 def __init__(self,c):self.c=c
 def fetchone(self):
  x=self.c.fetchone();return Row(dict(x)) if x is not None else None
 def __iter__(self):return (Row(dict(x)) for x in self.c.fetchall())
class Connection:
 def __init__(self,raw,mysql):self.raw=raw;self.mysql=mysql
 def execute(self,query,args=()):
  cur=self.raw.cursor();cur.execute(query.replace('?','%s') if self.mysql else query,args);return Cursor(cur)

@contextmanager
def db():
 test=os.environ.get('YAU_TEST_SQLITE')
 if test:
  raw=sqlite3.connect(test,timeout=10);raw.row_factory=sqlite3.Row;raw.execute('PRAGMA foreign_keys=ON')
 else:
  import pymysql
  raw=pymysql.connect(host=os.environ.get('YAU_DB_HOST','127.0.0.1'),port=int(os.environ.get('YAU_DB_PORT','3306')),user=os.environ.get('YAU_DB_USER','root'),password=os.environ.get('YAU_DB_PASSWORD',''),database=os.environ.get('YAU_DB_NAME','yau_digital_v5'),charset='utf8mb4',cursorclass=pymysql.cursors.DictCursor,connect_timeout=5,autocommit=False)
 try:
  yield Connection(raw,not bool(test));raw.commit()
 except BaseException:raw.rollback();raise
 finally:raw.close()

def event(c,code,msg):c.execute('INSERT INTO events(code,message,created) VALUES(?,?,?)',(code,msg,now()))
def record_prediction(c,code,t,days,load,deadline,inc,impact,pr,source,user_id=None):
 if pr is not None:c.execute('INSERT INTO predictions(code,user_id,type,days,`load`,deadline,incomplete,impact,probability,model,source,created) VALUES(?,?,?,?,?,?,?,?,?,?,?,?)',(code,user_id,t,days,load,deadline,inc,impact,pr,'Random Forest / riesgo de retraso',source,now()))
def init():
 from datetime import timedelta
 from ml.train import PLAZOS
 with db() as c:
  if not c.mysql:c.raw.executescript((BASE/'database'/'test_schema.sql').read_text(encoding='utf-8'))
  for i,t in enumerate(TYPES[:5]):
   if not c.execute('SELECT id FROM types WHERE id=?',(i,)).fetchone():c.execute('INSERT INTO types VALUES(?,?,?,?)',(i,t,AREAS[i],PLAZOS[i]))
   else:c.execute('UPDATE types SET default_deadline=? WHERE id=?',(PLAZOS[i],i))
  if not c.execute('SELECT id FROM users WHERE username=?',('admin',)).fetchone():c.execute('INSERT INTO users(username,password_hash,role,active) VALUES(?,?,?,?)',('admin',hash_password(os.environ.get('YAU_PASSWORD','YauDemo2026!')),'administrador',1))
  if c.execute('SELECT COUNT(*) FROM cases').fetchone()[0]:return
  for i in range(1,31):
   t=(i-1)%5; days=[1,2,4,7,12,0][(i-1)%6]; inc=int(i%4==0); obs=int(i%5==0); code=f'YAU-2026-{i:04d}';st='Resuelto' if i%7==0 else ('Observado' if inc else 'En revisión' if i%3==0 else 'Recibido'); created=(datetime.now()-timedelta(days=days)).isoformat(timespec='seconds');left=PLAZOS[t]-days
   c.execute('INSERT INTO cases VALUES(?,?,?,?,?,?,?,?,?,?,?,?)',(code,f'DEMO-{i:04d}',t,TYPES[t],days,0,left,inc,obs,None,st,created));c.execute('INSERT INTO case_details VALUES(?,?,?,?)',(code,'Expediente ficticio para la demostración.',obs,now() if st=='Resuelto' else None));event(c,code,'Expediente de demostración recibido.');
   if st!='Recibido':event(c,code,'Estado: '+st)
def rows(c,q,a=()):return [dict(x) for x in c.execute(q,a)]
def serialize(x,public=False):
 x=dict(x);x['category']=TYPES[x['type']];x['area']=AREAS[x['type']];x['priority']='Revisión humana' if x['probability'] is None else ('Alta' if x['probability']>=.5 else 'Normal');x.pop('token',None)
 if public:return {k:x[k] for k in ['code','category','area','status','created']}
 return x
