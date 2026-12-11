// Satranç uzun video (10 Ara 2026) — "Bir Kralı İflas Ettiren Oyun: Satrancın Kökeni" · karma stil, müziksiz.
// Zamanlama src/sat.json (ses gelene kadar tahmini; Doga sesi gelince gerçek satır zamanlarıyla değişir).
// Görseller public/sat/ (kamu malı), efektler public/sat/sfx/. Efekt sesi az: sahne değişimlerinde ses YOK.
import React from 'react';
import {AbsoluteFill, Audio, Img, interpolate, Sequence, staticFile, useCurrentFrame, Easing, random} from 'remotion';
import data from './sat.json';
import {A,C,F} from './kit';

const GOLD='#deb25c', CREAM='#efe6d4', NAVY='#0e1220', RUST='#e0775c', MUTED='rgba(239,230,212,.55)';
const PIECE='"DejaVu Sans", sans-serif';
const FPS=30;
const END=data.end;
export const SATRANC_FRAMES=Math.round(END*FPS);
const HAS_VOICE=!(data as {estimated?:boolean}).estimated;
const cl={extrapolateLeft:'clamp' as const, extrapolateRight:'clamp' as const};
const ease=Easing.bezier(0.65,0,0.35,1);
const LINES=(data.lines as number[][]).map(([t,d],i)=>({t,d,text:(data.cap as string[])[i]}));
const CH_LINES=data.chapters as number[];
const CH_TITLES:[string,string][]=[['I','Dört kollu ordu'],['II','Şah mat'],['III','Buğday taneleri'],['IV','Tahtanın ikinci yarısı'],['V','Deli kraliçe'],['VI','Kim icat etti?']];
// satır i'nin, uzunluğunun 'fr' kesrindeki an (ses gelince de yaklaşık doğru kalır)
const af=(i:number,fr=0)=>LINES[i].t+LINES[i].d*fr;
const ap=(T:number,a:number,d=0.45)=>interpolate(T,[a,a+d],[0,1],{...cl,easing:Easing.out(Easing.cubic)});
const useT=(t0:number)=>t0+useCurrentFrame()/FPS;

// ---------- Doku ----------
const NOISE=`url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='220' height='220'><filter id='n'><feTurbulence type='fractalNoise' baseFrequency='.9' numOctaves='2' stitchTiles='stitch'/><feColorMatrix values='0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  0 0 0 .9 0'/></filter><rect width='100%' height='100%' filter='url(%23n)'/></svg>")`;
const Dust=({seed}:{seed:number})=>{ const f=useCurrentFrame();
  return <AbsoluteFill style={{pointerEvents:'none'}}>
    {Array.from({length:22}).map((_,i)=>{const r=(k:string)=>random(`${seed}-${i}-${k}`);
      const x=(r('x')*1920+f*(0.25+r('v')*0.6)+Math.sin(f/50+r('p')*6)*30)%1960-20, y=(r('y')*1080-f*(0.15+r('w')*0.35)+2000)%1100-10;
      const s=1.5+r('s')*3.5, o=(0.12+0.3*r('o'))*(0.6+0.4*Math.sin(f/20+r('q')*9));
      return <div key={i} style={{position:'absolute',left:x,top:y,width:s,height:s,borderRadius:99,background:'#fff3d6',opacity:o,filter:'blur(1px)'}}/>;})}
  </AbsoluteFill>; };
const Bg=({children,seed=1}:{children?:React.ReactNode;seed?:number})=>{ const f=useCurrentFrame();
  return <AbsoluteFill style={{background:`radial-gradient(ellipse at 50% 40%, #1a2240, ${NAVY} 70%)`}}>
    <AbsoluteFill style={{transform:`translate(${Math.sin(f/90)*4}px, ${Math.cos(f/110)*3}px)`}}>{children}</AbsoluteFill>
    <Dust seed={seed+100}/>
  </AbsoluteFill>; };
const Center=({children,top=0}:{children:React.ReactNode;top?:number})=>
  <AbsoluteFill style={{justifyContent:'center',alignItems:'center'}}><div style={{textAlign:'center',position:'relative',marginTop:top}}>{children}</div></AbsoluteFill>;
const Ink=({text,a,T,size=84,color=CREAM,font=C,italic=true,step=0.09}:{text:string;a:number;T:number;size?:number;color?:string;font?:string;italic?:boolean;step?:number})=>
  <div style={{fontFamily:font,fontStyle:italic?'italic':'normal',fontSize:size,color,lineHeight:1.18}}>
    {text.split(' ').map((w,i)=>{const o=ap(T,a+i*step,0.35); return <span key={i} style={{display:'inline-block',marginRight:size*0.24,opacity:o,filter:`blur(${(1-o)*6}px)`,transform:`translateY(${(1-o)*14}px)`}}>{w}</span>;})}
  </div>;
const Label=({text,o,size=40,color=GOLD,sp=6}:{text:string;o:number;size?:number;color?:string;sp?:number})=>
  <div style={{fontFamily:A,fontSize:size,letterSpacing:sp,color,opacity:o,transform:`translateY(${(1-o)*12}px)`}}>{text}</div>;
const Pc=({g,size,color=CREAM,style}:{g:string;size:number;color?:string;style?:React.CSSProperties})=>
  <span style={{fontFamily:PIECE,fontSize:size,color,lineHeight:1,display:'inline-block',textShadow:'0 6px 24px rgba(0,0,0,.6)',...style}}>{g}</span>;
const RedStamp=({text,o,rot=-8,size=72}:{text:string;o:number;rot?:number;size?:number})=>
  <div style={{display:'inline-block',fontFamily:A,fontSize:size,letterSpacing:4,color:RUST,border:`6px solid ${RUST}`,padding:'6px 26px',borderRadius:8,
    opacity:o,transform:`rotate(${rot}deg) scale(${1.6-0.6*o})`}}>{text}</div>;

// ---------- Tahta ----------
// k: 0..63, sol alttan başlayıp sağa, sonra yukarı (a1, b1, … h8)
const sq=(k:number)=>({r:7-Math.floor(k/8),c:k%8});
const Board=({size,cell,children,glow=0}:{size:number;cell?:(k:number)=>React.ReactNode;children?:React.ReactNode;glow?:number})=>{
  const s=size/8;
  return <div style={{position:'relative',width:size,height:size,border:`3px solid ${GOLD}`,boxShadow:`0 30px 80px rgba(0,0,0,.6), 0 0 ${60*glow}px rgba(222,178,92,${.5*glow})`}}>
    {Array.from({length:64}).map((_,k)=>{const {r,c}=sq(k); const dark=(r+c)%2===1;
      return <div key={k} style={{position:'absolute',left:c*s,top:r*s,width:s,height:s,background:dark?'#2a3150':'#c9b48a',opacity:dark?1:.85,display:'flex',justifyContent:'center',alignItems:'center'}}>{cell?cell(k):null}</div>;})}
    {children}
  </div>; };
const SETUP:Record<number,string>={0:'♜',1:'♞',2:'♝',3:'♛',4:'♚',5:'♝',6:'♞',7:'♜'};
const setupPiece=(k:number)=>{const {r,c}=sq(k); if(r===6||r===1) return '♟'; if(r===7||r===0) return SETUP[c]; return null;};

