import {AbsoluteFill, Audio, Img, interpolate, Sequence, staticFile, useCurrentFrame, useVideoConfig, Easing} from 'remotion';
import {A,C,GOLD,CREAM,NAVY,FPS,cl,Person,Label,Bubble,Stage,makeCaps,Captions,Hook,Chrome,Scenes,sp} from './kit';

// Ses: public/th1/voice.mp3 (vidIQ Doga). Ses metninde okunuş: Teseus, Minotoros, Plutarkos, Tomas Hobs.
const L=[[0,2.586],[2.586,3.788],[6.374,5.068],[11.442,8.281],[19.722,5.068],[24.79,4.676],[29.466,7.158],[36.624,3.788],[40.411,6.348],[46.759,2.847]];
const T=["Bu gemide tek bir orijinal tahta yok.",
"Ama Atinalılara göre bu, hâlâ Theseus'un gemisiydi.",
"Efsaneye göre Theseus, Minotauros'u öldürüp Girit'ten bu gemiyle döndü.",
"Plutarkhos'un anlattığına göre Atinalılar gemiyi uzun yıllar sakladı. Çürüyen her tahtayı söküp yerine yenisini koydular.",
"Tahta tahta... ta ki eskiden tek bir parça kalmayana kadar.",
"Filozoflar o günden beri tartışıyor: Bu hâlâ aynı gemi mi?",
"Filozof Thomas Hobbes işi daha da zorlaştırdı: Biri o eski tahtaları toplayıp ikinci bir gemi yapsa?",
"Şimdi iki gemi var. Hangisi Theseus'un gemisi?",
"Vücudundaki birçok hücre de yıllar içinde yenileniyor. On yıl önceki sen, hâlâ sen misin?",
"Yorumlara yaz: Hangisi gerçek gemi?"];
const END=50.3;
const OLD='#4a3526', NEW='#c99a5e', WOOD='#6a4a30';

// --- Gemi: 6 sıra tahta, alttaki sıralar daralır; tahtalar tek tek değişir ---
const INSET=[0,14,34,64,104,154];
type Pl={r:number;x:number;y:number;w:number;h:number;i:number};
const PLANKS:Pl[]=(()=>{const out:Pl[]=[];let i=0;INSET.forEach((ins,r)=>{const x0=120+ins,x1=960-ins,n=r%2?7:8,w=(x1-x0)/n;
  for(let k=0;k<n;k++){out.push({r,x:x0+k*w,y:1180+r*40,w,h:38,i:i++});}});return out;})();
const NP=PLANKS.length;
// karışık ama sabit değişim sırası
const ORDER=PLANKS.map(p=>p.i).sort((a,b)=>((a*37)%NP)-((b*37)%NP));
const rank=(i:number)=>ORDER.indexOf(i);

const Plank=({p,color,dx=0,dy=0,op=1,rot=0}:{p:Pl;color:string;dx?:number;dy?:number;op?:number;rot?:number})=>
 <g transform={`translate(${p.x+dx+p.w/2},${p.y+dy+p.h/2}) rotate(${rot})`} opacity={op}>
  <rect x={-p.w/2+1} y={-p.h/2} width={p.w-2} height={p.h} rx="4" fill={color} stroke="rgba(0,0,0,.45)" strokeWidth="2"/>
  <path d={`M${-p.w/2+8} ${-4} Q0 ${color===OLD?4:-2} ${p.w/2-8} ${-2}`} stroke="rgba(0,0,0,.22)" strokeWidth="2" fill="none"/>
  {color===OLD && <path d={`M${-p.w/6} ${-p.h/2+4} l8 12 l-6 10`} stroke="rgba(0,0,0,.5)" strokeWidth="2" fill="none"/>}
 </g>;

