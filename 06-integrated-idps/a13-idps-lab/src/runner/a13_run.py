#!/usr/bin/env python3
"""A13 experiment runner. Stdlib; separate from a13_engine.py. No network probes.
Only respond() invokes the existing restricted PF helper, for one fixed lab source.
"""
import argparse, base64, collections, csv, fcntl, hashlib, ipaddress, json, math
import os, re, statistics, subprocess, sys, time, uuid
from datetime import datetime, timezone
from pathlib import Path

ROOT=Path('/opt/a13/evidence'); DIRECT=Path('/var/log/a13/scenario-direct.jsonl')
CUSTOM=Path('/var/log/a13/custom.jsonl'); VERSION='a13-scenarios-1.0'
RAW=[Path('/var/ossec/logs/archives/archives.json'),Path('/var/ossec/logs/alerts/alerts.json')]
SOURCE='192.168.10.10'; ASSET='192.168.20.10'; W=60

def utc(t=None): return datetime.fromtimestamp(time.time() if t is None else t,timezone.utc).isoformat()
def epoch(s): return datetime.fromisoformat(s.replace('Z','+00:00')).timestamp()
def hid(x): return hashlib.sha256(json.dumps(x,sort_keys=True,ensure_ascii=False).encode()).hexdigest()
def dump(p,x):
    p.parent.mkdir(parents=True,exist_ok=True); q=p.with_suffix(p.suffix+'.tmp')
    q.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n'); q.replace(p)
def append(p,x):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('a') as f: f.write(json.dumps(x,ensure_ascii=False)+'\n')
def load(p): return json.loads(p.read_text())
def rows(p):
    if not p.exists(): return []
    out=[]
    with p.open() as f:
        for line in f:
            if line.endswith('\n'): out.append(json.loads(line))
    return out

def safe_run(s):
    if not re.fullmatch(r'[A-Za-z0-9_-]{3,70}',s): raise ValueError('Run ID: 3..70 letters/digits/_/-')
    return ROOT/s

def entropy(s):
    c=collections.Counter(s); return -sum(n/len(s)*math.log2(n/len(s)) for n in c.values()) if s else 0

def normalize(r,is_alert=False):
    loc=str(r.get('location','')); agent=r.get('agent',{}).get('name','')
    if '/var/log/a13/custom.jsonl' in loc: return None
    text=r.get('full_log',''); e=None
    if is_alert:
        sc=r.get('syscheck',{}); path=sc.get('path','')
        if agent=='A13_DMZ' and path.startswith('/opt/a13/lab-data/ssh-lab/') and sc.get('event') in ('added','modified'):
            e={'kind':'fim','path':path,'sha256':sc.get('sha256_after')}
        else: return None
    else:
        try:
            o=json.loads(text)
            if agent=='A13_DMZ' and o.get('kind') in ('a13_app','a13_nginx','a13_ssh_impact'): e=dict(o)
            if agent=='A13_DMZ' and o.get('event_type')=='alert':
                e={'kind':'nids','src_ip':o.get('src_ip'),'sid':o.get('alert',{}).get('signature_id'),
                   'signature':o.get('alert',{}).get('signature'),'flow_id':o.get('flow_id')}
        except (ValueError,TypeError,AttributeError): pass
        if not e and 'filterlog' in text:
            try:
                a=next(csv.reader([re.split(r'filterlog(?:\[\d+\])?:\s*',text,maxsplit=1)[1]]))
                if a[8]=='4': e={'kind':'firewall','src_ip':a[18],'target_asset':a[19],
                    'action':a[6],'dst_port':int(a[21]) if a[16] in ('tcp','udp') else 0,'tracker':a[3]}
            except (IndexError,ValueError): pass
        if not e and agent=='A13_DMZ':
            m=re.search(r'query\[([^]]+)\]\s+(\S+)\s+from\s+([\d.]+)',text)
            if m: e={'kind':'dns','qtype':m[1],'qname':m[2].lower(),'src_ip':m[3]}
            # One canonical SSH source only. Journald may still be collected for other purposes.
            if not e and loc=='/var/log/auth.log':
                m=re.search(r'(Failed|Accepted) password for (?:invalid user )?(\S+) from ([\d.]+) port (\d+)',text)
                if m: e={'kind':'ssh_fail' if m[1]=='Failed' else 'ssh_success','user':m[2],'src_ip':m[3],'src_port':int(m[4])}
    if not e: return None
    e.setdefault('target_asset',ASSET)
    try:
        ts=e.get('timestamp_utc')
        if not ts and e['kind']=='firewall':
            m=re.search(r'(\d{4}-\d\d-\d\dT[^\s]+)',text)
            ts=m[1] if m else None
        e['t']=epoch(ts or r['timestamp']); e['time_basis']='source' if ts else 'wazuh_timestamp'
    except (ValueError,KeyError,TypeError): return None
    e.update(timestamp_utc=utc(e['t']),raw_id=hid(r),raw_event=r)
    return e

