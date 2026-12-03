#!/usr/bin/env python3
import hashlib,json,sqlite3,uuid
from datetime import datetime,timezone
from http.server import BaseHTTPRequestHandler,HTTPServer
from pathlib import Path
from urllib.parse import urlsplit,unquote
ROOT=Path('/var/lib/a13-web-lab'); DB=ROOT/'lab.db'; PROFILE=ROOT/'profile'
AUDIT=Path('/var/log/a13/app-audit.jsonl'); STATE=Path('/opt/a13/lab-data/records.json')
SAFE_CV_MISMATCH=b'MZ-A13-SIMULATION-NOT-PE-%PDF-1.5'
SAFE_CV_NORMAL=b'%PDF-1.5-A13-SIMULATION-NOT-A-REAL-PDF'
def stamp(): return datetime.now(timezone.utc).isoformat()
def records():
    with sqlite3.connect(DB) as c:
        return [dict(zip(('id','owner','value'),r)) for r in c.execute('select id,owner,value from records order by id')]
def snap():
    raw=json.dumps(records(),sort_keys=True).encode()
    if not STATE.exists() or STATE.read_bytes()!=raw: STATE.write_bytes(raw)
    return hashlib.sha256(raw).hexdigest()
with sqlite3.connect(DB) as c:
    c.execute('create table if not exists records(id integer primary key,owner text,value text)')
    c.executemany('insert or ignore into records values(?,?,?)',[(1,'testerA','FAKE_A'),(2,'testerB','FAKE_B')])
if not PROFILE.exists(): PROFILE.write_text('safe\n')
snap()
class Handler(BaseHTTPRequestHandler):
    def log_message(self,*a): pass
    def handle_lab(self):
        request_id=self.headers.get('X-A13-Request-ID','')[:80]
        path=unquote(urlsplit(self.path).path); actor=self.headers.get('X-Lab-User','anonymous')
        src=self.headers.get('X-Real-IP',self.client_address[0]); profile=PROFILE.read_text().strip()
        before_hash=snap(); before_all=records(); rid=None; before=None; after=None
        expected='allow'; actual='allow'; status=200; result={}; upload_fields={}
        if self.command=='GET' and path in ('/','/health','/a13-signature-check'):
            result={'status':'ok','app':'a13-web-lab','profile':profile}
        elif self.command=='GET' and path in ('/lab/beacon','/lab/heartbeat'):
            result={'lab':'synthetic_heartbeat','ok':True} # transport fixture, not a trusted task in contract
        elif self.command=='POST' and path=='/lab/cv-upload':
            try: n=int(self.headers.get('Content-Length','0'))
            except ValueError: n=0
            filename=self.headers.get('X-A13-Filename','')[:80]
            content_type=self.headers.get('Content-Type','')[:80]
            body=self.rfile.read(n) if 1<=n<=128 else b''
            safe=(filename=='cv.pdf' and content_type=='application/pdf'
                  and body in (SAFE_CV_MISMATCH,SAFE_CV_NORMAL))
            upload_fields={'action':'cv_upload_simulation','filename':filename,
              'content_type':content_type,'upload_bytes':len(body),
              'upload_sha256':hashlib.sha256(body).hexdigest() if body else None,
              'starts_mz':body.startswith(b'MZ'),'pdf_magic_offset':body.find(b'%PDF'),
              'safe_fixture':safe,'stored':False,'executed':False}
            if not safe: status=400; result={'error':'fixture_only'}
            else: status=202; result={'accepted':True,'stored':False,'executed':False}
        elif path.startswith('/api/records/') and self.command in ('GET','POST'):
            try: rid=int(path.rsplit('/',1)[1])
            except ValueError: rid=-1
            before=next((r for r in before_all if r['id']==rid),None)
            if before is None: status=404; result={'error':'not_found'}
            else:
                expected='allow' if actor==before['owner'] else 'deny'
                actual='allow' if profile=='vulnerable' or expected=='allow' else 'deny'
                if actual=='deny': status=403; result={'error':'forbidden'}
                elif self.command=='GET': result=before
                else:
                    try:
                        n=int(self.headers.get('Content-Length','0'))
                        if not 1<=n<=4096: raise ValueError()
                        value=str(json.loads(self.rfile.read(n))['value'])[:256]
                        with sqlite3.connect(DB) as c: c.execute('update records set value=? where id=?',(value,rid))
                        result={'updated':rid}
                    except (ValueError,KeyError,TypeError): status=400; result={'error':'bad_request'}
        else: status=404; expected=actual='deny'; result={'error':'not_found'}
        after_hash=snap(); after=next((r for r in records() if r['id']==rid),None)
        marker=self.headers.get('X-A13-Campaign','')[:80]
        event={'kind':'a13_app','event_id':str(uuid.uuid4()),'timestamp_utc':stamp(),
          'request_id':request_id,'src_ip':src,'target_asset':'192.168.20.10','method':self.command,'uri':path,'actor':actor,
          'record_id':rid,'before_record':before,'after_record':after,'expected_authz':expected,'actual_authz':actual,
          'before_hash':before_hash,'after_hash':after_hash,'status':status,'profile':profile,
          'campaign_sha256':hashlib.sha256(marker.encode()).hexdigest() if marker else None}
        if upload_fields: event.update(upload_fields)
        with AUDIT.open('a') as f: f.write(json.dumps(event)+'\n')
        body=json.dumps(result).encode(); self.send_response(status)
        self.send_header('Content-Type','application/json'); self.send_header('Content-Length',str(len(body)))
        self.end_headers(); self.wfile.write(body)
    do_GET=handle_lab; do_POST=handle_lab; do_PUT=handle_lab; do_DELETE=handle_lab
if __name__=='__main__': HTTPServer(('127.0.0.1',8080),Handler).serve_forever()