// swap(i): o tahtanın değişim ilerlemesi 0..1 (1 = yeni)
const Ship=({swap,assemble,sail=true,stem=WOOD}:{swap?:(i:number)=>number;assemble?:(i:number)=>number;sail?:boolean;stem?:string})=>{const f=useCurrentFrame();
 return <g>
  {Array.from({length:8}).map((_,i)=><line key={i} x1={300+i*68} y1={1290} x2={250+i*68+Math.sin(f/9+i)*10} y2={1470} stroke={WOOD} strokeWidth="9" strokeLinecap="round"/>)}
  <path d="M150 1200 Q70 1060 120 960 Q160 900 205 950 Q225 985 185 995" stroke={stem} strokeWidth="26" fill="none" strokeLinecap="round"/>
  <path d="M930 1200 Q1000 1100 975 1040" stroke={stem} strokeWidth="22" fill="none" strokeLinecap="round"/>
  <rect x="530" y="640" width="20" height="545" fill={WOOD}/>
  {sail && <><rect x="300" y="700" width="480" height="14" rx="6" fill={WOOD}/>
   <path d="M320 712 Q330 752 380 746 Q420 770 470 748 Q520 772 560 748 Q610 770 650 748 Q700 768 740 746 Q770 750 762 712 Z" fill={CREAM} stroke="rgba(0,0,0,.25)" strokeWidth="3"/>
   {[0,1,2,3,4,5,6].map(k=><line key={k} x1={330+k*68} y1={714} x2={330+k*68+30} y2={712} stroke={WOOD} strokeWidth="3"/>)}
   <line x1="540" y1="645" x2="150" y2="1000" stroke="rgba(60,40,25,.7)" strokeWidth="3"/><line x1="540" y1="645" x2="950" y2="1060" stroke="rgba(60,40,25,.7)" strokeWidth="3"/></>}
  {PLANKS.map(p=>{
   if(assemble){const a=assemble(p.i);if(a<=0) return null;
    const sx=(p.i*53)%300-150, sy=1120+(p.i%5)*18;
    return <Plank key={p.i} p={p} color={OLD} dx={(1-a)*(sx-p.x+390)} dy={(1-a)*sy} rot={(1-a)*((p.i%7)-3)*25}/>;}
   const s=swap?swap(p.i):0;
   if(s<=0) return <Plank key={p.i} p={p} color={OLD}/>;
   if(s>=1) return <Plank key={p.i} p={p} color={NEW}/>;
   return <g key={p.i}><Plank p={p} color={OLD} dy={-s*90} op={1-s} rot={-s*20}/><Plank p={p} color={NEW} dx={(1-s)*-160} op={s}/></g>;})}
  <rect x="120" y="1176" width="840" height="10" rx="5" fill={WOOD}/>
 </g>;};

const Sea=({y=1400}:{y?:number})=>{const f=useCurrentFrame();return <g>
 <rect y={y} width="1080" height={1920-y} fill="#101a30"/>
 {[0,1,2,3].map(k=><path key={k} d={`M-40 ${y+20+k*60} q60 ${-14} 120 0 t120 0 t120 0 t120 0 t120 0 t120 0 t120 0 t120 0 t120 0 t120 0`} transform={`translate(${((f*(1.5+k*.4))%120)-120},0)`} stroke={k%2?'#2a3a60':'#d9a25a'} strokeOpacity={k%2?.7:.25} strokeWidth="4" fill="none"/>)}
</g>;};
const Dusk=()=> <><rect width="1080" height="1920" fill="url(#skyD)"/><ellipse cx="540" cy="1160" rx="520" ry="160" fill="url(#gold)" opacity=".7"/></>;
const Up=({children}:any)=> <g transform="translate(0,-240)">{children}</g>;

// tablo sahnesi (Ken Burns)
const lim=(s:number,v:number)=>{const m=(s-1)/(2*s)*100-0.3;return Math.max(-m,Math.min(m,v));};
const Paint=({img,n,kb}:{img:string;n:number;kb:number[]})=>{const f=useCurrentFrame();
 const p=interpolate(f,[0,n],[0,1],{...cl,easing:Easing.inOut(Easing.quad)});const s=kb[0]+(kb[3]-kb[0])*p;
 const x=lim(s,kb[1]+(kb[4]-kb[1])*p),y=lim(s,kb[2]+(kb[5]-kb[2])*p);
 return <AbsoluteFill><Img src={staticFile(`th1/${img}.jpg`)} style={{width:'100%',height:'100%',objectFit:'cover',transform:`scale(${s}) translate(${x}%,${y}%)`}}/></AbsoluteFill>;};
const Title=({lines,at=8,top=300}:{lines:[string,string,number][];at?:number;top?:number})=>{const f=useCurrentFrame();const a=sp(f,at);
 return <div style={{position:'absolute',top,width:'100%',textAlign:'center',opacity:Math.min(1,a),transform:`scale(${0.85+0.15*a})`}}>
  {lines.map(([t,c,fs],i)=><div key={i} style={{fontFamily:A,fontSize:fs,lineHeight:1.05,color:c,textShadow:'0 6px 26px #000'}}>{t}</div>)}</div>;};

// 0 — kanca: ilk karede bir tahta sökülüyor
const S0=({n}:any)=>{const f=useCurrentFrame();const s=interpolate(f,[2,24],[0,1],{...cl,easing:Easing.out(Easing.cubic)});
 return <Stage n={n} zoom={[1.12,1.04]} origin="50% 55%"><Dusk/><Sea/><Up><Ship swap={i=>i===ORDER[0]?s:0}/></Up></Stage>;};
