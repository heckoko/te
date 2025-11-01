// Frontend app.js - communicates with backend for engine moves and explanations
const boardDiv = document.getElementById('board');
const fenEl = document.getElementById('fen');
const pgnEl = document.getElementById('pgn');
const robinEl = document.getElementById('robin');
const levelSel = document.getElementById('level');
const explainBtn = document.getElementById('explainBtn');
const saveBtn = document.getElementById('saveBtn');
const newBtn = document.getElementById('newBtn');
const lang = document.getElementById('lang');
const theme = document.getElementById('theme');

const game = new Chess();
const cg = Chessground(boardDiv, {orientation:'white', draggable:true, movable:{color:'white', free:false}, events:{move:onMove}});

function updateUI(){
  fenEl.textContent = game.fen();
  pgnEl.textContent = game.pgn();
}

async function onMove(orig, dest){
  const mv = game.move({from:orig, to:dest, promotion:'q'});
  if(!mv){ cg.set({fen: game.fen()}); return; }
  cg.set({fen: game.fen()});
  updateUI();
  // ask backend for engine reply
  const res = await fetch('/api/move', {method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({fen: game.fen(), level: parseInt(levelSel.value)})});
  const js = await res.json();
  if(js.bestmove){
    game.move({from: js.bestmove.slice(0,2), to: js.bestmove.slice(2,4), promotion: js.bestmove[4] || 'q'});
    cg.set({fen: game.fen()});
    updateUI();
  }
}

newBtn.onclick = ()=>{ game.reset(); cg.set({fen: game.fen()}); updateUI(); }

explainBtn.onclick = async ()=>{
  const res = await fetch('/api/explain', {method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({fen: game.fen()})});
  const js = await res.json();
  robinEl.textContent = js.explanation + " " + (js.analysis || "");
}

saveBtn.onclick = async ()=>{
  const pgn = game.pgn();
  await fetch('/api/save_match', {method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({pgn: pgn, white_id: 'local_user', black_id: 'robin', result: 'unknown'})});
  alert('Saved (demo)');
}

updateUI();