// ---------- Harita (soyut rota) ----------
const PLACES:[string,number,number][]=[['HİNDİSTAN',1560,600],['İRAN',1230,470],['BAĞDAT',1010,520],['ENDÜLÜS',470,500],['AVRUPA',640,300]];
const ROUTE='M1560 600 C 1450 520, 1320 460, 1230 470 S 1060 520, 1010 520 S 650 600, 470 500 S 560 330, 640 300';
const RouteMap=({T,p,lit=5,extra}:{T:number;p:number;lit?:number;extra?:React.ReactNode})=>
  <Bg seed={7}>
    <svg width={1920} height={1080} style={{position:'absolute'}}>
      {Array.from({length:12}).map((_,i)=><line key={'v'+i} x1={160*i} y1={0} x2={160*i} y2={1080} stroke="rgba(222,178,92,.05)"/>)}
      {Array.from({length:7}).map((_,i)=><line key={'h'+i} x1={0} y1={160*i} x2={1920} y2={160*i} stroke="rgba(222,178,92,.05)"/>)}
      <path d={ROUTE} fill="none" stroke="rgba(222,178,92,.15)" strokeWidth={4} strokeDasharray="4 14"/>
      <path d={ROUTE} fill="none" stroke={GOLD} strokeWidth={5} strokeLinecap="round" pathLength={1} strokeDasharray="1 1" strokeDashoffset={1-p} style={{filter:'drop-shadow(0 0 8px rgba(222,178,92,.8))'}}/>
    </svg>
    {PLACES.map(([n,x,y],i)=>{const o=i<lit?1:0.25; const pulse=i===lit-1?1+0.25*Math.sin(T*5):1;
      return <div key={n} style={{position:'absolute',left:x,top:y,opacity:o}}>
        <div style={{position:'absolute',left:-12,top:-12,width:24,height:24,borderRadius:99,background:GOLD,transform:`scale(${pulse})`,boxShadow:'0 0 20px rgba(222,178,92,.9)'}}/>
        <div style={{position:'absolute',left:-200,width:400,top:24,textAlign:'center',fontFamily:A,fontSize:38,letterSpacing:5,color:CREAM}}>{n}</div></div>;})}
    {extra}
  </Bg>;

// ---------- Kod sahneleri ----------
type CP={t0:number;n:number};
const HookBoard=({t0}:CP)=>{ const T=useT(t0); const fall=ap(T,af(0,.55),0.6);
  return <Bg seed={1}><AbsoluteFill style={{justifyContent:'center',alignItems:'center',perspective:1400}}>
    <div style={{transform:`rotateX(${50-6*ap(T,0,4)}deg) scale(${1.05+0.05*ap(T,0,4)})`,marginTop:260}}><Board size={720}/></div></AbsoluteFill>
    <div style={{position:'absolute',left:860,top:470,width:200,textAlign:'center'}}>
      <Pc g="♚" size={210} style={{transform:`rotate(${fall*32}deg)`,opacity:1-fall*.45,transformOrigin:'60% 92%',filter:'drop-shadow(0 20px 20px rgba(0,0,0,.7))'}}/></div>
    <AbsoluteFill style={{background:'linear-gradient(rgba(10,13,24,.75), rgba(10,13,24,0) 45%)'}}/>
    <div style={{position:'absolute',top:90,left:0,right:0,textAlign:'center'}}>
      <Label text="BU TAHTA BİR KRALA" o={ap(T,0.1)} size={96} color={CREAM} sp={4}/>
      <Label text="DÜNYAYI KAYBETTİRDİ" o={ap(T,af(0,.45))} size={140} color={GOLD} sp={4}/></div>
  </Bg>; };

const Board64=({t0}:CP)=>{ const T=useT(t0); const a=af(1,0);
  const nums:[string,string,number][]=[['64','KARE',.0],['32','TAŞ',.22],['1.500','YIL',.5]];
  return <Bg seed={2}><div style={{position:'absolute',left:220,top:150}}>
    <Board size={780} cell={k=>{const o=ap(T,a+k*0.02,0.25); const p=setupPiece(k); const po=ap(T,a+LINES[1].d*.22+k*0.01,0.3);
      return <div style={{width:'100%',height:'100%',opacity:o,display:'flex',justifyContent:'center',alignItems:'center'}}>{p?<Pc g={p} size={70} color={sq(k).r<2?'#111':CREAM} style={{opacity:po}}/>:null}</div>;}}/></div>
    <div style={{position:'absolute',left:1140,top:230}}>
      {nums.map(([n,l,fr])=>{const o=ap(T,af(1,fr)); return <div key={l} style={{display:'flex',alignItems:'baseline',gap:24,opacity:o,transform:`translateX(${(1-o)*40}px)`,marginBottom:30}}>
        <div style={{fontFamily:A,fontSize:140,color:GOLD,width:330,textAlign:'right'}}>{n}</div><div style={{fontFamily:A,fontSize:60,color:CREAM,letterSpacing:6}}>{l}</div></div>;})}
    </div></Bg>; };

const Route=({t0}:CP)=>{ const T=useT(t0); const p=interpolate(T,[af(2,.05),af(2,.55)],[0,1],{...cl,easing:ease});
  const lit=Math.min(5,1+Math.floor(p*4.99));
  return <RouteMap T={T} p={p} lit={lit} extra={<div style={{position:'absolute',left:0,right:0,top:820,textAlign:'center',opacity:ap(T,af(2,.6))}}>
    <span style={{fontFamily:C,fontStyle:'italic',fontSize:64,color:CREAM}}>1 buğday tanesi → </span><span style={{fontFamily:A,fontSize:72,color:GOLD}}>?</span></div>}/>; };

const Question=({t0}:CP)=>{ const T=useT(t0);
  return <Bg seed={3}><Center top={-60}><Label text="SONUNDA SORACAĞIM" o={ap(T,af(3,.05))}/><div style={{height:30}}/>
    <div style={{maxWidth:1400}}><Ink text="Bilge, krala aslında ne öğretmek istiyordu?" a={af(3,.35)} T={T} size={96}/></div></Center></Bg>; };

const MapIndia=({t0}:CP)=>{ const T=useT(t0); return <RouteMap T={T} p={0} lit={1}/>; };

const Four=({t0}:CP)=>{ const T=useT(t0);
  const arms:[string,string][]=[['♟','PİYADE'],['♞','SÜVARİ'],['♝','FİL'],['♜','SAVAŞ ARABASI']];
  return <Bg seed={4}><div style={{position:'absolute',top:120,left:0,right:0,textAlign:'center'}}>
      <Label text="ÇATURANGA" o={ap(T,af(5,0))} size={110} color={GOLD} sp={10}/>
      <div style={{fontFamily:C,fontStyle:'italic',fontSize:56,color:CREAM,opacity:ap(T,af(5,.18))}}>Sanskritçe: "dört kol"</div></div>
    <div style={{position:'absolute',top:470,left:0,right:0,display:'flex',justifyContent:'center',gap:60}}>
      {arms.map(([g,l],i)=>{const o=ap(T,af(5,.38+i*.1)); return <div key={l} style={{width:330,height:380,border:`2px solid rgba(222,178,92,.5)`,borderRadius:16,background:'rgba(222,178,92,.05)',
        display:'flex',flexDirection:'column',alignItems:'center',justifyContent:'center',opacity:o,transform:`translateY(${(1-o)*40}px)`}}>
        <Pc g={g} size={170}/><div style={{fontFamily:A,fontSize:42,letterSpacing:4,color:GOLD,marginTop:20}}>{l}</div></div>;})}
    </div></Bg>; };

