// Diyojen uzun video (9 Ara 2026) — karma stil: kamu malı tablolar + kodla çizimler.
// Şablon: Sokrates4 (geçişler, bölüm kartları, damgalar, film dokusu, ilerleme çubuğu).
// Ses: public/dy/voice.mp3 (Doga, 50 satır, bölüm öncesi boşluklu) · zamanlama src/dy.json
// Harita: src/dymap.json (scripts/dymap.mjs ile Natural Earth'ten üretilir).
import React from 'react';
import {AbsoluteFill, Audio, Img, interpolate, Sequence, staticFile, useCurrentFrame, Easing, random} from 'remotion';
import data from './dy.json';
import map from './dymap.json';
import {A,C,F} from './kit';

const GOLD='#deb25c', CREAM='#efe6d4', NAVY='#0e1220', RED='#c9573f';
const FPS=30;
const END=data.end;
export const DIYOJEN_UZUN_FRAMES=Math.round(END*FPS);
const cl={extrapolateLeft:'clamp' as const, extrapolateRight:'clamp' as const};
const ease=Easing.bezier(0.65,0,0.35,1);
const LINES=(data.lines as number[][]).map(([t,d],i)=>({t,d,text:(data.cap as string[])[i]}));
const CH_LINES=data.chapters as number[];
const CH_TITLES:[string,string][]=[['I','Sahte para'],['II','Küpteki adam'],['III','Gündüz fener'],['IV','Platon\'un tavuğu'],
  ['V','Köle pazarı'],['VI','Gölge etme'],['VII','Köpeğin mezarı'],['VIII','Dünya vatandaşı']];

// Tablolar: dosya · eser künyesi (sağ alt köşe) · sığdırma (cover = tam ekran, fit = bulanık zemin üstünde bütün tablo)
const ART:Record<string,{credit:string;fit?:boolean}>={
  ger:{credit:'Jean-Léon Gérôme · Diogenes · 1860'},
  ath:{credit:'Raffaello · Atina Okulu · 1509–1511'},
  ass:{credit:'Gioacchino Assereto · Feneriyle Diyojen · 17. yüzyıl'},
  mol:{credit:'Pieter van Mol · Dürüst bir insan arayan Diyojen · 17. yüzyıl'},
  pre:{credit:'Mattia Preti · Fenerli Diyojen · 17. yüzyıl',fit:true},
  war:{credit:'Anonim · Fıçıdaki Diyojen · Varşova Ulusal Müzesi',fit:true},
  cra:{credit:'Gaspar de Crayer · İskender ve Diyojen · 17. yüzyıl'},
  cor:{credit:'Lovis Corinth · Diyojen ve İskender'},
  loeb:{credit:'Louis Loeb · İskender ve Diyojen · 1898',fit:true},
  met:{credit:'İskender Diyojen\'i ziyaret ediyor · Metropolitan Sanat Müzesi',fit:true},
  gro:{credit:'Gerard van Groeningen · Fıçıdaki Diyojen ve İskender · 16. yüzyıl',fit:true},
};

// Sahne planı: satır → görsel (odak noktası fx,fy; yakınlaşma s0→s1) ya da kod sahnesi.
type Shot={line:number;off?:number;trans?:'fade'|'zoom';img?:string;fx?:number;fy?:number;s0?:number;s1?:number;code?:string;dark?:number};
const SHOTS:Shot[]=[
  {line:0,img:'ger',fx:.46,fy:.5,s0:1.35,s1:1.15},
  {line:1,img:'ger',fx:.7,fy:.7,s0:1.05,s1:1.25},
  {line:2,img:'ass',fx:.25,fy:.4,s0:1.1,s1:1.3},
  {line:3,img:'ath',fx:.5,fy:.5,s0:1.0,s1:1.12,dark:.35},
  {line:4,code:'book'},
  {line:5,code:'mapSinop'},
  {line:6,code:'coin'},
  {line:7,img:'pre',fx:.5,fy:.4,s0:1.0,s1:1.08,dark:.5},
  {line:8,code:'oracle'},
  {line:9,img:'war',fx:.5,fy:.35,s0:1.0,s1:1.15},
  {line:10,code:'mapAtina'},
  {line:11,img:'ath',fx:.26,fy:.42,s0:1.9,s1:2.2},
  {line:12,img:'cor',fx:.6,fy:.6,s0:1.05,s1:1.25},
  {line:13,img:'ger',fx:.4,fy:.45,s0:1.0,s1:1.3},
  {line:14,img:'war',fx:.5,fy:.6,s0:1.05,s1:1.2},
  {line:15,img:'pre',fx:.5,fy:.45,s0:1.05,s1:1.2},
  {line:16,code:'kyon'},
  {line:17,img:'ger',fx:.72,fy:.72,s0:1.5,s1:1.3},
  {line:18,img:'mol',fx:.35,fy:.6,s0:1.05,s1:1.3},
  {line:19,img:'ass',fx:.2,fy:.4,s0:1.2,s1:1.3,dark:.55},
  {line:20,img:'ass',fx:.65,fy:.4,s0:1.05,s1:1.25},
  {line:21,img:'mol',fx:.75,fy:.4,s0:1.2,s1:1.45},
  {line:22,img:'pre',fx:.75,fy:.45,s0:1.1,s1:1.3},
  {line:23,img:'ath',fx:.5,fy:.42,s0:1.4,s1:1.9},
  {line:24,img:'ath',fx:.48,fy:.42,s0:1.9,s1:2.3},
  {line:24,off:9.2,trans:'zoom',code:'define'},
  {line:27,img:'ath',fx:.5,fy:.5,s0:1.05,s1:1.2},
  {line:28,img:'ath',fx:.56,fy:.68,s0:2.0,s1:2.5,dark:.45},
  {line:29,code:'mapSea'},
  {line:30,img:'war',fx:.5,fy:.4,s0:1.0,s1:1.1,dark:.5},
  {line:31,img:'gro',fx:.5,fy:.72,s0:1.0,s1:1.15},
  {line:32,img:'mol',fx:.15,fy:.55,s0:1.3,s1:1.5},
  {line:33,img:'cor',fx:.75,fy:.3,s0:1.1,s1:1.3},
  {line:34,img:'cra',fx:.45,fy:.4,s0:1.05,s1:1.25},
  {line:35,img:'loeb',fx:.5,fy:.55,s0:1.0,s1:1.12},
  {line:36,img:'cra',fx:.8,fy:.62,s0:1.5,s1:1.7,dark:.5},
  {line:37,img:'cor',fx:.4,fy:.3,s0:1.2,s1:1.05},
  {line:38,img:'met',fx:.5,fy:.42,s0:1.25,s1:1.4},
  {line:39,img:'cra',fx:.8,fy:.6,s0:1.3,s1:1.1},
  {line:40,img:'pre',fx:.5,fy:.3,s0:1.0,s1:1.15},
  {line:41,img:'ger',fx:.5,fy:.5,s0:1.2,s1:1.0},
  {line:42,img:'loeb',fx:.5,fy:.75,s0:1.1,s1:1.25},
  {line:43,img:'war',fx:.5,fy:.4,s0:1.15,s1:1.0},
  {line:44,img:'ger',fx:.7,fy:.75,s0:1.25,s1:1.45},
  {line:45,code:'tree'},
  {line:47,img:'ath',fx:.5,fy:.45,s0:1.1,s1:1.2,dark:.5},
  {line:48,img:'ger',fx:.45,fy:.5,s0:1.4,s1:1.0},
  {line:49,img:'mol',fx:.4,fy:.6,s0:1.1,s1:1.25},
];