def feats(q,t):
    deny=[x for x in q if x['kind']=='firewall' and x.get('action')=='block']
    dns=[x for x in q if x['kind']=='dns']; fail=[x for x in q if x['kind']=='ssh_fail']
    labels=[max(x['qname'].rstrip('.').split('.'),key=len) for x in dns]
    return {'t':t,'timestamp_utc':utc(t),'distinct_ports':len({x['dst_port'] for x in deny}),
        'deny_count':len(deny),'ssh_fail_count':len(fail),'ssh_users':len({x['user'] for x in fail}),
        'dns_count':len(dns),'dns_max_label':max(map(len,labels),default=0),
        'dns_mean_entropy':statistics.mean(map(entropy,labels)) if labels else 0,
        'dns_unique_ratio':len({x['qname'] for x in dns})/len(dns) if dns else 0}

def analyze(events,b=None,marker=False):
    """No ground-truth labels or client generator markers participate in detectors."""
    ev=sorted({e['raw_id']:e for e in events}.values(),key=lambda e:(e['t'],e['raw_id']))
    valid=[e for e in ev if e.get('target_asset')==ASSET and (e.get('src_ip')==SOURCE or e['kind']=='fim')]
    byid={e['raw_id']:e for e in valid}; feature=[]; sig={}; inc={}; transitions=[]; states=[]
    allowed={'/':['GET'],'/health':['GET'],'/a13-signature-check':['GET'],
        '/lab/cv-upload':['POST'],'/lab/beacon':['GET'],
        '/api/records/1':['GET','POST'],'/api/records/2':['GET','POST']}
    def signal(kind,e,refs,detail):
        key=kind+'|'+e['raw_id']; sig[key]={'target_type':kind,'detector_type':{'S1':'anomaly','S2':'signature','S4':'anomaly','S5':'anomaly'}.get(kind,'specification'),
            't':e['t'],'evidence_ids':list(dict.fromkeys(refs)),'detail':detail}
    def incident(kind,e,refs,detail):
        # Exactly one incident of each target type per run, not one per repeated event.
        inc.setdefault(kind,{'target_type':kind,'t':e['t'],'first_seen':utc(min((byid[x]['t'] for x in refs if x in byid),default=e['t'])),
            'last_seen':utc(e['t']),'confidence':'multi_evidence_lab_not_probability','severity':'high',
            'evidence_ids':list(dict.fromkeys(refs)),'constituent_event_ids':list(dict.fromkeys(refs)),'detail':detail})
    q=[]; recon=None; credential=None
    for e in valid:
        q=[x for x in q if e['t']-x['t']<=W]; q.append(e)
        f=feats(q,e['t']); feature.append(f)
        if not b: continue
        h=b['thresholds']; refs=[x['raw_id'] for x in q]
        if f['distinct_ports']>=h['distinct_ports'] and f['deny_count']>=h['deny_count']:
            signal('S1',e,refs,f)
            if not recon: recon={'t':e['t'],'refs':refs}
        if e['kind'] in ('a13_nginx','dns') and recon and 0<=e['t']-recon['t']<=b['campaign_seconds']:
            incident('S1',e,recon['refs']+[e['raw_id']],{'sequence':'deny_fanout_then_permitted_service'})
        if f['ssh_fail_count']>=h['ssh_fail_count']:
            signal('S2',e,refs,f); incident('S2',e,refs,f)
        if e['kind']=='a13_ssh_impact' and e.get('user')=='labuser':
            successes=[x for x in valid if x['kind']=='ssh_success' and x.get('user')=='labuser' and 0<=e['t']-x['t']<=120]
            fails=[x for x in valid if x['kind']=='ssh_fail' and 0<=e['t']-x['t']<=120]
            matches=[x for x in valid if x['kind']=='fim' and x.get('path')==e.get('path') and x.get('sha256') and x['sha256']==e.get('sha256') and abs(x['t']-e['t'])<=120]
            if successes and len(fails)>=h['ssh_fail_count'] and matches:
                refs2=[x['raw_id'] for x in fails]+[successes[-1]['raw_id'],e['raw_id'],matches[0]['raw_id']]
                incident('S2_CHAIN',e,refs2,{'session':e.get('session'),'path':e['path']})
                if recon and recon['t']<successes[-1]['t'] and e['t']-recon['t']<=b['campaign_seconds']:
                    credential={'t':e['t'],'refs':refs2,'marker':e.get('campaign_sha256')}
        if e['kind']=='a13_app':
            before=e.get('before_record'); after=e.get('after_record'); rid=e.get('record_id')
            owner={1:'testerA',2:'testerB'}.get(rid)  # independent, fixed lab contract
            bola=(e.get('method')=='POST' and owner and e.get('actor') in ('testerA','testerB') and e['actor']!=owner
                and isinstance(before,dict) and isinstance(after,dict) and before.get('id')==rid and after.get('id')==rid
                and before.get('owner')==owner and after.get('owner')==owner and before.get('value')!=after.get('value')
                and e.get('actual_authz')=='allow')
            if bola:
                signal('S3',e,[e['raw_id']],{'policy_id':'record_ownership','expected':'deny','actual':'record_changed','before':before,'after':after})
                incident('S3',e,[e['raw_id']],{'record_id':rid,'actor':e['actor'],'owner':owner})
                if credential and recon and credential['t']<e['t'] and e['t']-recon['t']<=b['campaign_seconds']:
                    if not marker or (credential.get('marker') and credential['marker']==e.get('campaign_sha256')):
                        incident('S6',e,recon['refs']+credential['refs']+[e['raw_id']],{'stages':['RECON','CREDENTIAL_ACCESS','WEB_ABUSE'],'marker_checked':marker})
        if e['kind']=='dns':
            if not e['qname'].rstrip('.').endswith('.a13.test') or e['qtype'] not in ('A','AAAA'):
                signal('DNS_POLICY',e,[e['raw_id']],{'policy_id':'dns_zone_type'})
            if (f['dns_count']>=h['dns_count'] and f['dns_max_label']>=h['dns_max_label']
                and f['dns_mean_entropy']>=h['dns_mean_entropy'] and f['dns_unique_ratio']>=h['dns_unique_ratio']):
                signal('S4',e,refs,f); incident('S4',e,refs,f)
        if e['kind']=='a13_nginx':
            path=e['uri'].split('?',1)[0]; method=e.get('method')
            if method not in allowed.get(path,[]):
                signal('WEB_POLICY',e,[e['raw_id']],
                    {'policy_id':'web_path_method','path':path,'method':method})
    if b:
        h=b['thresholds']
        app_beacons=collections.defaultdict(list)
        nginx_beacons=collections.defaultdict(list)

        for x in valid:
            path=(x.get('uri') or '').split('?',1)[0]
            rid=x.get('request_id')
            if not rid:
                continue
            if (x.get('kind')=='a13_app' and path=='/lab/beacon'
                and x.get('method')=='GET'):
                app_beacons[rid].append(x)
            elif (x.get('kind')=='a13_nginx' and path=='/lab/beacon'
                and x.get('method')=='GET'):
                nginx_beacons[rid].append(x)

        beacon_pairs=[]
        for rid, ns in nginx_beacons.items():
            apps=app_beacons.get(rid,[])
            if len(ns)!=1 or len(apps)!=1:
                continue
            n=ns[0]; a=apps[0]
            if (str(n.get('status'))=='200' and n.get('actor')=='testerB'
                and str(a.get('status'))=='200' and a.get('actor')=='testerB'
                and a.get('src_ip')==n.get('src_ip')
                and a.get('target_asset')==n.get('target_asset')
                and abs(a['t']-n['t'])<=1.0):
                # Nginx timestamps have second precision; app audit has milliseconds.
                beacon_pairs.append((max(a['t'],n['t']),n,a))

        beacon_pairs.sort(key=lambda z:(z[0],z[1]['raw_id']))

        uploads=[x for x in valid
            if x.get('kind')=='a13_app'
            and x.get('uri')=='/lab/cv-upload'
            and x.get('method')=='POST'
            and str(x.get('status'))=='202'
            and x.get('actor')=='testerA'
            and x.get('filename')=='cv.pdf'
            and x.get('content_type')=='application/pdf'
            and x.get('starts_mz') is True
            and x.get('safe_fixture') is True
            and isinstance(x.get('pdf_magic_offset'),int)
            and x.get('pdf_magic_offset')>1
            and x.get('stored') is False
            and x.get('executed') is False
            and x.get('request_id')]

        uploads.sort(key=lambda x:(x['t'],x['raw_id']))

        for upload in uploads:
            upload_access=[x for x in valid
                if x.get('kind')=='a13_nginx'
                and (x.get('uri') or '').split('?',1)[0]=='/lab/cv-upload'
                and x.get('method')=='POST'
                and str(x.get('status'))=='202'
                and x.get('actor')=='testerA'
                and x.get('request_id')==upload.get('request_id')
                and x.get('src_ip')==upload.get('src_ip')
                and x.get('target_asset')==upload.get('target_asset')
                and abs(x['t']-upload['t'])<=1.0]

            if len(upload_access)!=1:
                continue

            up_access=upload_access[0]
            upload_time=max(upload['t'],up_access['t'])
            web=[z for z in beacon_pairs
                if upload_time<z[0]<=upload_time+60
                and z[1].get('src_ip')==upload.get('src_ip')
                and z[1].get('target_asset')==upload.get('target_asset')]

            if len(web)<h['beacon_min_requests']:
                continue

            times=[z[0] for z in web]
            gaps=[y-x for x,y in zip(times,times[1:])]
            if not gaps or min(gaps)<=0:
                continue

            cv=statistics.pstdev(gaps)/statistics.mean(gaps)
            sizes=[]
            for _,n,_ in web:
                try:
                    sizes.append(int(n.get('bytes') or 0))
                except (TypeError,ValueError):
                    sizes.append(0)

            sizecv=statistics.pstdev(sizes)/max(1,statistics.mean(sizes))
            uri_counts=b.get('uri_counts',{})
            rarity=uri_counts.get('/lab/beacon',0)/max(1,sum(uri_counts.values()))

            if (cv<=h['beacon_cv'] and sizecv<=h['beacon_size_cv']
                and rarity<=h['uri_rarity']):
                refs=[upload['raw_id'],up_access['raw_id']]
                for _,n,a in web:
                    refs.extend([a['raw_id'],n['raw_id']])
                refs=list(dict.fromkeys(refs))
                trigger=web[-1][1]
                detail={
                    'interval_cv':cv,'size_cv':sizecv,'rarity':rarity,
                    'path':'/lab/beacon','requests':len(web),'window_seconds':60,
                    'stages':['CV_UPLOAD_MISMATCH','HTTP_BEACON'],
                    'upload_actor':'testerA','beacon_actor':'testerB',
                    'upload_request_id':upload.get('request_id'),
                    'beacon_request_ids':[n.get('request_id') for _,n,_ in web],
                    'same_host_ip':True,'endpoint_separation':False,
                    'upload':{
                        'filename':upload.get('filename'),
                        'sha256':upload.get('upload_sha256'),
                        'stored':upload.get('stored'),
                        'executed':upload.get('executed')
                    }
                }
                signal('S5',trigger,refs,detail)
                incident('S5',trigger,refs,detail)
                break
    if recon: transitions.append({'stage':'RECON','t':recon['t'],'evidence_ids':recon['refs']})
    if credential: transitions.append({'stage':'CREDENTIAL_ACCESS','t':credential['t'],'evidence_ids':credential['refs']})
    if 'S6' in inc: transitions.append({'stage':'WEB_ABUSE','t':inc['S6']['t'],'evidence_ids':inc['S6']['evidence_ids']})
    return {'signals':list(sig.values()),'incidents':list(inc.values()),'features':feature,'transitions':transitions}

