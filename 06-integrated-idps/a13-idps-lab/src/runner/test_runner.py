import importlib.util,json,unittest,tempfile,base64,hashlib
from pathlib import Path
candidate=Path(__file__).parents[1]/'code/a13_run.py'
if not candidate.exists(): candidate=Path(__file__).parent/'a13_run.py'
spec=importlib.util.spec_from_file_location('run',candidate)
m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
B={'thresholds':{'distinct_ports':4,'deny_count':6,'ssh_fail_count':5,'dns_count':12,'dns_max_label':24,
'dns_mean_entropy':3.5,'dns_unique_ratio':.8,'beacon_min_requests':8,'beacon_cv':.25,'beacon_size_cv':.15,'uri_rarity':.01},
'uri_counts':{'/health':100},'campaign_seconds':600}
def event(kind,t,**kw):
 e={'kind':kind,'t':t,'raw_id':str(t)+kind+str(kw),'target_asset':m.ASSET,'src_ip':m.SOURCE,**kw};return e
def scan(): return [event('firewall',i,action='block',dst_port=20+i) for i in range(6)]
def chain():
 es=scan()+[event('a13_nginx',6,uri='/health',method='GET',bytes=40)]
 es += [event('ssh_fail',10+i,user='labuser') for i in range(5)]
 es += [event('ssh_success',16,user='labuser'), event('a13_ssh_impact',17,user='labuser',path='/opt/a13/lab-data/ssh-lab/RUN.txt',sha256='x',campaign_sha256='marker'),
 event('fim',18,path='/opt/a13/lab-data/ssh-lab/RUN.txt',sha256='x')]
 es += [event('a13_app',20,method='POST',record_id=2,actor='testerA',actual_authz='allow',before_record={'id':2,'owner':'testerB','value':'old'},after_record={'id':2,'owner':'testerB','value':'new'},campaign_sha256='marker')]
 return es
