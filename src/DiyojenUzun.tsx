// Diyojen uzun video v2 (9 Ara 2026) — "Diyojen haklı mıydı?" · karma stil: kamu malı tablolar + parşömen üstüne mürekkep çizimler.
// Ses: public/dy/voice.mp3 (Doga, 48 satır, sıkı aralıklı) · zamanlama src/dy.json · efektler public/dy/sfx/ (kodla sentezlendi).
// Harita: src/dymap.json. Müzik render'dan sonra ffmpeg ile eklenir.
import React from 'react';
import {AbsoluteFill, Audio, Img, interpolate, Sequence, staticFile, useCurrentFrame, Easing, random} from 'remotion';
import data from './dy.json';
import map from './dymap.json';
import {A,C,F} from './kit';

const GOLD='#deb25c', CREAM='#efe6d4', NAVY='#0e1220';
const INK='#2a2017', OCH='#9a6b22', RUST='#9b2f1f', LAND='#d6c08f';
const FPS=30;
const END=data.end;
export const DIYOJEN_UZUN_FRAMES=Math.round(END*FPS);
const cl={extrapolateLeft:'clamp' as const, extrapolateRight:'clamp' as const};
const ease=Easing.bezier(0.65,0,0.35,1);
const LINES=(data.lines as number[][]).map(([t,d],i)=>({t,d,text:(data.cap as string[])[i]}));
const CH_LINES=data.chapters as number[];
const CH_TITLES:[string,string][]=[['I','Sahte para'],['II','Küpteki adam'],['III','Gündüz fener'],['IV','Platon\'un tavuğu'],
  ['V','Köle pazarı'],['VI','Gölge etme'],['VII','Köpeğin mezarı'],['VIII','Hüküm']];
const at=(i:number,s=0)=>LINES[i].t+s;           // satır i başlangıcı + s saniye (kelime zamanları whisper'dan)
const ap=(T:number,a:number,d=0.45)=>interpolate(T,[a,a+d],[0,1],{...cl,easing:Easing.out(Easing.cubic)});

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

type Shot={line:number;off?:number;trans?:'fade'|'zoom';img?:string;fx?:number;fy?:number;s0?:number;s1?:number;code?:string;dark?:number};
const SHOTS:Shot[]=[
  {line:0,img:'ger',fx:.46,fy:.5,s0:1.35,s1:1.15},
  {line:1,img:'ger',fx:.7,fy:.7,s0:1.05,s1:1.25},
  {line:2,img:'ass',fx:.25,fy:.4,s0:1.1,s1:1.3},
  {line:3,img:'ath',fx:.5,fy:.5,s0:1.0,s1:1.12,dark:.45},
  {line:4,code:'question'},
  {line:5,code:'mapSinop'},
  {line:6,code:'coin'},
  {line:7,code:'oracle'},
  {line:8,code:'values'},
  {line:9,code:'feed'},
  {line:10,code:'bize1'},
  {line:11,code:'mapAtina'},
  {line:12,code:'pithos'},
  {line:13,img:'ger',fx:.4,fy:.45,s0:1.0,s1:1.3},
  {line:14,code:'shop'},
  {line:15,img:'pre',fx:.5,fy:.45,s0:1.05,s1:1.2},
  {line:16,code:'itiraz1'},
  {line:17,img:'war',fx:.5,fy:.4,s0:1.0,s1:1.12,dark:.3},
  {line:18,img:'mol',fx:.35,fy:.6,s0:1.05,s1:1.3},
  {line:19,img:'ass',fx:.2,fy:.4,s0:1.2,s1:1.3,dark:.55},
  {line:20,img:'mol',fx:.75,fy:.4,s0:1.2,s1:1.45},
  {line:21,img:'ath',fx:.56,fy:.68,s0:2.0,s1:2.5,dark:.2},
  {line:22,code:'viral'},
  {line:23,code:'bize2'},
  {line:24,img:'ath',fx:.48,fy:.42,s0:1.9,s1:2.3},
  {line:24,off:4.9,trans:'zoom',code:'define'},
  {line:27,code:'twoways'},
  {line:28,code:'bize3'},
  {line:29,code:'mapSea'},
  {line:30,img:'war',fx:.5,fy:.4,s0:1.0,s1:1.1,dark:.5},
  {line:31,img:'gro',fx:.5,fy:.72,s0:1.0,s1:1.15},
  {line:32,code:'chain'},
  {line:33,code:'itiraz2'},
  {line:34,code:'scale'},
  {line:35,img:'loeb',fx:.5,fy:.55,s0:1.0,s1:1.12},
  {line:36,img:'cra',fx:.45,fy:.4,s0:1.05,s1:1.25},
  {line:37,img:'cra',fx:.8,fy:.62,s0:1.5,s1:1.7,dark:.5},
  {line:38,img:'met',fx:.5,fy:.42,s0:1.25,s1:1.4,dark:.35},
  {line:39,code:'versus'},
  {line:40,code:'notify'},
  {line:41,img:'ger',fx:.5,fy:.5,s0:1.2,s1:1.0,dark:.35},
  {line:42,code:'tomb'},
  {line:43,img:'war',fx:.5,fy:.4,s0:1.15,s1:1.0},
  {line:44,code:'hukum'},
  {line:45,code:'tree'},
  {line:46,code:'mirror'},
  {line:47,img:'mol',fx:.4,fy:.6,s0:1.1,s1:1.3,dark:.35},
];

type Trans='fade'|'wipe'|'zoom'|'push'|'chapter'|'first';
type Group=Shot&{t:number;end:number;trans:Trans};
const GROUPS:Group[]=(()=>{
  const cycle:Trans[]=['fade','wipe','zoom','push']; let k=0;
  const T=(x:Shot)=>LINES[x.line].t+(x.off??0);
  return SHOTS.map((s,i)=>({...s,t:T(s),end:i<SHOTS.length-1?T(SHOTS[i+1]):END,
    trans:(i===0?'first':s.trans?s.trans:CH_LINES.includes(s.line)&&!s.off?'chapter':cycle[(k++)%cycle.length]) as Trans}));
})();
const PRE=(g:Group)=>g.trans==='first'?0:g.trans==='chapter'?1.4:0.4;   // sahne, satırdan bu kadar önce başlar
const TIN=20;

// ---------- Doku ve tablolar ----------
const NOISE=`url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='220' height='220'><filter id='n'><feTurbulence type='fractalNoise' baseFrequency='.9' numOctaves='2' stitchTiles='stitch'/><feColorMatrix values='0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  0 0 0 .9 0'/></filter><rect width='100%' height='100%' filter='url(%23n)'/></svg>")`;
const FIBER=`url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='600' height='600'><filter id='p'><feTurbulence type='fractalNoise' baseFrequency='.012 .04' numOctaves='4' seed='3'/><feColorMatrix values='0 0 0 0 .45  0 0 0 0 .3  0 0 0 0 .12  0 0 0 .55 0'/></filter><rect width='100%' height='100%' filter='url(%23p)'/></svg>")`;

// Dans eden toz zerreleri + titreyen sıcak ışık (tablolara canlılık).
const Dust=({seed}:{seed:number})=>{ const f=useCurrentFrame();
  return <AbsoluteFill style={{pointerEvents:'none'}}>
    {Array.from({length:26}).map((_,i)=>{const r=(k:string)=>random(`${seed}-${i}-${k}`);
      const x=(r('x')*1920+f*(0.25+r('v')*0.6)+Math.sin(f/50+r('p')*6)*30)%1960-20, y=(r('y')*1080-f*(0.15+r('w')*0.35)+2000)%1100-10;
      const s=1.5+r('s')*3.5, o=(0.15+0.35*r('o'))*(0.6+0.4*Math.sin(f/20+r('q')*9));
      return <div key={i} style={{position:'absolute',left:x,top:y,width:s,height:s,borderRadius:99,background:'#fff3d6',opacity:o,filter:'blur(1px)'}}/>;})}
  </AbsoluteFill>; };
const Flicker=()=>{ const f=useCurrentFrame(); const o=0.10+0.05*Math.sin(f/7)+0.03*Math.sin(f/2.3);
  return <AbsoluteFill style={{background:'radial-gradient(ellipse at 40% 35%, rgba(255,190,110,.9), rgba(255,170,80,0) 60%)',opacity:o,mixBlendMode:'soft-light'}}/>; };

const Painting=({g,p}:{g:Group;p:number})=>{
  const f=useCurrentFrame();
  const s=(g.s0??1)+((g.s1??1)-(g.s0??1))*p; const fx=(g.fx??.5)*100, fy=(g.fy??.5)*100;
  const fit=ART[g.img!].fit; const src=staticFile(`dy/${g.img}.jpg`);
  const rot=Math.sin(f/140)*0.25;
  return <AbsoluteFill style={{overflow:'hidden'}}>
    {fit?<AbsoluteFill><Img src={src} style={{width:'100%',height:'100%',objectFit:'cover',filter:'blur(40px) brightness(.45)',transform:'scale(1.2)'}}/></AbsoluteFill>:null}
    <AbsoluteFill><Img src={src} style={{width:'100%',height:'100%',objectFit:fit?'contain':'cover',objectPosition:`${fx}% ${fy}%`,transformOrigin:`${fx}% ${fy}%`,transform:`scale(${s}) rotate(${rot}deg)`}}/></AbsoluteFill>
    <Flicker/>
    {g.dark?<AbsoluteFill style={{background:`rgba(10,13,24,${g.dark})`}}/>:null}
    <Dust seed={g.line}/>
  </AbsoluteFill>;
};