const Army=({t0}:CP)=>{ const T=useT(t0);
  return <Bg seed={5}><div style={{position:'absolute',left:560,top:90,opacity:.55}}><Board size={800} cell={k=>{const p=setupPiece(k); return p?<Pc g={p} size={70} color={sq(k).r<2?'#111':CREAM}/>:null;}}/></div>
    <AbsoluteFill style={{background:'radial-gradient(ellipse at center, rgba(10,13,24,.75), rgba(10,13,24,.35))'}}/>
    <Center top={-40}><Ink text="Bir oyun değil," a={af(6,.15)} T={T} size={90} color={MUTED}/><Ink text="bir savaşın küçük modeli." a={af(6,.5)} T={T} size={110} color={GOLD}/></Center></Bg>; };

const Fil=({t0}:CP)=>{ const T=useT(t0);
  const chain:[string,string][]=[['Farsça','pīl'],['Arapça','fīl'],['Türkçe','FİL']];
  return <Bg seed={6}><div style={{position:'absolute',left:200,top:230,opacity:ap(T,af(7,0))}}><Pc g="♝" size={520} color={GOLD}/></div>
    <div style={{position:'absolute',left:820,top:300,display:'flex',alignItems:'center',gap:30}}>
      {chain.map(([l,w],i)=>{const o=ap(T,af(7,.25+i*.18)); return <React.Fragment key={l}>{i>0?<div style={{fontFamily:A,fontSize:70,color:MUTED,opacity:o}}>→</div>:null}
        <div style={{textAlign:'center',opacity:o}}><div style={{fontFamily:F,fontSize:34,color:MUTED,letterSpacing:3}}>{l}</div>
        <div style={{fontFamily:i===2?A:C,fontStyle:i===2?'normal':'italic',fontSize:i===2?130:96,color:i===2?GOLD:CREAM}}>{w}</div></div></React.Fragment>;})}
    </div>
    <div style={{position:'absolute',left:830,top:640,opacity:ap(T,af(7,.8)),fontFamily:C,fontStyle:'italic',fontSize:52,color:CREAM}}>Hint ordusunun fili, bugün tahtada.</div></Bg>; };

const MapPersia=({t0}:CP)=>{ const T=useT(t0); const p=interpolate(T,[af(8,.05),af(8,.4)],[0,.23],{...cl,easing:ease});
  return <RouteMap T={T} p={p} lit={p>.2?2:1}/>; };

const Scroll=({children,seed}:{children:React.ReactNode;seed:number})=>
  <Bg seed={seed}><Center top={-50}><div style={{width:1300,padding:'70px 90px',background:'linear-gradient(#e9dcbd,#d8c497)',borderRadius:10,boxShadow:'0 30px 80px rgba(0,0,0,.6)',
    borderTop:`14px solid #a88a52`,borderBottom:`14px solid #a88a52`}}>{children}</div></Center></Bg>;
const Riddle=({t0}:CP)=>{ const T=useT(t0);
  return <Scroll seed={8}><div style={{fontFamily:A,fontSize:36,letterSpacing:8,color:'#7a5a26',opacity:ap(T,af(9,0))}}>HİNT KRALINDAN HÜSREV'E</div>
    <div style={{height:24}}/><Ink text='"Kurallarını çözemezseniz, bize vergi ödersiniz."' a={af(9,.08)} T={T} size={78} color="#2a2017"/></Scroll>; };

const Tavla=({t0}:CP)=>{ const T=useT(t0);
  const tri=(x:number,up:boolean,c:string)=><polygon key={x+''+up} points={up?`${x},300 ${x+40},300 ${x+20},140`:`${x},0 ${x+40},0 ${x+20},160`} fill={c}/>;
  return <Bg seed={9}>
    <div style={{position:'absolute',left:220,top:250,opacity:ap(T,af(10,0)),textAlign:'center'}}><Board size={420} cell={k=>{const p=setupPiece(k); return p?<Pc g={p} size={38} color={sq(k).r<2?'#111':CREAM}/>:null;}}/>
      <Label text="SATRANÇ" o={1} size={50}/><div style={{fontFamily:C,fontStyle:'italic',fontSize:38,color:MUTED}}>Hindistan → İran</div></div>
    <div style={{position:'absolute',left:860,top:380,fontFamily:A,fontSize:120,color:GOLD,opacity:ap(T,af(10,.35))}}>⇄</div>
    <div style={{position:'absolute',left:1220,top:250,opacity:ap(T,af(10,.55)),textAlign:'center'}}>
      <svg width={480} height={300} style={{background:'#5a3d22',border:`6px solid ${GOLD}`,display:'block'}}>
        {Array.from({length:6}).map((_,i)=>[tri(i*40,true,i%2?CREAM:RUST),tri(i*40,false,i%2?RUST:CREAM),tri(240+i*40,true,i%2?CREAM:RUST),tri(240+i*40,false,i%2?RUST:CREAM)])}
        <rect x={236} y={0} width={8} height={300} fill={GOLD}/></svg>
      <div style={{height:120}}/><Label text="TAVLA" o={1} size={50}/><div style={{fontFamily:C,fontStyle:'italic',fontSize:38,color:MUTED}}>Büzürgmihr'in cevabı</div></div>
  </Bg>; };

const Truth=({t0}:CP)=>{ const T=useT(t0);
  return <Bg seed={10}><Center top={-60}><Ink text="Bu hikâye gerçek mi?" a={af(11,0)} T={T} size={110}/><div style={{height:50}}/>
    <RedStamp text="MUHTEMELEN DEĞİL" o={ap(T,af(11,.3),0.25)}/>
    <div style={{height:50}}/><div style={{fontFamily:C,fontStyle:'italic',fontSize:50,color:MUTED,opacity:ap(T,af(11,.6))}}>Ama satrancın İran sarayında ne kadar değerli olduğunu gösteriyor.</div></Center></Bg>; };

const Words=({t0}:CP)=>{ const T=useT(t0);
  const W:[string,string,number][]=[['ŞAH','kral',.45],['MAT','çaresiz',.72]];
  return <Bg seed={11}><div style={{position:'absolute',top:140,left:0,right:0,textAlign:'center'}}><Label text="FARSÇADAN TÜRKÇEYE" o={ap(T,af(12,.05))}/></div>
    <div style={{position:'absolute',top:330,left:0,right:0,display:'flex',justifyContent:'center',gap:160}}>
      {W.map(([w,m,fr])=>{const o=ap(T,af(12,fr)); return <div key={w} style={{textAlign:'center',opacity:o,transform:`scale(${1.2-0.2*o})`}}>
        <div style={{fontFamily:A,fontSize:220,color:GOLD,lineHeight:1}}>{w}</div><div style={{height:3,width:360,background:GOLD,margin:'20px auto'}}/>
        <div style={{fontFamily:C,fontStyle:'italic',fontSize:80,color:CREAM}}>{m}</div></div>;})}
    </div></Bg>; };

