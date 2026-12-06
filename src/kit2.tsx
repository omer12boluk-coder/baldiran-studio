// Baldıran çizim dili v2 (6 Ara 2026): kalın siyah kontur, düz renk, sert gölge,
// polaroid fotoğraf kartı, konturlu kart etiketler, ızgaralı zemin, büyük kafalı karakterler.
// Eski kit.tsx'e dokunmaz; yeni videolar bunu kullanır.
import React from 'react';
import {AbsoluteFill, Img, interpolate, spring, useCurrentFrame} from 'remotion';
import {A,F,GOLD,CREAM,NAVY,FPS,cl} from './kit';

export const INK='#1a1410', RED2='#c8432f', SAND='#d9b47a', SAND2='#c29a5c';
const ent=(f:number,at:number,d=12)=>spring({frame:f-at,fps:FPS,config:{damping:d}});

// Izgaralı koyu zemin (çizim kâğıdı)
export const GridBg=({color=NAVY,line='rgba(222,178,92,.09)',step=60}:{color?:string;line?:string;step?:number})=>
 <AbsoluteFill style={{background:color,
  backgroundImage:`linear-gradient(${line} 2px, transparent 2px), linear-gradient(90deg, ${line} 2px, transparent 2px)`,
  backgroundSize:`${step}px ${step}px`}}>
  <AbsoluteFill style={{background:'radial-gradient(ellipse at 50% 45%, rgba(0,0,0,0) 40%, rgba(0,0,0,.55) 100%)'}}/>
 </AbsoluteFill>;

// Polaroid: görsel kartı. enter = giriş karesi (sahne içi)
export const Polaroid=({src,x,y,w,h,rot=-3,label,enter=0,zoom=[1,1.12],n=120}:
 {src:string;x:number;y:number;w:number;h:number;rot?:number;label?:string;enter?:number;zoom?:number[];n?:number})=>{
 const f=useCurrentFrame();const e=ent(f,enter,13);const z=interpolate(f,[enter,enter+n],zoom,cl);
 return <div style={{position:'absolute',left:x,top:y,width:w,transform:`rotate(${rot+(1-e)*8}deg) scale(${0.6+0.4*e})`,opacity:Math.min(1,e*1.4),
  background:'#f3ead8',border:`6px solid ${INK}`,padding:'22px 22px 0 22px',boxShadow:`16px 18px 0 rgba(0,0,0,.5)`}}>
  <div style={{width:w-56,height:h,overflow:'hidden',border:`4px solid ${INK}`}}>
   <Img src={src} style={{width:'100%',height:'100%',objectFit:'cover',transform:`scale(${z})`}}/></div>
  <div style={{height:label?110:30,display:'flex',alignItems:'center',justifyContent:'center',fontFamily:A,fontSize:62,color:INK,letterSpacing:3}}>{label}</div>
 </div>;};

// Konturlu kart etiket (HTML katmanı). parts: [metin, renk] dizisi
export const Card=({x,y,parts,fs=64,enter=0,rot=0,bg=CREAM,w}:{x:number;y:number;parts:[string,string?][];fs?:number;enter?:number;rot?:number;bg?:string;w?:number})=>{
 const f=useCurrentFrame();const e=ent(f,enter,11);
 return <div style={{position:'absolute',left:x,top:y,transform:`translate(-50%,0) rotate(${rot}deg) scale(${e})`,opacity:Math.min(1,e*1.5),
  background:bg,border:`6px solid ${INK}`,borderRadius:24,boxShadow:`0 12px 0 ${INK}`,padding:'14px 34px',width:w,textAlign:'center',
  fontFamily:A,fontSize:fs,lineHeight:1.1,letterSpacing:2,whiteSpace:w?'normal':'nowrap'}}>
  {parts.map(([t,c],i)=><span key={i} style={{color:c||INK}}>{t}</span>)}</div>;};