def pf(command):
    if not re.fullmatch(r'status|(?:add 192\.168\.10\.10 (?:[3-9]\d|[1-8]\d\d|900))|del 192\.168\.10\.10',command):
        raise ValueError('PF command rejected')
    a=['ssh','-o','BatchMode=yes','-o','StrictHostKeyChecking=yes','-o','ConnectTimeout=5',
       '-i','/root/.ssh/a13_pf','admin@192.168.30.1',command]
    r=subprocess.run(a,text=True,capture_output=True,timeout=15)
    if r.returncode or 'A13_PF_STATUS_OK' not in r.stdout: raise RuntimeError(r.stdout+r.stderr)
    return r.stdout

def record(c,kind,payload):
    p=safe_run(c['run_id']); ident=hid([c['run_id'],kind,payload])
    e={'event_id':ident,'a13_kind':kind,'timestamp_utc':utc(),'run_id':c['run_id'],'scenario_id':c['scenario_id'],
       'policy_profile':c['policy_profile'],'detector_version':VERSION,'source':'a13_scenario_runner',
       'src_ip':SOURCE,'target_asset':ASSET,'evidence_ref':str(p/'normalized.jsonl'),**payload}
    append(p/(kind+'.jsonl'),e)
    append(CUSTOM if kind=='detection' else DIRECT,e)
    return e