const ShahMat=({t0}:CP)=>{ const T=useT(t0); const fall=ap(T,af(13,.35),0.5);
  return <Bg seed={12}><div style={{position:'absolute',left:300,top:260}}><Pc g="♚" size={480} style={{transform:`rotate(${fall*32}deg)`,opacity:1-fall*.45,transformOrigin:'50% 92%'}}/></div>
    <div style={{position:'absolute',left:960,top:330}}><Label text="ŞAH MAT" o={ap(T,af(13,.05))} size={200} sp={10}/>
      <div style={{fontFamily:C,fontStyle:'italic',fontSize:72,color:CREAM,opacity:ap(T,af(13,.55))}}>Kral çaresiz kaldı.</div></div></Bg>; };

const Sissa=({t0}:CP)=>{ const T=useT(t0);
  return <Scroll seed={13}><div style={{fontFamily:A,fontSize:36,letterSpacing:8,color:'#7a5a26',opacity:ap(T,af(14,.1))}}>İBN HALLİKAN · 13. YÜZYIL</div>
    <div style={{height:20}}/><Ink text="Satrancı icat eden bilgenin adı:" a={af(15,.2)} T={T} size={64} color="#2a2017"/>
    <div style={{fontFamily:A,fontSize:170,letterSpacing:20,color:'#8b2f1c',opacity:ap(T,af(15,.7)),transform:`scale(${1.3-0.3*ap(T,af(15,.7))})`}}>SİSSA</div></Scroll>; };

const King=({t0}:CP)=>{ const T=useT(t0);
  return <Bg seed={14}><Center top={-40}><div style={{opacity:ap(T,af(16,0))}}><Pc g="♔" size={300} color={GOLD}/></div>
    <Ink text='"Dilediğini iste."' a={af(16,.6)} T={T} size={110}/></Center></Bg>; };

// Ana sahne: buğday tahtası (satır 17–23)
const fmt=(b:bigint)=>b.toString().replace(/\B(?=(\d{3})+(?!\d))/g,'.');
const pow2=(k:number)=>BigInt(2)**BigInt(k);
const WheatBoard=({t0}:CP)=>{ const T=useT(t0);
  // her karenin dolma anı
  const fillAt=(k:number)=>{
    if(k<3) return af(17,.5+k*.12);
    if(k<6) return af(18,.2+(k-3)*.2);
    if(k<9) return af(19,.15+(k-6)*.25);
    if(k===9) return af(20,.15);
    if(k<20) return af(21,.05+(k-10)*.035);
    if(k<32) return af(22,.05+(k-20)*.03);
    return af(23,.3+(k-32)*.012); };
  let cur=-1; for(let k=0;k<64;k++) if(T>=fillAt(k)) cur=k;
  const tag:[number,string][]=[[9,'bir avuç'],[19,'birkaç çuval'],[31,'koca bir ambar']];
  const sub=T>=af(23,.3)?'…ve tahtanın ikinci yarısı':(tag.find(([k])=>k===cur)?.[1]??'');
  const half=ap(T,af(23,.25),0.6);
  return <Bg seed={15}>
    <div style={{position:'absolute',left:140,top:110}}>
      <Board size={860} glow={half} cell={k=>{const on=T>=fillAt(k); const p=ap(T,fillAt(k),0.3); const r=Math.min(44,8+Math.log2(k+1)*7);
        return on?<div style={{width:r*p,height:r*p,borderRadius:99,background:`radial-gradient(circle, #f5d58c, ${GOLD})`,boxShadow:'0 0 14px rgba(222,178,92,.9)',
          display:'flex',justifyContent:'center',alignItems:'center',fontFamily:A,fontSize:18,color:NAVY}}>{k<4?String(2**k):''}</div>:null;}}/></div>
    <div style={{position:'absolute',left:1110,top:190,width:720}}>
      <Label text={cur>=0?`${cur+1}. KARE`:'1. KARE'} o={ap(T,af(17,.45))} size={60}/>
      <div style={{fontFamily:A,fontSize:cur>=50?64:cur>=31?96:150,color:CREAM,lineHeight:1.1,marginTop:10,opacity:ap(T,af(17,.45))}}>{fmt(pow2(Math.max(0,cur)))}</div>
      <div style={{fontFamily:F,fontSize:38,color:MUTED,letterSpacing:2}}>buğday tanesi</div>
      <div style={{height:50}}/>
      <div style={{fontFamily:C,fontStyle:'italic',fontSize:72,color:GOLD}}>{sub}</div>
      <div style={{position:'absolute',top:640,fontFamily:A,fontSize:56,color:RUST,opacity:ap(T,af(17,.7))*(T<af(20,0)?1:0)}}>HER KAREDE ×2</div>
    </div></Bg>; };

const BigNum=({t0}:CP)=>{ const T=useT(t0); const s=fmt(pow2(64)-BigInt(1)); const n=Math.floor(interpolate(T,[af(24,.15),af(24,.7)],[0,s.length],cl));
  return <Bg seed={16}><Center top={-60}><Label text="64 KARENİN TOPLAMI" o={ap(T,af(24,0))}/><div style={{height:30}}/>
    <div style={{fontFamily:A,fontSize:118,color:CREAM,letterSpacing:2}}>{s.slice(0,n)}<span style={{color:GOLD,opacity:n<s.length?1:0}}>▍</span></div>
    <div style={{height:30}}/><div style={{fontFamily:C,fontStyle:'italic',fontSize:64,color:GOLD,opacity:ap(T,af(24,.75))}}>18 kentilyondan fazla buğday tanesi</div></Center></Bg>; };

const Years=({t0}:CP)=>{ const T=useT(t0); const p=interpolate(T,[af(25,.3),af(25,.9)],[0,1],{...cl,easing:Easing.in(Easing.quad)});
  return <Bg seed={17}><Center top={-60}><Label text="BUGÜNKÜ DÜNYA ÜRETİMİYLE" o={ap(T,af(25,0))}/><div style={{height:20}}/>
    <div style={{fontFamily:A,fontSize:260,color:GOLD,lineHeight:1}}>~{Math.round(p*1000).toLocaleString('tr-TR')}</div>
    <div style={{fontFamily:A,fontSize:80,color:CREAM,letterSpacing:10}}>YIL</div>
    <div style={{width:1100,height:16,background:'rgba(239,230,212,.15)',borderRadius:8,margin:'40px auto 0'}}><div style={{width:`${p*100}%`,height:'100%',background:GOLD,borderRadius:8}}/></div></Center></Bg>; };

const Debt=({t0}:CP)=>{ const T=useT(t0);
  return <Bg seed={18}><Center top={-40}><div style={{opacity:.5*ap(T,af(26,0))}}><Pc g="♚" size={260}/></div>
    <Ink text="Hazineler yetmedi." a={af(26,.05)} T={T} size={100}/><Ink text="Kral, bilgeye borçlu kaldı." a={af(26,.45)} T={T} size={84} color={GOLD}/></Center></Bg>; };

const Card=({label,lines,t0,kind='bize'}:{label:string;lines:[string,number,number?,string?][];t0:number;kind?:'bize'|'itiraz'})=>{ const T=useT(t0);
  const c=kind==='bize'?GOLD:RUST;
  return <Bg seed={19}><Center top={-40}><div style={{borderLeft:`8px solid ${c}`,padding:'20px 60px',textAlign:'left',maxWidth:1500}}>
    <Label text={label} o={ap(T,t0+0.2)} color={c} sp={10}/><div style={{height:24}}/>
    {lines.map(([s,a,size,col],i)=><Ink key={i} text={s} a={a} T={T} size={size??88} color={col??CREAM}/>)}</div></Center></Bg>; };
