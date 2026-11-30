import os,sys,tempfile,threading,urllib.request,json,base64
from pathlib import Path
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root));os.environ['YAU_TEST_SQLITE']=str(Path(tempfile.mkdtemp())/'test.db')
from backend.database import init,db
from backend.api import Handler
from http.server import ThreadingHTTPServer
init();srv=ThreadingHTTPServer(('127.0.0.1',0),Handler);threading.Thread(target=srv.serve_forever,daemon=True).start();url=f'http://127.0.0.1:{srv.server_port}'
def api(path,body=None,token=''):
 req=urllib.request.Request(url+'/api/'+path,data=None if body is None else json.dumps(body).encode(),headers={'Content-Type':'application/json','Authorization':'Bearer '+token});return json.load(urllib.request.urlopen(req))
# actual fixture PDF
p=root/'docs'/'ejemplo_documento.pdf';f={'name':p.name,'content':base64.b64encode(p.read_bytes()).decode()}
token=api('login',{'username':'admin','password':'YauDemo2026!'})['session'];d=api('data',token=token);assert len(d['cases'])==30;print('seed and predictions',[(x['code'],x['probability'],x['priority']) for x in d['cases'][:3]])
r=api('register',{'type':1,'title':'Constancia de prueba','description':'Demostración del flujo completo','file':f});d=api('data',token=token);x=next(x for x in d['cases'] if x['code']==r['code']);assert x['probability'] is not None and x['days']==0 and x['deadline']==7
key=r['token'];assert api('track?code='+r['code']+'&token='+key)['case']['status']=='Recibido'
api('status',{'code':r['code'],'status':'Observado','incomplete':1,'note':'Revisar documento'},token);x=next(x for x in api('data',token=token)['cases'] if x['code']==r['code']);assert x['observations']==1;detail=api('detail?code='+r['code'],token=token);assert len(detail['history'])>=2 and len(detail['documents'])==1
api('attach',{'code':r['code'],'token':key,'file':f});api('status',{'code':r['code'],'status':'Resuelto','incomplete':0,'note':'Solicitud resuelta'},token);assert api('track?code='+r['code']+'&token='+key)['case']['status']=='Resuelto';api('feedback',{'code':r['code'],'token':key,'rating':5,'comment':'Prueba'});assert api('data',token=token)['feedback'][0]['rating']==5
cv=api('cv',{'requirements':'Manejo de Excel\nGestión documental','file':f},token);assert len(cv['evidence'])==2;print('API assertions passed: login, seed, register, track, observe, history, attach, resolve, feedback, CV')

srv.shutdown()