def respond(c,incident):
    p=safe_run(c['run_id']); state=p/'response-state.json'
    if state.exists(): return load(state) # no automatic repeat/extend after timeout or restart
    if not c['allow_response'] or incident['target_type']!=c['focus']: return None
    profile=c['policy_profile']; focus=c['focus']
    if (focus.startswith('S2') and profile!='OBSERVE_SSH') or (focus=='S6' and profile!='CHAIN_OBSERVE'):
        raise ValueError('Response profile mismatch')
    if profile=='CHAIN_OBSERVE' and focus!='S6': raise ValueError('No early response in CHAIN_OBSERVE')
    if not incident.get('evidence_ids'): raise ValueError('Missing evidence')
    # Store intent BEFORE network action. On ambiguous failure do not retry automatically.
    s={'status':'intent','incident_id':incident['incident_id'],'until':time.time()+c['ttl']}
    dump(state,s); before=pf('status')
    if re.search(r'^\s*192\.168\.10\.10\s*$',before,re.M): raise RuntimeError('Source already blocked; investigate owner/run')
    out=pf('add '+SOURCE+' '+str(c['ttl']))
    table_present=bool(re.search(r'^\s*192\.168\.10\.10\s*$',out,re.M))
    s.update(status='table_present' if table_present else 'unverified',output=out)
    dump(state,s)
    record(c,'response',{'incident_id':incident['incident_id'],'response_id':hid([c['run_id'],'response']),
        'action':'block','status':s['status'],'ttl':c['ttl'],'block_until':utc(s['until']),
        'note':'Table membership only; requires client failure AND PF hit verification.'})
    return s