const Bence=({t0}:CP)=><Card t0={t0} label="BENCE" lines={[['Asıl konu buğday değil,',af(27,.3)],['aklımızın kör noktası.',af(27,.65),104,GOLD]]}/>;

const LinExp=({t0}:CP)=>{ const T=useT(t0); const p1=interpolate(T,[af(28,.1),af(28,.45)],[0,1],cl); const p2=interpolate(T,[af(28,.55),af(28,.95)],[0,1],cl);
  const X0=260,Y0=900,W=1400,H=720; const exp=Array.from({length:60}).map((_,i)=>{const x=i/59; return `${X0+x*W},${Y0-H*(Math.pow(2,x*10)-1)/1023}`;}).join(' ');
  return <Bg seed={20}><svg width={1920} height={1080} style={{position:'absolute'}}>
      <line x1={X0} y1={Y0} x2={X0+W} y2={Y0} stroke={MUTED} strokeWidth={3}/><line x1={X0} y1={Y0} x2={X0} y2={Y0-H-20} stroke={MUTED} strokeWidth={3}/>
      <line x1={X0} y1={Y0} x2={X0+W*p1} y2={Y0-H*0.35*p1} stroke={CREAM} strokeWidth={8} strokeLinecap="round"/>
      <polyline points={exp} fill="none" stroke={GOLD} strokeWidth={10} strokeLinecap="round" pathLength={1} strokeDasharray="1 1" strokeDashoffset={1-p2} style={{filter:'drop-shadow(0 0 10px rgba(222,178,92,.8))'}}/></svg>
    <div style={{position:'absolute',left:1250,top:560,fontFamily:C,fontStyle:'italic',fontSize:56,color:CREAM,opacity:ap(T,af(28,.3))}}>düz çizgi</div>
    <div style={{position:'absolute',left:1350,top:160,fontFamily:A,fontSize:64,color:GOLD,opacity:ap(T,af(28,.85))}}>KATLANARAK</div></Bg>; };

const Three=({t0}:CP)=>{ const T=useT(t0); const items:[string,number][]=[['BİR SALGIN',.05],['BİR BORCUN FAİZİ',.35],['YÜZDE BİR ALIŞKANLIK',.65]];
  return <Bg seed={21}><div style={{position:'absolute',top:300,left:0,right:0,display:'flex',justifyContent:'center',gap:60}}>
    {items.map(([l,fr],i)=>{const o=ap(T,af(29,fr)); const p=interpolate(T,[af(29,fr),af(29,fr)+2.5],[0,1],cl);
      const pts=Array.from({length:30}).map((_,j)=>{const x=j/29; return `${20+x*360},${300-260*(Math.pow(2,x*8)-1)/255}`;}).join(' ');
      return <div key={i} style={{width:440,opacity:o,textAlign:'center'}}><svg width={400} height={320}><line x1={20} y1={300} x2={380} y2={300} stroke={MUTED} strokeWidth={2}/>
        <polyline points={pts} fill="none" stroke={GOLD} strokeWidth={7} pathLength={1} strokeDasharray="1 1" strokeDashoffset={1-p}/></svg>
        <div style={{fontFamily:A,fontSize:40,letterSpacing:3,color:CREAM,marginTop:20}}>{l}</div></div>;})}
  </div></Bg>; };

const Half=({t0}:CP)=>{ const T=useT(t0); const g=ap(T,af(30,.45),0.8);
  return <Bg seed={22}><div style={{position:'absolute',left:560,top:70}}>
    <Board size={800} cell={k=>k<32?<div style={{width:16,height:16,borderRadius:99,background:GOLD,opacity:.35}}/>:<div style={{width:'100%',height:'100%',background:`rgba(222,178,92,${.75*g})`,boxShadow:g>0?`inset 0 0 20px rgba(255,230,160,${g})`:'none'}}/>}/></div>
    <AbsoluteFill style={{background:'linear-gradient(rgba(10,13,24,0) 60%, rgba(10,13,24,.9))'}}/>
    <div style={{position:'absolute',bottom:150,left:0,right:0,textAlign:'center'}}><Ink text="Fark ettiğimizde, çoğu zaman tahtanın ikinci yarısındayızdır." a={af(30,.4)} T={T} size={64}/></div></Bg>; };

const Book=({t0}:CP)=>{ const T=useT(t0); const o=ap(T,af(31,.35),0.8);
  return <Bg seed={23}><Center top={-40}><div style={{display:'flex',opacity:o,transform:`perspective(1600px) rotateX(${(1-o)*30}deg)`}}>
    {[0,1].map(i=><div key={i} style={{width:560,height:640,background:'linear-gradient(#ecdfc2,#d6c294)',boxShadow:'0 30px 80px rgba(0,0,0,.6)',padding:50,boxSizing:'border-box',
      borderRadius:i?'0 10px 10px 0':'10px 0 0 10px',borderLeft:i?'2px solid #a88a52':'none',textAlign:'center'}}>
      {i===0?<><div style={{fontFamily:C,fontStyle:'italic',fontSize:40,color:'#6b4a1e'}}>Libro de los juegos</div><div style={{fontFamily:A,fontSize:36,color:'#8b2f1c',letterSpacing:4,marginTop:20}}>OYUNLAR KİTABI</div>
        <div style={{fontFamily:C,fontSize:30,color:'#2a2017',marginTop:40,lineHeight:1.5}}>Kastilya Kralı Alfonso<br/>Satranç · Zar · Tavla<br/>Yüzlerce resimli sayfa</div></>
      :<div style={{marginTop:60,display:'inline-block'}}><Board size={380} cell={k=>{const p=setupPiece(k); return p&&ap(T,af(31,.6))?<Pc g={p} size={34} color={sq(k).r<2?'#111':CREAM}/>:null;}}/></div>}</div>)}
  </div></Center></Bg>; };

const Slow=({t0}:CP)=>{ const T=useT(t0);
  return <Bg seed={24}><Center top={-40}><Ink text="O zamanki satranç," a={af(32,.05)} T={T} size={90} color={MUTED}/><Ink text="bugünkünden çok daha yavaştı." a={af(32,.4)} T={T} size={104} color={GOLD}/></Center></Bg>; };

