import http.server as hs,subprocess as sp,os,sys,tempfile,pathlib,time
os.chdir(pathlib.Path(__file__).parent)
import json,shutil
source=sys.argv.pop(1) if len(sys.argv)>1 and sys.argv[1].endswith('.json') else 'scene.json'
scene=json.loads(pathlib.Path(source).read_text(encoding='utf-8-sig'))
pathlib.Path('scene.js').write_text('const story='+json.dumps(scene))
frames=list(map(int,sys.argv[1:])) or list(range(round(30*scene['duration'])))
dest=pathlib.Path('../frames')/pathlib.Path(source).stem;dest.mkdir(parents=True,exist_ok=True)
class Handler(hs.SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
 def do_POST(self):
  data=self.rfile.read(int(self.headers['Content-Length']))
  if self.path=='/error':frames.clear();self.send_error(500);print(data);self.server.failed=True
  else:
   f=int(self.path[1:]);(dest/f'{f:04}.jpg').write_bytes(data);frames.remove(f)
   if len(frames)%100==0:print(len(frames),'remaining',flush=True)
  self.send_response(200);self.end_headers()
with hs.HTTPServer(('127.0.0.1',0),Handler) as srv,tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
 pathlib.Path('queue.json').write_text(json.dumps(frames))
 url='http://127.0.0.1:%d/index.html?frames=queue'%srv.server_port
 p=sp.Popen([os.getenv('CHROME') or shutil.which('google-chrome') or shutil.which('chromium') or r'C:\Program Files\Google\Chrome\Application\chrome.exe','--headless','--no-first-run','--user-data-dir='+tmp,url],stderr=sp.DEVNULL)
 srv.timeout=35;srv.failed=False
 try:
  while frames:
   count=len(frames);start=time.time();srv.handle_request()
   if len(frames)==count and time.time()-start>34:raise TimeoutError()
  if srv.failed:raise RuntimeError('Frame failed')
 finally:p.terminate();p.wait()