type Trans='fade'|'wipe'|'zoom'|'push'|'chapter'|'first';
type Group=Shot&{t:number;end:number;trans:Trans};
const GROUPS:Group[]=(()=>{
  const cycle:Trans[]=['fade','wipe','zoom','push']; let k=0;
  const T=(x:Shot)=>LINES[x.line].t+(x.off??0);
  return SHOTS.map((s,i)=>({...s,t:T(s),end:i<SHOTS.length-1?T(SHOTS[i+1]):END,
    trans:(i===0?'first':s.trans?s.trans:CH_LINES.includes(s.line)&&!s.off?'chapter':cycle[(k++)%cycle.length]) as Trans}));
})();
const TIN=24;

const Painting=({g,p}:{g:Group;p:number})=>{
  const s=(g.s0??1)+((g.s1??1)-(g.s0??1))*p; const fx=(g.fx??.5)*100, fy=(g.fy??.5)*100;
  const fit=ART[g.img!].fit; const src=staticFile(`dy/${g.img}.jpg`);
  const img=<Img src={src} style={{width:'100%',height:'100%',objectFit:fit?'contain':'cover',objectPosition:`${fx}% ${fy}%`,transformOrigin:`${fx}% ${fy}%`,transform:`scale(${s})`}}/>;
  return <AbsoluteFill style={{overflow:'hidden'}}>
    {fit?<AbsoluteFill><Img src={src} style={{width:'100%',height:'100%',objectFit:'cover',filter:'blur(40px) brightness(.45)',transform:'scale(1.2)'}}/></AbsoluteFill>:null}
    <AbsoluteFill>{img}</AbsoluteFill>
    {g.dark?<AbsoluteFill style={{background:`rgba(10,13,24,${g.dark})`}}/>:null}
  </AbsoluteFill>;
};

const Scene=({g,n}:{g:Group;n:number})=>{
  const f=useCurrentFrame();
  const p=interpolate(f,[0,n],[0,1],{...cl,easing:Easing.inOut(Easing.quad)});
  const q=interpolate(f,[0,g.trans==='chapter'?36:TIN],[0,1],{...cl,easing:ease});
  let style:React.CSSProperties={}; let edge:React.ReactNode=null;
  if(g.trans==='fade') style={opacity:q};
  if(g.trans==='first') style={opacity:interpolate(f,[0,12],[0,1],cl)};
  if(g.trans==='chapter') style={opacity:q, filter:`brightness(${0.35+0.65*q})`};
  if(g.trans==='zoom') style={opacity:q, filter:`blur(${(1-q)*14}px)`, transform:`scale(${1.12-0.12*q})`};
  if(g.trans==='push') style={transform:`translateX(${(1-q)*100}%)`, boxShadow:'-30px 0 60px rgba(0,0,0,.6)'};
  if(g.trans==='wipe'){
    style={clipPath:`polygon(0 0, ${q*125}% 0, ${q*125-25}% 100%, 0 100%)`};
    if(q>0 && q<1) edge=<div style={{position:'absolute',top:0,bottom:0,left:`${q*125-25}%`,width:'25%',
      background:`linear-gradient(to bottom right, transparent calc(50% - 3px), ${GOLD} 50%, transparent calc(50% + 3px))`,
      filter:'drop-shadow(0 0 12px rgba(222,178,92,.9))',opacity:Math.sin(q*Math.PI)}}/>;
  }
  const C_=g.code?CODE[g.code]:null;
  return <AbsoluteFill>
    <AbsoluteFill style={{overflow:'hidden',background:NAVY,...style}}>
      {g.img?<Painting g={g} p={p}/>:null}
      {C_?<C_ n={n}/>:null}
    </AbsoluteFill>
    {edge}
  </AbsoluteFill>;
};

// Sağ alt köşe: ressam · eser · yıl (tablo sahnelerinde).
const Credit=({text,n}:{text:string;n:number})=>{ const f=useCurrentFrame(); const o=interpolate(f,[10,30,n-20,n],[0,.85,.85,0],cl);
  return <div style={{position:'absolute',right:46,top:40,opacity:o,fontFamily:F,fontSize:24,color:CREAM,letterSpacing:1,textShadow:'0 2px 8px #000, 0 0 2px #000'}}>{text}</div>; };

// ---------- Kod sahneleri ----------
const BG=({children}:{children:React.ReactNode})=><AbsoluteFill style={{background:`radial-gradient(ellipse at 50% 40%, #1a2240, ${NAVY} 70%)`}}>{children}</AbsoluteFill>;