const QK=27; // d4
const Vizier=({t0,neu}:CP&{neu?:boolean})=>{ const T=useT(t0); const li=neu?34:33; const qr=sq(QK);
  const reach=(k:number)=>{const {r,c}=sq(k); const dr=r-qr.r, dc=c-qr.c; if(k===QK) return 0;
    if(!neu) return Math.abs(dr)===1&&Math.abs(dc)===1?1:0;
    if(dr===0||dc===0||Math.abs(dr)===Math.abs(dc)) return Math.max(Math.abs(dr),Math.abs(dc)); return 0;};
  return <Bg seed={25}><div style={{position:'absolute',left:200,top:110}}>
    <Board size={860} cell={k=>{const d=reach(k); if(k===QK) return <Pc g="♛" size={92} color={GOLD}/>;
      if(!d) return null; const o=ap(T,af(li,.45)+d*0.12,0.25);
      return <div style={{width:34,height:34,borderRadius:99,background:neu?GOLD:RUST,opacity:o,boxShadow:`0 0 16px ${neu?GOLD:RUST}`}}/>;}}/></div>
    <div style={{position:'absolute',left:1170,top:300,width:640}}>
      <Label text={neu?'YENİ VEZİR':'ESKİ VEZİR'} o={ap(T,af(li,.1))} size={80} color={neu?GOLD:RUST}/>
      <div style={{height:20}}/><Ink text={neu?'Her yöne, istediği kadar.':'Sadece bir kare, çapraz.'} a={af(li,.45)} T={T} size={70}/>
      {neu?<div style={{fontFamily:F,fontSize:34,color:MUTED,letterSpacing:3,marginTop:40,opacity:ap(T,af(li,.2))}}>İSPANYA · 1400'LERİN SONU</div>:null}</div></Bg>; };
const VizierOld=(p:CP)=><Vizier {...p}/>; const VizierNew=(p:CP)=><Vizier {...p} neu/>;

const MadQ=({t0}:CP)=>{ const T=useT(t0);
  return <Bg seed={26}><Center top={-60}><div style={{fontFamily:C,fontSize:170,color:GOLD,lineHeight:.6,opacity:ap(T,af(36,.3))}}>“</div>
    <Ink text="Deli kraliçenin satrancı" a={af(36,.45)} T={T} size={130}/><div style={{height:20}}/>
    <Label text="AVRUPA · 15. YÜZYILIN SONU" o={ap(T,af(36,.75))} size={36}/></Center></Bg>; };

const Vezir=({t0}:CP)=>{ const T=useT(t0);
  return <Bg seed={27}><div style={{position:'absolute',top:250,left:0,right:0,display:'flex',justifyContent:'center',gap:140}}>
    <div style={{textAlign:'center',opacity:ap(T,af(37,.05))}}><Label text="AVRUPA" o={1} size={44} color={MUTED}/><Pc g="♛" size={240}/>
      <div style={{fontFamily:C,fontStyle:'italic',fontSize:84,color:CREAM}}>kraliçe</div></div>
    <div style={{textAlign:'center',opacity:ap(T,af(37,.55))}}><Label text="TÜRKÇE" o={1} size={44} color={MUTED}/><Pc g="♛" size={240} color={GOLD}/>
      <div style={{fontFamily:A,fontSize:110,color:GOLD,letterSpacing:6}}>VEZİR</div></div></div></Bg>; };

const Origin=({t0}:CP)=>{ const T=useT(t0);
  const Q:[string,number,number,number][]=[['HİNDİSTAN?',1560,500,.45],['ORTA ASYA?',1380,250,.55],['ÇİN?',1760,330,.65]];
  return <RouteMap T={T} p={1} lit={0} extra={<>
    {Q.map(([n,x,y,fr])=>{const o=ap(T,af(38,fr)); return <div key={n} style={{position:'absolute',left:x-200,width:400,top:y-60,textAlign:'center',opacity:o}}>
      <div style={{fontFamily:A,fontSize:90,color:GOLD}}>?</div><div style={{fontFamily:A,fontSize:34,letterSpacing:4,color:CREAM}}>{n}</div></div>;})}
    <div style={{position:'absolute',left:0,right:0,top:780,textAlign:'center'}}><RedStamp text="SİSSA? KANIT YOK" o={ap(T,af(39,.6),0.25)} size={64} rot={-4}/></div></>}/>; };

const Chain3=({t0}:CP)=>{ const T=useT(t0); const C3:[string,string,string][]=[['♝','fil','Hindistan'],['♚','şah','İran'],['♛','kraliçe','Avrupa']];
  return <Bg seed={28}><div style={{position:'absolute',top:120,left:0,right:0,textAlign:'center'}}><Ink text="Her kültür onu biraz değiştirdi." a={af(40,.4)} T={T} size={76}/></div>
    <div style={{position:'absolute',top:360,left:0,right:0,display:'flex',justifyContent:'center',alignItems:'center',gap:50}}>
    {C3.map(([g,w,p],i)=>{const o=ap(T,af(40,.5+i*.12)); return <React.Fragment key={w}>{i>0?<div style={{fontFamily:A,fontSize:70,color:MUTED,opacity:o}}>→</div>:null}
      <div style={{textAlign:'center',opacity:o,width:340}}><Pc g={g} size={200} color={i===2?GOLD:CREAM}/><div style={{fontFamily:C,fontStyle:'italic',fontSize:72,color:CREAM}}>{w}</div>
      <div style={{fontFamily:A,fontSize:34,letterSpacing:4,color:GOLD}}>{p.toLocaleUpperCase('tr-TR')}</div></div></React.Fragment>;})}</div></Bg>; };

const Lesson=({t0}:CP)=>{ const T=useT(t0);
  return <Bg seed={29}><Center top={-60}><Label text="BİLGENİN DERSİ" o={ap(T,af(42,.4))}/><div style={{height:30}}/>
    <Ink text="Küçük başlayan şeyi" a={af(42,.6)} T={T} size={110}/><Ink text="asla küçümseme." a={af(42,.75)} T={T} size={130} color={GOLD}/></Center></Bg>; };

const Grow=({t0}:CP)=>{ const T=useT(t0); const I:[string,number][]=[['BİR BUĞDAY TANESİ',.05],['BİR OYUN',.22],['BİR ALIŞKANLIK',.38]];
  return <Bg seed={30}><div style={{position:'absolute',left:260,top:250}}>
    {I.map(([l,fr],i)=>{const o=ap(T,af(43,fr)); return <div key={l} style={{fontFamily:A,fontSize:86,letterSpacing:4,color:CREAM,opacity:o,transform:`translateX(${(1-o)*-40}px)`,marginBottom:20}}>{l}</div>;})}</div>
    <div style={{position:'absolute',left:1150,top:330,fontFamily:A,fontSize:110,color:MUTED,opacity:ap(T,af(43,.55))}}>→</div>
    <div style={{position:'absolute',left:1350,top:240,textAlign:'center',opacity:ap(T,af(43,.65))}}><Pc g="♔" size={260} color={GOLD}/>
      <div style={{fontFamily:C,fontStyle:'italic',fontSize:56,color:CREAM}}>bir krallığı değiştirir</div></div></Bg>; };

const FinalQ=({t0}:CP)=>{ const T=useT(t0); const k=Math.floor(interpolate(T,[af(44,0),af(44,.9)],[0,63],cl));
  return <Bg seed={31}><div style={{position:'absolute',left:560,top:70,opacity:.5}}><Board size={800} cell={j=>j===k?<div style={{width:'100%',height:'100%',background:GOLD,boxShadow:'0 0 40px rgba(222,178,92,1)'}}/>:null}/></div>
    <AbsoluteFill style={{background:'radial-gradient(ellipse at center, rgba(10,13,24,.8), rgba(10,13,24,.4))'}}/>
    <Center top={-40}><Ink text="Peki sen şu an" a={af(44,.05)} T={T} size={100}/><Ink text="hangi karedesin?" a={af(44,.35)} T={T} size={140} color={GOLD}/></Center></Bg>; };

// ---------- Tablolar ----------
const ART:Record<string,{credit:string;fit?:boolean}>={
  radha:{credit:'Radha ve Krişna satranç oynarken · Hint minyatürü',fit:true},
  isabella:{credit:'Juan de Flandes · Kastilyalı İsabella · 1500–1504',fit:true},
  anguissola:{credit:'Sofonisba Anguissola · Satranç Oyunu · 1555'},
};
const Painting=({img,p,fx=.5,fy=.5,s0=1,s1=1.12,dark=0}:{img:string;p:number;fx?:number;fy?:number;s0?:number;s1?:number;dark?:number})=>{
  const s=s0+(s1-s0)*p; const fit=ART[img].fit; const src=staticFile(`sat/${img}.jpg`);
  return <AbsoluteFill style={{overflow:'hidden',background:NAVY}}>
    {fit?<AbsoluteFill><Img src={src} style={{width:'100%',height:'100%',objectFit:'cover',filter:'blur(40px) brightness(.4)',transform:'scale(1.2)'}}/></AbsoluteFill>:null}
    <AbsoluteFill><Img src={src} style={{width:'100%',height:'100%',objectFit:fit?'contain':'cover',objectPosition:`${fx*100}% ${fy*100}%`,transformOrigin:`${fx*100}% ${fy*100}%`,transform:`scale(${s})`}}/></AbsoluteFill>
    {dark?<AbsoluteFill style={{background:`rgba(10,13,24,${dark})`}}/>:null}
    <Dust seed={img.length}/>
  </AbsoluteFill>; };

// ---------- Sahne listesi ----------
type Shot={line:number;code?:string;img?:string;fx?:number;fy?:number;s0?:number;s1?:number;dark?:number};
const SHOTS:Shot[]=[
  {line:0,code:'hook'},{line:1,code:'board64'},{line:2,code:'route'},{line:3,code:'question'},
  {line:4,img:'radha',s0:1,s1:1.08},{line:5,code:'four'},{line:6,code:'army'},{line:7,code:'fil'},
  {line:8,code:'mapPersia'},{line:9,code:'riddle'},{line:10,code:'tavla'},{line:11,code:'truth'},{line:12,code:'words'},{line:13,code:'shahmat'},
  {line:14,code:'sissa'},{line:16,code:'king'},{line:17,code:'wheat'},{line:24,code:'bignum'},{line:25,code:'years'},{line:26,code:'debt'},
  {line:27,code:'bence'},{line:28,code:'linexp'},{line:29,code:'three'},{line:30,code:'half'},
  {line:31,code:'book'},{line:32,code:'slow'},{line:33,code:'vizOld'},{line:34,code:'vizNew'},{line:35,img:'isabella',s0:1,s1:1.1},{line:36,code:'madq'},{line:37,code:'vezir'},
  {line:38,code:'origin'},{line:40,code:'chain3'},{line:41,img:'anguissola',fx:.45,fy:.6,s0:1.05,s1:1.22,dark:.15},{line:42,code:'lesson'},{line:43,code:'grow'},{line:44,code:'final'},
];
const CODE:Record<string,React.FC<CP>>={hook:HookBoard,board64:Board64,route:Route,question:Question,mapIndia:MapIndia,four:Four,army:Army,fil:Fil,
  mapPersia:MapPersia,riddle:Riddle,tavla:Tavla,truth:Truth,words:Words,shahmat:ShahMat,sissa:Sissa,king:King,wheat:WheatBoard,bignum:BigNum,years:Years,debt:Debt,
  bence:Bence,linexp:LinExp,three:Three,half:Half,book:Book,slow:Slow,vizOld:VizierOld,vizNew:VizierNew,madq:MadQ,vezir:Vezir,origin:Origin,chain3:Chain3,
  lesson:Lesson,grow:Grow,final:FinalQ};

const TIN=14;
const isCh=(s:Shot)=>CH_LINES.includes(s.line);
const PRE=(s:Shot,i:number)=>i===0?0:isCh(s)?0.95:0.35;
const L44=LINES[44]; const END_T=L44.t+L44.d+0.6;
const Scene=({s,n,t0}:{s:Shot;n:number;t0:number})=>{ const f=useCurrentFrame();
  const q=interpolate(f,[0,TIN],[0,1],{...cl,easing:ease}); const C_=s.code?CODE[s.code]:null;
  const p=interpolate(f,[0,n],[0,1],{...cl,easing:Easing.inOut(Easing.quad)});
  return <AbsoluteFill style={{opacity:t0===0?1:q}}>
    {s.img?<Painting img={s.img} p={p} fx={s.fx} fy={s.fy} s0={s.s0} s1={s.s1} dark={s.dark}/>:null}
    {C_?<C_ n={n} t0={t0}/>:null}</AbsoluteFill>; };

const Credit=({text,n}:{text:string;n:number})=>{ const f=useCurrentFrame(); const o=interpolate(f,[10,30,n-20,n],[0,.85,.85,0],cl);
  return <div style={{position:'absolute',right:46,top:40,opacity:o,fontFamily:F,fontSize:24,color:CREAM,letterSpacing:1,textShadow:'0 2px 8px #000, 0 0 2px #000'}}>{text}</div>; };

const CH_PRE=1.5, CH_POST=0.9;
const ChapterCard=({num,title,n}:{num:string;title:string;n:number})=>{ const f=useCurrentFrame();
  const bg=interpolate(f,[0,12,n-16,n],[0,1,1,0],{...cl,easing:Easing.inOut(Easing.quad)});
  const o=interpolate(f,[14,24,n-18,n-6],[0,1,1,0],cl); const line=interpolate(f,[16,40],[0,1],{...cl,easing:ease});
  const y=interpolate(f,[14,30],[24,0],{...cl,easing:Easing.out(Easing.cubic)}); const sp=interpolate(f,[14,56],[28,12],{...cl,easing:Easing.out(Easing.cubic)});
  return <AbsoluteFill style={{justifyContent:'center',alignItems:'center'}}>
    <AbsoluteFill style={{background:`radial-gradient(ellipse at center, #141a2e, ${NAVY} 75%)`,opacity:bg}}/>
    <div style={{textAlign:'center',opacity:o,transform:`translateY(${y}px)`,marginTop:-80,position:'relative'}}>
      <div style={{fontFamily:A,fontSize:46,color:GOLD,letterSpacing:sp}}>BÖLÜM {num}</div>
      <div style={{height:3,width:700*line,background:`linear-gradient(90deg, transparent, ${GOLD}, transparent)`,margin:'18px auto'}}/>
      <div style={{fontFamily:C,fontStyle:'italic',fontSize:104,color:CREAM}}>{title}</div></div></AbsoluteFill>; };

const STAMPS:[number,string][]=[[4,'KUZEY HİNDİSTAN · 6. YÜZYIL'],[8,'SASANİ İRANI'],[31,'KASTİLYA · 1283'],[35,'KASTİLYALI İSABELLA']];
const Stamp=({text,n}:{text:string;n:number})=>{ const f=useCurrentFrame();
  const chars=Math.floor(interpolate(f,[8,8+text.length*1.6],[0,text.length],cl)); const o=interpolate(f,[0,8,n-15,n],[0,1,1,0],cl);
  return <div style={{position:'absolute',left:70,top:70,opacity:o,display:'flex',alignItems:'center',gap:18}}>
    <div style={{width:6,height:56,background:GOLD}}/>
    <div style={{fontFamily:A,fontSize:44,letterSpacing:5,color:CREAM,textShadow:'0 3px 14px #000, 0 0 2px #000'}}>{text.slice(0,chars)}</div></div>; };

const EndCard=()=>{ const f=useCurrentFrame(); const o=interpolate(f,[0,20],[0,1],cl); const pop=interpolate(f,[30,40,46],[0,1.12,1],cl);
  return <AbsoluteFill style={{justifyContent:'center',alignItems:'center',opacity:o,background:'radial-gradient(circle, rgba(10,13,24,.6), rgba(10,13,24,.97))'}}>
    <div style={{textAlign:'center',marginTop:-140}}><div style={{fontFamily:A,fontSize:150,color:GOLD,letterSpacing:8}}>BALDIRAN</div>
      <div style={{fontFamily:C,fontStyle:'italic',fontSize:52,color:CREAM}}>Felsefe ve tarih, sorgulayarak.</div>
      <div style={{display:'inline-block',marginTop:30,transform:`scale(${pop})`,fontFamily:F,fontWeight:700,fontSize:40,color:NAVY,background:GOLD,padding:'12px 38px',borderRadius:99}}>ABONE OL</div></div></AbsoluteFill>; };

function chunks(line:{t:number;d:number;text:string}){
  const words=line.text.split(' '); const out:string[]=[]; let cur='';
  for(const w of words){ if((cur+' '+w).trim().length>46 && cur){out.push(cur.trim()); cur=w;} else cur+=' '+w; }
  if(cur.trim()) out.push(cur.trim());
  const total=out.reduce((a,b)=>a+b.length,0); let acc=line.t;
  return out.map(c=>{const d=line.d*c.length/total; const r={t:acc,d,text:c}; acc+=d; return r;}); }
const HIDE:[number,number][]=[[LINES[0].t,LINES[0].t+LINES[0].d]];
const CAPS=LINES.flatMap(chunks).filter(c=>!HIDE.some(([a,b])=>c.t>=a-0.05&&c.t<b));
const Caption=({text,n}:{text:string;n:number})=>{ const f=useCurrentFrame(); const o=interpolate(f,[0,5,Math.max(6,n-4),Math.max(7,n)],[0,1,1,0],cl);
  return <div style={{position:'absolute',bottom:64,left:0,right:0,textAlign:'center',opacity:o}}>
    <span style={{fontFamily:F,fontWeight:600,fontSize:48,color:CREAM,background:'rgba(10,13,24,.72)',padding:'8px 22px',borderRadius:10}}>{text}</span></div>; };
const Grain=()=>{ const f=Math.floor(useCurrentFrame()/2);
  return <AbsoluteFill style={{backgroundImage:NOISE,backgroundPosition:`${Math.floor(random('x'+f)*220)}px ${Math.floor(random('y'+f)*220)}px`,opacity:.05,mixBlendMode:'overlay'}}/>; };
const Progress=()=>{ const t=useCurrentFrame()/FPS; const starts=CH_LINES.map(c=>LINES[c].t); const ends=[...starts.slice(1),END];
  return <div style={{position:'absolute',top:0,left:0,right:0,height:6,display:'flex',gap:4,opacity:.9}}>
    <div style={{flex:starts[0],background:'rgba(239,230,212,.18)',position:'relative'}}><div style={{position:'absolute',inset:0,width:`${Math.min(1,t/starts[0])*100}%`,background:GOLD}}/></div>
    {starts.map((s,i)=>{const p=Math.max(0,Math.min(1,(t-s)/(ends[i]-s)));
      return <div key={i} style={{flex:ends[i]-s,background:'rgba(239,230,212,.18)',position:'relative'}}><div style={{position:'absolute',inset:0,width:`${p*100}%`,background:GOLD}}/></div>;})}</div>; };

// ---------- Efekt sesleri: az ve kısık. Sahne değişimlerinde ses yok. ----------
type Sfx=[number,string,number];
const SFX:Sfx[]=[
  ...CH_LINES.map(li=>[LINES[li].t-CH_PRE,'whoosh',.16] as Sfx),
  [af(0,.55),'boom',.22],
  [af(11,.3),'stamp',.3],
  [af(13,.35),'boom',.2],
  [af(17,.5),'coin',.2],[af(17,.62),'coin',.2],[af(17,.74),'coin',.2],
  [af(23,.25),'riser',.25],
  [af(39,.6),'stamp',.28],
  [END_T,'ding',.25],
];

export const Satranc=()=>{
  return <AbsoluteFill style={{background:NAVY}}>
    {SHOTS.map((s,i)=>{const st=Math.max(0,LINES[s.line].t-PRE(s,i)); const nx=SHOTS[i+1];
      const e=nx?LINES[nx.line].t-PRE(nx,i+1)+TIN/FPS+0.05:END; const n=Math.round((e-st)*FPS); const t0=Math.round(st*FPS)/FPS;
      return <Sequence key={i} name={`Sahne ${i+1} (${s.img??s.code})`} from={Math.round(st*FPS)} durationInFrames={n}><Scene s={s} n={n} t0={t0}/></Sequence>;})}
    <AbsoluteFill style={{background:'radial-gradient(ellipse at center, rgba(0,0,0,0) 60%, rgba(6,8,16,.55) 100%)'}}/>
    <Grain/>
    {SHOTS.map((s,i)=>{ if(!s.img) return null; const nx=SHOTS[i+1]; const st=LINES[s.line].t+0.3; const n=Math.round(((nx?LINES[nx.line].t:END)-st-0.2)*FPS);
      return n>60?<Sequence key={'cr'+i} from={Math.round(st*FPS)} durationInFrames={n}><Credit text={ART[s.img].credit} n={n}/></Sequence>:null;})}
    {STAMPS.map(([li,txt])=>{const n=Math.round(Math.min(4.5,LINES[li].d+0.5)*FPS);
      return <Sequence key={'st'+li} name={`Damga: ${txt}`} from={Math.round((LINES[li].t+0.2)*FPS)} durationInFrames={n}><Stamp text={txt} n={n}/></Sequence>;})}
    <Sequence name="Kapanış" from={Math.round(END_T*FPS)}><EndCard/></Sequence>
    {CAPS.filter(c=>c.t<END_T).map((c,i)=>{const n=Math.max(14,Math.round(c.d*FPS)); return <Sequence key={'c'+i} from={Math.round(c.t*FPS)} durationInFrames={n} layout="none"><Caption text={c.text} n={n}/></Sequence>;})}
    {CH_LINES.map((li,k)=>{const n=Math.round((CH_PRE+CH_POST)*FPS); return <Sequence key={'ch'+li} name={`Bölüm ${CH_TITLES[k][0]}`} from={Math.round((LINES[li].t-CH_PRE)*FPS)} durationInFrames={n}><ChapterCard num={CH_TITLES[k][0]} title={CH_TITLES[k][1]} n={n}/></Sequence>;})}
    {HAS_VOICE?<Audio src={staticFile('sat/voice.mp3')}/>:null}
    {SFX.map(([t,f,v],i)=><Sequence key={'sx'+i} name={`Efekt: ${f}`} from={Math.max(0,Math.round(t*FPS))} layout="none"><Audio src={staticFile(`sat/sfx/${f}.wav`)} volume={v}/></Sequence>)}
    <Progress/>
  </AbsoluteFill>;
};
