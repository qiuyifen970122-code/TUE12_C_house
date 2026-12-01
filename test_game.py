import sys, os, unittest, unittest.mock
sys.path.insert(0,os.path.dirname(os.path.dirname(__file__)))
import app as game
class GameTests(unittest.TestCase):
 def setUp(self):
  game.app.config.update(TESTING=True,SECRET_KEY='test');self.c=game.app.test_client()
 def start(self,n=2): return self.c.post('/api/start',json={'count':n,'names':[]})
 def test_player_count_validation(self): self.assertEqual(self.c.post('/api/start',json={'count':5}).status_code,400)
 def test_start_players(self):
  r=self.start(3);d=r.get_json();self.assertEqual(len(d['players']),3);self.assertEqual([p['pos'] for p in d['players']],[0,0,0])
 def test_roll_opens_first_stage_when_crossed(self):
  self.start(1)
  with self.c.session_transaction() as s:s['game']['players'][0]['pos']=1
  with unittest.mock.patch.object(game.random,'randint',return_value=6):
   d=self.c.post('/api/roll').get_json()
  self.assertEqual(d['phase'],'challenge_ready');self.assertEqual(d['challenge']['pos'],2)
 def test_challenge_id_required(self):
  self.start(1)
  with self.c.session_transaction() as s:
   g=s['game'];g['players'][0]['pos']=1
  with unittest.mock.patch.object(game.random,'randint',return_value=1):d=self.c.post('/api/roll').get_json()
  r=self.c.post('/api/challenge/start',json={'id':'wrong'});self.assertEqual(r.status_code,200)
  bad=self.c.post('/api/challenge/action',json={'id':'wrong','event':'wire_finish','valid':True});self.assertEqual(bad.status_code,400)
 def test_emoji_answer_server_validation(self):
  self.start(1)
  with self.c.session_transaction() as s:
   g=s['game'];g['players'][0]['pos']=4
  with unittest.mock.patch.object(game.random,'randint',return_value=1):d=self.c.post('/api/roll').get_json()
  self.c.post('/api/challenge/start',json={})
  ch=d['challenge_data'];
  for idx in ch['odd_indices']:
   r=self.c.post('/api/challenge/action',json={'id':ch['id'],'event':'emoji_found','index':idx})
  self.assertEqual(r.get_json()['phase'],'turn');self.assertEqual(r.get_json()['players'][0]['done'],[5])
if __name__=='__main__':unittest.main()
