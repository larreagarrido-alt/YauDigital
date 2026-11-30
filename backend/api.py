import json,secrets,threading,mimetypes,base64,io,csv,re
from datetime import datetime
from http.server import BaseHTTPRequestHandler
from urllib.parse import urlparse,parse_qs
from .config import BASE,TYPES,AREAS,STATES
from .database import db,now,event,rows,record_prediction,verify_password
from ml.predict import predict,METRICS
from ml.train import DATASET,PLAZOS
from pypdf import PdfReader
SESSIONS={}; LOCK=threading.RLock()
def pdf(a):
 name=str(a.get('name',''))[:180];b=base64.b64decode(a.get('content',''),validate=True);assert name.lower().endswith('.pdf') and b.startswith(b'%PDF-') and len(b)<=3_000_000,'Adjunta un PDF de hasta 3 MB';return name,b

def refresh(c,source='actualización automática',uid=None):
 all=rows(c,'SELECT c.*,d.description,d.observations,d.resolved FROM cases c JOIN case_details d ON c.code=d.code');counts={t:sum(x['type']==t and x['status']!='Resuelto' for x in all) for t in range(5)}
 for x in all:
  if x['status']=='Resuelto':continue
  t=x['type'];days=max(0,(datetime.now().date()-datetime.fromisoformat(x['created']).date()).days);left=PLAZOS[t]-days;load=max(0,counts[t]-1);inc=x['incomplete'];obs=x['observations'];pr=predict(t,days,load,left,inc,obs)
  old=(x['days'],x['load'],x['deadline'],x['impact'],x['probability']);new=(days,load,left,obs,pr)
  last=c.execute('SELECT incomplete FROM predictions WHERE code=? ORDER BY id DESC LIMIT 1',(x['code'],)).fetchone()
  if old!=new or not last or last['incomplete']!=inc:
   c.execute('UPDATE cases SET days=?,`load`=?,deadline=?,impact=?,probability=? WHERE code=?',(*new,x['code']));record_prediction(c,x['code'],t,days,load,left,inc,obs,pr,source,uid)
  x.update(days=days,load=load,deadline=left,impact=obs,probability=pr)
 for x in all:
  x.pop('token',None);x['category']=TYPES[x['type']];x['area']=AREAS[x['type']];x['priority']='Resuelto' if x['status']=='Resuelto' else ('Vencido' if x['deadline']<=0 else 'Alta' if x['probability']>=.5 else 'Normal')
 return sorted(all,key=lambda x:(x['status']=='Resuelto',x['deadline']>0,-(x['probability'] or 0),x['deadline']))
