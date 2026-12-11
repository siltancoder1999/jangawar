import {makeBattle,send,advance} from '../../public/engine.mjs';
const MAPS={"AW":1,"AF":5,"AO":3,"AI":1,"AX":1,"AL":3,"AD":1,"AE":7,"AR":11,"AM":1,"AS":1,"AQ":0,"TF":1,"AG":1,"AU":11,"AT":28,"AZ":1,"BI":1,"BE":12,"BJ":4,"BQ":1,"BF":2,"BD":2,"BG":6,"BH":1,"BS":2,"BA":1,"BL":1,"BY":1,"BZ":5,"BM":1,"BO":6,"BR":13,"BB":1,"BN":1,"BT":2,"BV":0,"BW":2,"CF":1,"CA":17,"CC":1,"CH":15,"CL":12,"CN":13,"CI":4,"CM":3,"CD":6,"CG":2,"CK":1,"CO":10,"KM":1,"CV":1,"CR":3,"CU":6,"CW":1,"CX":1,"KY":1,"CY":2,"CZ":6,"DE":79,"DJ":2,"DM":2,"DK":11,"DO":5,"DZ":8,"EC":8,"EG":10,"ER":1,"EH":1,"ES":11,"EE":1,"ET":2,"FI":9,"FJ":1,"FK":1,"FR":14,"FO":1,"FM":1,"GA":2,"GB":12,"GE":1,"GG":1,"GH":3,"GI":1,"GN":5,"GP":1,"GM":1,"GW":1,"GQ":2,"GR":9,"GD":2,"GL":1,"GT":4,"GF":2,"GU":1,"GY":2,"HK":1,"HM":0,"HN":4,"HR":3,"HT":2,"HU":6,"ID":10,"IM":1,"IN":11,"IO":1,"IE":5,"IR":8,"IQ":18,"IS":2,"IL":6,"IT":12,"JM":2,"JE":1,"JO":3,"JP":12,"KZ":1,"KE":4,"KG":1,"KH":1,"KI":2,"KN":1,"KR":6,"KW":1,"LA":4,"LB":2,"LR":1,"LY":2,"LC":1,"LI":1,"LK":5,"LS":1,"LT":1,"LU":6,"LV":1,"MO":1,"MF":1,"MA":14,"MC":1,"MD":1,"MG":7,"MV":2,"MX":16,"MH":1,"MK":1,"ML":7,"MT":1,"MM":6,"ME":1,"MN":4,"MP":1,"MZ":4,"MR":2,"MS":1,"MQ":1,"MU":1,"MW":4,"MY":6,"YT":1,"NA":3,"NC":1,"NE":5,"NF":1,"NG":5,"NI":2,"NU":1,"NL":12,"NO":6,"NP":4,"NR":1,"NZ":5,"OM":2,"PK":8,"PA":5,"PN":1,"PE":9,"PH":9,"PW":1,"PG":3,"PL":12,"PR":1,"KP":2,"PT":8,"PY":6,"PS":1,"PF":1,"QA":1,"RE":1,"RO":9,"RU":13,"RW":2,"SA":11,"SD":5,"SN":5,"SG":4,"GS":1,"SH":1,"SJ":1,"SB":1,"SL":2,"SV":3,"SM":1,"SO":4,"PM":1,"RS":1,"SS":1,"ST":1,"SR":1,"SK":2,"SI":1,"SE":11,"SZ":2,"SX":1,"SC":1,"SY":8,"TC":1,"TD":2,"TG":2,"TH":6,"TJ":1,"TK":1,"TM":1,"TL":1,"TO":1,"TT":1,"TN":5,"TR":9,"TV":1,"TW":10,"TZ":6,"UG":4,"UA":3,"UM":0,"UY":5,"US":259,"UZ":1,"VA":1,"VC":1,"VE":8,"VG":1,"VI":1,"VN":7,"VU":1,"WF":1,"WS":1,"YE":5,"ZA":7,"ZM":4,"ZW":4,"XK":1,"KURD":50};
import { randomBytes, createHash, scryptSync, timingSafeEqual } from 'node:crypto';
const fail=(message,status=400)=>{throw Object.assign(new Error(message),{status});};
const text=(v,min,max)=>{if(typeof v!=='string'||v.trim().length<min||v.trim().length>max)fail('Invalid text length');return v.trim();};
const userId=v=>{const x=text(v,3,24).toLowerCase();if(!/^[a-z0-9_]+$/.test(x)||['constructor','prototype','__proto__'].includes(x))fail('Use 3–24 Latin letters, numbers or underscore');return x;};
const hash=v=>createHash('sha256').update(v).digest('hex');
const secret=()=>randomBytes(32).toString('hex');
const get=(o,k)=>Object.hasOwn(o,k)?o[k]:undefined;
const tokenFor=(u,now)=>{const t=secret();u.sessions=u.sessions.filter(s=>s.expires>now).slice(-4);u.sessions.push({hash:hash(t),expires:now+30*86400000});return t;};
const publicUser=(id,u)=>({id,name:u.name,country:u.country,clan:u.clan||null,rank:u.rank||0});
export const initial=()=>({users:{},clans:{},rooms:{},messages:[],live:{},queue:{}});
export function action(db,b,token,now=Date.now()){
 if(!b||typeof b.action!=='string')fail('Invalid action');const op=b.action;
 if(op==='register'||op==='login'){
 const id=userId(b.id),pw=text(b.password,8,128);let u=get(db.users,id);
 if(op==='register'){
 if(u)fail('Username already taken',409);if(Object.keys(db.users).length>=100)fail('Test server capacity reached',503);const salt=secret();u={name:text(b.name,2,32),country:text(b.country||'KURD',2,5),salt,password:scryptSync(pw,salt,32).toString('hex'),sessions:[],friends:[],requests:[],clan:null,lastMessage:0};db.users[id]=u;
 }else{if(!u)fail('Invalid credentials',401);const p=scryptSync(pw,u.salt,32);if(!timingSafeEqual(p,Buffer.from(u.password,'hex')))fail('Invalid credentials',401);}
 return {token:tokenFor(u,now),me:publicUser(id,u)};
 }
 if(typeof token!=='string'||!/^[a-f0-9]{64}$/.test(token))fail('Sign in first',401);const h=hash(token),entry=Object.entries(db.users).find(([,u])=>u.sessions.some(s=>s.hash===h&&s.expires>now));if(!entry)fail('Session expired',401);const [id,u]=entry;
 const target=v=>{const other=userId(v),x=get(db.users,other);if(!x||other===id)fail('Player not found');return [other,x];};

 db.live??={};db.queue??={};
 const active=()=>Object.entries(db.live).find(([,r])=>r.players.includes(id)&&!r.winner);
 const settle=r=>{if(r.winner&&!r.settled){r.settled=true;if(r.winner!=='draw'&&get(db.users,r.winner))db.users[r.winner].rank=(db.users[r.winner].rank||0)+1;}};
 if(op==='liveJoin'){
 const map=String(b.map),level=b.level;if(!Object.hasOwn(MAPS,map)||!Number.isInteger(level)||level<1||level>MAPS[map])fail('Invalid map');
 const old=active();if(old){advance(old[1],now);settle(old[1]);if(!old[1].winner)return {code:old[0],battle:old[1]};}
 for(const [k,q] of Object.entries(db.queue))if(now-q.at>20000)delete db.queue[k];
 const other=Object.entries(db.queue).find(([k,q])=>k!==id&&q.map===map&&q.level===level&&Math.abs((u.rank||0)-(db.users[k]?.rank||0))<=5&&!Object.values(db.live).some(r=>r.players.includes(k)&&!r.winner));
 if(other){const [p]=other;delete db.queue[p];delete db.queue[id];for(const [k,r] of Object.entries(db.live))if(r.winner&&now-r.started>600000)delete db.live[k];if(Object.keys(db.live).length>=50)fail('Test rooms full',503);const code=secret().slice(0,12);const battle=makeBattle(map,level,[p,id],now);battle.flags={[p]:db.users[p].country,[id]:u.country};db.live[code]=battle;return {code,battle};}
 db.queue[id]={map,level,at:now};return {waiting:true};}
 if(op==='liveCancel'){delete db.queue[id];return {ok:true};}
 if(['liveState','liveMove','liveLeave'].includes(op)){const r=get(db.live,String(b.code));if(!r||!r.players.includes(id))fail('Room unavailable',404);advance(r,now);if(op==='liveMove'&&!send(r,id,b.from,b.to,now))fail('Invalid move');if(op==='liveLeave'&&!r.winner)r.winner=r.players.find(p=>p!==id);settle(r);return {code:b.code,battle:r};}
 if(op==='liveResume'){const entry=Object.entries(db.live).reverse().find(([,r])=>r.players.includes(id)&&now-r.started<300000);if(!entry)return {};advance(entry[1],now);settle(entry[1]);return {code:entry[0],battle:entry[1]};}
 if(op==='setHome'){if(!Object.hasOwn(MAPS,b.country)||!MAPS[b.country])fail('Invalid country');u.country=b.country;return {me:publicUser(id,u)};}
 if(op==='logout'){u.sessions=u.sessions.filter(s=>s.hash!==h);return {ok:true};}
 if(op==='friendRequest'){const [other,x]=target(b.target);if(u.friends.includes(other))fail('Already friends');if(!x.requests.includes(id)){if(x.requests.length>=30)fail('Request list full');x.requests.push(id);}return {ok:true};}
 if(op==='friendAccept'){const [other,x]=target(b.target);if(!u.requests.includes(other))fail('No request');if(u.friends.length>=40||x.friends.length>=40)fail('Friend list full');u.requests=u.requests.filter(v=>v!==other);x.requests=x.requests.filter(v=>v!==id);if(!u.friends.includes(other))u.friends.push(other);if(!x.friends.includes(id))x.friends.push(id);return {ok:true};}
 if(op==='clanCreate'){if(u.clan)fail('Leave current clan first');const name=text(b.name,3,32),code=randomBytes(4).toString('hex');db.clans[code]={name,owner:id,members:[id]};u.clan=code;return {code};}
 if(op==='clanJoin'){if(u.clan)fail('Leave current clan first');const code=text(b.code,8,8).toLowerCase(),c=get(db.clans,code);if(!c||c.members.length>=20)fail('Clan unavailable');c.members.push(id);u.clan=code;return {ok:true};}
 if(op==='clanLeave'){const c=get(db.clans,u.clan);if(c){c.members=c.members.filter(x=>x!==id);if(!c.members.length)delete db.clans[u.clan];else if(c.owner===id)c.owner=c.members[0];}u.clan=null;return {ok:true};}
 if(op==='message'){const msg=text(b.message,1,300);if(now-u.lastMessage<1000)fail('Slow down',429);let to,kind=b.kind;if(kind==='clan'){if(!u.clan)fail('Join a clan');to=u.clan;}else{kind='friend';[to]=target(b.target);if(!u.friends.includes(to))fail('Friends only');}u.lastMessage=now;db.messages.push({from:id,to,kind,msg,at:now});db.messages=db.messages.slice(-600);return {ok:true};}
 if(op==='roomCreate'){const [other]=target(b.target);if(!u.friends.includes(other))fail('Friends only');if(Object.keys(db.rooms).length>=100){const old=Object.keys(db.rooms).find(k=>db.rooms[k].winner||now-db.rooms[k].created>86400000);if(old)delete db.rooms[old];else fail('Rooms full');}const code=randomBytes(4).toString('hex');db.rooms[code]={players:[id,other],turn:id,accepted:false,created:now,winner:null,steps:0,bases:Array.from({length:20},(_,i)=>({owner:i<2?id:i>17?other:null,n:i<2||i>17?25:7+i%6}))};return {code};}
 if(op==='roomAccept'||op==='roomMove'||op==='roomLeave'){
 const code=text(b.code,8,8),r=get(db.rooms,code);if(!r||!r.players.includes(id))fail('Room unavailable');if(op==='roomLeave'){r.winner=r.players.find(x=>x!==id);return {ok:true};}if(op==='roomAccept'){if(r.players[1]!==id||r.winner)fail('Cannot accept');r.accepted=true;return {ok:true};}if(!r.accepted||r.winner||r.turn!==id)fail('Wait for your turn');const a=b.from,z=b.to;if(!Number.isInteger(a)||!Number.isInteger(z)||a<0||z<0||a>=20||z>=20||Math.abs(a%5-z%5)+Math.abs(Math.floor(a/5)-Math.floor(z/5))!==1)fail('Choose adjacent bases');const f=r.bases[a],t=r.bases[z];if(f.owner!==id||f.n<2)fail('Choose your base with troops');const n=Math.floor(f.n*.65);f.n-=n;if(t.owner===id)t.n=Math.min(80,t.n+n);else if(n>t.n){t.owner=id;t.n=n-t.n;}else t.n-=n;r.steps++;const other=r.players.find(x=>x!==id);if(!r.bases.some(x=>x.owner===other))r.winner=id;else if(r.steps>=250){const count=p=>r.bases.filter(x=>x.owner===p).length;r.winner=count(id)===count(other)?'draw':count(id)>count(other)?id:other;}else{r.turn=other;for(const base of r.bases)if(base.owner===other)base.n=Math.min(80,base.n+2);}return {ok:true};}
 if(op==='state'){
 const clan=u.clan?get(db.clans,u.clan):null;const messages=db.messages.filter(m=>m.kind==='clan'?u.clan&&m.to===u.clan:(m.from===id||m.to===id)&&u.friends.includes(m.from===id?m.to:m.from)).slice(-120);return {me:publicUser(id,u),friends:u.friends.map(x=>publicUser(x,db.users[x])),requests:u.requests.map(x=>publicUser(x,db.users[x])),clan:clan?{code:u.clan,name:clan.name,members:clan.members.map(x=>publicUser(x,db.users[x]))}:null,messages,rooms:Object.entries(db.rooms).filter(([,r])=>r.players.includes(id)).slice(-20).map(([code,r])=>({code,...r}))};
 }
 fail('Unknown action');
}
