// Learn path levels 2-5. Level 1 is BASICS (basics.js).
// Each lesson draws rated, themed puzzles (Lichess puzzle database, CC0) from puzzles-learn.json.
var LEARN=[
 {lv:2,name:"Level 2 · Winning material",sub:"You know the rules and have played some games (about 700–1100).",ch:[
  {name:"Look before you move",lessons:[
   {id:"l2_hang",title:"Free pieces",theme:"hangingPiece",min:400,max:1100,need:6,text:"Most games between new players are decided by pieces left undefended. Every move, ask: what did my opponent just leave unprotected?"},
   {id:"l2_m1",title:"Checkmate in one",theme:"mateIn1",min:400,max:1100,need:6,text:"Before anything else, look for checks. Sometimes one of them ends the game."},
   {id:"l2_back",title:"Back-rank checkmates",theme:"backRankMate",min:400,max:1300,need:6,text:"A king behind its own pawns has no escape square. A rook or queen landing on the back row can finish it."}
  ]},
  {name:"The big three tactics",lessons:[
   {id:"l2_fork",title:"Forks",theme:"fork",min:400,max:1200,need:6,text:"One piece attacks two targets. Your opponent can only save one."},
   {id:"l2_pin",title:"Pins",theme:"pin",min:400,max:1200,need:6,text:"A piece cannot move because something more valuable stands behind it. Attack the pinned piece again."},
   {id:"l2_skewer",title:"Skewers",theme:"skewer",min:400,max:1300,need:6,text:"Attack a valuable piece; when it moves, take what was behind it."}
  ]},
  {name:"More ways to win material",lessons:[
   {id:"l2_disc",title:"Discovered attacks",theme:"discoveredAttack",min:500,max:1300,need:6,text:"Move one piece out of the way and a piece behind it attacks. Two threats from one move."},
   {id:"l2_trap",title:"Trapped pieces",theme:"trappedPiece",min:500,max:1400,need:5,text:"A piece with no safe squares can be won by simply attacking it."},
   {id:"l2_promo",title:"Promote a pawn",theme:"promotion",min:400,max:1300,need:5,text:"A pawn one step from the end can be as strong as an extra piece. Push it, and clear the way."}
  ]}
 ]},
 {lv:3,name:"Level 3 · Thinking ahead",sub:"You know basic tactics and want to calculate deeper (about 1100–1600).",ch:[
  {name:"Two-move combinations",lessons:[
   {id:"l3_m2",title:"Checkmate in two",theme:"mateIn2",min:900,max:1700,need:6,text:"Find a forcing first move (usually a check or a sacrifice) that leaves only one reply, then mate."},
   {id:"l3_dc",title:"Double check",theme:"doubleCheck",min:900,max:1700,need:5,text:"Two pieces give check at once. The king must move, since nothing can block or capture both."},
   {id:"l3_remove",title:"Remove the defender",theme:"capturingDefender",min:900,max:1700,need:6,text:"If one piece holds everything together, take it and the position collapses."}
  ]},
  {name:"Forcing ideas",lessons:[
   {id:"l3_defl",title:"Deflection",theme:"deflection",min:1000,max:1800,need:6,text:"Force a defender to leave the square or line it guards."},
   {id:"l3_attr",title:"Attraction",theme:"attraction",min:1000,max:1800,need:6,text:"Sacrifice to drag a piece (often the king) onto a bad square."},
   {id:"l3_inter",title:"In-between moves",theme:"intermezzo",min:1000,max:1800,need:5,text:"Before recapturing, look for a stronger move first. A check or threat in between can change everything."}
  ]},
  {name:"First endgames",lessons:[
   {id:"l3_pawnend",title:"Pawn endgames",theme:"pawnEndgame",min:900,max:1700,need:6,text:"With few pieces left, the king is a fighter. Use it, and count pawn races carefully."},
   {id:"l3_rookend",title:"Rook endgames",theme:"rookEndgame",min:1000,max:1800,need:6,text:"The most common endgame. Active rooks win; passive rooks lose."},
   {id:"l3_sac",title:"Sacrifices",theme:"sacrifice",min:1000,max:1800,need:6,text:"Give material to get something bigger: mate, a stronger attack, or more material back."}
  ]}
 ]},
 {lv:4,name:"Level 4 · Strong club player",sub:"You calculate well and want harder ideas (about 1600–2100).",ch:[
  {name:"Deep calculation",lessons:[
   {id:"l4_m3",title:"Checkmate in three",theme:"mateIn3",min:1500,max:2300,need:5,text:"Keep every move forcing so your opponent never gets a free move."},
   {id:"l4_clear",title:"Clearance",theme:"clearance",min:1500,max:2200,need:5,text:"Move your own piece out of the way, often with tempo, to open a line or square for another."},
   {id:"l4_interf",title:"Interference",theme:"interference",min:1500,max:2200,need:5,text:"Put a piece between two enemy pieces so they stop defending each other."}
  ]},
  {name:"Quiet moves and defense",lessons:[
   {id:"l4_quiet",title:"Quiet moves",theme:"quietMove",min:1500,max:2200,need:5,text:"The strongest move is not always a check or capture. Sometimes a calm move creates an unstoppable threat."},
   {id:"l4_def",title:"Defensive moves",theme:"defensiveMove",min:1500,max:2200,need:5,text:"Find the only move that holds. Good players save lost-looking positions."},
   {id:"l4_xray",title:"X-ray attacks",theme:"xRayAttack",min:1500,max:2200,need:5,text:"A piece attacks or defends a square through another piece."}
  ]},
  {name:"Endgame technique",lessons:[
   {id:"l4_zug",title:"Zugzwang",theme:"zugzwang",min:1500,max:2300,need:5,text:"Any move your opponent makes worsens their position. Sometimes the winning idea is a waiting move, so your opponent has to move."},
   {id:"l4_queenend",title:"Queen endgames",theme:"queenEndgame",min:1500,max:2300,need:5,text:"Checks everywhere. Calculate perpetual check and king safety precisely."},
   {id:"l4_minor",title:"Knight endgames",theme:"knightEndgame",min:1500,max:2300,need:5,text:"Knights are short-range and slow to switch sides. Count every move, and bring your king in to help."}
  ]}
 ]},
 {lv:5,name:"Level 5 · Expert to master",sub:"You are rated about 2100+ and want the hardest positions.",ch:[
  {name:"Master-level tactics",lessons:[
   {id:"l5_long",title:"Very long combinations",theme:"veryLong",min:2000,max:3200,need:5,text:"Four or more accurate moves in a row. Visualize every position before you touch a piece."},
   {id:"l5_master",title:"From master games",theme:"master",min:2000,max:3200,need:5,text:"Positions from games played by titled players."},
   {id:"l5_super",title:"Super-GM positions",theme:"superGM",min:1800,max:3200,need:5,text:"Moments from games between the world's very best players."}
  ]},
  {name:"Hardest themes",lessons:[
   {id:"l5_under",title:"Underpromotion",theme:"underPromotion",min:1700,max:3200,need:4,text:"A queen is not always best. A knight with check, or a rook to avoid stalemate, can be the only win."},
   {id:"l5_mate4",title:"Checkmate in four or more",theme:"mateIn4",min:1900,max:3200,need:4,text:"Long forcing mates. Every reply must be checked."},
   {id:"l5_crush",title:"Crushing advantages",theme:"crushing",min:2100,max:3200,need:5,text:"Find the most decisive continuation in sharp positions."}
  ]}
 ]}
];
if(typeof module!=="undefined")module.exports={LEARN:LEARN};