class Reader:
    def __init__(self,path,mark):
        self.path=path; self.f=path.open('rb'); st=os.fstat(self.f.fileno())
        if st.st_ino!=mark['inode'] or st.st_size<mark['pos']: raise RuntimeError('Source rotated/truncated before watch: '+str(path))
        self.f.seek(mark['pos'])
    def read(self):
        out=[]
        while True:
            pos=self.f.tell(); line=self.f.readline()
            if not line or not line.endswith(b'\n'): self.f.seek(pos); break
            out.append((pos,line))
        st=self.path.stat()
        if st.st_ino!=os.fstat(self.f.fileno()).st_ino:
            self.f.close(); self.f=self.path.open('rb') # old inode drained first
        elif st.st_size<self.f.tell(): raise RuntimeError('Source copytruncated mid-run; mark run telemetry error')
        return out

def begin(a):
    p=safe_run(a.run)
    if p.exists(): raise ValueError('Run already exists; choose new ID')
    current=Path('/opt/a13/scenarios/CURRENT')
    if current.exists():
        old=safe_run(current.read_text().strip())
        if not (old/'STOP').exists() and not (old/'watch-end.json').exists():
            raise ValueError('Previous run not ended; end it first')
    if not re.fullmatch(r'S[1-6]|NORMAL|HIDS',a.scenario): raise ValueError('Scenario invalid')
    if a.profile=='CHAIN_OBSERVE' and a.focus!='S6': raise ValueError('CHAIN_OBSERVE requires focus S6')
    b=load(Path(a.baseline)) if a.baseline else None
    if a.allow_response and (not b or not b.get('frozen')): raise ValueError('Response requires frozen baseline')
    if a.purpose=='test' and (not b or not b.get('frozen')): raise ValueError('Test requires frozen baseline')
    if not 30<=a.ttl<=900: raise ValueError('TTL 30..900')
    p.mkdir(parents=True,mode=0o700)
    def source_mark(path):
        with path.open('rb') as f:
            st=os.fstat(f.fileno())
            cursor=st.st_size
            pos=0
            while cursor>0:
                start=max(0,cursor-65536)
                f.seek(start)
                chunk=f.read(cursor-start)
                nl=chunk.rfind(bytes([10]))
                if nl>=0:
                    pos=start+nl+1
                    break
                cursor=start
            return {'inode':st.st_ino,'pos':pos}
    marks={str(x):source_mark(x) for x in RAW}
    c={'run_id':a.run,'scenario_id':a.scenario,'case_id':a.case,'policy_profile':a.profile,
       'focus':a.focus,'purpose':a.purpose,'start_utc':utc(),'allow_response':a.allow_response,'ttl':a.ttl,
       'marker':a.marker,'ssh_source':'/var/log/auth.log','baseline_id':b.get('baseline_id') if b else None,'marks':marks}
    dump(p/'run.json',c)
    if b: dump(p/'baseline.json',b)
    dump(p/'ground_truth.json',{'run_id':a.run,'scenario_id':a.scenario,'case_id':a.case,'policy_profile':a.profile,'source_ip':SOURCE,'target_asset':ASSET,
       'detector_version':VERSION,'baseline_id':c['baseline_id'],'ssh_log_source':c['ssh_source'],
       'planned_label':a.label,'behavior_confirmed':None,
       'target_type':a.focus,'purpose':a.purpose,'start_utc':c['start_utc'],'end_utc':None,'phase_start':{},'notes':[]})
    current.parent.mkdir(parents=True,exist_ok=True); current.write_text(a.run+'\n')
    print('RUN_READY',a.run,'START',c['start_utc'],'RESPONSE',a.allow_response)
    print("WIN_COMMAND: Start-A13Client '"+a.run+"'")