class Handler(BaseHTTPRequestHandler):
 def reply(self,data,status=200):
  b=json.dumps(data,ensure_ascii=False).encode();self.send_response(status);self.send_header('Content-Type','application/json; charset=utf-8');self.send_header('Content-Length',str(len(b)));self.send_header('Cache-Control','no-store');self.end_headers();self.wfile.write(b)
 def binary(self,b,kind,attachment=False):
  self.send_response(200);self.send_header('Content-Type',kind);self.send_header('Content-Length',str(len(b)));self.send_header('X-Content-Type-Options','nosniff');
  if attachment:self.send_header('Content-Disposition','attachment; filename="documento.pdf"')
  self.end_headers();self.wfile.write(b)
 def user(self):return SESSIONS.get(self.headers.get('Authorization','').removeprefix('Bearer '))
 def do_GET(self):
  p=urlparse(self.path);q=parse_qs(p.query);get=lambda k:q.get(k,[''])[0]
  if p.path=='/' or p.path.startswith('/static/'):
   base=(BASE/'frontend').resolve();f=(base/('index.html' if p.path=='/' else p.path.removeprefix('/static/'))).resolve()
   if not f.is_relative_to(base) or not f.is_file() or f.suffix not in ('.html','.css','.js','.svg','.png'):return self.reply({'error':'Recurso no encontrado'},404)
   return self.binary(f.read_bytes(),mimetypes.guess_type(f.name)[0] or 'application/octet-stream')
  try:
   with LOCK,db() as c:
    if p.path=='/api/track':
     x=c.execute('SELECT * FROM cases WHERE code=? AND token=?',(get('code'),get('token'))).fetchone()
     if not x:return self.reply({'error':'Código o clave incorrectos'},404)
     return self.reply({'case':dict(code=x['code'],category=TYPES[x['type']],area=AREAS[x['type']],status=x['status'],created=x['created'],title=x['title']),'events':rows(c,'SELECT message,created FROM events WHERE code=? ORDER BY id DESC',(x['code'],))})
    if not self.user():return self.reply({'error':'Inicia sesión'},401)
    if p.path=='/api/data':return self.reply({'cases':refresh(c),'events':rows(c,'SELECT * FROM events ORDER BY id DESC LIMIT 40'),'feedback':rows(c,'SELECT * FROM feedback ORDER BY id DESC'),'metrics':METRICS,'database':'MySQL / MariaDB' if c.mysql else 'SQLite de pruebas'})
    if p.path=='/api/detail':return self.reply({'documents':rows(c,'SELECT id,name FROM documents WHERE code=?',(get('code'),)),'history':rows(c,'SELECT probability,days,`load`,deadline,incomplete,impact,created,source FROM predictions WHERE code=? ORDER BY id DESC',(get('code'),)),'events':rows(c,'SELECT message,created FROM events WHERE code=? ORDER BY id DESC',(get('code'),))})
    if p.path=='/api/document':
     x=c.execute('SELECT content FROM documents WHERE id=?',(get('id'),)).fetchone();return self.binary(x['content'],'application/pdf',True) if x else self.reply({'error':'No encontrado'},404)
    if p.path=='/api/cv':return self.reply({'records':rows(c,'SELECT id,name,requirements,evidence,status,created FROM cv_records ORDER BY created DESC')})
    if p.path=='/api/dataset':
     with DATASET.open(encoding='utf-8') as f:return self.reply({'rows':list(csv.DictReader(f))[:12]})
    return self.reply({'error':'Ruta no encontrada'},404)
  except Exception as e:print(repr(e),flush=True);return self.reply({'error':'Error de consulta'},500)
 def do_POST(self):
  try:
   n=int(self.headers.get('Content-Length',0));assert 0<n<5_000_000,'Solicitud demasiado grande';a=json.loads(self.rfile.read(n));p=self.path
   with LOCK,db() as c:
    if p=='/api/login':
     u=c.execute('SELECT * FROM users WHERE username=? AND active=1',(str(a.get('username','admin')),)).fetchone()
     if not u or not verify_password(str(a.get('password','')),u['password_hash']):return self.reply({'error':'Usuario o contraseña incorrectos'},401)
     s=secrets.token_urlsafe(32);SESSIONS[s]={'id':u['id']};return self.reply({'session':s})
    if p=='/api/logout':SESSIONS.pop(self.headers.get('Authorization','').removeprefix('Bearer '),None);return self.reply({'ok':True})
    if p not in ['/api/register','/api/feedback','/api/attach'] and not self.user():return self.reply({'error':'Inicia sesión'},401)
    if p=='/api/register':
     t=int(a['type']);title=str(a['title']).strip();desc=str(a.get('description','')).strip();assert 0<=t<5 and 3<=len(title)<=140 and 3<=len(desc)<=1500,'Completa asunto y descripción';f=pdf(a['file']) if a.get('file') else None;code='YAU-2026-'+secrets.token_hex(4).upper();key=secrets.token_urlsafe(12)
     c.execute('INSERT INTO cases VALUES(?,?,?,?,?,?,?,?,?,?,?,?)',(code,key,t,title,0,0,PLAZOS[t],1,0,None,'Recibido',now()));c.execute('INSERT INTO case_details VALUES(?,?,?,?)',(code,desc,0,None))
     if f:c.execute('INSERT INTO documents VALUES(?,?,?,?)',(secrets.token_hex(12),code,*f))
     event(c,code,'Solicitud recibida. Pendiente de revisión documental.');refresh(c,'registro automático');return self.reply({'code':code,'token':key,'deadline':PLAZOS[t]},201)
    if p=='/api/status':
     code=str(a['code']);st=a['status'];note=str(a.get('note','')).strip()[:300];assert st in STATES,'Estado inválido';old=c.execute('SELECT status FROM cases WHERE code=?',(code,)).fetchone();assert old and old['status']!='Resuelto','Expediente cerrado o inexistente';inc=int(a['incomplete']);assert inc in [0,1],'Validación inválida';assert st!='Resuelto' or not inc,'Completa documentación antes de resolver';assert st!='Observado' or note,'Indica la observación';c.execute('UPDATE cases SET status=?,incomplete=? WHERE code=?',(st,inc,code));c.execute('UPDATE case_details SET observations=observations+?,resolved=? WHERE code=?',(int(st=='Observado' and old['status']!='Observado'),now() if st=='Resuelto' else None,code));event(c,code,'Estado: '+st+('. '+note if note else ''));refresh(c,'revisión documental',self.user()['id']);return self.reply({'ok':True})
    if p=='/api/attach':
     x=c.execute('SELECT status FROM cases WHERE code=? AND token=?',(a['code'],a['token'])).fetchone();assert x and x['status']!='Resuelto','Expediente no disponible';f=pdf(a['file']);c.execute('INSERT INTO documents VALUES(?,?,?,?)',(secrets.token_hex(12),a['code'],*f));event(c,a['code'],'Documento adicional recibido; pendiente de validación.');return self.reply({'ok':True})
    if p=='/api/feedback':
     assert c.execute('SELECT 1 FROM cases WHERE code=? AND token=?',(a['code'],a['token'])).fetchone(),'Clave inválida';rating=int(a['rating']);assert 1<=rating<=5,'Calificación inválida';c.execute('INSERT INTO feedback(code,rating,comment,created) VALUES(?,?,?,?)',(a['code'],rating,str(a.get('comment',''))[:500],now()));return self.reply({'ok':True})
    if p=='/api/cv':
     name,b=pdf(a['file']);req=[x.strip() for x in str(a['requirements']).splitlines() if x.strip()][:10];assert req,'Indica requisitos profesionales';reader=PdfReader(io.BytesIO(b));assert not reader.is_encrypted and len(reader.pages)<=50,'PDF cifrado o superior a 50 páginas';txt='\n'.join(p.extract_text() or '' for p in reader.pages)[:40000];assert txt.strip(),'El PDF no contiene texto extraíble; revisión manual necesaria'
     from sklearn.feature_extraction.text import TfidfVectorizer
     from sklearn.metrics.pairwise import cosine_similarity
     chunks=[s.strip() for s in re.split(r'\n+|(?<=[.!?])\s+',txt) if len(s.strip())>=5][:300];assert chunks,'No hay texto suficiente';e=[]
     for r in req:
      try:
       v=TfidfVectorizer(strip_accents='unicode',ngram_range=(1,2)).fit_transform([r]+chunks);sim=cosine_similarity(v[0:1],v[1:]).ravel();i=int(sim.argmax());e.append({'requirement':r,'excerpt':chunks[i][:350] if sim[i]>.05 else 'Sin coincidencia textual; revisar manualmente.'})
      except ValueError:e.append({'requirement':r,'excerpt':'Revisión manual.'})
     c.execute('INSERT INTO cv_records VALUES(?,?,?,?,?,?,?)',(secrets.token_hex(12),name,json.dumps(req,ensure_ascii=False),json.dumps(e,ensure_ascii=False),'Pendiente de revisión',b,now()));return self.reply({'evidence':e})
    if p=='/api/cv-status':
     st=a['status'];assert st in ['Pendiente de revisión','Revisión completada'],'Estado inválido';c.execute('UPDATE cv_records SET status=? WHERE id=?',(st,a['id']));return self.reply({'ok':True})
    return self.reply({'error':'Ruta no encontrada'},404)
  except (AssertionError,KeyError,ValueError,TypeError) as e:return self.reply({'error':str(e) or 'Datos inválidos'},400)
  except Exception as e:print(repr(e),flush=True);return self.reply({'error':'Error interno. Revisa consola.'},500)
