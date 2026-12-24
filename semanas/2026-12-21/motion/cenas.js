// MOTION: uma bolinha faz o vídeo inteiro (one take). 3 cores, 2 fontes, tudo freia no fim, blur real por subquadros.
(()=>{
const ID='mo1',DK='#17121F',LT='#F3F0F6',AC='#FF3E7F',F1='Bric',F2='Inter';
const ex=u=>u>=1?1:1-Math.pow(2,-10*u),sm=u=>u<.5?8*u**4:1-Math.pow(-2*u+2,4)/2,li=u=>u,inn=u=>u*u*u;
const mola=u=>u>=1?1:1-Math.exp(-6.5*u)*Math.cos(9*u);
const K=(t,v,l)=>{for(const[a,d,n,e]of l){if(t<=a)break;v=lerp(v,n,(e||ex)(p(t,a,d)))}return v};
const N=s=>s.toLowerCase().normalize('NFD').replace(/[^a-z0-9]/g,'');
const wd=(f,pre)=>T[ID].words.find(w=>w[3]==f&&N(w[0]).startsWith(pre))[1];
// legenda: [fala, linhas]; *palavra* = destaque
const LEG=[[0,['Um chat','responde.']],[0,['Um agente','*faz.*']],[1,['E a diferença','cabe em','*três* peças.']],[2,['Primeira:','um *objetivo.*']],[2,['Não uma','pergunta.']],[3,['Segunda:','*ferramentas.*']],[3,['Agenda,','e-mail,','planilha.']],[4,['Terceira:','um *ciclo.*']],[4,['Ele faz,','confere','e corrige.']],[5,['E só para','quando','*termina,*']],[5,['ou quando','precisa','do seu *sim.*']],[6,['Sem o ciclo,']],[6,['é só um chat','bem *vestido.*']],[7,['Então:','o seu','responde,']],[7,['ou *faz?*']]];
let LT0;function legPrep(){let i=0;const ws=T[ID].words;LT0=LEG.map(([f,ls])=>{const o=[];ls.forEach((l,y)=>l.split(' ').forEach(s=>{const n=N(s);let a=ws[i];if(!(a&&(N(a[0]).startsWith(n)||n.startsWith(N(a[0]))||N(a[0]).includes(n))))console.error('desalinhou',s,a);o.push({s:s.replace(/\*/g,''),k:s[0]=='*'||s.endsWith('*'),y,t:a[1]});i++}));return o})}
function legenda(t,claro){if(!LT0)legPrep();const Z=108,LH=114;LT0.forEach((g,j)=>{const nx=LT0[j+1]?LT0[j+1][0].t:T[ID].dur,a0=g[0].t-.12;if(t<a0||t>nx+.05)return;let x=188,y=-1;c.font=`800 ${Z}px ${F1}`;
 g.forEach((w,i)=>{if(w.y!=y){x=188;y=w.y}const W0=c.measureText(w.s+' ').width,e=ex(p(t,w.t-.12,.42)),s=inn(p(t,nx-.24+i*.012,.17)),on=!g[i+1]||t<g[i+1].t-.05;if(t>=w.t-.12){c.globalAlpha=Math.min(1,e*1.4)*(1-s);txt(c,w.s,x,282+y*LH+(1-e)*70-s*60,Z,F1,w.k?AC:claro?DK:LT,{w:800,al:'left'});if(!on&&!w.k){}}x+=W0});c.globalAlpha=1})}
const linha=(P,a,b,w,cor)=>{ // trecho a..b de uma polilinha
 const L=[];let S=0;for(let i=1;i<P.length;i++){const d=Math.hypot(P[i][0]-P[i-1][0],P[i][1]-P[i-1][1]);L.push(d);S+=d}
 const at2=u=>{let d=u*S;for(let i=0;i<L.length;i++){if(d<=L[i]||i==L.length-1)return[lerp(P[i][0],P[i+1][0],d/L[i]),lerp(P[i][1],P[i+1][1],d/L[i]),i];d-=L[i]}};
 const A=at2(a),B=at2(b);if(b>a+1e-3&&w){c.strokeStyle=cor;c.lineWidth=w;c.lineCap=c.lineJoin='round';c.beginPath();c.moveTo(A[0],A[1]);for(let i=A[2]+1;i<=B[2];i++)c.lineTo(...P[i]);c.lineTo(B[0],B[1]);c.stroke()}return B};
const disco=(x,y,r,cor)=>{if(r<=0)return;c.beginPath();c.arc(x,y,r,0,TAU);c.fillStyle=cor;c.fill()};
const balao=(s,dy=0,rot=0)=>at(540,1010+dy,rot,s,g=>{rr(g,-320,-150,640,300,110);g.fillStyle=LT;g.fill();g.beginPath();g.moveTo(-230,90);g.quadraticCurveTo(-235,205,-300,225);g.quadraticCurveTo(-170,220,-110,130);g.fill()});
const gravata=(y,r)=>at(540,y,r,1,g=>{g.fillStyle=AC;for(const s of[-1,1]){g.beginPath();g.moveTo(0,-20);g.quadraticCurveTo(s*70,-85,s*138,-72);g.quadraticCurveTo(s*156,0,s*138,72);g.quadraticCurveTo(s*70,85,0,20);g.fill()}rr(g,-30,-36,60,72,20);g.fillStyle=DK;g.fill();rr(g,-24,-30,48,60,16);g.fillStyle=AC;g.fill()});
const ico=[(g)=>{rr(g,-38,-34,76,72,14);g.lineWidth=10;g.stroke();g.beginPath();g.moveTo(-38,-8);g.lineTo(38,-8);g.moveTo(-18,-46);g.lineTo(-18,-26);g.moveTo(18,-46);g.lineTo(18,-26);g.stroke()},
 g=>{rr(g,-44,-32,88,64,14);g.lineWidth=10;g.stroke();g.beginPath();g.moveTo(-38,-22);g.lineTo(0,10);g.lineTo(38,-22);g.stroke()},
 g=>{rr(g,-42,-36,84,72,14);g.lineWidth=10;g.stroke();g.beginPath();g.moveTo(-42,-10);g.lineTo(42,-10);g.moveTo(-12,-36);g.lineTo(-12,36);g.moveTo(-42,14);g.lineTo(42,14);g.stroke()}];
const est=[g=>{g.beginPath();g.moveTo(-14,-22);g.lineTo(24,0);g.lineTo(-14,22);g.closePath();g.fill();g.stroke()},g=>{g.beginPath();g.moveTo(-24,2);g.lineTo(-6,20);g.lineTo(26,-18);g.stroke()},g=>{g.beginPath();g.arc(0,0,24,-.25,4.6);g.stroke();g.beginPath();g.moveTo(-18,-38);g.lineTo(2,-24);g.lineTo(-14,-6);g.closePath();g.fill()}];
const CK=[[320,1030],[480,1190],[770,850]],CX=540,CY=1010;
function cena(t){const q=T[ID].cues,D=T[ID].dur;
 const tA=wd(0,'agente'),tF=wd(0,'faz'),t3=wd(1,'tres'),tO=wd(2,'objetivo'),tP=wd(2,'pergunta'),tT=wd(3,'ferram'),tc=[wd(3,'agenda'),wd(3,'e'),wd(3,'planilha')],tC=wd(4,'ciclo'),ts=[wd(4,'faz'),wd(4,'confere'),wd(4,'corrige')],tE=wd(5,'termina'),tN=wd(5,'precisa'),tS=wd(5,'sim'),tV=wd(6,'vestido'),tR=wd(7,'responde'),tZ=wd(7,'faz');
 // fundo: cada troca nasce da bolinha (sem corte)
 let bg=DK;c.fillStyle=DK;c.fillRect(0,0,W,H);
 const onda=(a,x,y,cor)=>{const u=sm(p(t,a,.8));if(u>0){disco(x,y,u*1500,cor);if(u>.35)bg=cor}};
 onda(q[2]-.3,CX,CY,LT);onda(q[3]-.3,CX,1030,DK);onda(q[4]-.3,250,CY,LT);onda(q[6]-.3,690,CY,DK);
 const claro=bg==LT;let x=CX,y=CY,r=34,cor=AC;
 const dig=(i,t0)=>{const u=(t-t0)*1.9-i*.16;const f=((u%1.15)+1.15)%1.15;return f<.5?-Math.sin(f/.5*Math.PI)*30:0};
 const s6=t>=q[6]-.3;
 // 0 — chat digitando -> check
 if(t<q[1]+.9){const sai=sm(p(t,tA-.12,.5));if(sai<1){at(-sai*900,0,0,1,()=>{balao(1);disco(430,CY+dig(0,0),34,DK+'');disco(650,CY+dig(2,0),34,DK)})}
  const u=ex(p(t,tA-.08,.55)),k=sm(p(t,tF-.12,.5)),z=sm(p(t,q[1]-.15,.45));
  x=lerp(CX,CK[0][0],u);y=lerp(CY+dig(1,0)*(1-p(t,tA-.1,.1)),CK[0][1],u)-Math.sin(u*Math.PI)*170;
  if(k>0){const B=linha(CK,z,k,64,LT);x=B[0];y=B[1];r=K(t,34,[[tF-.1,.4,54]])}}
 // 1 — vira três peças
 if(t>=q[1]+.05&&t<q[2]+.6){const g=ex(p(t,q[1]+.1,.7));const[bx,by]=CK[2];x=lerp(bx,CX,g);y=lerp(by,CY,g);r=lerp(54,64,g);
  const volta=sm(p(t,q[2]-.42,.4));[0,1,2].forEach(i=>{const a=t3-.12+[.09,0,.18][i],m=mola(p(t,a,.9))*(1-volta),X=CX+(i-1)*245*m;if(i==1)r=lerp(64,104,m)-volta*20;else if(m>.01)disco(X,CY,104*Math.min(1,m),AC);
   });y-=Math.sin(p(t,wd(1,'cabe')-.45,.5)*Math.PI)*120;if(r)disco(x,y,r,AC);[0,1,2].forEach(i=>{const m=ex(p(t,t3+.12+i*.1,.45))*(1-volta);if(m>.01)at(CX+(i-1)*245,CY+(1-m)*50,0,m,g2=>txt(g2,String(i+1),0,8,132,F1,DK,{w:800}))});r=t<t3+.1&&t<q[2]-.4?r:t>q[2]-.03?r:0}
 // 2 — objetivo: alvo
 if(t>=q[2]-.02&&t<q[3]+.6){const fim=sm(p(t,q[3]-.3,.5)),hit=tO+.12;[330,220,110].forEach((R,i)=>{const m=ex(p(t,tO-.28+(2-i)*.07,.6));const o=t>hit+.2?Math.exp(-(t-hit-.2)*6)*Math.sin((t-hit-.2)*26-i)*13:0;const RR=(R*m+o)*(1-fim*.4);if(m>0&&fim<1){c.beginPath();c.arc(CX,1030,Math.max(0,RR-14),0,TAU);c.strokeStyle=DK;c.lineWidth=28;c.stroke()}});
  x=K(t,CX,[[q[2]+.1,.6,232],[hit-.12,.42,CX]]);y=K(t,CY,[[q[2]+.1,.6,760],[hit-.12,.42,1030]]);r=K(t,84,[[q[2]+.05,.5,46],[hit+.05,.4,62]]);
  const a=tP-.12;if(t>a&&t<a+1.3){const e=ex(p(t,a,.32)),g=Math.max(0,t-a-.3);at(lerp(1300,868,e)+g*130,900-g*150+g*g*2300,.12+g*2.2,1,g2=>txt(g2,'?',0,0,420,F1,DK,{w:800}))}}
 // 3 — ferramentas
 if(t>=q[3]-.3&&t<q[4]+.6){const Y=[790,1010,1230];x=K(t,CX,[[q[3]+.08,.65,262]]);y=K(t,1030,[[q[3]+.08,.65,CY]]);r=K(t,62,[[q[3]+.1,.6,74]]);const o=[0,1,2].reduce((s,i)=>s+(t>tc[i]-.05?Math.exp(-(t-tc[i]+.05)*7)*12:0),0);
  [0,1,2].forEach(i=>{const m=ex(p(t,q[3]+.32+i*.1,.6)),v=sm(p(t,q[4]-.42+i*.05,.38)),k=m*(1-v);if(k<=.002)return;const X=lerp(262,652,k),yy=lerp(CY,Y[i],k);c.strokeStyle=t>tc[i]-.05?AC:'#5B5368';c.lineWidth=10;c.beginPath();c.moveTo(262,CY);c.bezierCurveTo(lerp(262,350,k),CY,lerp(262,330,k),yy,lerp(262,420,k),yy);c.stroke();
   const f=ex(p(t,tc[i]-.1,.4)),b=1+Math.sin(Math.min(1,p(t,tc[i]-.1,.4))*Math.PI)*.07;at(X,yy,0,k*b,g=>{rr(g,-238,-88,476,176,46);g.lineWidth=8;g.strokeStyle='#5B5368';g.stroke();if(f>0){g.save();g.clip();disco2(g,-238,0,f*560,LT);g.restore()}
    g.strokeStyle=f>.5?AC:'#8A8198';g.lineCap=g.lineJoin='round';at(-160,0,0,1,ico[i],g);txt(g,['agenda','e-mail','planilha'][i],-84,3,62,F2,f>.4?DK:'#8A8198',{w:700,al:'left'})})});r+=o}
 // 4/5 — ciclo -> botão
 if(t>=q[4]-.05&&t<q[6]+.5){const R=250,m=sm(p(t,tN-.25,.6)),f=sm(p(t,q[6]-.3,.4));
  const ang=-90+K(t,0,[[tC-.05,Math.max(.4,ts[0]-tC),360,sm],[ts[0]+.08,Math.max(.25,ts[1]-ts[0]-.1),120,sm],[ts[1]+.08,1,0,li]].slice(0,1));
  let A=-90;const seg=[[tC-.08,ts[0]-tC+.05,360],[ts[0]+.1,ts[1]-ts[0]-.12,120],[ts[1]+.1,ts[2]-ts[1]-.12,120],[ts[2]+.25,tE-ts[2]-.25,480]];for(const[a,d,g]of seg)A+=g*sm(p(t,a,Math.max(.2,d)));
  const d1=sm(p(t,seg[0][0],seg[0][1]));
  if(m<=0){c.strokeStyle=DK;c.lineWidth=26;c.lineCap='round';if(d1>0){c.beginPath();c.arc(CX,CY,R,-Math.PI/2,-Math.PI/2+TAU*d1);c.stroke()}}
  else{const w=lerp(R*2,540,m),h=lerp(R*2,240,m)*1,on=ex(p(t,tS-.08,.45));rr(c,CX-w/2,CY-h/2,w,h,h/2);c.lineWidth=26;c.strokeStyle=DK;c.stroke();if(on>0){c.save();c.clip();disco(CX-150,CY,on*620,DK);c.restore();c.globalAlpha=on;txt(c,'sim',CX-92,CY+2,130,F1,LT,{w:800});c.globalAlpha=1}}
  [-90,30,150].forEach((g,i)=>{const a=ts[i]-.12,e=mola(p(t,q[4]+.22+i*.12,.7))*(1-sm(p(t,tN-.42+i*.05,.3)));if(e<=.01)return;const rad=g*Math.PI/180,l=ex(p(t,a,.35));at(CX+Math.cos(rad)*R,CY+Math.sin(rad)*R,0,e*(1+.2*Math.sin(p(t,a,.4)*Math.PI)),z=>{disco2(z,0,0,68,DK);z.strokeStyle=z.fillStyle=l>.5?AC:LT;z.lineWidth=11;z.lineCap=z.lineJoin='round';est[i](z)})});
  const go=ex(p(t,q[4]+.05,Math.max(.3,tC-q[4]-.1))),ra=A*Math.PI/180;const ox=CX+Math.cos(ra)*R,oy=CY+Math.sin(ra)*R;x=lerp(262,ox,go);y=lerp(CY,oy,go);r=K(t,74,[[q[4]+.05,.5,40]]);
  if(m>0){const s=ex(p(t,tS-.1,.45));x=lerp(ox,CX-150+300*s,m);y=lerp(oy,CY,m);r=lerp(40,86,m)}
  if(f>0){x=lerp(CX+150,CX,ex(p(t,q[6]-.1,.6)));r=lerp(86,34,ex(p(t,q[6]-.1,.6)))}}
 // 6/7 — volta ao chat
 if(s6){const m=mola(p(t,q[6]-.02,.9)),fim=t>=q[7]-.1;if(t>q[6]-.02)balao(m,0,Math.sin(p(t,tV,.5)*Math.PI*2)*.03*(1-p(t,tV,.5)));
  const amp=fim?1:0,t0=D;[430,650].forEach((X,i)=>{const k=ex(p(t,q[6]+.18+i*.09,.5));if(k>0)disco(X,CY+dig(i*2,t0)*amp*p(t,q[7]-.1,.2),34*k,DK)});
  if(t>=q[6]+.5){x=CX;r=34;y=CY+dig(1,t0)*amp*p(t,q[7]-.1,.2)*(1-p(t,tZ-.1,.1)*(1-p(t,D-.12,.1)));const j=p(t,tZ-.1,.5);y-=Math.sin(ex(j)*Math.PI)*0+Math.sin(j*Math.PI)*330}
  if(t>tV-.2){const g=Math.max(0,t-tR+.1),e=mola(p(t,tV-.2,.7));const yy=lerp(560,1172,Math.min(1.06,e))+(g>0?-g*250+g*g*2600:0);if(yy<2100){c.globalAlpha=p(t,tV-.2,.08);gravata(yy,g*2.4);c.globalAlpha=1}}}
 disco(x,y,r,cor);legenda(t,claro)}
function disco2(g,x,y,r,cor){if(r<=0)return;g.beginPath();g.arc(x,y,r,0,TAU);g.fillStyle=cor;g.fill()}
const AQ=off(W,H,()=>{}),ag=AQ.getContext('2d');
ST[ID]={draw(t){const n=window.SUB||10;for(let i=0;i<n;i++){c.globalAlpha=1;cena(Math.max(0,t+(i/n-.5)*.55/30*1.0));ag.globalAlpha=1/(i+1);ag.drawImage(cv,0,0)}c.globalAlpha=1;c.drawImage(AQ,0,0)}};
})();
