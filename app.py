from flask import Flask, render_template, request, jsonify, session
from uuid import uuid4
import random, time, threading
app=Flask(__name__); app.secret_key='hopscotch-local-dev-key'
GAMES={2:{'name':'電流急急棒','kind':'wire','limit':None},3:{'name':'接金幣','kind':'coin','limit':15},5:{'name':'找不同','kind':'emoji','limit':20},7:{'name':'迷宮','kind':'maze','limit':30}}
PAIRS=[('😀','😃'),('😊','🙂'),('😠','😡'),('😢','😭'),('🤔','🧐'),('😴','😪'),('😎','🤓')]
def maze(seed):
 r=random.Random(seed); n=13; g=[[1]*n for _ in range(n)];g[1][1]=0;stack=[(1,1)]
 while stack:
  y,x=stack[-1]; opts=[(y+dy,x+dx,dy,dx) for dy,dx in [(-2,0),(2,0),(0,-2),(0,2)] if 0<y+dy<n-1 and 0<x+dx<n-1 and g[y+dy][x+dx]]
  if not opts: stack.pop();continue
  yy,xx,dy,dx=r.choice(opts);g[y+dy//2][x+dx//2]=0;g[yy][xx]=0;stack.append((yy,xx))
 return g
def state(): return session.get('game')
def public(g):
 if not g:return {'started':False}
 return {'started':True,'players':g['players'],'current':g['current'],'phase':g['phase'],'winner':g['winner'],'message':g['message'],'last_roll':g['last_roll'],'challenge':g['challenge'],'version':g['version'],'rules_version':'Python Tkinter 原始程式優先 v1.0'}
def err(msg,code=400): return jsonify({'ok':False,'error':msg,'state':public(state())}),code
def bump(g,msg): g['version']+=1;g['message']=msg
@app.get('/')
def index(): return render_template('index.html')
@app.get('/api/state')
def get_state(): return jsonify(public(state()))
@app.post('/api/start')
def start():
 d=request.get_json() or {}; n=int(d.get('count',2))
 if not 1<=n<=4:return err('玩家人數需為 1 至 4 人。')
 g={'players':[{'name':(d.get('names') or [])[i] if i<len(d.get('names') or []) and (d.get('names') or [])[i].strip() else f'玩家 {i+1}','pos':0,'done':[]} for i in range(n)],'current':0,'phase':'turn','winner':None,'message':'遊戲開始，請擲骰子。','last_roll':None,'challenge':None,'version':1}
 session['game']=g;return jsonify(public(g))
@app.post('/api/roll')
def roll():
 g=state()
 if not g:return err('請先開始遊戲。')
 if g['phase']!='turn' or g['winner']:return err('目前不能擲骰。')
 p=g['players'][g['current']]; pos=p['pos']; pending=next((s for s in sorted(GAMES) if pos==s and s not in p['done']),None)
 if pending: return launch(g,pending,True)
 die=random.randint(1,6); target=min(pos+die,9); blocked=False
 for s in sorted(GAMES):
  if s not in p['done'] and pos<s<=target: target=s;blocked=True;break
 p['pos']=target;g['last_roll']=die
 msg=f"{p['name']} 擲出 {die} 點，移動到第 {target} 格"+("（被尚未完成的關卡擋住）" if blocked and target!=min(pos+die,9) else '')
 if target in GAMES and target not in p['done']: return launch(g,target,False,msg)
 bump(g,msg);advance_if_end(g);return jsonify(public(g))
def launch(g,pos,retry=False,msg=None):
 p=g['players'][g['current']]; kind=GAMES[pos]['kind']; seed=random.randrange(1,2**31)
 ch={'id':str(uuid4()),'pos':pos,'kind':kind,'started_at':None,'seed':seed,'retry':retry,'status':'ready','maze':maze(seed) if kind=='maze' else None}
 if kind=='emoji':
  r=random.Random(seed);base,odd=r.choice(PAIRS);inds=r.sample(range(30),2);ch.update(base=base,odd=odd,odd_indices=inds)
 g['challenge']=ch;g['phase']='challenge_ready';bump(g,msg or f"{p['name']} 重新挑戰：{GAMES[pos]['name']}" if retry else msg or f"抵達第 {pos} 格：{GAMES[pos]['name']}")
 return jsonify({**public(g),'challenge_data':{k:v for k,v in ch.items() if k not in ('started_at',)}})
@app.post('/api/challenge/start')
def challenge_start():
 g=state();
 if not g or g['phase']!='challenge_ready':return err('目前沒有可開始的挑戰。')
 ch=g['challenge'];ch['started_at']=time.time();ch['status']='running';g['phase']='challenge';bump(g,'挑戰開始！');return jsonify({**public(g),'challenge_data':{k:v for k,v in ch.items() if k!='started_at'}})
@app.post('/api/challenge/action')
def challenge_action():
 g=state();d=request.get_json() or {}
 if not g or g['phase']!='challenge':return err('目前沒有進行中的挑戰。')
 ch=g['challenge'];p=g['players'][g['current']]
 if d.get('id')!=ch['id']:return err('挑戰識別碼錯誤。')
 elapsed=time.time()-ch['started_at'];kind=ch['kind'];event=d.get('event');success=False;detail=''
 if kind=='wire' and event=='wire_finish':
  success=bool(d.get('valid')) and elapsed>=0.05;detail='成功抵達終點。' if success else '路線判定失敗。'
 elif kind=='coin' and event=='coin_score':
  score=int(d.get('score',0));success=score>=5 and elapsed<=15;detail=f'接住 {min(score,99)} 個金幣。'
 elif kind=='emoji' and event=='emoji_found':
  idx=int(d.get('index',-1));
  if elapsed>20: detail='時間到。'
  elif idx in ch['odd_indices'] and idx not in ch.setdefault('found',[]):
   ch['found'].append(idx);success=len(ch['found'])==2;detail=f'已找到 {len(ch["found"])} / 2。'
  else:
   ch['penalty'] = ch.get('penalty',0)+2;detail='選錯了，扣除 2 秒。'
   if elapsed+ch['penalty']>=20: detail='時間到，挑戰失敗。'
 elif kind=='maze' and event=='maze_path':
  path=d.get('path',[]); y=x=1;valid=True
  for step in path:
   dy,dx=step
   if abs(dy)+abs(dx)!=1:valid=False;break
   y+=dy;x+=dx
   if not(0<=y<13 and 0<=x<13) or ch['maze'][y][x]:valid=False;break
  success=valid and (y,x)==(11,11) and elapsed<=30;detail='成功走出迷宮。' if success else '路徑無效或尚未抵達出口。'
 else:return err('不支援的挑戰操作。')
 if kind=='wire' and not success: return finish(g,False,detail)
 if kind=='coin' and elapsed>15:return finish(g,False,'時間到，未接滿 5 個金幣。')
 if kind=='emoji' and (elapsed+ch.get('penalty',0)>=20):return finish(g,False,'時間到，未找出兩個不同的表情符號。')
 if kind=='maze' and elapsed>30:return finish(g,False,'時間到，尚未找到出口。')
 if success:return finish(g,True,detail)
 bump(g,detail);return jsonify(public(g))
def finish(g,ok,detail):
 ch=g['challenge'];p=g['players'][g['current']];pos=ch['pos'];g['phase']='turn';g['challenge']=None
 if ok:p['done'].append(pos)
 bump(g,(f'{p["name"]} 完成「{GAMES[pos]["name"]}」！' if ok else f'{p["name"]}「{GAMES[pos]["name"]}」挑戰失敗，留在原地，下回合重新挑戰。')+' '+detail)
 if p['pos']==9 and len(p['done'])==4:g['winner']=p['name'];g['phase']='ended';g['message']+=f' 🎉 {p["name"]} 完成四個關卡並抵達終點，獲勝！'
 else:g['current']=(g['current']+1)%len(g['players'])
 return jsonify(public(g))
def advance_if_end(g):
 p=g['players'][g['current']]
 if p['pos']==9 and len(p['done'])==4:g['winner']=p['name'];g['phase']='ended';g['message']+=f' 🎉 {p["name"]} 獲勝！'
 else:g['current']=(g['current']+1)%len(g['players'])
@app.post('/api/restart')
def restart():return start()
@app.post('/api/reset')
def reset():
 session.pop('game',None)
 return jsonify({'started':False})
if __name__=='__main__':app.run(host='127.0.0.1',port=5000,debug=False)