// Parşömen zemin: sıcak kağıt, lif dokusu, kenar kararması, lekeler.
const Parch=({children,seed=1}:{children?:React.ReactNode;seed?:number})=>{ const f=useCurrentFrame();
  return <AbsoluteFill style={{background:'radial-gradient(ellipse at 50% 42%, #f3e8cf 0%, #e6d4ad 55%, #c4a674 100%)'}}>
    <AbsoluteFill style={{backgroundImage:FIBER,opacity:.55,mixBlendMode:'multiply'}}/>
    <AbsoluteFill style={{background:`radial-gradient(circle at ${20+seed*13%60}% ${70-seed*7%40}%, rgba(140,95,40,.16), transparent 22%), radial-gradient(circle at ${80-seed*11%50}% ${25+seed*5%30}%, rgba(140,95,40,.12), transparent 18%)`}}/>
    <AbsoluteFill style={{transform:`translate(${Math.sin(f/90)*4}px, ${Math.cos(f/110)*3}px)`}}>{children}</AbsoluteFill>
    <AbsoluteFill style={{background:'radial-gradient(ellipse at center, transparent 55%, rgba(70,45,15,.45) 100%)'}}/>
  </AbsoluteFill>; };

// Kelime kelime mürekkeple beliren yazı.
const Ink=({text,a,T,size=84,color=INK,font=C,italic=true,step=0.09,style}:{text:string;a:number;T:number;size?:number;color?:string;font?:string;italic?:boolean;step?:number;style?:React.CSSProperties})=>
  <div style={{fontFamily:font,fontStyle:italic?'italic':'normal',fontSize:size,color,lineHeight:1.18,...style}}>
    {text.split(' ').map((w,i)=>{const o=ap(T,a+i*step,0.35); return <span key={i} style={{display:'inline-block',marginRight:size*0.24,opacity:o,filter:`blur(${(1-o)*6}px)`,transform:`translateY(${(1-o)*14}px)`}}>{w}</span>;})}
  </div>;
// Çizilerek beliren yol (mürekkep kalemi).
const Draw=({d,p,w=5,c=INK,fill='none',op=1}:{d:string;p:number;w?:number;c?:string;fill?:string;op?:number})=>
  <path d={d} pathLength={1} strokeDasharray="1" strokeDashoffset={1-p} stroke={c} strokeWidth={w} fill={fill} strokeLinecap="round" strokeLinejoin="round" opacity={op}/>;
const Label=({text,a,T,color=OCH}:{text:string;a:number;T:number;color?:string})=>{ const o=ap(T,a);
  return <div style={{display:'flex',alignItems:'center',justifyContent:'center',gap:20,opacity:o,marginBottom:26}}>
    <div style={{height:3,width:120*o,background:color}}/><div style={{fontFamily:A,fontSize:40,letterSpacing:10,color}}>{text}</div><div style={{height:3,width:120*o,background:color}}/></div>; };
const RedStamp=({text,a,T,rot=-7,size=70}:{text:string;a:number;T:number;rot?:number;size?:number})=>{ const o=ap(T,a,0.12); const s=interpolate(T,[a,a+0.12,a+0.22],[1.8,0.94,1],cl);
  return <div style={{display:'inline-block',opacity:o*0.92,transform:`rotate(${rot}deg) scale(${s})`,border:`7px solid ${RUST}`,color:RUST,fontFamily:A,fontSize:size,letterSpacing:6,padding:'4px 30px',borderRadius:8,mixBlendMode:'multiply'}}>{text}</div>; };

type CP={n:number;t0:number};
const useT=(t0:number)=>t0+useCurrentFrame()/FPS;
const Center=({children,top=-110}:{children:React.ReactNode;top?:number})=><AbsoluteFill style={{justifyContent:'center',alignItems:'center'}}><div style={{textAlign:'center',marginTop:top,maxWidth:1560,position:'relative'}}>{children}</div></AbsoluteFill>;

// Bizim yorumumuz / itiraz / hüküm kartı
type Item=[string,number,{size?:number;color?:string;italic?:boolean;font?:string}?];
const Card=({t0,label,kind,items}:{t0:number;label:string;kind:'bize'|'itiraz'|'hukum'|'soru';items:Item[]})=>{ const T=useT(t0);
  return <Parch seed={items[0][1]|0}><Center>
    {kind==='itiraz'?<div style={{marginBottom:34}}><RedStamp text={label} a={t0+0.5} T={T}/></div>:<Label text={label} a={t0+0.2} T={T} color={kind==='hukum'?RUST:OCH}/>}
    {items.map(([tx,a,o],i)=><Ink key={i} text={tx} a={a} T={T} size={o?.size??84} color={o?.color??INK} italic={o?.italic??true} font={o?.font??C} style={{marginTop:i?14:0}}/>)}
  </Center></Parch>; };