def watch(a):
    p=safe_run(a.run); c=load(p/'run.json')
    lock=(p/'watch.lock').open('w'); fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    if (p/'watch-started').exists(): raise RuntimeError('Watch is single-session. Interrupted run: export and repeat with NEW ID; do not silently resume.')
    (p/'watch-started').write_text(utc())
    readers=[Reader(x,c['marks'][str(x)]) for x in RAW]
    b=load(p/'baseline.json') if (p/'baseline.json').exists() else None
    events=[]; seen=set(); emitted=set(); totals=collections.Counter(); deadline=time.time()+a.seconds
    print('WATCH_READY',flush=True)
    try:
        while time.time()<deadline and not (p/'STOP').exists():
            for ix,reader in enumerate(readers):
                for pos,line in reader.read():
                    totals['raw_lines']+=1
                    nul_prefix=len(line)-len(line.lstrip(b'\x00'))
                    if nul_prefix:
                        candidate=line[nul_prefix:]
                        try: json.loads(candidate)
                        except (ValueError,TypeError): pass
                        else:
                            line=candidate
                            totals['nul_prefix_recovered']+=1
                            append(p/'telemetry-recovery.jsonl',
                                {'path':str(RAW[ix]),'pos':pos,'leading_nul_bytes':nul_prefix})
                    try: r=json.loads(line); e=normalize(r,ix==1)
                    except (ValueError,TypeError) as err:
                        append(p/'telemetry-errors.jsonl',{'path':str(RAW[ix]),'pos':pos,'error':str(err)}); continue
                    if e and e['raw_id'] not in seen:
                        seen.add(e['raw_id'])
                        if e['t']<epoch(c['start_utc'])-1:
                            totals['late_pre_run']+=1; continue
                        e['run_id']=a.run; events.append(e); append(p/'normalized.jsonl',e)
                        append(p/'raw-excerpt.jsonl',{'origin':str(RAW[ix]),'offset':pos,'raw':r})
            result=analyze(events,b,c['marker'])
            for s in result['signals']:
                key=hid(s)
                if key not in emitted:
                    record(c,'detection',s); emitted.add(key)
            for i in result['incidents']:
                i=dict(i,incident_id=hid([a.run,i['target_type']]))
                key=i['incident_id']
                if key not in emitted:
                    record(c,'incident',i); emitted.add(key)
                if c['allow_response'] and i['target_type']==c['focus']: respond(c,i)
            dump(p/'analysis.json',result); dump(p/'counts.json',dict(totals,normalized=len(events)))
            time.sleep(2)
    except KeyboardInterrupt: print('WATCH_INTERRUPTED; run must be marked/repeated, not silently resumed')
    except Exception as err:
        append(p/'telemetry-errors.jsonl',{'timestamp_utc':utc(),'error':str(err)}); raise
    finally:
        for reader in readers: reader.f.close()
        dump(p/'watch-end.json',{'end_utc':utc(),'normalized':len(events)})
    print('WATCH_ENDED',len(events),'normalized events')

