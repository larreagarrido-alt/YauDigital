"""Punto de entrada de Yau Digital. Ejecutar desde la raíz."""
import os,sys,threading,webbrowser
from http.server import ThreadingHTTPServer
from backend.api import Handler
from backend.database import init
if __name__=='__main__':
 try:
  init()
 except Exception as exc:
  print("No se pudo conectar con la base de datos. Inicia MySQL en XAMPP e importa database/yau_digital_v5.sql desde phpMyAdmin.",file=sys.stderr)
  print(f"Detalle: {exc}",file=sys.stderr)
  sys.exit(1)
 port=int(os.environ.get('YAU_PORT','8765'));server=ThreadingHTTPServer(('127.0.0.1',port),Handler)
 url=f'http://127.0.0.1:{port}';print('Yau Digital: '+url,flush=True)
 if '--open' in sys.argv: threading.Timer(.5,lambda:webbrowser.open(url)).start()
 try:server.serve_forever()
 except KeyboardInterrupt:pass
 finally:server.server_close()
