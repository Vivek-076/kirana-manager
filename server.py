from contextlib import closing
import sqlite3,json,secrets,time,webbrowser,sys
from pathlib import Path
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
root=Path(__file__).resolve().parent
db=root/'beta.sqlite'
sessions={}
def store(name,address):
 return dict(name=name,address=address,hours='8 am – 9 pm',active=True,products=[],orders=[],log=[])
def seed():
 shops=[store('Lakshmi General Store','12 Market Road, Bengaluru'),store('Green Basket','8 Lake Road, Bengaluru')]
 for i,s in enumerate(shops):
  for name,unit,price,n,cat,icon in [('Basmati rice','kg',95,12,'Grains','🍚'),('Fresh milk','500 ml',28,22,'Dairy','🥛'),('Bananas','dozen',65,8,'Produce','🍌'),('Whole wheat atta','5 kg',245,18,'Grains','🌾'),('Tomatoes','kg',38,16,'Produce','🍅'),('Farm eggs','6 pack',52,9,'Dairy','🥚'),('Sunflower oil','litre',145,24,'Pantry','🌻'),('Potatoes','kg',34,20,'Produce','🥔'),('Toor dal','kg',155,15,'Grains','🫘')]:
   s['products'].append(dict(name=name,unit=unit,price=price+5*i,n=n,r=0,limit=10,cat=cat,icon=icon))
 return dict(shops=shops,saved={'Meera':[],'Arjun':[]},seq=1000)
def check(ok,msg='Access denied'):
 if not ok:raise ValueError(msg)
def num(v):
 check(type(v)==int and 0<=v<=1000000,'Enter a valid whole number')
 return v
def label(v):
 check(isinstance(v,str) and 0<len(v.strip())<=80,'Check text fields')
 return v.strip()
def run(d,user,b):
 shops=d['shops'];a=b['action'];i=num(b['shop'])
 admin=user=='Admin';owner=user=='Owner '+str(i);buyer=user in d['saved']
 if a=='register':
  check(admin);shops.append(store(label(b['name']),label(b['address'])));return {}
 check(i<len(shops),'Store unavailable')
 s=shops[i];ps=s['products'];orders=s['orders']
 if a=='state':
  out=dict(user=user,shops=[dict(name=t['name'],active=t['active']) for t in shops],saved=d['saved'].get(user,[]))
  if admin:out['stats']=[dict(products=len(t['products']),orders=len(t['orders']),sales=sum(o['total'] for o in t['orders'] if o['status']=='Collected')) for t in shops]
  if owner:out['store']=s
  elif s['active'] or buyer:
   out['store']=dict(name=s['name'],address=s['address'],hours=s['hours'],products=[dict(name=p['name'],unit=p['unit'],price=p['price'],cat=p['cat'],icon=p['icon'],available=p['n']-p['r']) for p in ps] if s['active'] else [],orders=[o for o in orders if o['buyer']==user])
  return out
 if a=='toggle':check(admin);s['active']=not s['active'];return {}
 def log(m):s['log'].insert(0,time.strftime('%d %b %H:%M')+' · '+user+' · '+m)
 if a=='save':
  check(buyer);v=d['saved'][user];v.remove(i) if i in v else v.append(i)
 elif a=='details':
  check(owner)
  for k in ['name','address','hours']:s[k]=label(b[k])
 elif a=='edit':
  check(owner);j=num(b['id']);check(j<=len(ps))
  if j==len(ps):ps.append(dict(icon='🛒',r=0,n=0))
  p=ps[j];old=p['n']
  for k in ['name','cat','unit']:p[k]=label(b[k])
  for k in ['price','n','limit']:p[k]=num(b[k])
  check(p['n']>=p['r'] and p['price']>0,'Check price and reserved quantity')
  log(f"{p['name']} · stock {old} → {p['n']}")
 elif a=='sale':
  check(owner);p=ps[num(b['id'])];q=num(b['qty']);check(0<q<=p['n']-p['r'],'Insufficient available stock');p['n']-=q;log(f"Walk-in · {p['name']} −{q}")
 elif a=='place':
  check(buyer and s['active'],'Sign in or check store status')
  key=label(b['key'])
  if any(o['key']==key and o['buyer']==user for o in orders):return {}
  lines=[]
  for j,q in b['cart'].items():
   p=ps[num(int(j))];check(0<num(q)<=p['n']-p['r'],p['name']+' stock changed. Adjust your cart.')
   check(b['prices'][j]==p['price'],'Price changed. Review cart.')
   p['r']+=q;lines.append(dict(id=int(j),name=p['name'],unit=p['unit'],price=p['price'],qty=q))
  check(lines,'Empty cart');d['seq']+=1
  orders.insert(0,dict(id=d['seq'],key=key,buyer=user,items=lines,status='Placed',total=sum(l['price']*l['qty'] for l in lines),date=time.strftime('%d %b %H:%M')))
  log('Reserved #'+str(d['seq']))
 elif a=='status':
  o=next(x for x in orders if x['id']==b['id']);st=o['status'];new=b['status']
  if owner:check(new in {'Placed':['Accepted','Rejected'],'Accepted':['Packing','Rejected'],'Packing':['Ready for pickup'],'Ready for pickup':['Collected']}.get(st,[]),'Invalid order transition')
  else:check(o['buyer']==user and st=='Placed' and new=='Cancelled')
  if new in ('Collected','Cancelled','Rejected'):
   for l in o['items']:
    p=ps[l['id']];p['r']-=l['qty']
    if new=='Collected':p['n']-=l['qty']
  o['status']=new;log(new+' #'+str(o['id']))
 else:check(False)
 return {}
class Handler(BaseHTTPRequestHandler):
 def send(self,data,kind='application/json',status=200):
  self.send_response(status);self.send_header('Content-Type',kind+'; charset=utf-8');self.send_header('Cache-Control','no-store');self.end_headers();self.wfile.write(data)
 def do_GET(self):self.send((root/'index.html').read_bytes(),'text/html')
 def do_POST(self):
  try:
   check(self.headers.get('Content-Type')=='application/json' and self.headers.get('Host')==f'127.0.0.1:{self.server.server_port}')
   size=int(self.headers['Content-Length']);check(0<size<65536)
   b=json.loads(self.rfile.read(size));user=sessions.get(self.headers.get('Authorization'),'Guest')
   with closing(sqlite3.connect(db,timeout=10)) as c, c:
    c.execute('BEGIN IMMEDIATE');c.execute('CREATE TABLE IF NOT EXISTS state(id INTEGER PRIMARY KEY,data TEXT)')
    row=c.execute('SELECT data FROM state').fetchone();d=json.loads(row[0]) if row else seed()
    if b['action']=='login':
     u=b['user'];check(u in ['Guest','Admin','Meera','Arjun']+['Owner '+str(i) for i in range(len(d['shops']))]);token=secrets.token_hex(20);sessions[token]=u;res=dict(token=token)
    else:res=run(d,user,b)
    if b['action'] not in ('state','login'):c.execute('REPLACE INTO state VALUES(1,?)',(json.dumps(d),))
   self.send(json.dumps(res).encode())
  except Exception as e:self.send(json.dumps(dict(error=str(e) if isinstance(e,ValueError) else 'Invalid request')).encode(),status=400)
if __name__=='__main__':
 server=ThreadingHTTPServer(('127.0.0.1',int(sys.argv[1]) if len(sys.argv)>1 else 8765),Handler)
 url='http://127.0.0.1:%d/'%server.server_port
 print(url,flush=True)
 if len(sys.argv)==1:webbrowser.open(url)
 server.serve_forever()

