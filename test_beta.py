import server as s, tempfile,threading,urllib.request as http,json,concurrent.futures
from pathlib import Path
with tempfile.TemporaryDirectory() as tmp:
 s.db=Path(tmp)/'test.db'
 h=s.ThreadingHTTPServer(('127.0.0.1',0),s.Handler)
 threading.Thread(target=h.serve_forever,daemon=True).start()
 url='http://127.0.0.1:%s/'%h.server_port
 tokens={}
 def call(u,a,shop=0,fail=False,**kw):
  req=http.Request(url+'api/v1',json.dumps(dict(action=a,shop=shop,**kw)).encode(),{'Content-Type':'application/json','Authorization':tokens.get(u,'')})
  try:r=http.urlopen(req)
  except http.HTTPError as ex:
   if fail and ex.code==400:return False
   raise
  assert not fail
  return json.load(r)
 for u in ['Meera','Arjun','Owner 0','Admin']:tokens[u]=call('', 'login',user=u)['token']
 owner='Owner 0'
 def stock():
  p=call(owner,'state')['store']['products'][0];return p['n'],p['r']
 def buy(u,key,q=4,fail=False):return call(u,'place',cart={'0':q},prices={'0':95},key=key,fail=fail)
 def move(st,u=owner,fail=False):call(u,'status',id=1001,status=st,fail=fail)
 buy('Meera','a');buy('Meera','a');assert stock()==(12,4)
 call(owner,'sale',id=0,qty=9,fail=True)
 call(owner,'edit',shop=1,id=0,name='abc',cat='abc',unit='kg',n=1,limit=0,price=1,fail=True)
 assert not call(owner,'state',shop=1)['store']['orders'] and 'log' not in call(owner,'state',shop=1)['store']
 move('Accepted');move('Cancelled','Meera',True);move('Packing');move('Rejected',fail=True);move('Ready for pickup');assert stock()==(12,4)
 move('Collected');move('Collected',fail=True);assert stock()==(8,0)
 buy('Meera','b');call('Meera','status',id=1002,status='Cancelled');assert stock()==(8,0)
 buy('Arjun','c');call(owner,'status',id=1003,status='Rejected');assert stock()==(8,0)
 call('Admin','toggle');buy('Meera','d',fail=True);call('Admin','toggle')
 call('Meera','place',cart={'0':1,'1':999},prices={'0':95,'1':28},key='x',fail=True);assert stock()==(8,0)
 call(owner,'sale',id=0,qty=7)
 def race(u):
  try:buy(u,'last',1);return True
  except http.HTTPError:return False
 with concurrent.futures.ThreadPoolExecutor(2) as pool:assert sum(pool.map(race,['Meera','Arjun']))==1
 assert stock()==(1,1)
 h.shutdown();h.server_close()
 print('Passed API and concurrency tests')