const pt=(k:string)=>(map.pts as Record<string,number[]>)[k];
const MapScene=({n,kind}:{n:number;kind:'sinop'|'atina'|'sea'})=>{
  const f=useCurrentFrame();
  const cam={sinop:{c:pt('Sinop'),s0:2.2,s1:1.6},atina:{c:[1000,420],s0:1.25,s1:1.1},sea:{c:[640,700],s0:1.55,s1:1.75}}[kind];
  const s=interpolate(f,[0,n],[cam.s0,cam.s1],{...cl,easing:Easing.inOut(Easing.quad)});
  const route:string[]={sinop:[],atina:['Sinop','Istanbul','Canakkale','Atina'],sea:['Atina','Egine','Iraklion','Korint']}[kind];
  const P=route.map(pt);
  let d=''; if(P.length){ d=`M${P[0][0]} ${P[0][1]}`; for(let i=1;i<P.length;i++){const a=P[i-1],b=P[i]; const mx=(a[0]+b[0])/2+(b[1]-a[1])*.18, my=(a[1]+b[1])/2-(b[0]-a[0])*.18; d+=` Q${mx} ${my} ${b[0]} ${b[1]}`;} }
  const prog=interpolate(f,[25,kind==='sea'?12.4*FPS:6.2*FPS],[0,1],{...cl,easing:Easing.inOut(Easing.cubic)});
  const LEN=4000;
  const cities:string[]={sinop:['Sinop'],atina:['Sinop','Atina'],sea:['Atina','Egine','Girit','Korint']}[kind];
  const labels:[string,string][]= [['Karadeniz','KARADENİZ'],['Ege','EGE DENİZİ'],['Akdeniz','AKDENİZ'],['Anadolu','ANADOLU'],['Yunanistan','YUNANİSTAN']];
  const inv=1/s;
  return <BG><AbsoluteFill style={{transform:`translateY(${kind==='sea'?-170:0}px) scale(${s})`,transformOrigin:`${cam.c[0]}px ${cam.c[1]}px`}}>
    <svg width={1920} height={1080} viewBox="0 0 1920 1080">
      <defs><pattern id="grid" width="80" height="80" patternUnits="userSpaceOnUse"><path d="M80 0H0V80" fill="none" stroke="rgba(222,178,92,.06)" strokeWidth="1"/></pattern></defs>
      <rect width="1920" height="1080" fill="url(#grid)"/>
      <path d={map.d} fill="#232c4a" stroke="rgba(222,178,92,.55)" strokeWidth={1.4*inv}/>
      {labels.map(([k,t])=>{const p=pt(k); return <text key={k} x={p[0]} y={p[1]} textAnchor="middle" fontFamily={C} fontStyle="italic" fontSize={30*inv} fill="rgba(239,230,212,.35)" letterSpacing={6*inv}>{t}</text>;})}
      {d?<path d={d} fill="none" stroke={GOLD} strokeWidth={5*inv} strokeDasharray={`${LEN}`} strokeDashoffset={LEN*(1-prog)} strokeLinecap="round" style={{filter:'drop-shadow(0 0 6px rgba(222,178,92,.8))'}}/>:null}
      {cities.map((k,i)=>{const p=pt(k); const at=kind==='sea'?[0.3,4.5,9.5,12.0][i]:[0.3,6.0][i]; const a=interpolate(f,[(at+0.2)*FPS,(at+0.7)*FPS],[0,1],cl); const pulse=1+0.35*Math.sin(f/8);
        const dx=k==='Korint'?-14:k==='Egine'?-10:14, dy=k==='Egine'?36:k==='Korint'?-14:-14, anc=(k==='Korint'||k==='Egine')?'end':'start';
        return <g key={k} opacity={a}><circle cx={p[0]} cy={p[1]} r={14*pulse*inv} fill="none" stroke={GOLD} strokeWidth={2*inv} opacity={.6}/>
          <circle cx={p[0]} cy={p[1]} r={7*inv} fill={GOLD}/>
          <text x={p[0]+dx*inv} y={p[1]+dy*inv} textAnchor={anc} fontFamily={A} fontSize={40*inv} fill={CREAM} letterSpacing={3*inv} stroke="rgba(0,0,0,.6)" strokeWidth={5*inv} style={{paintOrder:'stroke'}}>{(k==='Girit'?'GİRİT':k.toLocaleUpperCase('tr'))}</text></g>;})}
    </svg></AbsoluteFill>
    {kind==='sea'?<Pirate n={n}/>:null}
  </BG>;
};
const Pirate=({n}:{n:number})=>{ const f=useCurrentFrame(); const o=interpolate(f,[5.0*FPS,5.5*FPS,n-15,n],[0,1,1,0],cl);
  return <div style={{position:'absolute',left:90,top:160,opacity:o,fontFamily:F,fontWeight:700,fontSize:38,color:CREAM,background:'rgba(201,87,63,.85)',padding:'10px 24px',borderRadius:8}}>Korsan baskını · Girit'te köle pazarı</div>; };

const Coin=({n,broken}:{n:number;broken?:boolean})=>{ const f=useCurrentFrame();
  const appear=interpolate(f,[0,20],[0,1],{...cl,easing:Easing.out(Easing.back(1.4))});
  const rot=interpolate(f,[0,40],[-90,0],{...cl,easing:Easing.out(Easing.cubic)});
  const scratch=interpolate(f,[broken?20:60,broken?50:100],[0,1],cl);
  const crack=broken?interpolate(f,[60,75],[0,1],cl):0;
  const word=broken?interpolate(f,[70,90],[0,1],cl):interpolate(f,[100,120],[0,1],cl);
  return <BG><AbsoluteFill style={{justifyContent:'center',alignItems:'center'}}>
    <div style={{transform:`scale(${appear}) rotateY(${rot}deg)`,marginTop:-120}}>
      <svg width={520} height={520} viewBox="-260 -260 520 520">
        <defs><radialGradient id="cg" cx="40%" cy="35%"><stop offset="0" stopColor="#f3d28a"/><stop offset=".7" stopColor="#c8953f"/><stop offset="1" stopColor="#8a6224"/></radialGradient></defs>
        <g transform={`translate(${-crack*30} 0) rotate(${-crack*8})`} clipPath={broken?undefined:undefined}>
          <circle r={230} fill="url(#cg)" stroke="#6e4c17" strokeWidth={10}/>
          <circle r={195} fill="none" stroke="#7a561c" strokeWidth={4} strokeDasharray="6 10"/>
          {/* Sinop sikkesi: kartal ve yunus (sade çizim) */}
          <path d="M-110 -20 Q-60 -90 0 -40 Q60 -90 110 -20 Q60 -40 20 0 L0 60 L-20 0 Q-60 -40 -110 -20Z" fill="#7a561c" opacity={.85}/>
          <path d="M-90 90 Q-40 50 20 80 Q70 100 100 70 Q80 120 20 118 Q-40 118 -90 90Z" fill="#7a561c" opacity={.85}/>
          <text y={-130} textAnchor="middle" fontFamily={C} fontSize={44} fill="#6e4c17" fontWeight={700}>ΣΙΝΩ</text>
        </g>
        <path d="M-160 -120 L150 110 M-140 60 L120 -150 M-60 -190 L40 190" stroke={RED} strokeWidth={14} strokeLinecap="round" strokeDasharray="700" strokeDashoffset={700*(1-scratch)} opacity={.9}/>
        {broken?<path d="M10 -235 L-20 -90 L25 -10 L-15 80 L15 235" stroke={NAVY} strokeWidth={10*crack} fill="none"/>:null}
      </svg></div>
    <div style={{position:'absolute',bottom:250,width:'100%',textAlign:'center',opacity:word,transform:`scale(${0.8+0.2*word})`,fontFamily:A,fontSize:broken?110:72,letterSpacing:8,color:broken?GOLD:CREAM,textShadow:'0 6px 26px #000'}}>
      {broken?'"PARAYI BOZ"':'DAMGASI BOZULMUŞ PARA'}</div>
  </AbsoluteFill></BG>; };

const Book=({n})=>{ const f=useCurrentFrame(); const o=interpolate(f,[0,20,n-12,n],[0,1,1,0],cl);
  const y=interpolate(f,[0,30],[40,0],{...cl,easing:Easing.out(Easing.cubic)}); const gap=interpolate(f,[40,70],[0,1],cl);
  return <BG><AbsoluteFill style={{justifyContent:'center',alignItems:'center',opacity:o}}>
    <div style={{textAlign:'center',transform:`translateY(${y}px)`,marginTop:-110}}>
      <div style={{fontFamily:A,fontSize:40,letterSpacing:10,color:GOLD}}>ANA KAYNAK</div>
      <div style={{fontFamily:C,fontStyle:'italic',fontSize:96,color:CREAM,margin:'14px 0'}}>Ünlü Filozofların Yaşamları</div>
      <div style={{fontFamily:F,fontWeight:600,fontSize:44,color:CREAM,opacity:.9}}>Diogenes Laertios · VI. kitap</div>
      <div style={{marginTop:56,display:'flex',alignItems:'center',justifyContent:'center',gap:24,opacity:gap}}>
        <span style={{fontFamily:A,fontSize:44,color:GOLD}}>DİYOJEN ÖLÜYOR</span>
        <div style={{width:520*gap,height:4,background:`linear-gradient(90deg, ${GOLD}, rgba(222,178,92,.2))`}}/>
        <span style={{fontFamily:A,fontSize:44,color:GOLD}}>KİTAP YAZILIYOR</span></div>
      <div style={{fontFamily:F,fontSize:36,color:CREAM,opacity:gap*.85,marginTop:12}}>arada 500 yılı aşkın süre</div>
    </div></AbsoluteFill></BG>; };

const Oracle=({n})=>{ const f=useCurrentFrame();
  const rays=interpolate(f,[0,60],[0,1],cl);
  return <BG><AbsoluteFill style={{justifyContent:'center',alignItems:'center'}}>
    <svg width={1920} height={1080} style={{position:'absolute'}}>
      {Array.from({length:24}).map((_,i)=>{const a=i/24*Math.PI*2+f/200; return <line key={i} x1={960} y1={430} x2={960+Math.cos(a)*900*rays} y2={430+Math.sin(a)*900*rays} stroke="rgba(222,178,92,.08)" strokeWidth={18}/>;})}
    </svg>
    <svg width={460} height={420} viewBox="0 0 460 420" style={{marginTop:-200,opacity:rays}}>
      {/* tapınak cephesi */}
      <path d="M30 120 L230 30 L430 120Z" fill="none" stroke={GOLD} strokeWidth={6}/>
      <rect x={40} y={126} width={380} height={18} fill={GOLD} opacity={.8}/>
      {[70,145,220,295,370].map(x=><rect key={x} x={x} y={150} width={22} height={210} fill={GOLD} opacity={.75}/>)}
      <rect x={30} y={362} width={400} height={20} fill={GOLD} opacity={.8}/>
    </svg>
    <div style={{position:'absolute',top:640,width:'100%',textAlign:'center'}}>
      <div style={{fontFamily:A,fontSize:42,letterSpacing:10,color:GOLD,opacity:interpolate(f,[20,40],[0,1],cl)}}>DELFİ KÂHİNİ</div>
      <div style={{fontFamily:C,fontStyle:'italic',fontSize:110,color:CREAM,opacity:interpolate(f,[(6.3+0.45)*FPS,(6.8+0.45)*FPS],[0,1],cl),textShadow:'0 6px 26px #000'}}>"Parayı boz."</div>
    </div></AbsoluteFill></BG>; };

const Kyon=({n})=>{ const f=useCurrentFrame();
  const a=interpolate(f,[0,20],[0,1],cl), b=interpolate(f,[70,95],[0,1],cl), c=interpolate(f,[150,175],[0,1],cl);
  const W=({o,big,small,col}:{o:number;big:string;small:string;col:string})=><div style={{opacity:o,transform:`translateY(${(1-o)*20}px)`,textAlign:'center',minWidth:380}}>
    <div style={{fontFamily:C,fontSize:130,color:col,lineHeight:1}}>{big}</div><div style={{fontFamily:F,fontSize:38,color:CREAM,opacity:.85,marginTop:8}}>{small}</div></div>;
  return <BG><AbsoluteFill style={{justifyContent:'center',alignItems:'center'}}>
    <div style={{display:'flex',alignItems:'center',gap:40,marginTop:-120}}>
      <W o={a} big="κύων" small="küon · köpek (Yunanca)" col={GOLD}/>
      <div style={{fontFamily:A,fontSize:90,color:GOLD,opacity:b}}>→</div>
      <W o={b} big="kynikos" small="köpek gibi" col={CREAM}/>
      <div style={{fontFamily:A,fontSize:90,color:GOLD,opacity:c}}>→</div>
      <W o={c} big="Kinik" small="Diyojen'in yolu" col={GOLD}/>
    </div></AbsoluteFill></BG>; };

// Tüyleri yolunmuş tavuk (sade çizim): yukarıdan düşer, sekerek oturur.
const Chicken=({p,f}:{p:number;f:number})=>{ if(p<=0) return null;
  const y=interpolate(p,[0,.6,.8,1],[-700,0,-40,0]); const r=interpolate(p,[0,1],[-40,0]);
  const skin='#e9b9a0', dark='#b7826a';
  return <svg width={300} height={300} viewBox="-150 -150 300 300" style={{position:'absolute',left:-340,top:40,transform:`translateY(${y}px) rotate(${r+Math.sin(f/6)*2}deg)`}}>
    <ellipse cx={0} cy={20} rx={95} ry={70} fill={skin} stroke={dark} strokeWidth={4}/>
    {[-40,-10,20,50].map((x,i)=><circle key={i} cx={x} cy={10+(i%2)*25} r={4} fill={dark} opacity={.6}/>)}
    <path d="M70 -10 Q95 -70 85 -95" stroke={skin} strokeWidth={26} strokeLinecap="round" fill="none"/>
    <circle cx={88} cy={-100} r={24} fill={skin} stroke={dark} strokeWidth={4}/>
    <circle cx={96} cy={-106} r={4} fill="#1a1a1a"/>
    <path d="M110 -100 L132 -94 L110 -88Z" fill={GOLD}/>
    <path d="M80 -124 q6 -14 12 0 q6 -14 12 0" fill={RED}/>
    <path d="M-25 85 L-35 135 M-35 135 l-14 8 M-35 135 l4 12 M25 85 L30 135 M30 135 l-12 10 M30 135 l12 8" stroke={GOLD} strokeWidth={7} strokeLinecap="round" fill="none"/>
  </svg>; };

// Platon'un tanımı: satır 24 başı → 26 sonu (tek sahne).
const Define=({n})=>{ const f=useCurrentFrame(); const t=f/FPS+LINES[24].t+9.2-0.45;
  const at=(x:number)=>interpolate(t,[x,x+0.6],[0,1],cl);
  const l1=at(LINES[24].t+9.5), l2=at(LINES[24].t+10.3), l3=at(LINES[24].t+11.3);
  const chick=at(LINES[25].t+5.4), add=at(LINES[26].t+3.9);
  const shake=chick>0&&chick<1?Math.sin(f*2)*8:0;
  return <BG><AbsoluteFill style={{justifyContent:'center',alignItems:'center'}}>
    <div style={{marginTop:-140,textAlign:'left',position:'relative'}}>
      <div style={{fontFamily:A,fontSize:40,letterSpacing:10,color:GOLD,opacity:at(LINES[24].t+9.0),marginBottom:18}}>PLATON'A GÖRE</div>
      <div style={{display:'flex',alignItems:'baseline',gap:28,fontFamily:C,fontSize:104,color:CREAM}}>
        <span style={{opacity:l1}}>İnsan =</span>
        <span style={{opacity:l2,color:GOLD}}>iki ayaklı</span>
        <span style={{opacity:l3,color:GOLD}}>+ tüysüz</span>
      </div>
      <div style={{fontFamily:C,fontSize:104,color:'#9fd18b',opacity:add,transform:`translateX(${(1-add)*40}px)`,marginLeft:286}}>+ geniş tırnaklı</div>
      <Chicken p={at(LINES[25].t+3.7)} f={f}/>
      <div style={{position:'absolute',right:-20,top:330,transform:`rotate(-8deg) scale(${0.6+0.4*chick}) translateX(${shake}px)`,opacity:chick*(1-add*0.6),
        border:`8px solid ${RED}`,color:RED,fontFamily:A,fontSize:62,padding:'8px 26px',letterSpacing:3,background:'rgba(14,18,32,.8)'}}>"İŞTE PLATON'UN İNSANI!"</div>
    </div></AbsoluteFill></BG>; };

// Soy ağacı: Sokrates → Antistenes → Diyojen → Krates → Zenon → Stoacılık
const Tree=({n})=>{ const f=useCurrentFrame(); const t=f/FPS;
  const NODES:[string,string,number][]=[['SOKRATES','Sorgulayan',0.3],['ANTİSTENES','Erdem yeter',0.8],['DİYOJEN','Kinik',1.3],['KRATES','Servetini dağıttı',6.0],['ZENON','Stoacılığı kurdu',9.9]];
  const STO:[string,number][]=[['EPİKTETOS',LINES[46].t-LINES[45].t+0.6],['MARCUS AURELIUS',LINES[46].t-LINES[45].t+2.2]];
  const X=(i:number)=>270+i*345; // kutu merkezleri
  return <BG><AbsoluteFill>
    <div style={{position:'absolute',top:120,width:'100%',textAlign:'center',fontFamily:A,fontSize:42,letterSpacing:10,color:GOLD,opacity:interpolate(t,[0,0.6],[0,1],cl)}}>BİR FİKRİN SOYU</div>
    <svg width={1920} height={1080} style={{position:'absolute'}}>
      {NODES.slice(1).map((nd,i)=>{const p=interpolate(t,[nd[2]-0.4,nd[2]+0.3],[0,1],cl); return <line key={i} x1={X(i)+95} y1={410} x2={X(i)+95+(345-190)*p} y2={410} stroke={GOLD} strokeWidth={4}/>;})}
      {STO.map(([s,tt],i)=>{const p=interpolate(t,[tt-0.3,tt+0.3],[0,1],cl); return <path key={s} d={`M${X(4)} 470 Q${X(4)} ${600+i*130} ${X(4)-150} ${600+i*130}`} fill="none" stroke={GOLD} strokeWidth={3} strokeDasharray="400" strokeDashoffset={400*(1-p)} opacity={.8}/>;})}
    </svg>
    {NODES.map(([name,sub,tt],i)=>{const a=interpolate(t,[tt,tt+0.5],[0,1],{...cl,easing:Easing.out(Easing.back(1.6))}); const hi=name==='DİYOJEN';
      return <div key={name} style={{position:'absolute',left:X(i)-170,top:375,width:340,textAlign:'center',opacity:Math.min(1,a),transform:`scale(${a})`}}>
        <div style={{display:'inline-block',fontFamily:A,fontSize:hi?54:44,letterSpacing:3,color:hi?NAVY:CREAM,background:hi?GOLD:'rgba(239,230,212,.08)',border:`2px solid ${GOLD}`,padding:'10px 24px',borderRadius:10}}>{name}</div>
        <div style={{fontFamily:F,fontSize:30,color:CREAM,opacity:.8,marginTop:10}}>{sub}</div></div>;})}
    {STO.map(([s,tt],i)=>{const a=interpolate(t,[tt,tt+0.5],[0,1],cl);
      return <div key={s} style={{position:'absolute',left:X(4)-570,top:575+i*130,width:400,textAlign:'right',opacity:a,fontFamily:A,fontSize:42,color:GOLD,letterSpacing:3}}>{s}</div>;})}
  </AbsoluteFill></BG>; };

const CODE:Record<string,React.FC<{n:number}>>={
  book:Book, oracle:Oracle, kyon:Kyon, define:Define, tree:Tree,
  coin:({n})=><Coin n={n}/>,
  mapSinop:({n})=><MapScene n={n} kind="sinop"/>, mapAtina:({n})=><MapScene n={n} kind="atina"/>, mapSea:({n})=><MapScene n={n} kind="sea"/>,
};

// ---------- Kartlar ----------
const ChapterCard=({num,title}:{num:string;title:string})=>{
  const f=useCurrentFrame(); const n=130;
  const bg=interpolate(f,[0,8,80,n],[0.9,0.85,0.55,0],cl);
  const o=interpolate(f,[6,22,100,n],[0,1,1,0],cl);
  const line=interpolate(f,[10,45],[0,1],{...cl,easing:ease});
  const y=interpolate(f,[6,30],[30,0],{...cl,easing:Easing.out(Easing.cubic)});
  const sp=interpolate(f,[6,60],[30,12],{...cl,easing:Easing.out(Easing.cubic)});
  return <AbsoluteFill style={{justifyContent:'center',alignItems:'center'}}>
    <AbsoluteFill style={{background:`radial-gradient(ellipse at center, rgba(10,13,24,${bg*0.8}), rgba(10,13,24,${bg}))`}}/>
    <div style={{textAlign:'center',opacity:o,transform:`translateY(${y}px)`,marginTop:-120,position:'relative'}}>
      <div style={{fontFamily:A,fontSize:46,color:GOLD,letterSpacing:sp,textShadow:'0 4px 20px #000'}}>BÖLÜM {num}</div>
      <div style={{height:3,width:700*line,background:`linear-gradient(90deg, transparent, ${GOLD}, transparent)`,margin:'18px auto'}}/>
      <div style={{fontFamily:C,fontStyle:'italic',fontSize:104,color:CREAM,textShadow:'0 6px 26px #000'}}>{title}</div>
    </div>
  </AbsoluteFill>;
};

const STAMPS:[number,string,number][]=[[5,'SİNOP · MÖ ~410',1.5],[10,'ATİNA',1.5],[18,'ATİNA · AGORA',1.5],[23,'ATİNA · AKADEMİ',1.5],
  [31,'KORİNT',0.4],[34,'KORİNT · MÖ 336',1.5],[40,'KORİNT · MÖ 323',1.5]];
const Stamp=({text,n}:{text:string;n:number})=>{
  const f=useCurrentFrame();
  const chars=Math.floor(interpolate(f,[8,8+text.length*1.6],[0,text.length],cl));
  const o=interpolate(f,[0,8,n-15,n],[0,1,1,0],cl);
  const bar=interpolate(f,[0,14],[0,1],{...cl,easing:ease});
  return <div style={{position:'absolute',left:70,top:70,opacity:o,display:'flex',alignItems:'center',gap:18}}>
    <div style={{width:6,height:56*bar,background:GOLD,boxShadow:'0 0 12px rgba(222,178,92,.7)'}}/>
    <div style={{fontFamily:A,fontSize:44,letterSpacing:5,color:CREAM,textShadow:'0 3px 14px #000, 0 0 2px #000'}}>
      {text.slice(0,chars)}<span style={{color:GOLD,opacity:f%20<10?1:0}}>{chars<text.length?'▍':''}</span></div>
  </div>;
};

const Hook=({n}:{n:number})=>{ const f=useCurrentFrame(); const o=interpolate(f,[0,6,n-8,n],[0,1,1,0],cl);
  const s=interpolate(f,[0,12],[1.25,1],{...cl,easing:Easing.out(Easing.back(1.5))});
  return <AbsoluteFill style={{justifyContent:'center',alignItems:'center',opacity:o,background:'linear-gradient(rgba(10,13,24,.15), rgba(10,13,24,.55))'}}>
    <div style={{textAlign:'center',transform:`scale(${s})`,marginTop:-80}}>
      <div style={{fontFamily:A,fontSize:96,color:CREAM,letterSpacing:4,textShadow:'0 6px 30px #000'}}>DÜNYANIN EFENDİSİNE</div>
      <div style={{fontFamily:A,fontSize:170,color:GOLD,lineHeight:1.05,textShadow:'0 6px 30px #000'}}>"GÖLGE ETME"</div>
      <div style={{fontFamily:A,fontSize:96,color:CREAM,letterSpacing:4,textShadow:'0 6px 30px #000'}}>DEDİ</div></div></AbsoluteFill>; };

const Title=({n}:{n:number})=>{ const f=useCurrentFrame(); const o=interpolate(f,[0,20,n-20,n],[0,1,1,0],cl);
  const s=interpolate(f,[0,90],[1.1,1],{...cl,easing:Easing.out(Easing.cubic)}); const sp=interpolate(f,[0,90],[40,8],{...cl,easing:Easing.out(Easing.cubic)});
  const line=interpolate(f,[20,60],[0,1],{...cl,easing:ease});
  return <AbsoluteFill style={{justifyContent:'center',alignItems:'center',opacity:o,background:'radial-gradient(circle, rgba(10,13,24,.25), rgba(10,13,24,.8))'}}>
    <div style={{transform:`scale(${s})`,textAlign:'center',marginTop:-140}}>
      <div style={{fontFamily:A,fontSize:200,color:GOLD,letterSpacing:sp,textShadow:'0 6px 30px #000'}}>DİYOJEN</div>
      <div style={{height:3,width:820*line,background:`linear-gradient(90deg, transparent, ${GOLD}, transparent)`,margin:'4px auto 14px'}}/>
      <div style={{fontFamily:C,fontStyle:'italic',fontSize:62,color:CREAM,textShadow:'0 4px 18px #000'}}>Küpte yaşayan, İskender'i kovan filozof</div></div></AbsoluteFill>; };

const QUOTES:[number,string,string,number][]=[[7,'Ben de onları orada kalmaya mahkûm ettim.','DİYOJEN · SİNOPLULARA',6.9],
  [19,'İnsan arıyorum.','DİYOJEN · ATİNA ÇARŞISI',3.0],[28,'Çıldırmış Sokrates.','PLATON · DİYOJEN İÇİN',2.2],
  [30,'Beni şu adama satın. Onun bir efendiye ihtiyacı var.','DİYOJEN · GİRİT KÖLE PAZARI',9.0],
  [36,'Gölge etme, başka ihsan istemem.','DİYOJEN · BÜYÜK İSKENDER\'E',3.0],[47,'Dünya vatandaşıyım.','DİYOJEN',2.8]];
const Quote=({text,by,n}:{text:string;by:string;n:number})=>{ const f=useCurrentFrame(); const o=interpolate(f,[0,15,n-15,n],[0,1,1,0],cl);
  const words=text.split(' '); const big=text.length<26;
  return <AbsoluteFill style={{justifyContent:'center',alignItems:'center',opacity:o}}>
    <div style={{textAlign:'center',maxWidth:1500,marginTop:-120,position:'relative'}}>
      <div style={{fontFamily:C,fontSize:170,color:GOLD,lineHeight:0.6}}>“</div>
      <div style={{fontFamily:C,fontStyle:'italic',fontSize:big?120:84,color:CREAM,lineHeight:1.15,textShadow:'0 4px 20px #000'}}>
        {words.map((w,i)=>{const a=interpolate(f,[8+i*5,20+i*5],[0,1],cl); return <span key={i} style={{opacity:a,display:'inline-block',transform:`translateY(${(1-a)*16}px)`,marginRight:22}}>{w}</span>;})}</div>
      <div style={{fontFamily:A,fontSize:38,color:GOLD,letterSpacing:6,marginTop:26,opacity:interpolate(f,[30+words.length*5,45+words.length*5],[0,1],cl)}}>{by}</div></div></AbsoluteFill>; };

const EndCard=()=>{ const f=useCurrentFrame(); const o=interpolate(f,[0,20],[0,1],cl);
  const pop=interpolate(f,[30,40,46],[0,1.12,1],cl);
  return <AbsoluteFill style={{justifyContent:'center',alignItems:'center',opacity:o,background:'radial-gradient(circle, rgba(10,13,24,.4), rgba(10,13,24,.92))'}}>
    <div style={{textAlign:'center',marginTop:-140}}>
      <div style={{fontFamily:A,fontSize:150,color:GOLD,letterSpacing:8}}>BALDIRAN</div>
      <div style={{fontFamily:C,fontStyle:'italic',fontSize:52,color:CREAM}}>Felsefe ve tarih, sorgulayarak.</div>
      <div style={{display:'inline-block',marginTop:30,transform:`scale(${pop})`,fontFamily:F,fontWeight:700,fontSize:40,color:NAVY,background:GOLD,padding:'12px 38px',borderRadius:99}}>ABONE OL</div></div></AbsoluteFill>; };

// ---------- Altyazı ----------
function chunks(line:{t:number;d:number;text:string}){
  const words=line.text.split(' '); const out:string[]=[]; let cur='';
  for(const w of words){ if((cur+' '+w).trim().length>46 && cur){out.push(cur.trim()); cur=w;} else cur+=' '+w; }
  if(cur.trim()) out.push(cur.trim());
  const total=out.reduce((a,b)=>a+b.length,0); let acc=line.t;
  return out.map(c=>{const d=line.d*c.length/total; const r={t:acc,d,text:c}; acc+=d; return r;});
}
// Alıntı kartı ya da tam ekran kod kartı varken altyazı gizlenir (yazı üst üste binmesin).
const HIDE:[number,number][]=[[LINES[0].t,LINES[0].t+LINES[0].d],
  ...QUOTES.map(([li,,,off])=>[LINES[li].t+off-0.2,LINES[li].t+LINES[li].d] as [number,number])];
const CAPS=LINES.flatMap(chunks).filter(c=>!HIDE.some(([a,b])=>c.t>=a-0.05&&c.t<b));
const Caption=({text,n}:{text:string;n:number})=>{ const f=useCurrentFrame(); const e=Math.min(4,Math.floor((n-6)/2)); const o=interpolate(f,[0,5,Math.max(6,n-e),Math.max(7,n)],[0,1,1,0],cl);
  const y=interpolate(f,[0,6],[10,0],cl);
  return <div style={{position:'absolute',bottom:64,left:0,right:0,textAlign:'center',opacity:o,transform:`translateY(${y}px)`}}>
    <span style={{fontFamily:F,fontWeight:600,fontSize:48,color:CREAM,background:'rgba(10,13,24,.66)',padding:'8px 22px',borderRadius:10}}>{text}</span></div>; };

const NOISE=`url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='220' height='220'><filter id='n'><feTurbulence type='fractalNoise' baseFrequency='.9' numOctaves='2' stitchTiles='stitch'/><feColorMatrix values='0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  0 0 0 .9 0'/></filter><rect width='100%' height='100%' filter='url(%23n)'/></svg>")`;
const Grain=()=>{ const f=Math.floor(useCurrentFrame()/2);
  return <AbsoluteFill style={{backgroundImage:NOISE,backgroundPosition:`${Math.floor(random('x'+f)*220)}px ${Math.floor(random('y'+f)*220)}px`,opacity:.07,mixBlendMode:'overlay'}}/>; };

const Progress=()=>{ const t=useCurrentFrame()/FPS;
  const starts=CH_LINES.map(c=>LINES[c].t); const ends=[...starts.slice(1),END];
  return <div style={{position:'absolute',top:0,left:0,right:0,height:6,display:'flex',gap:4,opacity:.9}}>
    <div style={{flex:starts[0],background:'rgba(239,230,212,.18)',position:'relative'}}><div style={{position:'absolute',inset:0,width:`${Math.min(1,t/starts[0])*100}%`,background:GOLD}}/></div>
    {starts.map((s,i)=>{const p=Math.max(0,Math.min(1,(t-s)/(ends[i]-s)));
      return <div key={i} style={{flex:ends[i]-s,background:'rgba(239,230,212,.18)',position:'relative'}}><div style={{position:'absolute',inset:0,width:`${p*100}%`,background:GOLD}}/></div>;})}
  </div>; };

const L49=LINES[49]; const END_T=L49.t+L49.d*0.49;
export const DIYOJEN_END_CARD_T=END_T;

export const DiyojenUzun=()=>{
  return <AbsoluteFill style={{background:NAVY}}>
    {GROUPS.map((g,i)=>{const pre=g.trans==='first'?0:(g.trans==='chapter'?0.2:0.45); const s=Math.max(0,g.t-pre);
      const e=i<GROUPS.length-1?GROUPS[i+1].t+0.6:END; const n=Math.round((e-s)*FPS);
      return <Sequence key={i} name={`Sahne ${i+1} (${g.img??g.code}, ${g.trans})`} from={Math.round(s*FPS)} durationInFrames={n}><Scene g={g} n={n}/></Sequence>;})}
    <AbsoluteFill style={{background:'radial-gradient(ellipse at center, rgba(0,0,0,0) 55%, rgba(6,8,16,.78) 100%)'}}/>
    <Grain/>
    {GROUPS.filter(g=>g.img).map((g,i)=>{const s=g.t+0.3; const n=Math.round((g.end-s-0.2)*FPS);
      return n>70?<Sequence key={'cr'+i} name={`Künye: ${g.img}`} from={Math.round(s*FPS)} durationInFrames={n}><Credit text={ART[g.img!].credit} n={n}/></Sequence>:null;})}
    {STAMPS.map(([li,txt,off])=>{const n=Math.round(Math.min(5.5,LINES[li].d+1)*FPS);
      return <Sequence key={'st'+li} name={`Damga: ${txt}`} from={Math.round((LINES[li].t+off)*FPS)} durationInFrames={n}><Stamp text={txt} n={n}/></Sequence>;})}
    {CH_LINES.map((li,k)=><Sequence key={'ch'+li} name={`Bölüm ${CH_TITLES[k][0]}`} from={Math.round((LINES[li].t-3.0)*FPS)} durationInFrames={130}><ChapterCard num={CH_TITLES[k][0]} title={CH_TITLES[k][1]}/></Sequence>)}
    <Sequence name="Kanca" from={0} durationInFrames={Math.round((LINES[0].t+LINES[0].d+0.3)*FPS)}><Hook n={Math.round((LINES[0].t+LINES[0].d+0.3)*FPS)}/></Sequence>
    <Sequence name="Başlık" from={Math.round(LINES[3].t*FPS)} durationInFrames={Math.round(LINES[3].d*FPS)}><Title n={Math.round(LINES[3].d*FPS)}/></Sequence>
    {QUOTES.map(([li,txt,by,off])=>{const s=LINES[li].t+off; const n=Math.round((LINES[li].t+LINES[li].d+0.4-s)*FPS);
      return <Sequence key={'q'+li} name={`Alıntı: ${txt}`} from={Math.round(s*FPS)} durationInFrames={n}><Quote text={txt} by={by} n={n}/></Sequence>;})}
    <Sequence name="Kapanış" from={Math.round(END_T*FPS)}><EndCard/></Sequence>
    {CAPS.filter(c=>c.t<END_T).map((c,i)=>{const n=Math.max(14,Math.round(c.d*FPS)); return <Sequence key={'c'+i} from={Math.round(c.t*FPS)} durationInFrames={n} layout="none"><Caption text={c.text} n={n}/></Sequence>;})}
    <Audio src={staticFile('dy/voice.mp3')}/>
    {/* Müzik render'dan sonra ffmpeg ile eklenir (public/dy/music-mix: anlatı altında ~0.14, kapanışta ~0.32). */}
    <Progress/>
  </AbsoluteFill>;
};