// Büyük başlık: kontur + gölge + kırmızı alt çizgi
export const Title2=({lines,y=230,enter=0,under=true}:{lines:[string,string,number][];y?:number;enter?:number;under?:boolean})=>{
 const f=useCurrentFrame();const e=ent(f,enter,10);const u=interpolate(f,[enter+8,enter+20],[0,1],cl);
 return <div style={{position:'absolute',top:y,left:30,right:30,textAlign:'center',transform:`scale(${0.75+0.25*e})`,opacity:Math.min(1,e*1.5)}}>
  {lines.map(([t,c,fs],i)=><div key={i} style={{fontFamily:A,fontSize:fs,lineHeight:1.02,color:c,WebkitTextStroke:`5px ${INK}`,paintOrder:'stroke fill',textShadow:`0 9px 0 ${INK}`}}>{t}</div>)}
  {under&&<div style={{margin:'14px auto 0',height:14,width:`${60*u}%`,background:RED2,borderRadius:7,border:`4px solid ${INK}`}}/>}
 </div>;};

// SVG konuşma balonu (konturlu)
export const Bubble2=({x,y,text,s=1,fs=56,w=0}:{x:number;y:number;text:string;s?:number;fs?:number;w?:number})=>{const ww=w||text.length*fs*0.6+80;
 return <g transform={`translate(${x},${y}) scale(${s})`}>
  <path d={`M${-ww/2+30} -66 H${ww/2-30} Q${ww/2} -66 ${ww/2} -36 V26 Q${ww/2} 56 ${ww/2-30} 56 H10 L-40 110 L-30 56 H${-ww/2+30} Q${-ww/2} 56 ${-ww/2} 26 V-36 Q${-ww/2} -66 ${-ww/2+30} -66Z`}
   fill={CREAM} stroke={INK} strokeWidth="7" strokeLinejoin="round"/>
  <text x="0" y={fs*0.32} textAnchor="middle" fontFamily={A} fontSize={fs} fill={INK} letterSpacing="2">{text}</text></g>;};