class Tests(unittest.TestCase):
 def kinds(self,es,marker=False): return {i['target_type'] for i in m.analyze(es,B,marker)['incidents']}
 def test_scan_needs_probe(self):
  self.assertNotIn('S1',self.kinds(scan())); self.assertIn('S1',self.kinds(scan()+[event('dns',7,qname='dmz.a13.test',qtype='A')]))
 def test_chain(self): self.assertIn('S6',self.kinds(chain(),True))
 def test_missing_fim(self): self.assertNotIn('S6',self.kinds([x for x in chain() if x['kind']!='fim']))
 def test_wrong_hash(self):
  es=chain(); es[-2]['sha256']='wrong'; self.assertNotIn('S6',self.kinds(es))
 def test_marker_mismatch(self):
  es=chain(); es[-1]['campaign_sha256']='bad'; self.assertNotIn('S6',self.kinds(es,True)); self.assertIn('S6',self.kinds(es,False))
 def test_wrong_source(self):
  es=chain()
  for e in es:
   if e['kind'].startswith('ssh') or e['kind']=='a13_ssh_impact': e['src_ip']='192.168.10.11'
  self.assertNotIn('S6',self.kinds(es))
 def test_wrong_asset(self):
  es=chain(); es[-1]['target_asset']='192.168.20.11'; self.assertNotIn('S6',self.kinds(es))
 def test_order(self):
  es=chain(); es[-1]['t']=-1; self.assertNotIn('S6',self.kinds(es))
 def test_timeout(self):
  es=chain(); es[-1]['t']=611; self.assertNotIn('S6',self.kinds(es))
 def test_http_200_not_impact(self):
  e=chain()[-1]; e['after_record']=e['before_record'].copy(); self.assertNotIn('S3',self.kinds([e]))
 def test_owner_normal(self):
  e=chain()[-1]; e['actor']='testerB'; self.assertNotIn('S3',self.kinds([e]))
 def _s5_events(self):
  upload_id='unit-upload'
  es=[event('a13_app',0,uri='/lab/cv-upload',method='POST',status=202,actor='testerA',request_id=upload_id,
   filename='cv.pdf',content_type='application/pdf',starts_mz=True,pdf_magic_offset=25,
   safe_fixture=True,stored=False,executed=False,upload_sha256=hashlib.sha256(b'A13_UNIT_MARKER').hexdigest()),
   event('a13_nginx',0.1,uri='/lab/cv-upload',method='POST',status=202,actor='testerA',request_id=upload_id,bytes=48)]
  for i in range(8):
   rid=f'unit-beacon-{i:02d}'; t=4*(i+1)
   es += [event('a13_nginx',t,uri='/lab/beacon',method='GET',status=200,actor='testerB',request_id=rid,bytes=48),
    event('a13_app',t+0.1,uri='/lab/beacon',method='GET',status=200,actor='testerB',request_id=rid)]
  return es
 def test_beacon_and_health(self):
  es=self._s5_events()
  self.assertNotIn('S5',self.kinds([e for e in es if e['uri']=='/lab/beacon']))
  for e in es:
   if e['uri']=='/lab/beacon': e['uri']='/health'
  self.assertNotIn('S5',self.kinds(es))
 def test_s5_upload_then_paired_beacons(self):
  inc=[i for i in m.analyze(self._s5_events(),B)['incidents'] if i['target_type']=='S5']
  self.assertEqual(len(inc),1)
  self.assertEqual(inc[0]['detail']['stages'],['CV_UPLOAD_MISMATCH','HTTP_BEACON'])
  self.assertEqual(inc[0]['detail']['requests'],8)
  self.assertEqual(inc[0]['detail']['upload_actor'],'testerA')
  self.assertEqual(inc[0]['detail']['beacon_actor'],'testerB')
  self.assertEqual(len(inc[0]['evidence_ids']),18)
 def test_s5_upload_only(self):
  self.assertNotIn('S5',self.kinds([e for e in self._s5_events() if e['uri']=='/lab/cv-upload']))
 def test_s5_normal_pdf_marker(self):
  es=self._s5_events()
  for e in es:
   if e['kind']=='a13_app' and e['uri']=='/lab/cv-upload':
    e['starts_mz']=False; e['pdf_magic_offset']=0
  self.assertNotIn('S5',self.kinds(es))
 def test_s5_same_actor(self):
  es=self._s5_events()
  for e in es:
   if e['uri']=='/lab/beacon': e['actor']='testerA'
  self.assertNotIn('S5',self.kinds(es))
 def test_s5_wrong_order(self):
  es=self._s5_events()
  for e in es:
   if e['uri']=='/lab/cv-upload': e['t']+=40
  self.assertNotIn('S5',self.kinds(es))
 def test_s5_requires_complete_pairs(self):
  for kind,rid in [('a13_app','unit-upload'),('a13_nginx','unit-upload'),
   ('a13_app','unit-beacon-00'),('a13_nginx','unit-beacon-00')]:
   with self.subTest(kind=kind,request_id=rid):
    es=[e for e in self._s5_events() if not(e['kind']==kind and e.get('request_id')==rid)]
    self.assertNotIn('S5',self.kinds(es))
 def test_s5_outside_upload_window(self):
  es=self._s5_events()
  for e in es:
   if e['uri']=='/lab/beacon': e['t']+=61
  self.assertNotIn('S5',self.kinds(es))
 def test_no_malicious_label_dependency(self):
  es=chain(); a=self.kinds(es)
  for e in es:e['ground_truth']='normal'
  self.assertEqual(a,self.kinds(es))
 def test_dns_one_long_query_not_incident(self):
  self.assertNotIn('S4',self.kinds([event('dns',0,qname='abcdefghijklmnopqrstuvwxyz234567.a13.test',qtype='A')]))
 def test_decoder(self):
  r={'timestamp':'2026-11-13T14:12:49.088+0000','agent':{'name':'SOC-WAZUH'},'location':'/var/log/a13/pfsense.log',
  'full_log':'2026-11-13T14:12:47.668820+00:00 _gateway filterlog[6982]: 87,,,123,em1,match,block,in,4,0x2,0,128,55439,0,DF,6,tcp,52,192.168.10.10,192.168.20.10,50658,80,0,SEC,1,,64240,,mss'}
  e=m.normalize(r);self.assertEqual(e['dst_port'],80);self.assertEqual(e['action'],'block');self.assertEqual(e['time_basis'],'source')
 def test_replay_dedup(self):
  self.assertEqual(len(m.analyze(chain()*2,B)['incidents']),len(m.analyze(chain(),B)['incidents']))
 def test_parser_fim_and_bola(self):
  r={'timestamp':'2026-11-13T14:12:49+0000','agent':{'name':'A13_DMZ'},'location':'syscheck','syscheck':{'path':'/opt/a13/lab-data/ssh-lab/RUN.txt','event':'added','sha256_after':'a'}}
  self.assertEqual(m.normalize(r,True)['sha256'],'a')
if __name__=='__main__': unittest.main()