def fit(a):
    all_events=[]; provenance=[]
    for run in a.runs:
        p=safe_run(run); c=load(p/'run.json'); g=load(p/'ground_truth.json')
        if c['purpose']!='calibration' or g['planned_label']!='normal' or g['behavior_confirmed'] is not True:
            raise ValueError('Only confirmed NORMAL CALIBRATION runs may fit')
        if (p/'telemetry-errors.jsonl').exists(): raise ValueError('Telemetry errors: '+run)
        es=rows(p/'normalized.jsonl'); all_events.append(es); provenance.append({'run_id':run,'sha256':hid(es)})
    fs=[f for es in all_events for f in analyze(es)['features']]
    if not fs: raise ValueError('No observed features')
    def q(k,pct=.99):
        vals=sorted(f[k] for f in fs); return vals[min(len(vals)-1,math.ceil(pct*len(vals))-1)]
    uris=collections.Counter(e['uri'].split('?',1)[0] for es in all_events for e in es if e['kind']=='a13_nginx')
    h={'distinct_ports':max(4,int(q('distinct_ports'))+1),'deny_count':max(6,int(q('deny_count'))+2),
       'ssh_fail_count':max(5,int(q('ssh_fail_count'))+2),'dns_count':max(12,int(q('dns_count'))+3),
       'dns_max_label':max(24,int(q('dns_max_label'))+1),'dns_mean_entropy':max(3.5,q('dns_mean_entropy')+.15),
       'dns_unique_ratio':.80,'beacon_min_requests':8,'beacon_cv':.25,'beacon_size_cv':.15,'uri_rarity':.01}
    b={'baseline_id':'B-'+hid(provenance)[:16],'version':VERSION,'frozen':False,'window_seconds':60,
       'campaign_seconds':600,'thresholds':h,'uri_counts':dict(uris),'calibration_runs':provenance,
       'note':'Candidate: P99+margin and explicit engineering floors. Validate separately; not empirical accuracy guarantee.'}
    dump(Path(a.output),b); print(json.dumps(b,indent=2))

def finish(a):
    p=safe_run(a.run)
    if not (p/'STOP').exists(): (p/'STOP').write_text(utc())
    g=load(p/'ground_truth.json'); g['end_utc']=utc(); dump(p/'ground_truth.json',g)
    print('STOP_REQUESTED. Wait for WATCH_ENDED in watch terminal; then confirm/evaluate.')

def confirm(a):
    p=safe_run(a.run); g=load(p/'ground_truth.json')
    g['behavior_confirmed']=a.valid=='yes'; g['notes'].append({'at':utc(),'note':a.note})
    dump(p/'ground_truth.json',g); print('GROUND_TRUTH_UPDATED')

def evaluate(a):
    result=[]; groups=set()
    for run in a.runs:
        p=safe_run(run); c=load(p/'run.json'); g=load(p/'ground_truth.json')
        if not (p/'watch-end.json').exists() or not g['end_utc']: raise ValueError('Run not finished')
        groups.add((c['focus'],c['purpose'],c.get('baseline_id')))
        if len(groups)>1: raise ValueError('Evaluate same focus/purpose/baseline only; report other groups separately')
        detected=any(i['target_type']==c['focus'] for i in load(p/'analysis.json')['incidents'])
        known=g['behavior_confirmed'] is True and g['planned_label'] in ('normal','attack')
        cell=(('TP' if detected else 'FN') if g['planned_label']=='attack' else ('FP' if detected else 'TN')) if known else 'INVALID'
        r={'run_id':run,'focus':c['focus'],'cell':cell,'detected':detected,'purpose':c['purpose'],
           'telemetry_error':(p/'telemetry-errors.jsonl').exists(),'notes':g['notes']}
        ds=[x for x in rows(p/'incident.jsonl') if x.get('target_type')==c['focus']]
        start=g.get('phase_start',{}).get('ATTACK_START')
        r['detection_latency_s']=(epoch(ds[0]['timestamp_utc'])-epoch(start)) if cell=='TP' and ds and start else None
        dump(p/'evaluation.json',r); result.append(r)
    counts=collections.Counter(x['cell'] for x in result)
    def ratio(n,d): return n/d if d else None
    tp,fp,fn,tn=(counts[k] for k in ('TP','FP','FN','TN'))
    print(json.dumps({'runs':result,'counts':dict(counts),'precision':ratio(tp,tp+fp),
       'recall':ratio(tp,tp+fn),'f1':ratio(2*tp,2*tp+fp+fn),'fpr':ratio(fp,fp+tn)},indent=2,ensure_ascii=False))