// ---------- Kod sahneleri ----------
const pt=(k:string)=>(map.pts as Record<string,number[]>)[k];
const MapScene=({n,kind}:{n:number;kind:'sinop'|'atina'|'sea'})=>{
  const f=useCurrentFrame(); const T=f/FPS;
  const cam={sinop:{c:pt('Sinop'),s0:2.2,s1:1.6},atina:{c:[1000,420],s0:1.25,s1:1.1},sea:{c:[640,700],s0:1.55,s1:1.75}}[kind];
  const s=interpolate(f,[0,n],[cam.s0,cam.s1],{...cl,easing:Easing.inOut(Easing.quad)});
  const route:string[]={sinop:[],atina:['Sinop','Istanbul','Canakkale','Atina'],sea:['Atina','Egine','Iraklion','Korint']}[kind];
  const P=route.map(pt);
  let d=''; if(P.length){ d=`M${P[0][0]} ${P[0][1]}`; for(let i=1;i<P.length;i++){const a=P[i-1],b=P[i]; const mx=(a[0]+b[0])/2+(b[1]-a[1])*.18, my=(a[1]+b[1])/2-(b[0]-a[0])*.18; d+=` Q${mx} ${my} ${b[0]} ${b[1]}`;} }
  const prog=interpolate(T,[1.6,kind==='sea'?7.5:6.4],[0,1],{...cl,easing:Easing.inOut(Easing.cubic)});
  const cities:string[]={sinop:['Sinop'],atina:['Sinop','Atina'],sea:['Atina','Egine','Girit','Korint']}[kind];
  const times:number[]={sinop:[1.6],atina:[1.4,6.4],sea:[1.5,3.4,5.6,7.5]}[kind];
  const labels:[string,string][]= [['Karadeniz','KARADENİZ'],['Ege','EGE DENİZİ'],['Akdeniz','AKDENİZ'],['Anadolu','ANADOLU'],['Yunanistan','YUNANİSTAN']];
  const inv=1/s; const land=ap(T,0,1.2); const mid=`rm-${kind}`;
  return <Parch seed={7}><AbsoluteFill style={{transform:`translateY(${kind==='sea'?-170:0}px) scale(${s})`,transformOrigin:`${cam.c[0]}px ${cam.c[1]}px`}}>
    <svg width={1920} height={1080} viewBox="0 0 1920 1080">
      <defs><pattern id="grid" width="80" height="80" patternUnits="userSpaceOnUse"><path d="M80 0H0V80" fill="none" stroke="rgba(42,32,23,.07)" strokeWidth="1"/></pattern>
        {d?<mask id={mid}><path d={d} pathLength={1} fill="none" stroke="#fff" strokeWidth={16*inv} strokeDasharray="1" strokeDashoffset={1-prog}/></mask>:null}</defs>
      <rect width="1920" height="1080" fill="url(#grid)"/>
      <path d={map.d} fill={LAND} fillOpacity={0.85*land} stroke={INK} strokeOpacity={0.7*land} strokeWidth={1.6*inv}/>
      {labels.map(([k,t])=>{const p=pt(k); return <text key={k} x={p[0]} y={p[1]} textAnchor="middle" fontFamily={C} fontStyle="italic" fontSize={30*inv} fill="rgba(42,32,23,.45)" letterSpacing={6*inv}>{t}</text>;})}
      {d?<path d={d} fill="none" stroke={RUST} strokeWidth={5*inv} strokeDasharray={`${14*inv} ${10*inv}`} strokeLinecap="round" mask={`url(#${mid})`}/>:null}
      {cities.map((k,i)=>{const p=pt(k); const a=ap(T,times[i]); const pulse=1+0.35*Math.sin(f/8);
        const dx=k==='Korint'?-14:k==='Egine'?-10:14, dy=k==='Egine'?36:k==='Korint'?-14:-14, anc=(k==='Korint'||k==='Egine')?'end':'start';
        return <g key={k} opacity={a}><circle cx={p[0]} cy={p[1]} r={14*pulse*inv} fill="none" stroke={RUST} strokeWidth={2*inv} opacity={.6}/>
          <circle cx={p[0]} cy={p[1]} r={7*inv} fill={RUST}/>
          <text x={p[0]+dx*inv} y={p[1]+dy*inv} textAnchor={anc} fontFamily={A} fontSize={40*inv} fill={INK} letterSpacing={3*inv} stroke="rgba(243,232,207,.85)" strokeWidth={6*inv} style={{paintOrder:'stroke'}}>{(k==='Girit'?'GİRİT':k.toLocaleUpperCase('tr'))}</text></g>;})}
    </svg></AbsoluteFill>
    {kind==='sea'?<div style={{position:'absolute',left:90,top:150,opacity:ap(T,3.0)*interpolate(f,[n-15,n],[1,0],cl),fontFamily:F,fontWeight:700,fontSize:38,color:'#f3e8cf',background:RUST,padding:'10px 24px',borderRadius:8}}>Korsan baskını · Girit'te köle pazarı</div>:null}
  </Parch>;
};

const CoinSVG=({size=420,crack=0,label,id='cg'}:{size?:number;crack?:number;label?:string;id?:string})=>
  <svg width={size} height={size} viewBox="-260 -260 520 520">
    <defs><radialGradient id={id} cx="40%" cy="35%"><stop offset="0" stopColor="#f3d28a"/><stop offset=".7" stopColor="#c8953f"/><stop offset="1" stopColor="#8a6224"/></radialGradient></defs>
    <g transform={`translate(${-crack*24} ${crack*10}) rotate(${-crack*9})`}>
      <circle r={230} fill={`url(#${id})`} stroke="#6e4c17" strokeWidth={10}/>
      <circle r={195} fill="none" stroke="#7a561c" strokeWidth={4} strokeDasharray="6 10"/>
      {label?<text y={28} textAnchor="middle" fontFamily={A} fontSize={92} fill="#5e3f12" letterSpacing={2}>{label}</text>:<>
        <path d="M-110 -20 Q-60 -90 0 -40 Q60 -90 110 -20 Q60 -40 20 0 L0 60 L-20 0 Q-60 -40 -110 -20Z" fill="#7a561c" opacity={.85}/>
        <path d="M-90 90 Q-40 50 20 80 Q70 100 100 70 Q80 120 20 118 Q-40 118 -90 90Z" fill="#7a561c" opacity={.85}/>
        <text y={-130} textAnchor="middle" fontFamily={C} fontSize={44} fill="#6e4c17" fontWeight={700}>ΣΙΝΩ</text></>}
    </g>
    {crack>0?<path d="M10 -235 L-20 -90 L25 -10 L-15 80 L15 235" stroke={INK} strokeWidth={10} pathLength={1} strokeDasharray="1" strokeDashoffset={1-crack} fill="none"/>:null}
  </svg>;

const Coin=({t0}:CP)=>{ const T=useT(t0); const f=useCurrentFrame();
  const appear=interpolate(f,[0,20],[0,1],{...cl,easing:Easing.out(Easing.back(1.4))});
  const rot=interpolate(f,[0,40],[-90,0],{...cl,easing:Easing.out(Easing.cubic)});
  const scratch=interpolate(T,[at(6,3.2),at(6,4.4)],[0,1],cl);
  return <Parch seed={2}><Center top={-150}>
    <div style={{transform:`scale(${appear}) rotateY(${rot}deg)`,display:'inline-block',filter:'drop-shadow(0 18px 22px rgba(60,35,10,.45))',position:'relative'}}>
      <CoinSVG id="cg0"/>
      <svg width={420} height={420} viewBox="-260 -260 520 520" style={{position:'absolute',left:0,top:0}}><Draw d="M-160 -120 L150 110 M-140 60 L120 -150" p={scratch} w={16} c={RUST}/></svg></div>
    <Ink text="Sahte para suçlaması" a={at(6,1.5)} T={T} size={64} italic={false} font={A} color={INK}/>
    <div style={{marginTop:14}}><RedStamp text="SÜRGÜN" a={at(6,5.6)} T={T} size={62}/></div>
  </Center></Parch>; };

const Oracle=({t0}:CP)=>{ const T=useT(t0); const f=useCurrentFrame(); const p=ap(T,t0+0.2,2.2);
  return <Parch seed={3}><AbsoluteFill>
    <svg width={1920} height={1080} style={{position:'absolute'}}>
      {Array.from({length:22}).map((_,i)=>{const a=i/22*Math.PI*2+f/260; return <line key={i} x1={960} y1={390} x2={960+Math.cos(a)*900*p} y2={390+Math.sin(a)*900*p} stroke="rgba(154,107,34,.10)" strokeWidth={18}/>;})}
      <g transform="translate(730 150)">
        <Draw d="M0 110 L230 20 L460 110 Z" p={p} w={6}/>
        <Draw d="M10 118 H450 M10 138 H450" p={ap(T,t0+0.8,1)} w={5}/>
        {[50,140,230,320,410].map((x,i)=><Draw key={x} d={`M${x} 150 V360`} p={ap(T,t0+1+i*0.15,0.7)} w={14} c={OCH}/>)}
        <Draw d="M0 372 H460 M-10 392 H470" p={ap(T,t0+1.8,0.8)} w={6}/>
      </g>
    </svg>
    <div style={{position:'absolute',top:610,width:'100%',textAlign:'center'}}>
      <div style={{fontFamily:A,fontSize:42,letterSpacing:10,color:OCH,opacity:ap(T,t0+0.6)}}>DELFİ KÂHİNİ</div>
      <Ink text={'"Parayı boz."'} a={at(7,4.1)} T={T} size={120} step={0.18}/>
    </div></AbsoluteFill></Parch>; };

const Values=({t0}:CP)=>{ const T=useT(t0); const strike=ap(T,at(8,5.0),0.4);
  const coins:[string,number][]=[['ŞÖHRET',7.94],['SERVET',8.78],['GÖRGÜ',9.78]];
  return <Parch seed={4}><Center top={-130}>
    <div style={{display:'flex',justifyContent:'center',alignItems:'baseline',gap:30,position:'relative'}}>
      <div style={{position:'relative'}}><Ink text="madeni para" a={at(8,3.6)} T={T} size={78} color="#6b5a45"/>
        <div style={{position:'absolute',left:0,top:'52%',height:7,width:`${strike*100}%`,background:RUST}}/></div>
      <Ink text="değil →" a={at(8,5.0)} T={T} size={60} italic={false} font={A} color={RUST}/>
      <Ink text="sahte değerler" a={at(8,5.8)} T={T} size={78}/>
    </div>
    <div style={{display:'flex',justifyContent:'center',gap:70,marginTop:46}}>
      {coins.map(([w,s],i)=>{const a=at(8,s); const o=ap(T,a,0.18); const k=ap(T,a+0.45,0.35);
        return <div key={w} style={{opacity:o,transform:`scale(${interpolate(T,[a,a+0.18,a+0.3],[1.5,.95,1],cl)})`,filter:'drop-shadow(0 14px 16px rgba(60,35,10,.4))'}}><CoinSVG size={300} label={w} crack={k} id={`cv${i}`}/></div>;})}
    </div>
  </Center></Parch>; };

const Feed=({t0}:CP)=>{ const T=useT(t0);
  const items:[string,string,number,number][]=[['♥','BEĞENİ',2.92,12480],['◉','TAKİPÇİ',4.02,98300],['®','MARKA',5.02,0],['★','UNVAN',5.9,0]];
  const q=ap(T,at(9,8.6));
  return <Parch seed={5}><Center top={-120}>
    <Ink text="Bizim paramız ne?" a={at(9,0.6)} T={T} size={92}/>
    <div style={{display:'flex',justifyContent:'center',gap:44,marginTop:50}}>
      {items.map(([ic,name,s,cnt],i)=>{const a=at(9,s); const o=ap(T,a,0.2); const c=Math.floor(cnt*interpolate(T,[a,a+2.5],[0,1],{...cl,easing:Easing.out(Easing.cubic)}));
        return <div key={name} style={{opacity:o,transform:`translateY(${(1-o)*30}px) rotate(${(i-1.5)*2}deg)`,width:290,padding:'28px 0',background:'rgba(255,250,238,.75)',border:`3px solid ${INK}`,borderRadius:20,boxShadow:'0 14px 26px rgba(60,35,10,.3)',position:'relative'}}>
          <div style={{fontSize:86,color:RUST,lineHeight:1}}>{ic}</div>
          <div style={{fontFamily:A,fontSize:46,color:INK,letterSpacing:3,marginTop:8}}>{name}</div>
          <div style={{fontFamily:F,fontWeight:700,fontSize:36,color:OCH,height:44}}>{cnt?c.toLocaleString('tr-TR'):''}</div>
          <div style={{position:'absolute',right:-18,top:-22,opacity:q,transform:`scale(${0.6+0.4*q}) rotate(12deg)`,width:70,height:70,borderRadius:99,background:RUST,color:'#f3e8cf',fontFamily:A,fontSize:52,lineHeight:'70px'}}>?</div>
        </div>;})}
    </div>
    <div style={{marginTop:40}}><Ink text="Herkes değer veriyor, kimse sorgulamıyor." a={at(9,7.0)} T={T} size={54} color={OCH}/></div>
  </Center></Parch>; };

const Pithos=({t0}:CP)=>{ const T=useT(t0); const p=ap(T,t0+0.2,2.4); const strike=ap(T,at(12,0.9),0.3);
  return <Parch seed={6}><AbsoluteFill>
    <svg width={1920} height={1080} style={{position:'absolute'}}>
      <g transform="translate(400 150)">
        <Draw d="M90 40 Q60 40 60 70 Q0 140 10 330 Q20 560 200 640 Q380 560 390 330 Q400 140 340 70 Q340 40 310 40 Z" p={p} w={7} fill={`rgba(176,108,54,${0.35*p})`}/>
        <Draw d="M70 60 H330 M40 200 Q200 240 360 200 M30 420 Q200 470 370 420" p={ap(T,t0+1.2,1.2)} w={4} c={OCH}/>
        <Draw d="M520 640 V350 M498 328 a22 22 0 1 0 44 0 a22 22 0 1 0 -44 0 M520 420 L480 520 M520 420 L560 520 M520 640 L490 700 M520 640 L550 700" p={ap(T,at(12,4.1),0.8)} w={5}/>
      </g>
    </svg>
    <div style={{position:'absolute',left:1080,top:220,textAlign:'left'}}>
      <div style={{position:'relative',display:'inline-block'}}><Ink text="fıçı" a={at(12,0.4)} T={T} size={90} color="#6b5a45"/>
        <div style={{position:'absolute',left:-6,top:'55%',height:8,width:`${strike*110}%`,background:RUST,transform:'rotate(-4deg)'}}/></div>
      <Ink text="pithos" a={at(12,1.8)} T={T} size={130} italic={false} font={A} color={INK}/>
      <Ink text="dev toprak küp" a={at(12,2.1)} T={T} size={64}/>
      <div style={{display:'flex',gap:24,marginTop:24}}>
        <Ink text="· şarap" a={at(12,2.3)} T={T} size={52} color={OCH}/><Ink text="· tahıl" a={at(12,3.1)} T={T} size={52} color={OCH}/></div>
      <Ink text="(insan boyunda)" a={at(12,4.1)} T={T} size={42} color="#6b5a45"/>
    </div></AbsoluteFill></Parch>; };

const Shop=({t0}:CP)=>{ const T=useT(t0); const tag=ap(T,at(14,4.1),0.3);
  const chips:[string,number][]=[['beyaz kupa',7.6],['keten çanta',8.0],['ahşap tepsi',8.5],['“az eşya” kitabı',9.0]];
  return <Parch seed={8}><Center top={-90}>
    <Ink text="MİNİMALİZM" a={at(14,0.8)} T={T} size={120} italic={false} font={A} style={{letterSpacing:14}}/>
    <div style={{display:'inline-flex',alignItems:'center',gap:30,marginTop:24,opacity:tag,transform:`rotate(-3deg) scale(${0.8+0.2*tag})`}}>
      <svg width={120} height={120} viewBox="0 0 120 120"><Draw d="M20 40 H100 L92 108 H28 Z M42 40 Q42 10 60 10 Q78 10 78 40" p={tag} w={6}/></svg>
      <div style={{background:'#fff6e4',border:`4px solid ${INK}`,borderRadius:'14px 40px 40px 14px',padding:'14px 40px',fontFamily:A,fontSize:54,color:INK,letterSpacing:2}}>SADE YAŞAM SETİ · <span style={{color:RUST}}>4.999 ₺</span></div>
    </div>
    <div style={{display:'flex',justifyContent:'center',gap:20,marginTop:34,flexWrap:'wrap'}}>
      {chips.map(([c,s])=>{const o=ap(T,at(14,s),0.25); return <div key={c} style={{opacity:o,transform:`translateY(${(1-o)*-40}px)`,fontFamily:F,fontWeight:600,fontSize:36,color:INK,border:`3px dashed ${OCH}`,borderRadius:99,padding:'8px 26px',background:'rgba(255,250,238,.6)'}}>+ {c}</div>;})}
    </div>
  </Center></Parch>; };

// Platon'un tanımı ve tavuk (satır 24'ün ortasından 26 sonuna).
const Chicken=({p,f}:{p:number;f:number})=>{ if(p<=0) return null;
  const y=interpolate(p,[0,.6,.8,1],[-700,0,-40,0]); const r=interpolate(p,[0,1],[-40,0]);
  const skin='#e9b9a0', dark='#8a5a44';
  return <svg width={300} height={300} viewBox="-150 -150 300 300" style={{position:'absolute',left:-360,top:40,transform:`translateY(${y}px) rotate(${r+Math.sin(f/6)*2}deg)`,filter:'drop-shadow(0 12px 10px rgba(60,35,10,.35))'}}>
    <ellipse cx={0} cy={20} rx={95} ry={70} fill={skin} stroke={dark} strokeWidth={5}/>
    {[-40,-10,20,50].map((x,i)=><circle key={i} cx={x} cy={10+(i%2)*25} r={4} fill={dark} opacity={.6}/>)}
    <path d="M70 -10 Q95 -70 85 -95" stroke={skin} strokeWidth={26} strokeLinecap="round" fill="none"/>
    <circle cx={88} cy={-100} r={24} fill={skin} stroke={dark} strokeWidth={5}/>
    <circle cx={96} cy={-106} r={4} fill="#1a1a1a"/>
    <path d="M110 -100 L132 -94 L110 -88Z" fill={OCH}/>
    <path d="M80 -124 q6 -14 12 0 q6 -14 12 0" fill={RUST}/>
    <path d="M-25 85 L-35 135 M-35 135 l-14 8 M-35 135 l4 12 M25 85 L30 135 M30 135 l-12 10 M30 135 l12 8" stroke={OCH} strokeWidth={7} strokeLinecap="round" fill="none"/>
  </svg>; };
const Define=({t0}:CP)=>{ const T=useT(t0); const f=useCurrentFrame(); const add=ap(T,at(26,4.1));
  return <Parch seed={9}><Center top={-150}>
    <div style={{textAlign:'left',position:'relative',display:'inline-block'}}>
      <div style={{fontFamily:A,fontSize:40,letterSpacing:10,color:OCH,opacity:ap(T,at(24,5.0)),marginBottom:18}}>PLATON'A GÖRE</div>
      <div style={{display:'flex',alignItems:'baseline',gap:28}}>
        <Ink text="İnsan =" a={at(24,5.1)} T={T} size={104}/><Ink text="iki ayaklı" a={at(24,5.8)} T={T} size={104} color={OCH}/><Ink text="+ tüysüz" a={at(24,6.9)} T={T} size={104} color={OCH}/></div>
      <div style={{marginLeft:286,transform:`translateX(${(1-add)*40}px)`}}><Ink text="+ geniş tırnaklı" a={at(26,4.1)} T={T} size={104} color="#3f6b2f"/></div>
      <Chicken p={interpolate(T,[at(25,6.2),at(25,7.4)],[0,1],cl)} f={f}/>
      <div style={{position:'absolute',right:-40,top:330,opacity:1-add*0.5}}><RedStamp text={"\"İŞTE PLATON'UN İNSANI!\""} a={at(25,7.78)} T={T} size={58} rot={-8}/></div>
    </div></Center></Parch>; };

// Tanım ↔ hayat: kutu çizilir, sonra büyüyen bir çizgi kutuyu kırar.
const TwoWays=({t0}:CP)=>{ const T=useT(t0); const box=ap(T,at(27,4.4),1.2), life=ap(T,at(27,8.0),3.4), crack=ap(T,at(27,11.7),0.3);
  return <Parch seed={10}><AbsoluteFill>
    <div style={{position:'absolute',top:110,width:'100%',textAlign:'center'}}><Ink text="İki düşünme biçimi" a={at(27,1.8)} T={T} size={70}/></div>
    <svg width={1920} height={1080} style={{position:'absolute'}}>
      <g transform={`translate(560 300) rotate(${crack*6} 200 200)`}><Draw d="M0 0 H400 V400 H0 Z" p={box} w={8}/>
        <Draw d="M0 133 H400 M0 266 H400 M133 0 V400 M266 0 V400" p={box} w={3} c={OCH} op={.7}/></g>
      <Draw d="M1500 820 C1380 760 1420 640 1300 600 S1120 520 1060 470 S960 380 900 420 S820 520 760 470 S700 360 700 300" p={life} w={9} c={RUST}/>
      {crack>0?<Draw d="M760 300 L790 380 L770 430 L800 520 L780 600 L810 700" p={crack} w={7}/>:null}
    </svg>
    <div style={{position:'absolute',left:560,top:730,width:400,textAlign:'center',opacity:ap(T,at(27,4.4))}}><div style={{fontFamily:A,fontSize:50,color:INK,letterSpacing:4}}>PLATON</div><div style={{fontFamily:C,fontStyle:'italic',fontSize:40,color:OCH}}>tanımlarla anlamak</div></div>
    <div style={{position:'absolute',left:1260,top:830,width:500,textAlign:'center',opacity:ap(T,at(27,8.0))}}><div style={{fontFamily:A,fontSize:50,color:RUST,letterSpacing:4}}>DİYOJEN</div><div style={{fontFamily:C,fontStyle:'italic',fontSize:40,color:OCH}}>hayat tanıma sığmaz</div></div>
  </AbsoluteFill></Parch>; };

const Chain=({t0}:CP)=>{ const T=useT(t0); const draw=ap(T,t0+0.2,1.4); const brk=ap(T,at(32,2.6),0.6);
  const link=(x:number,i:number)=>{const off=i<4?-brk*60:brk*60; const rot=i===3||i===4?(i===3?-1:1)*brk*25:0; const fall=(i===3||i===4)?brk*90:0;
    return <g key={i} transform={`translate(${x+off} ${540+fall}) rotate(${rot})`}><Draw d={i%2?'M-60 -22 H60 A22 22 0 0 1 60 22 H-60 A22 22 0 0 1 -60 -22 Z':'M-60 -36 H60 A36 36 0 0 1 60 36 H-60 A36 36 0 0 1 -60 -36 Z'} p={draw} w={i%2?14:12} c={i%2?INK:'#4b3a2a'}/></g>;};
  return <Parch seed={11}><AbsoluteFill>
    <svg width={1920} height={1080} style={{position:'absolute',top:-120}}>{Array.from({length:8}).map((_,i)=>link(330+i*180,i))}</svg>
    <div style={{position:'absolute',top:640,width:'100%',textAlign:'center'}}>
      <Ink text="Özgürlük zincirde değil," a={at(32,0.4)} T={T} size={76}/>
      <Ink text="insanın içinde." a={at(32,3.2)} T={T} size={96} color={RUST}/></div>
  </AbsoluteFill></Parch>; };

const Scale=({t0}:CP)=>{ const T=useT(t0); const f=useCurrentFrame(); const d=ap(T,t0+0.2,1.4);
  const L=ap(T,at(34,2.9)), R=ap(T,at(34,4.9)), eq=ap(T,at(34,7.3),1.0);
  const tilt=(L-R)*(1-eq)*-9 + Math.sin(f/18)*0.6*(1-eq);
  return <Parch seed={12}><AbsoluteFill>
    <svg width={1920} height={1080} style={{position:'absolute'}}>
      <Draw d="M960 200 V760 M840 760 H1080 M900 760 L960 700 L1020 760" p={d} w={9}/>
      <g transform={`rotate(${tilt} 960 240)`}>
        <Draw d="M560 240 H1360" p={d} w={9}/>
        <g transform={`rotate(${-tilt} 560 240)`}><Draw d="M560 240 L470 470 M560 240 L650 470 M440 470 Q560 540 680 470 Z" p={d} w={6} fill={`rgba(176,108,54,${0.25*L})`}/></g>
        <g transform={`rotate(${-tilt} 1360 240)`}><Draw d="M1360 240 L1270 470 M1360 240 L1450 470 M1240 470 Q1360 540 1480 470 Z" p={d} w={6} fill={`rgba(176,108,54,${0.25*R})`}/></g>
      </g>
    </svg>
    <div style={{position:'absolute',left:360,top:560,width:400,textAlign:'center',opacity:L,fontFamily:A,fontSize:56,color:INK,letterSpacing:3}}>İÇ ÖZGÜRLÜK</div>
    <div style={{position:'absolute',left:1160,top:560,width:400,textAlign:'center',opacity:R,fontFamily:A,fontSize:56,color:INK,letterSpacing:3}}>DIŞ ÖZGÜRLÜK</div>
    <div style={{position:'absolute',top:800,width:'100%',textAlign:'center'}}><Ink text="İkisi de gerekli." a={at(34,7.3)} T={T} size={88} color={RUST}/></div>
  </AbsoluteFill></Parch>; };

const Versus=({t0}:CP)=>{ const T=useT(t0); const a=ap(T,at(39,0.3)), b=ap(T,at(39,3.2)), q=ap(T,at(39,6.4));
  const Col=({o,title,sub,icon,x}:{o:number;title:string;sub:string;icon:string;x:number})=><div style={{position:'absolute',left:x,top:200,width:640,textAlign:'center',opacity:o,transform:`translateY(${(1-o)*30}px)`}}>
    <svg width={220} height={180} viewBox="0 0 220 180"><Draw d={icon} p={o} w={7}/></svg>
    <div style={{fontFamily:A,fontSize:76,color:INK,letterSpacing:4}}>{title}</div><div style={{fontFamily:C,fontStyle:'italic',fontSize:52,color:OCH}}>{sub}</div></div>;
  return <Parch seed={13}><AbsoluteFill>
    <Col o={a} x={200} title="KRAL" sub="dünyayı istedi" icon="M20 150 H200 L190 60 L150 110 L110 30 L70 110 L30 60 Z"/>
    <div style={{position:'absolute',left:930,top:300,fontFamily:A,fontSize:90,color:RUST,opacity:Math.min(a,b)}}>×</div>
    <Col o={b} x={1080} title="DİYOJEN" sub="hiçbir şey istemedi" icon="M110 20 V40 M80 40 H140 L150 140 H70 Z M90 70 H130 M110 140 V165 M80 165 H140"/>
    <div style={{position:'absolute',top:690,width:'100%',textAlign:'center',opacity:q,transform:`scale(${0.9+0.1*q})`}}><div style={{display:'inline-block',fontFamily:A,fontSize:80,color:'#f3e8cf',background:INK,padding:'12px 44px',borderRadius:12,letterSpacing:3}}>HANGİSİ DAHA ÖZGÜRDÜ?</div></div>
  </AbsoluteFill></Parch>; };

const Notify=({t0}:CP)=>{ const T=useT(t0);
  const notes:[string,string,number][]=[['🔔','3 yeni bildirim',8.4],['🏷️','Sepette %50 indirim!',9.4],['➕','Daha fazlası için dokun…',10.3]];
  const strings=ap(T,at(40,11.7),1.0);
  return <Parch seed={14}><AbsoluteFill>
    <div style={{position:'absolute',left:140,top:250,width:860}}>
      <Ink text="Ne kadar çok istersen," a={at(40,2.1)} T={T} size={72}/>
      <Ink text="o kadar çok bağlanırsın." a={at(40,4.0)} T={T} size={72} color={RUST}/>
    </div>
    <div style={{position:'absolute',left:1080,top:120,width:560,height:820,borderRadius:60,border:`10px solid ${INK}`,background:'rgba(255,250,238,.55)',boxShadow:'0 20px 40px rgba(60,35,10,.35)',opacity:ap(T,at(40,6.0)),overflow:'hidden'}}>
      <div style={{margin:'26px auto 0',width:140,height:22,borderRadius:99,background:INK}}/>
      {notes.map(([ic,tx,s],i)=>{const o=ap(T,at(40,s),0.25); return <div key={i} style={{margin:'26px 28px 0',opacity:o,transform:`translateY(${(1-o)*-60}px)`,background:'#fff',borderRadius:22,padding:'20px 24px',boxShadow:'0 8px 16px rgba(0,0,0,.18)',display:'flex',gap:18,alignItems:'center'}}>
        <div style={{fontSize:44}}>{ic}</div><div style={{fontFamily:F,fontWeight:600,fontSize:34,color:INK,textAlign:'left'}}>{tx}</div></div>;})}
    </div>
    <svg width={1920} height={1080} style={{position:'absolute'}}>{[1180,1360,1540].map((x,i)=><Draw key={x} d={`M${x} 0 V${300+i*110}`} p={strings} w={3} c={INK}/>)}</svg>
    <div style={{position:'absolute',left:140,top:560,width:860}}><Ink text="…ve bizi kolayca yönetiyor." a={at(40,11.7)} T={T} size={64} color={OCH}/></div>
  </AbsoluteFill></Parch>; };

const Tomb=({t0}:CP)=>{ const T=useT(t0); const col=ap(T,at(42,2.9),2.6), dog=ap(T,at(42,7.6),1.0);
  return <Parch seed={15}><AbsoluteFill>
    <svg width={1920} height={1080} style={{position:'absolute'}}>
      <g transform="translate(1100 -20)">
        <Draw d="M-40 930 H240 M-20 900 H220 V930 M-20 900 V930 M30 900 V420 M170 900 V420 M60 900 V420 M140 900 V420 M100 900 V420 M10 420 H190 M0 395 H200 V420 H0 Z" p={col} w={6}/>
        <g opacity={dog}><Draw d="M20 395 L20 330 Q20 300 50 300 L130 300 Q150 300 160 280 L165 240 L175 260 L185 240 L188 280 Q200 300 190 320 L170 330 L170 395 M120 395 V340 M60 395 V340 M20 330 Q0 320 -10 290" p={dog} w={7} fill={`rgba(220,210,190,${0.6*dog})`}/></g>
      </g>
    </svg>
    <div style={{position:'absolute',left:220,top:320,width:760}}>
      <Ink text="Korint · kent kapısı" a={at(42,4.1)} T={T} size={60} color={OCH}/>
      <Ink text="mermer bir sütun," a={at(42,6.0)} T={T} size={76}/>
      <Ink text="üstünde bir köpek" a={at(42,7.6)} T={T} size={76} color={RUST}/>
    </div>
  </AbsoluteFill></Parch>; };

// Soy ağacı: Sokrates → Antistenes → Diyojen → Krates → Zenon → Epiktetos, Marcus Aurelius
const Tree=({t0}:CP)=>{ const T=useT(t0);
  const NODES:[string,string,number][]=[['SOKRATES','sorgulayan',t0+0.6],['ANTİSTENES','erdem yeter',t0+1.1],['DİYOJEN','Kinik',t0+1.6],['KRATES','servetini dağıttı',at(45,3.7)],['ZENON','Stoa\'yı kurdu',at(45,5.0)]];
  const STO:[string,number][]=[['EPİKTETOS',at(45,6.3)],['MARCUS AURELIUS',at(45,7.6)]];
  const X=(i:number)=>270+i*345;
  return <Parch seed={16}><AbsoluteFill>
    <div style={{position:'absolute',top:120,width:'100%',textAlign:'center',fontFamily:A,fontSize:42,letterSpacing:10,color:OCH,opacity:ap(T,t0+0.2)}}>BİR FİKRİN SOYU</div>
    <svg width={1920} height={1080} style={{position:'absolute'}}>
      {NODES.slice(1).map((nd,i)=><Draw key={i} d={`M${X(i)+95} 410 H${X(i+1)-95}`} p={ap(T,nd[2]-0.4,0.6)} w={4} c={INK}/>)}
      {STO.map(([s,tt],i)=><Draw key={s} d={`M${X(4)} 470 Q${X(4)} ${600+i*130} ${X(4)-150} ${600+i*130}`} p={ap(T,tt-0.3,0.6)} w={3} c={OCH}/>)}
    </svg>
    {NODES.map(([name,sub,tt],i)=>{const a=interpolate(T,[tt,tt+0.5],[0,1],{...cl,easing:Easing.out(Easing.back(1.6))}); const hi=name==='DİYOJEN';
      return <div key={name} style={{position:'absolute',left:X(i)-170,top:375,width:340,textAlign:'center',opacity:Math.min(1,a),transform:`scale(${a})`}}>
        <div style={{display:'inline-block',fontFamily:A,fontSize:hi?54:44,letterSpacing:3,color:hi?'#f3e8cf':INK,background:hi?RUST:'rgba(255,250,238,.6)',border:`3px solid ${INK}`,padding:'10px 24px',borderRadius:10}}>{name}</div>
        <div style={{fontFamily:C,fontStyle:'italic',fontSize:32,color:OCH,marginTop:10}}>{sub}</div></div>;})}
    {STO.map(([s,tt],i)=><div key={s} style={{position:'absolute',left:X(4)-570,top:575+i*130,width:400,textAlign:'right',opacity:ap(T,tt),fontFamily:A,fontSize:42,color:INK,letterSpacing:3}}>{s}</div>)}
    <div style={{position:'absolute',top:840,left:0,width:900,textAlign:'center'}}><Ink text="Stoa felsefesi" a={at(45,9.4)} T={T} size={70} color={RUST}/></div>
  </AbsoluteFill></Parch>; };

const Question=({t0}:CP)=>{ const T=useT(t0); const yr=Math.round(2400*interpolate(T,[at(4,1.6),at(4,3.4)],[0,1],{...cl,easing:Easing.out(Easing.cubic)}));
  const swap=ap(T,at(4,5.0),0.5);
  return <Parch seed={17}><AbsoluteFill>
    <Center top={-120}><div style={{opacity:1-swap}}>
      <div style={{fontFamily:A,fontSize:190,color:INK,letterSpacing:4}}>{yr.toLocaleString('tr-TR')} YIL</div>
      <div style={{marginTop:10}}><RedStamp text="HÂLÂ CEVAPSIZ" a={at(4,4.2)} T={T} size={64}/></div></div></Center>
    <Center top={-120}><div style={{opacity:swap}}><Label text="ASIL SORU" a={at(4,5.0)} T={T}/>
      <Ink text="Mutlu olmak için" a={at(4,5.4)} T={T} size={96}/>
      <Ink text="gerçekten neye ihtiyacımız var?" a={at(4,6.4)} T={T} size={96} color={RUST}/></div></Center>
  </AbsoluteFill></Parch>; };

const Viral=({t0}:CP)=>{ const T=useT(t0); const f=useCurrentFrame(); const ph=ap(T,t0+0.3,0.6);
  const likes=Math.floor(2400000*interpolate(T,[at(22,2.4),at(22,4.2)],[0,1],{...cl,easing:Easing.in(Easing.quad)}));
  const iro=ap(T,at(22,4.2));
  return <Parch seed={18}><AbsoluteFill>
    <div style={{position:'absolute',left:220,top:100,width:440,height:840,borderRadius:56,border:`10px solid ${INK}`,overflow:'hidden',opacity:ph,transform:`rotate(-4deg) translateY(${(1-ph)*60}px)`,boxShadow:'0 20px 40px rgba(60,35,10,.35)',background:'#000'}}>
      <Img src={staticFile('dy/ger.jpg')} style={{width:'100%',height:'100%',objectFit:'cover',objectPosition:'42% 50%',transform:`scale(${1.1+f*0.0008})`}}/>
      <div style={{position:'absolute',right:24,bottom:140,textAlign:'center',color:'#fff',fontFamily:F,fontWeight:700,fontSize:30,textShadow:'0 2px 6px #000'}}><div style={{fontSize:56,color:'#ff4d5e'}}>♥</div>{(likes/1e6).toFixed(1).replace('.',',')} Mn</div>
      <div style={{position:'absolute',left:24,bottom:40,color:'#fff',fontFamily:F,fontWeight:700,fontSize:30,textShadow:'0 2px 6px #000'}}>@kupteyasayan</div>
    </div>
    <div style={{position:'absolute',left:700,top:120,transform:`rotate(8deg)`}}><RedStamp text="VİRAL" a={at(22,3.0)} T={T} size={72}/></div>
    <div style={{position:'absolute',left:820,top:330,width:950}}>
      <div style={{fontFamily:A,fontSize:46,letterSpacing:10,color:OCH,opacity:iro,marginBottom:16}}>İRONİ</div>
      <Ink text="Gösterişi eleştirmek için" a={at(22,5.9)} T={T} size={74}/>
      <Ink text="herkesten çok dikkat çekmek." a={at(22,7.3)} T={T} size={74} color={RUST}/>
    </div>
  </AbsoluteFill></Parch>; };

const Mirror=({t0}:CP)=>{ const T=useT(t0); const m=ap(T,at(46,1.4),1.4);
  return <Parch seed={19}><AbsoluteFill>
    <svg width={1920} height={1080} style={{position:'absolute'}}>
      <ellipse cx={520} cy={500} rx={230} ry={320} fill={`rgba(200,215,225,${0.35*m})`} stroke="none"/>
      <Draw d="M520 180 A230 320 0 1 1 519.9 180 Z" p={m} w={14} c={OCH}/>
      <Draw d="M520 820 V930 M440 930 H600" p={m} w={10} c={OCH}/>
      <Draw d="M430 310 L560 240 M440 380 L600 290" p={ap(T,at(46,2.6),0.6)} w={6} c="rgba(255,255,255,.85)"/>
    </svg>
    <div style={{position:'absolute',left:860,top:260,width:960}}>
      <Label text="BİZE GÖRE" a={t0+0.2} T={T}/>
      <Ink text="Diyojen bir öğretmenden çok" a={at(46,0.8)} T={T} size={72}/>
      <Ink text="bir aynaydı." a={at(46,2.7)} T={T} size={100} color={RUST}/>
      <div style={{height:30}}/>
      <Ink text="Ona bakınca kendi alışkanlıklarımızı görüyoruz." a={at(46,4.3)} T={T} size={56} color={OCH}/>
    </div>
  </AbsoluteFill></Parch>; };

const CODE:Record<string,React.FC<CP>>={
  question:Question, coin:Coin, oracle:Oracle, values:Values, feed:Feed, pithos:Pithos, shop:Shop, define:Define, twoways:TwoWays,
  chain:Chain, scale:Scale, versus:Versus, notify:Notify, tomb:Tomb, tree:Tree, viral:Viral, mirror:Mirror,
  mapSinop:({n})=><MapScene n={n} kind="sinop"/>, mapAtina:({n})=><MapScene n={n} kind="atina"/>, mapSea:({n})=><MapScene n={n} kind="sea"/>,
  bize1:({t0})=><Card t0={t0} label="BİZE GÖRE" kind="bize" items={[['Bir şeye değer veriyorsun.',at(10,3.1),{size:64,color:OCH}],['Bu değeri sen mi seçtin,',at(10,4.9)],['yoksa sana mı verildi?',at(10,7.0),{color:RUST}]]}/>,
  itiraz1:({t0})=><Card t0={t0} label="İTİRAZ" kind="itiraz" items={[['"Kimseye muhtaç değilim."',at(16,3.1),{size:70,color:'#6b5a45'}],['Peki ekmeğini kim pişirdi?',at(16,6.2),{size:96,color:RUST}]]}/>,
  bize2:({t0})=><Card t0={t0} label="BİZE GÖRE" kind="bize" items={[['Bir şey söylemek istiyorsan,',at(23,2.2)],['önce duyulman gerekir.',at(23,4.6),{color:RUST}]]}/>,
  bize3:({t0})=><Card t0={t0} label="BİZCE İKİSİ DE HAKLI" kind="bize" items={[['Tanımlar olmadan düşünemeyiz.',at(28,1.9)],['Ama hiçbir tanım',at(28,4.0)],['bir insanı tam anlatamaz.',at(28,5.2),{color:RUST}]]}/>,
  itiraz2:({t0})=><Card t0={t0} label="AMA DÜRÜST OLALIM" kind="itiraz" items={[['Zincirdekine "sen aslında özgürsün" demek…',at(33,4.3),{size:70}],['kolaya kaçmak değil mi?',at(33,7.6),{size:96,color:RUST}]]}/>,
  hukum:({t0})=><Card t0={t0} label="HÜKÜM" kind="hukum" items={[['Diyojen haklı mıydı?',at(44,0.1),{size:100}],['Her konuda değil.',at(44,2.2),{color:RUST}],['Başkalarına yaslandı.',at(44,4.7),{size:62,color:OCH}],['Bazen sadece kışkırtmak için kışkırttı.',at(44,6.2),{size:62,color:OCH}]]}/>,
};

const Scene=({g,n,t0}:{g:Group;n:number;t0:number})=>{
  const f=useCurrentFrame();
  const p=interpolate(f,[0,n],[0,1],{...cl,easing:Easing.inOut(Easing.quad)});
  const q=interpolate(f,[0,TIN],[0,1],{...cl,easing:ease});
  let style:React.CSSProperties={}; let edge:React.ReactNode=null;
  if(g.trans==='fade') style={opacity:q};
  if(g.trans==='first') style={opacity:interpolate(f,[0,8],[0,1],cl)};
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
      {C_?<C_ n={n} t0={t0}/>:null}
    </AbsoluteFill>
    {edge}
  </AbsoluteFill>;
};

const Credit=({text,n}:{text:string;n:number})=>{ const f=useCurrentFrame(); const o=interpolate(f,[10,30,n-20,n],[0,.85,.85,0],cl);
  return <div style={{position:'absolute',right:46,top:40,opacity:o,fontFamily:F,fontSize:24,color:CREAM,letterSpacing:1,textShadow:'0 2px 8px #000, 0 0 2px #000'}}>{text}</div>; };

// ---------- Kartlar ----------
// Bölüm kartı: tam karartma (altındaki sahne görünmez), sonra açılır.
const CH_PRE=1.5, CH_POST=0.9;
const ChapterCard=({num,title,n}:{num:string;title:string;n:number})=>{
  const f=useCurrentFrame();
  const bg=interpolate(f,[0,7,n-14,n],[0,1,1,0],cl);
  const o=interpolate(f,[5,16,n-18,n-6],[0,1,1,0],cl);
  const line=interpolate(f,[8,34],[0,1],{...cl,easing:ease});
  const y=interpolate(f,[5,22],[24,0],{...cl,easing:Easing.out(Easing.cubic)});
  const sp=interpolate(f,[5,50],[28,12],{...cl,easing:Easing.out(Easing.cubic)});
  return <AbsoluteFill style={{justifyContent:'center',alignItems:'center'}}>
    <AbsoluteFill style={{background:`radial-gradient(ellipse at center, #141a2e, ${NAVY} 75%)`,opacity:bg}}/>
    <AbsoluteFill style={{backgroundImage:NOISE,opacity:.06*bg,mixBlendMode:'overlay'}}/>
    <div style={{textAlign:'center',opacity:o,transform:`translateY(${y}px)`,marginTop:-80,position:'relative'}}>
      <div style={{fontFamily:A,fontSize:46,color:GOLD,letterSpacing:sp}}>BÖLÜM {num}</div>
      <div style={{height:3,width:700*line,background:`linear-gradient(90deg, transparent, ${GOLD}, transparent)`,margin:'18px auto'}}/>
      <div style={{fontFamily:C,fontStyle:'italic',fontSize:104,color:CREAM}}>{title}</div>
    </div>
  </AbsoluteFill>;
};

const STAMPS:[number,string,number][]=[[5,'SİNOP · MÖ ~410',0.3],[11,'ATİNA',0.3],[18,'ATİNA · AGORA',0.3],[24,'ATİNA · AKADEMİ',0.3],
  [30,'GİRİT · KÖLE PAZARI',0.3],[31,'KORİNT',0.3],[35,'KORİNT · MÖ 336',0.3],[41,'KORİNT · MÖ 323',0.3]];
const Stamp=({text,n,light}:{text:string;n:number;light?:boolean})=>{
  const f=useCurrentFrame();
  const chars=Math.floor(interpolate(f,[8,8+text.length*1.6],[0,text.length],cl));
  const o=interpolate(f,[0,8,n-15,n],[0,1,1,0],cl);
  const bar=interpolate(f,[0,14],[0,1],{...cl,easing:ease});
  return <div style={{position:'absolute',left:70,top:70,opacity:o,display:'flex',alignItems:'center',gap:18}}>
    <div style={{width:6,height:56*bar,background:light?RUST:GOLD}}/>
    <div style={{fontFamily:A,fontSize:44,letterSpacing:5,color:light?INK:CREAM,textShadow:light?'none':'0 3px 14px #000, 0 0 2px #000'}}>
      {text.slice(0,chars)}<span style={{color:light?RUST:GOLD,opacity:f%20<10?1:0}}>{chars<text.length?'▍':''}</span></div>
  </div>;
};

const Hook=({n}:{n:number})=>{ const f=useCurrentFrame(); const o=interpolate(f,[0,4,n-8,n],[0,1,1,0],cl);
  const s=interpolate(f,[0,12],[1.25,1],{...cl,easing:Easing.out(Easing.back(1.5))});
  return <AbsoluteFill style={{justifyContent:'center',alignItems:'center',opacity:o,background:'linear-gradient(rgba(10,13,24,.15), rgba(10,13,24,.55))'}}>
    <div style={{textAlign:'center',transform:`scale(${s})`,marginTop:-80}}>
      <div style={{fontFamily:A,fontSize:96,color:CREAM,letterSpacing:4,textShadow:'0 6px 30px #000'}}>DÜNYANIN EFENDİSİNE</div>
      <div style={{fontFamily:A,fontSize:170,color:GOLD,lineHeight:1.05,textShadow:'0 6px 30px #000'}}>"GÖLGE ETME"</div>
      <div style={{fontFamily:A,fontSize:96,color:CREAM,letterSpacing:4,textShadow:'0 6px 30px #000'}}>DEDİ</div></div></AbsoluteFill>; };

const Title=({n}:{n:number})=>{ const f=useCurrentFrame(); const T=f/FPS; const o=interpolate(f,[0,14,n-14,n],[0,1,1,0],cl);
  const s=interpolate(f,[0,90],[1.1,1],{...cl,easing:Easing.out(Easing.cubic)}); const sp=interpolate(f,[0,90],[40,8],{...cl,easing:Easing.out(Easing.cubic)});
  const line=interpolate(f,[14,50],[0,1],{...cl,easing:ease}); const q=ap(T,4.6,0.35);
  return <AbsoluteFill style={{justifyContent:'center',alignItems:'center',opacity:o,background:'radial-gradient(circle, rgba(10,13,24,.25), rgba(10,13,24,.8))'}}>
    <div style={{transform:`scale(${s})`,textAlign:'center',marginTop:-140}}>
      <div style={{fontFamily:A,fontSize:200,color:GOLD,letterSpacing:sp,textShadow:'0 6px 30px #000'}}>DİYOJEN</div>
      <div style={{height:3,width:820*line,background:`linear-gradient(90deg, transparent, ${GOLD}, transparent)`,margin:'4px auto 14px'}}/>
      <div style={{fontFamily:C,fontStyle:'italic',fontSize:84,color:CREAM,textShadow:'0 4px 18px #000',opacity:q,transform:`scale(${1.3-0.3*q})`}}>Haklı mıydı?</div></div></AbsoluteFill>; };

// [satır, metin, kim, satır içi başlangıç saniyesi]
const QUOTES:[number,string,string,number][]=[[13,'Bir çocuk, beni sadelikte yendi.','DİYOJEN · TASINI ATARKEN',5.9],
  [19,'İnsan arıyorum.','DİYOJEN · ATİNA ÇARŞISI',3.1],
  [30,'Beni şuna satın. Onun bir efendiye ihtiyacı var.','DİYOJEN · GİRİT KÖLE PAZARI',8.1],
  [37,'Gölge etme, başka ihsan istemem.','DİYOJEN · BÜYÜK İSKENDER\'E',3.2],
  [38,'İskender olmasaydım, Diyojen olmak isterdim.','BÜYÜK İSKENDER · PLUTARKHOS\'A GÖRE',2.7]];
const Quote=({text,by,n}:{text:string;by:string;n:number})=>{ const f=useCurrentFrame(); const o=interpolate(f,[0,10,n-12,n],[0,1,1,0],cl);
  const words=text.split(' '); const big=text.length<26;
  return <AbsoluteFill style={{justifyContent:'center',alignItems:'center',opacity:o,background:'radial-gradient(ellipse at center, rgba(10,13,24,.55), rgba(10,13,24,.15))'}}>
    <div style={{textAlign:'center',maxWidth:1500,marginTop:-120,position:'relative'}}>
      <div style={{fontFamily:C,fontSize:170,color:GOLD,lineHeight:0.6}}>“</div>
      <div style={{fontFamily:C,fontStyle:'italic',fontSize:big?120:84,color:CREAM,lineHeight:1.15,textShadow:'0 4px 20px #000'}}>
        {words.map((w,i)=>{const a=interpolate(f,[4+i*4,14+i*4],[0,1],cl); return <span key={i} style={{opacity:a,display:'inline-block',transform:`translateY(${(1-a)*16}px)`,marginRight:22}}>{w}</span>;})}</div>
      <div style={{fontFamily:A,fontSize:38,color:GOLD,letterSpacing:6,marginTop:26,opacity:interpolate(f,[20+words.length*4,32+words.length*4],[0,1],cl)}}>{by}</div></div></AbsoluteFill>; };

// Son soru (satır 47) ve kapanış kartı.
const FinalQ=({n}:{n:number})=>{ const f=useCurrentFrame(); const o=interpolate(f,[0,14,n-10,n],[0,1,1,0],cl);
  return <AbsoluteFill style={{justifyContent:'center',alignItems:'center',opacity:o,background:'radial-gradient(ellipse at center, rgba(10,13,24,.7), rgba(10,13,24,.35))'}}>
    <div style={{textAlign:'center',maxWidth:1400,marginTop:-120}}>
      <div style={{fontFamily:A,fontSize:40,letterSpacing:10,color:GOLD,marginBottom:20}}>KENDİNE SOR</div>
      <div style={{fontFamily:C,fontStyle:'italic',fontSize:92,color:CREAM,lineHeight:1.15,textShadow:'0 4px 20px #000'}}>Değer verdiğim şeylerin hangisini<br/><span style={{color:GOLD}}>gerçekten ben seçtim?</span></div></div></AbsoluteFill>; };
const EndCard=()=>{ const f=useCurrentFrame(); const o=interpolate(f,[0,20],[0,1],cl);
  const pop=interpolate(f,[30,40,46],[0,1.12,1],cl);
  return <AbsoluteFill style={{justifyContent:'center',alignItems:'center',opacity:o,background:'radial-gradient(circle, rgba(10,13,24,.6), rgba(10,13,24,.96))'}}>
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
const FINAL_Q=at(47,7.7);
const HIDE:[number,number][]=[[LINES[0].t,LINES[0].t+LINES[0].d],[FINAL_Q-0.1,at(47,11.3)],
  ...QUOTES.map(([li,,,off])=>[LINES[li].t+off-0.2,LINES[li].t+LINES[li].d] as [number,number])];
const CAPS=LINES.flatMap(chunks).filter(c=>!HIDE.some(([a,b])=>c.t>=a-0.05&&c.t<b));
const Caption=({text,n}:{text:string;n:number})=>{ const f=useCurrentFrame(); const e=Math.min(4,Math.floor((n-6)/2)); const o=interpolate(f,[0,5,Math.max(6,n-e),Math.max(7,n)],[0,1,1,0],cl);
  const y=interpolate(f,[0,6],[10,0],cl);
  return <div style={{position:'absolute',bottom:64,left:0,right:0,textAlign:'center',opacity:o,transform:`translateY(${y}px)`}}>
    <span style={{fontFamily:F,fontWeight:600,fontSize:48,color:CREAM,background:'rgba(10,13,24,.72)',padding:'8px 22px',borderRadius:10}}>{text}</span></div>; };

const Grain=()=>{ const f=Math.floor(useCurrentFrame()/2);
  return <AbsoluteFill style={{backgroundImage:NOISE,backgroundPosition:`${Math.floor(random('x'+f)*220)}px ${Math.floor(random('y'+f)*220)}px`,opacity:.06,mixBlendMode:'overlay'}}/>; };

const Progress=()=>{ const t=useCurrentFrame()/FPS;
  const starts=CH_LINES.map(c=>LINES[c].t); const ends=[...starts.slice(1),END];
  return <div style={{position:'absolute',top:0,left:0,right:0,height:6,display:'flex',gap:4,opacity:.9}}>
    <div style={{flex:starts[0],background:'rgba(239,230,212,.18)',position:'relative'}}><div style={{position:'absolute',inset:0,width:`${Math.min(1,t/starts[0])*100}%`,background:GOLD}}/></div>
    {starts.map((s,i)=>{const p=Math.max(0,Math.min(1,(t-s)/(ends[i]-s)));
      return <div key={i} style={{flex:ends[i]-s,background:'rgba(239,230,212,.18)',position:'relative'}}><div style={{position:'absolute',inset:0,width:`${p*100}%`,background:GOLD}}/></div>;})}
  </div>; };

const L47=LINES[47]; const END_T=L47.t+L47.d+0.3;
export const DIYOJEN_END_CARD_T=END_T;

// ---------- Efekt sesleri ----------
type Sfx=[number,string,number];
const SFX:Sfx[]=(()=>{ const s:Sfx[]=[];
  s.push([0.0,'boom',.55]);
  GROUPS.forEach((g,i)=>{ if(i===0||g.trans==='chapter') return; const t=g.t-PRE(g);
    if(g.code&&!g.code.startsWith('map')) s.push([t,'paper',.55]);
    else if(g.trans==='wipe') s.push([t,'swish',.45]);
    else if(g.trans==='push'||g.trans==='zoom') s.push([t,'whoosh',.4]); });
  CH_LINES.forEach(li=>{ s.push([at(li)-CH_PRE,'boom',.5]); });
  STAMPS.forEach(([li,txt,off])=>{ const t=at(li)+off+8/FPS; for(let k=0;k<txt.length;k+=2) s.push([t+k*1.6/FPS,'tick',.14]); });
  const ev:Sfx[]=[
    [at(4,4.2),'stamp',.5],[at(6,0.2),'coin',.45],[at(6,3.2),'scratch',.6],[at(6,5.6),'stamp',.55],[at(7,4.1),'boom',.3],
    [at(8,5.0),'scratch',.6],[at(8,7.94),'coin',.4],[at(8,8.4),'stamp',.35],[at(8,8.78),'coin',.4],[at(8,9.2),'stamp',.35],[at(8,9.78),'coin',.4],[at(8,10.2),'stamp',.35],
    [at(9,2.92),'click',.5],[at(9,4.02),'click',.5],[at(9,5.02),'click',.5],[at(9,5.9),'click',.5],[at(9,8.6),'stamp',.35],
    [at(10,4.9),'scratch',.45],[at(12,0.9),'scratch',.6],[at(13,4.9),'coin',.45],
    [at(14,4.1),'ding',.4],[at(14,7.6),'coin',.35],[at(14,8.5),'click',.4],[at(14,9.0),'ding',.35],
    [at(16,1.2),'stamp',.6],[at(22,3.0),'stamp',.5],[at(22,3.4),'ding',.3],[at(22,3.7),'ding',.25],
    [at(23,4.6),'scratch',.45],[at(24,5.1),'scratch',.5],[at(25,6.2),'whoosh',.5],[at(25,7.4),'stamp',.4],[at(25,7.78),'stamp',.6],
    [at(26,4.1),'scratch',.5],[at(27,11.7),'stamp',.55],[at(28,4.0),'scratch',.45],
    [at(32,0.3),'chain',.55],[at(32,2.6),'chain',.7],[at(33,0.5),'stamp',.6],
    [at(34,2.9),'tick',.5],[at(34,4.9),'tick',.5],[at(34,7.3),'stamp',.45],[at(37,3.2),'boom',.35],
    [at(39,6.4),'stamp',.5],[at(40,8.4),'ding',.4],[at(40,9.4),'ding',.4],[at(40,10.3),'ding',.4],[at(40,11.7),'scratch',.45],
    [at(42,7.6),'stamp',.5],[at(44,2.2),'stamp',.6],[at(45,3.7),'tick',.4],[at(45,5.0),'tick',.4],[at(45,6.3),'tick',.4],[at(45,7.6),'tick',.4],
    [at(47,7.4),'riser',.35],[END_T,'boom',.45]];
  return [...s,...ev]; })();
// Ortam sesleri: [başlangıç, bitiş, dosya, ses]
const BEDS:[number,number,string,number][]=[[at(18)-0.5,at(20)+2,'crowd',.22],[at(25,7.6),at(25,7.6)+3.5,'crowd',.25],[at(30),at(31),'crowd',.2],[at(35),at(36),'crowd',.2],[at(19)-0.3,at(19)+5,'fire',.25]];

export const DiyojenUzun=()=>{
  return <AbsoluteFill style={{background:NAVY}}>
    {GROUPS.map((g,i)=>{const s=Math.max(0,g.t-PRE(g));
      const e=i<GROUPS.length-1?GROUPS[i+1].t-PRE(GROUPS[i+1])+TIN/FPS+0.1:END; const n=Math.round((e-s)*FPS);
      return <Sequence key={i} name={`Sahne ${i+1} (${g.img??g.code}, ${g.trans})`} from={Math.round(s*FPS)} durationInFrames={n}><Scene g={g} n={n} t0={Math.round(s*FPS)/FPS}/></Sequence>;})}
    <AbsoluteFill style={{background:'radial-gradient(ellipse at center, rgba(0,0,0,0) 60%, rgba(6,8,16,.55) 100%)'}}/>
    <Grain/>
    {GROUPS.filter(g=>g.img).map((g,i)=>{const s=g.t+0.3; const n=Math.round((g.end-s-0.2)*FPS);
      return n>70?<Sequence key={'cr'+i} name={`Künye: ${g.img}`} from={Math.round(s*FPS)} durationInFrames={n}><Credit text={ART[g.img!].credit} n={n}/></Sequence>:null;})}
    {STAMPS.map(([li,txt,off])=>{const n=Math.round(Math.min(4.5,LINES[li].d+0.5)*FPS); const g=GROUPS.find(x=>x.line===li&&!x.off);
      return <Sequence key={'st'+li} name={`Damga: ${txt}`} from={Math.round((LINES[li].t+off)*FPS)} durationInFrames={n}><Stamp text={txt} n={n} light={!!g?.code}/></Sequence>;})}
    <Sequence name="Kanca" from={0} durationInFrames={Math.round((LINES[0].t+LINES[0].d+0.3)*FPS)}><Hook n={Math.round((LINES[0].t+LINES[0].d+0.3)*FPS)}/></Sequence>
    <Sequence name="Başlık" from={Math.round(LINES[3].t*FPS)} durationInFrames={Math.round((LINES[3].d+0.3)*FPS)}><Title n={Math.round((LINES[3].d+0.3)*FPS)}/></Sequence>
    {QUOTES.map(([li,txt,by,off])=>{const s=LINES[li].t+off; const n=Math.round((LINES[li].t+LINES[li].d+0.4-s)*FPS);
      return <Sequence key={'q'+li} name={`Alıntı: ${txt}`} from={Math.round(s*FPS)} durationInFrames={n}><Quote text={txt} by={by} n={n}/></Sequence>;})}
    <Sequence name="Son soru" from={Math.round(FINAL_Q*FPS)} durationInFrames={Math.round((at(47,11.3)-FINAL_Q)*FPS)}><FinalQ n={Math.round((at(47,11.3)-FINAL_Q)*FPS)}/></Sequence>
    <Sequence name="Kapanış" from={Math.round(END_T*FPS)}><EndCard/></Sequence>
    {CAPS.filter(c=>c.t<END_T).map((c,i)=>{const n=Math.max(14,Math.round(c.d*FPS)); return <Sequence key={'c'+i} from={Math.round(c.t*FPS)} durationInFrames={n} layout="none"><Caption text={c.text} n={n}/></Sequence>;})}
    {CH_LINES.map((li,k)=>{const n=Math.round((CH_PRE+CH_POST)*FPS); return <Sequence key={'ch'+li} name={`Bölüm ${CH_TITLES[k][0]}`} from={Math.round((at(li)-CH_PRE)*FPS)} durationInFrames={n}><ChapterCard num={CH_TITLES[k][0]} title={CH_TITLES[k][1]} n={n}/></Sequence>;})}
    <Audio src={staticFile('dy/voice.mp3')}/>
    {SFX.map(([t,f,v],i)=><Sequence key={'sx'+i} name={`Efekt: ${f}`} from={Math.max(0,Math.round(t*FPS))} layout="none"><Audio src={staticFile(`dy/sfx/${f}.wav`)} volume={v}/></Sequence>)}
    {BEDS.map(([a,b,f,v],i)=>{const n=Math.round((b-a)*FPS); return <Sequence key={'bd'+i} name={`Ortam: ${f}`} from={Math.round(a*FPS)} durationInFrames={n} layout="none"><Audio src={staticFile(`dy/sfx/${f}.wav`)} loop volume={(fr)=>v*interpolate(fr,[0,20,n-20,n],[0,1,1,0],cl)}/></Sequence>;})}
    <Progress/>
  </AbsoluteFill>;
};