// Büyük kafalı, konturlu karakter. Orijin: ayak hizası. kind: arsimet | asker | marcellus
type K='arsimet'|'asker'|'marcellus';
type Pose='stand'|'draw'|'sword'|'swordDown'|'point';
export const Person2=({x,y,s=1,kind,pose='stand',face='calm',flip=false,dim=1}:{x:number;y:number;s?:number;kind:K;pose?:Pose;face?:'calm'|'focus'|'angry'|'shock';flip?:boolean;dim?:number})=>{
 const f=useCurrentFrame();const br=Math.sin(f/13)*2;
 const robe=kind==='arsimet'?'#e9dcc0':kind==='asker'?'#8f7a5a':'#6e1f3a';
 const skin=kind==='asker'?'#c48a5e':'#d9a57a';
 const kneel=pose==='draw';
 const bodyH=kneel?150:230; const top=-bodyH;
 const st={stroke:INK,strokeWidth:6,strokeLinejoin:'round' as const,strokeLinecap:'round' as const};
 // kol: omuzdan el noktasına
 const sh:[number,number]=[30,top+26];
 const hand:[number,number]={stand:[48,top+120],draw:[120,-6],sword:[70,top-90],swordDown:[150,top+60],point:[150,top+40]}[pose];
 const headY=top-78;
 return <g transform={`translate(${x},${y}) scale(${flip?-s:s},${s})`} opacity={dim}>
  <ellipse cx="0" cy="6" rx={kneel?110:80} ry="14" fill="rgba(0,0,0,.35)"/>
  <g transform={`translate(0,${br})`}>
  {(kind!=='arsimet')&&<path d={`M-44 ${top+20} L-70 0 L60 0 L40 ${top+20}Z`} fill={kind==='asker'?RED2:'#3a1020'} {...st}/>}
  {kneel? <path d={`M-50 ${top+10} Q0 ${top-6} 50 ${top+10} L70 -6 Q80 6 60 8 L-90 8 Q-110 4 -96 -10Z`} fill={robe} {...st}/>
        : <path d={`M-56 ${top+12} Q0 ${top-8} 56 ${top+12} L74 0 L-74 0Z`} fill={robe} {...st}/>}
  {kind==='asker'&&<><path d={`M-46 ${top+20} H46 L50 ${top+90} H-50Z`} fill="#9aa0a8" {...st}/>
   {[0,1,2].map(i=><path key={i} d={`M-48 ${top+40+i*20} H48`} stroke={INK} strokeWidth="4"/>)}</>}
  {kind==='arsimet'&&<path d={`M-40 ${top+14} Q10 ${top+70} 44 ${kneel?-4:-2}`} stroke="rgba(0,0,0,.18)" strokeWidth="14" fill="none"/>}
  {/* kol */}
  <path d={`M${sh[0]} ${sh[1]} Q${(sh[0]+hand[0])/2+20} ${(sh[1]+hand[1])/2} ${hand[0]} ${hand[1]}`} stroke={INK} strokeWidth="34" fill="none" strokeLinecap="round"/>
  <path d={`M${sh[0]} ${sh[1]} Q${(sh[0]+hand[0])/2+20} ${(sh[1]+hand[1])/2} ${hand[0]} ${hand[1]}`} stroke={robe} strokeWidth="22" fill="none" strokeLinecap="round"/>
  {pose==='draw'&&<path d={`M${hand[0]} ${hand[1]} L${hand[0]+70} ${hand[1]+14}`} stroke="#6a4420" strokeWidth="9" strokeLinecap="round"/>}
  {(pose==='sword'||pose==='swordDown')&&(()=>{const ang=pose==='sword'?-80:20;const r=ang*Math.PI/180;const ex=hand[0]+Math.cos(r)*190,ey=hand[1]+Math.sin(r)*190;
   return <g><path d={`M${hand[0]} ${hand[1]} L${ex} ${ey}`} stroke={INK} strokeWidth="24" strokeLinecap="round"/><path d={`M${hand[0]} ${hand[1]} L${ex} ${ey}`} stroke="#dfe3e8" strokeWidth="13" strokeLinecap="round"/>
    <path d={`M${hand[0]-Math.sin(r)*30} ${hand[1]+Math.cos(r)*30} L${hand[0]+Math.sin(r)*30} ${hand[1]-Math.cos(r)*30}`} stroke={INK} strokeWidth="14" strokeLinecap="round"/></g>;})()}
  <circle cx={hand[0]} cy={hand[1]} r="15" fill={skin} {...st}/>
  {/* boyun + kafa */}
  <rect x="-14" y={top-24} width="28" height="30" fill={skin} {...st}/>
  <circle cx="0" cy={headY} r="66" fill={skin} {...st}/>
  <ellipse cx="-58" cy={headY+6} rx="12" ry="18" fill={skin} {...st}/>
  {kind==='arsimet'&&<><path d={`M-62 ${headY-10} Q-70 ${headY-50} -40 ${headY-48}`} fill="none" stroke="#f1eee8" strokeWidth="14"/>
   <path d={`M-48 ${headY+22} Q-46 ${headY+120} 6 ${headY+130} Q58 ${headY+120} 60 ${headY+22} Q8 ${headY+52} -48 ${headY+22}Z`} fill="#f4f1ea" {...st}/></>}
  {kind==='marcellus'&&<path d={`M-62 ${headY-14} Q0 ${headY-96} 62 ${headY-14} Q30 ${headY-50} -62 ${headY-14}Z`} fill="#2a1e14" {...st}/>}
  {kind==='marcellus'&&<path d={`M-58 ${headY-30} Q0 ${headY-70} 58 ${headY-30}`} stroke="#6f9a3a" strokeWidth="12" strokeDasharray="12 6" fill="none"/>}
  {kind==='asker'&&<><path d={`M-70 ${headY-4} Q-70 ${headY-86} 0 ${headY-86} Q70 ${headY-86} 70 ${headY-4} L54 ${headY-4} L54 ${headY+40} L40 ${headY+40} L40 ${headY-10} L-40 ${headY-10} L-40 ${headY+40} L-54 ${headY+40} L-54 ${headY-4}Z`} fill="#c9a24a" {...st}/>
   <path d={`M-40 ${headY-96} Q0 ${headY-150} 40 ${headY-96}`} stroke={INK} strokeWidth="34" fill="none" strokeLinecap="round"/><path d={`M-40 ${headY-96} Q0 ${headY-150} 40 ${headY-96}`} stroke={RED2} strokeWidth="22" fill="none" strokeLinecap="round"/></>}
  {/* yüz: göz, kaş, burun */}
  {(()=>{const ex=18, ey=headY-6; const lookDown=face==='focus';
   return <g><ellipse cx={ex} cy={ey} rx="13" ry={face==='shock'?16:12} fill="#fff" {...st} strokeWidth={4}/>
    <circle cx={ex+4} cy={ey+(lookDown?6:0)} r="5.5" fill={INK}/>
    <ellipse cx={ex+30} cy={ey} rx="10" ry="11" fill="#fff" stroke={INK} strokeWidth="4"/><circle cx={ex+32} cy={ey+(lookDown?6:0)} r="4.5" fill={INK}/>
    <path d={face==='angry'?`M${ex-12} ${ey-26} L${ex+14} ${ey-16} M${ex+22} ${ey-16} L${ex+44} ${ey-24}`:face==='shock'?`M${ex-12} ${ey-30} Q${ex} ${ey-38} ${ex+12} ${ey-30}`:`M${ex-12} ${ey-22} L${ex+12} ${ey-22}`}
     stroke={kind==='arsimet'?'#d8d4cc':INK} strokeWidth="7" strokeLinecap="round"/>
    <path d={`M${ex+44} ${ey+6} L${ex+66} ${ey+30} L${ex+40} ${ey+34}`} fill={skin} {...st} strokeWidth={5}/>
    {kind!=='arsimet'&&<path d={face==='angry'?`M${ex+6} ${ey+52} L${ex+36} ${ey+50}`:`M${ex+8} ${ey+50} Q${ex+22} ${ey+58} ${ex+36} ${ey+50}`} stroke={INK} strokeWidth="5" fill="none" strokeLinecap="round"/>}
   </g>;})()}
  </g>
 </g>;};

