#!/usr/bin/env python3
# Root-owned executable; only writes synthetic lab paths. Run after seeded SSH login.
import hashlib,json,os,re,sys
from pathlib import Path
from datetime import datetime,timezone
run=sys.argv[1] if len(sys.argv)==2 else ''
if not re.fullmatch('[A-Za-z0-9_-]{3,70}',run): raise SystemExit('Invalid run ID')
session=os.environ.get('SSH_CONNECTION','').split()
if len(session)!=4 or session[0]!='192.168.10.10': raise SystemExit('Only seeded SSH from WIN lab')
root=Path('/opt/a13/lab-data/ssh-lab'); path=root/(run+'.txt')
marker=hashlib.sha256((run+'|SYNTHETIC_CAMPAIGN').encode()).hexdigest()[:24]
body='SYNTHETIC_ONLY '+run+' '+marker+'\n'; path.write_text(body)
e={'kind':'a13_ssh_impact','timestamp_utc':datetime.now(timezone.utc).isoformat(),
   'src_ip':session[0],'target_asset':'192.168.20.10','user':'labuser','session':' '.join(session),
   'path':str(path),'sha256':hashlib.sha256(body.encode()).hexdigest(),
   'campaign_sha256':hashlib.sha256(marker.encode()).hexdigest()}
with open('/var/log/a13/ssh-impact.jsonl','a') as f: f.write(json.dumps(e)+'\n')
print('SEEDED_LOGIN_FILE_CHANGED',path); print('CAMPAIGN_MARKER='+marker)