const S1=({n}:any)=><AbsoluteFill><Paint img="liman" n={n} kb={[1.2,0,4,1.06,0,0]}/><Title top={250} lines={[["THESEUS'UN",CREAM,96],["GEMİSİ",GOLD,150]]}/></AbsoluteFill>;
const S2=({n}:any)=><AbsoluteFill><Paint img="minotor" n={n} kb={[1.05,0,0,1.22,4,-3]}/><Title top={170} at={4} lines={[["EFSANEYE GÖRE",GOLD,64]]}/></AbsoluteFill>;
// 3 — çürüyen tahtalar tek tek değişiyor
const S3=({n}:any)=>{const f=useCurrentFrame();const half=Math.floor(NP/2);
 const sw=(i:number)=>{const k=rank(i);if(k>=half) return 0;const t0=24+k*8;return interpolate(f,[t0,t0+14],[0,1],{...cl,easing:Easing.out(Easing.cubic)});};
 const done=PLANKS.filter(p=>sw(p.i)>=1).length;
 return <AbsoluteFill><Stage n={n} zoom={[1,1.08]}><Dusk/><Sea/><Up><Ship swap={sw}/></Up>
  <Person x={170} y={1390} s={1.6} robe="#8a6a4a" hair="#2a1e16" beard="short" arm="hold"/>
  <Person x={910} y={1390} s={1.6} flip robe="#5a6a8a" hair="#3b2a1e" arm="up"/></Stage>
  <Title top={190} at={6} lines={[["PLUTARKHOS",GOLD,84]]}/>
  <div style={{position:'absolute',top:305,width:'100%',textAlign:'center',fontFamily:C,fontStyle:'italic',fontSize:52,color:CREAM,textShadow:'0 4px 18px #000',opacity:interpolate(f,[20,32],[0,1],cl)}}>değişen tahta: {done}</div></AbsoluteFill>;};
// 4 — hız artar, eski tek parça kalmaz
const S4=({n}:any)=>{const f=useCurrentFrame();const half=Math.floor(NP/2);
 const sw=(i:number)=>{const k=rank(i);if(k<half) return 1;const t0=4+(k-half)*4.6;return interpolate(f,[t0,t0+10],[0,1],{...cl,easing:Easing.out(Easing.cubic)});};
 const left=PLANKS.filter(p=>sw(p.i)<1).length;
 return <AbsoluteFill><Stage n={n} zoom={[1.08,1]}><Dusk/><Sea/><Up><Ship swap={sw}/></Up></Stage>
  <div style={{position:'absolute',top:270,width:'100%',textAlign:'center'}}>
   <div style={{fontFamily:A,fontSize:70,color:CREAM,textShadow:'0 6px 24px #000'}}>ESKİ PARÇA</div>
   <div style={{fontFamily:A,fontSize:200,lineHeight:1,color:left===0?GOLD:CREAM,textShadow:'0 6px 24px #000',transform:`scale(${left===0?1+0.08*Math.sin(f/4):1})`}}>{left}</div></div></AbsoluteFill>;};
// 5 — filozoflar tartışıyor
const S5=({n}:any)=>{const f=useCurrentFrame();const b1=sp(f,10),b2=sp(f,40);
 return <AbsoluteFill><Stage n={n} zoom={[1,1.06]}><Dusk/><Sea/>
  <g transform="translate(270,160) scale(.5)"><Ship swap={()=>1}/></g>
  <Person x={250} y={1760} s={2.3} bald beard="white" robe={CREAM} arm="point"/>
  <Person x={830} y={1760} s={2.3} flip beard="grey" hair="#6a5a4a" robe="#8aa0b8" arm="up" face="angry"/>
  <Bubble x={290} y={1020} text="AYNI GEMİ!" s={b1} fs={54}/><Bubble x={790} y={900} text="ARTIK DEĞİL!" s={b2} fs={54}/></Stage>
  <Title top={250} at={4} lines={[["AYNI GEMİ Mİ?",GOLD,120]]}/></AbsoluteFill>;};