// Kumda kendiliğinden çizilen geometri (SVG). p = 0..1 ilerleme; broken = 0..1 dağılma
export const SandGeometry=({cx,cy,r=170,p,broken=0,color=GOLD}:{cx:number;cy:number;r?:number;p:number;broken?:number;color?:string})=>{
 const C=2*Math.PI*r;const seg=(a:number,b:number)=>Math.max(0,Math.min(1,(p-a)/(b-a)));
 const j=(k:number)=>broken*((k*53)%31-15)*4;
 return <g opacity={1-broken*0.7}>
  <circle cx={cx+j(1)} cy={cy+j(2)} r={r} fill="none" stroke={color} strokeWidth="9" strokeDasharray={C} strokeDashoffset={C*(1-seg(0,.4))} strokeLinecap="round"/>
  <circle cx={cx+j(3)} cy={cy+j(4)} r={r*0.55} fill="none" stroke={color} strokeWidth="7" strokeDasharray={C} strokeDashoffset={C*(1-0.55*seg(.3,.6))}/>
  <path d={`M${cx-r+j(5)} ${cy} L${cx+r} ${cy+j(6)}`} stroke={color} strokeWidth="6" strokeDasharray={2*r} strokeDashoffset={2*r*(1-seg(.5,.7))}/>
  <path d={`M${cx} ${cy-r+j(7)} L${cx+r*0.87} ${cy+r*0.5} L${cx-r*0.87} ${cy+r*0.5+j(8)}Z`} fill="none" stroke={color} strokeWidth="6" strokeDasharray={5*r} strokeDashoffset={5*r*(1-seg(.65,1))}/>
 </g>;};

export {cl};