def receiver(a):
    p=safe_run(a.run); parts={}; found=0
    for e in rows(p/'normalized.jsonl'):
        if e['kind']!='dns': continue
        m=re.fullmatch(r'r'+re.escape(a.token.lower())+r'\.(\d{3})\.([a-z2-7]+)\.a13\.test\.?',e['qname'])
        if m: parts[int(m[1])]=m[2]; found+=1
    seq=sorted(parts)
    if seq!=list(range(a.fragments)): raise ValueError('Missing/extra fragments: '+str(seq))
    raw=''.join(parts[k] for k in seq).upper(); data=base64.b32decode(raw+'='*((-len(raw))%8))
    sha=hashlib.sha256(data).hexdigest(); ok=sha.lower()==a.sha.lower()
    obj={'token':a.token,'fragments':len(parts),'queries_observed':found,'payload_bytes':len(data),'sha256':sha,'checksum_ok':ok}
    dump(p/'dns-receiver.json',obj); print(json.dumps(obj,indent=2))
    if not ok: raise SystemExit(1)

def main():
    os.umask(0o027)
    ap=argparse.ArgumentParser(); sub=ap.add_subparsers(dest='cmd',required=True)
    p=sub.add_parser('begin'); p.add_argument('--run',required=True); p.add_argument('--scenario',required=True)
    p.add_argument('--case',required=True); p.add_argument('--profile',choices=['DEFAULT','OBSERVE_SSH','CHAIN_OBSERVE'],required=True)
    p.add_argument('--focus',choices=['S1','S2','S2_CHAIN','S3','S4','S5','S6'],required=True)
    p.add_argument('--purpose',choices=['development','calibration','validation','test'],required=True)
    p.add_argument('--label',choices=['normal','attack','unknown'],required=True); p.add_argument('--baseline')
    p.add_argument('--allow-response',action='store_true'); p.add_argument('--ttl',type=int,default=120); p.add_argument('--marker',action='store_true')
    p=sub.add_parser('watch'); p.add_argument('--run',required=True); p.add_argument('--seconds',type=int,default=900)
    p=sub.add_parser('fit'); p.add_argument('--runs',nargs='+',required=True); p.add_argument('--output',required=True)
    p=sub.add_parser('freeze'); p.add_argument('--file',required=True); p.add_argument('--note',required=True)
    p=sub.add_parser('end'); p.add_argument('--run',required=True)
    p=sub.add_parser('confirm'); p.add_argument('--run',required=True); p.add_argument('--valid',choices=['yes','no'],required=True); p.add_argument('--note',required=True)
    p=sub.add_parser('evaluate'); p.add_argument('--runs',nargs='+',required=True)
    p=sub.add_parser('phase'); p.add_argument('--run',required=True); p.add_argument('--name',required=True)
    p=sub.add_parser('pf'); p.add_argument('action',choices=['status','rollback'])
    p=sub.add_parser('receiver'); p.add_argument('--run',required=True); p.add_argument('--token',required=True)
    p.add_argument('--fragments',type=int,required=True); p.add_argument('--sha',required=True)
    p=sub.add_parser('verification'); p.add_argument('--run',required=True); p.add_argument('--stage',choices=['before','blocked','recovered'],required=True); p.add_argument('--note',required=True)
    a=ap.parse_args()
    if a.cmd=='begin': begin(a)
    elif a.cmd=='watch': watch(a)
    elif a.cmd=='fit': fit(a)
    elif a.cmd=='freeze':
        p=Path(a.file); b=load(p); b.update(frozen=True,freeze_note=a.note,frozen_utc=utc()); dump(p,b); print('BASELINE_FROZEN',b['baseline_id'])
    elif a.cmd=='end': finish(a)
    elif a.cmd=='confirm': confirm(a)
    elif a.cmd=='evaluate': evaluate(a)
    elif a.cmd=='phase':
        p=safe_run(a.run); g=load(p/'ground_truth.json'); g['phase_start'][a.name]=utc(); dump(p/'ground_truth.json',g); print('PHASE',a.name,g['phase_start'][a.name])
    elif a.cmd=='pf': print(pf('status' if a.action=='status' else 'del '+SOURCE))
    elif a.cmd=='receiver': receiver(a)
    elif a.cmd=='verification':
        c=load(safe_run(a.run)/'run.json'); record(c,'verification',{'stage':a.stage,'note':a.note,'operator_observed':True,'pf_status':pf('status')}); print('VERIFICATION_RECORDED; attach client/PF evidence too')
if __name__=='__main__': main()