// 6 — Hobbes: eski tahtalardan ikinci gemi
const S6=({n}:any)=>{const f=useCurrentFrame();
 const as=(i:number)=>{const t0=40+rank(i)*3.2;return interpolate(f,[t0,t0+22],[0,1],{...cl,easing:Easing.inOut(Easing.cubic)});};
 return <AbsoluteFill><Stage n={n} zoom={[1,1.05]}><rect width="1080" height="1920" fill="url(#skyN)"/><Sea y={1060}/>
  <g transform="translate(-20,330) scale(.54)"><Ship swap={()=>1}/></g>
  <g transform="translate(497,330) scale(.54)"><Ship assemble={as} sail={f>150} stem={f>120?WOOD:'rgba(106,74,48,.25)'}/></g>
  <Label x={272} y={640} text="YENİ" fs={64} color={NEW}/><Label x={790} y={640} text="ESKİ" fs={64} color={CREAM} op={interpolate(f,[150,170],[0,1],cl)}/></Stage>
  <Title top={250} at={4} lines={[["THOMAS HOBBES",GOLD,90]]}/>
  <div style={{position:'absolute',top:360,width:'100%',textAlign:'center',fontFamily:C,fontStyle:'italic',fontSize:52,color:CREAM,textShadow:'0 4px 18px #000',opacity:interpolate(f,[30,45],[0,1],cl)}}>eski tahtalardan ikinci gemi</div></AbsoluteFill>;};
const S7=({n}:any)=><AbsoluteFill><Paint img="iki" n={n} kb={[1.25,0,4,1.08,0,2]}/><Title top={170} at={20} lines={[["HANGİSİ?",GOLD,170]]}/></AbsoluteFill>;
// 8 — sen: hücreler yenileniyor, ayna
const S8=({n}:any)=>{const f=useCurrentFrame();const a=sp(f,110,10);
 return <AbsoluteFill><Stage n={n} zoom={[1,1.1]} origin="50% 50%"><rect width="1080" height="1920" fill="#0a0d18"/>
  <ellipse cx="540" cy="1120" rx="330" ry="470" fill="url(#gold)" opacity=".35"/>
  <ellipse cx="540" cy="1120" rx="300" ry="440" fill="#141b30" stroke={GOLD} strokeWidth="14"/>
  <Person x={540} y={1440} s={3.1} robe="#5a6a8a" hair="#2a1e16" arm="down"/>
  {Array.from({length:90}).map((_,i)=>{const x=380+(i*47)%320,y=760+((i*83)%640);const t=(f+i*11)%70;const o=interpolate(t,[0,10,40,70],[0,.9,.9,0]);
   return <rect key={i} x={x} y={y} width="14" height="14" rx="3" fill={i%3?GOLD:CREAM} opacity={o*0.75}/>;})}</Stage>
  <div style={{position:'absolute',top:250,width:'100%',textAlign:'center',transform:`scale(${a})`}}>
   <div style={{fontFamily:A,fontSize:90,lineHeight:1.05,color:CREAM,textShadow:'0 6px 24px #000'}}>ON YIL ÖNCEKİ SEN</div>
   <div style={{fontFamily:A,fontSize:120,lineHeight:1.05,color:GOLD,textShadow:'0 6px 24px #000'}}>HÂLÂ SEN MİSİN?</div></div></AbsoluteFill>;};
const S9=({n}:any)=>{const f=useCurrentFrame();const a=sp(f,2,9);return <AbsoluteFill><Paint img="iki" n={n} kb={[1.08,0,2,1.15,0,0]}/>
 <AbsoluteFill style={{background:'rgba(10,13,24,.35)'}}/>
 <div style={{position:'absolute',top:300,width:'100%',textAlign:'center',transform:`scale(${a})`}}>
  <div style={{fontFamily:A,fontSize:110,lineHeight:1.05,color:CREAM,textShadow:'0 6px 24px #000'}}>HANGİSİ</div>
  <div style={{fontFamily:A,fontSize:130,lineHeight:1.05,color:GOLD,textShadow:'0 6px 24px #000'}}>GERÇEK GEMİ?</div></div></AbsoluteFill>;};

const CAPS=makeCaps(L,T);
export const THESEUS_FRAMES=Math.round(END*FPS);
export const Theseus=()=>{const {durationInFrames}=useVideoConfig();
 return <AbsoluteFill style={{background:NAVY}}>
  <Scenes list={[[0,S0],[L[1][0],S1],[L[2][0],S2],[L[3][0],S3],[L[4][0],S4],[L[5][0],S5],[L[6][0],S6],[L[7][0],S7],[L[8][0],S8],[L[9][0],S9]]} end={END}/>
  <Sequence from={0} durationInFrames={84}><Hook n={84} lines={[["BU GEMİDE",CREAM,112],["TEK BİR ORİJİNAL",CREAM,96],["TAHTA YOK",GOLD,156]]}/></Sequence>
  <Captions caps={CAPS.filter(c=>c.t<L[9][0])}/>
  <Audio src={staticFile('th1/voice.mp3')}/>
  <Chrome durationInFrames={durationInFrames}/>
 </AbsoluteFill>;};
