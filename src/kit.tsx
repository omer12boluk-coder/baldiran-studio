import React from 'react';
import {AbsoluteFill, interpolate, useCurrentFrame, spring, Easing, Sequence} from 'remotion';
import {loadLocalFonts} from './fonts';
loadLocalFonts();
export const A = 'Anton', C = 'Cardo', F = 'Fira Sans';
export const GOLD='#deb25c', CREAM='#efe6d4', NAVY='#0e1220', STONE='#3a4668', STONE2='#46547a', RED='#b8543a';
export const FPS=30;
export const cl = {extrapolateLeft:'clamp' as const, extrapolateRight:'clamp' as const};
export const W=1080, H=1920, GROUND=1500;

export const Defs = () => <defs>
  <linearGradient id="skyN" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#0a0e1c"/><stop offset="1" stopColor="#222b48"/></linearGradient>
  <linearGradient id="skyD" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#1c2342"/><stop offset=".6" stopColor="#6b4a4a"/><stop offset="1" stopColor="#d9a25a"/></linearGradient>
  <linearGradient id="skyR" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#1a0e14"/><stop offset="1" stopColor="#6e2a22"/></linearGradient>
  <linearGradient id="skyDay" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#3b5b8a"/><stop offset="1" stopColor="#e3c08a"/></linearGradient>
  <radialGradient id="gold" cx="50%" cy="50%" r="50%"><stop offset="0" stopColor={GOLD} stopOpacity=".6"/><stop offset="1" stopColor={GOLD} stopOpacity="0"/></radialGradient>
  <radialGradient id="redg" cx="50%" cy="50%" r="50%"><stop offset="0" stopColor="#e0533c" stopOpacity=".55"/><stop offset="1" stopColor="#e0533c" stopOpacity="0"/></radialGradient>
  <radialGradient id="fireg" cx="50%" cy="70%" r="60%"><stop offset="0" stopColor="#ffd27a"/><stop offset=".5" stopColor="#f08a3a"/><stop offset="1" stopColor="#b8341f"/></radialGradient>
</defs>;

type P = {x:number;y:number;s?:number;robe?:string;skin?:string;hair?:string;beard?:string;bald?:boolean;helmet?:boolean;laurel?:boolean;crown?:boolean;turban?:string;cape?:string;flip?:boolean;arm?:string;face?:string;dim?:number;glow?:string;rot?:number;view?:'front'|'side';talk?:boolean;wig?:string;ws?:number;look?:number};

// Yüz: karşıdan bakan (front) iki göz; yandan (side) tek göz + burun. Göz kırpma ~3,7 sn'de bir; talk = konuşan ağız.
const INK='#161616';
const Face=({f,face,view,talk,look,eyeY}:{f:number;face:string;view:string;talk:boolean;look:number;eyeY:number})=>{
  const cyc=(((f+look*31)%110)+110)%110; const blink=cyc<4?Math.max(0.12,Math.abs(cyc-2)/2):1;
  const mo=talk?Math.max(0,Math.sin(f*0.9)*0.5+Math.sin(f*0.37)*0.5):0;
  const xs=view==='side'?[14]:[-10,10];
  const shut=face==='sleep';
  return <g>
    {xs.map(x=> shut ? <path key={x} d={`M${x-6} ${eyeY} q6 5 12 0`} stroke={INK} strokeWidth="3" fill="none"/>
      : <ellipse key={x} cx={x+look} cy={eyeY} rx="3.6" ry={4.2*blink} fill={INK}/>)}
    {face==='angry' && xs.map(x=><path key={'b'+x} d={view==='side'?`M${x-9} ${eyeY-11} L${x+8} ${eyeY-6}`:`M${x-8*Math.sign(x)} ${eyeY-5} L${x+7*Math.sign(x)} ${eyeY-12}`} stroke={INK} strokeWidth="3.5" strokeLinecap="round"/>)}
    {(face==='sad'||face==='cry') && xs.map(x=><path key={'b'+x} d={view==='side'?`M${x-8} ${eyeY-6} L${x+8} ${eyeY-11}`:`M${x-8*Math.sign(x)} ${eyeY-12} L${x+7*Math.sign(x)} ${eyeY-6}`} stroke={INK} strokeWidth="3" strokeLinecap="round"/>)}
    {face==='surprised' && xs.map(x=><path key={'b'+x} d={`M${x-6} ${eyeY-12} q6 -5 12 0`} stroke={INK} strokeWidth="3" fill="none" strokeLinecap="round"/>)}
    {(()=>{const mx=view==='side'?19:0, my=eyeY+16;
      if(talk) return <ellipse cx={mx} cy={my} rx="6.5" ry={1.5+mo*6} fill="#5a1e1e"/>;
      if(face==='laugh') return <path d={`M${mx-9} ${my-2} q9 12 18 0 z`} fill="#5a1e1e"/>;
      if(face==='surprised') return <ellipse cx={mx} cy={my} rx="4.5" ry="6" fill="#5a1e1e"/>;
      if(face==='sad'||face==='cry') return <path d={`M${mx-7} ${my+3} q7 -6 14 0`} stroke={INK} strokeWidth="3" fill="none" strokeLinecap="round"/>;
      if(face==='angry') return <path d={`M${mx-7} ${my+1} L${mx+7} ${my+1}`} stroke={INK} strokeWidth="3" strokeLinecap="round"/>;
      if(face==='sleep') return null;
      return <path d={`M${mx-6} ${my} q6 4 12 0`} stroke={INK} strokeWidth="2.6" fill="none" strokeLinecap="round"/>;})()}
    {face==='cry' && xs.map(x=><path key={'t'+x} d={`M${x} ${eyeY+5} q-4 10 0 14 q4 -4 0 -14z`} fill="#7ec8f0"/>)}
  </g>;
};
export const Person = ({x,y,s=1,robe=CREAM,skin='#d9a77c',hair='#3b2a1e',beard='',bald=false,helmet=false,laurel=false,crown=false,turban='',cape='',flip=false,arm='down',face='neutral',dim=1,glow='',rot=0,view='front',talk=false,wig='',ws=1,look=0}:P) => {
  const f=useCurrentFrame(); const breathe=Math.sin(f/14)*1.5;
  const side=view==='side';
  const armEnd:any=(side?{down:[22,-26],up:[44,-205],point:[96,-116],hold:[58,-72],play:[46,-80]}:{down:[30,-24],up:[58,-205],point:[100,-112],hold:[64,-70],play:[50,-80]})[arm]||[30,-24];
  const sh=side?6:22; // omuz
  const shade='rgba(0,0,0,.18)';
  const eyeY=-154;
  const capHair=!bald && !helmet && !turban && !wig;
  return <g transform={`translate(${x},${y}) rotate(${rot}) scale(${flip?-s:s},${s})`} opacity={dim}>
    {glow && <ellipse cx="0" cy="-70" rx="110" ry="170" fill={glow} opacity=".28"/>}
    <ellipse cx="0" cy="42" rx={side?46:60} ry="11" fill="rgba(0,0,0,.35)"/>
    {cape && <path d={side?"M-30 -116 L-46 40 L30 40 L18 -116 Z":"M-36 -116 L-56 40 L56 40 L36 -116 Z"} fill={cape}/>}
    <g transform={`translate(0,${breathe})`}>
    {/* uzun saç: gövdenin arkasında, omuzlardan aşağı */}
    {wig && ws===2 && <path d={side?"M-30 -160 Q-40 -110 -34 -66 Q-24 -58 -14 -70 Q-8 -60 2 -70 L6 -130 Z":"M-34 -160 Q-44 -110 -40 -66 Q-30 -56 -20 -68 Q-10 -58 0 -68 Q10 -58 20 -68 Q30 -56 40 -66 Q44 -110 34 -160 Z"} fill={wig}/>}
    <path d={side?"M-24 -120 Q-2 -132 22 -120 L32 40 L-32 40 Z":"M-30 -120 Q0 -134 30 -120 L44 40 L-44 40 Z"} fill={robe}/>
    <path d={side?"M-20 -116 Q-4 -60 6 38":"M-28 -116 Q6 -60 24 38"} stroke={shade} strokeWidth="7" fill="none"/>
    <path d={`M${sh} -110 Q${(sh+armEnd[0])/2+12} ${(-110+armEnd[1])/2} ${armEnd[0]} ${armEnd[1]}`} stroke={robe} strokeWidth="17" fill="none" strokeLinecap="round"/>
    <path d={`M${sh} -110 Q${(sh+armEnd[0])/2+12} ${(-110+armEnd[1])/2} ${armEnd[0]} ${armEnd[1]}`} stroke={shade} strokeWidth="17" fill="none" strokeLinecap="round"/>
    <circle cx={armEnd[0]} cy={armEnd[1]} r="9.5" fill={skin}/>
    <rect x={side?-6:-9} y="-140" width={side?16:18} height="16" fill={skin}/>
    {/* topuz (başın arkasında) */}
    {wig && ws===1 && <circle cx={side?-18:0} cy={side?-182:-188} r="15" fill={wig}/>}
    {/* kulaklar (karşıdan iki yanda) */}
    {!side && !helmet && !turban && <><circle cx="-27" cy="-150" r="6.5" fill={skin}/><circle cx="27" cy="-150" r="6.5" fill={skin}/></>}
    <circle cx="0" cy="-152" r="27" fill={skin}/>
    {/* yan profil: burun + çene */}
    {side && <path d="M23 -164 L35 -149 L24 -145 Z M14 -129 Q24 -131 26 -138 L18 -136 Z" fill={skin}/>}
    {/* saç */}
    {capHair && (side
      ? <path d="M-27 -146 Q-31 -182 0 -182 Q22 -182 25 -166 Q8 -172 -2 -162 Q-8 -148 -20 -132 Z" fill={hair}/>
      : <path d="M-28 -152 Q-26 -184 0 -182 Q26 -184 28 -152 Q14 -168 -28 -152Z" fill={hair}/>)}
    {wig && (side
      ? <path d="M-28 -144 Q-32 -184 0 -184 Q24 -184 26 -166 Q12 -174 0 -168 Q-4 -150 -18 -132 Z" fill={wig}/>
      : ws===3
        ? <path d="M-30 -156 Q-32 -186 0 -186 Q32 -186 30 -156 Q26 -150 22 -158 Q18 -150 13 -164 Q6 -170 0 -166 Q-6 -170 -13 -164 Q-18 -150 -22 -158 Q-26 -150 -30 -156Z" fill={wig}/>
        : <path d="M-29 -152 Q-30 -186 2 -184 Q30 -183 29 -154 Q20 -172 -2 -170 Q-18 -168 -29 -152Z" fill={wig}/>)}
    {wig && !side && ws===1 && [-1,1].map(k=><path key={k} d={`M${31*k} -150 q${6*k} 8 0 14 q${-6*k} 6 0 13`} stroke={wig} strokeWidth="7" fill="none" strokeLinecap="round"/>)}
    {wig && !side && ws===3 && [-1,1].map(k=><circle key={k} cx={29*k} cy={-160} r="7" fill={wig}/>)}
    {/* yan profil: kulak (saçın üstünde) */}
    {side && !helmet && !turban && <circle cx="-4" cy="-150" r="6.5" fill={skin} stroke="rgba(0,0,0,.15)" strokeWidth="2"/>}
    {bald && <path d="M-26 -146 q-4 12 4 18 M26 -146 q4 12 -4 18" stroke="#e8e8e8" strokeWidth="7" fill="none" strokeLinecap="round"/>}
    {turban && <><path d="M-30 -160 Q-30 -196 0 -198 Q30 -196 30 -160 Q0 -150 -30 -160Z" fill={turban}/><path d="M-26 -176 Q0 -168 26 -182" stroke="rgba(0,0,0,.15)" strokeWidth="5" fill="none"/></>}
    <g transform={side?'translate(9,0) scale(.72,1)':undefined}>
    {beard==='white' && <path d="M-23 -146 Q-20 -100 0 -96 Q20 -100 23 -146 Q0 -130 -23 -146Z" fill="#f1efe9"/>}
    {beard==='grey' && <path d="M-24 -146 Q-24 -92 0 -86 Q24 -92 24 -146 Q0 -130 -24 -146Z" fill="#b9b4aa"/>}
    {beard==='dark' && <path d="M-23 -146 Q-18 -106 0 -102 Q18 -106 23 -146 Q0 -132 -23 -146Z" fill="#2a1e16"/>}
    {beard==='short' && <path d="M-22 -146 Q-14 -118 0 -116 Q14 -118 22 -146 Q0 -134 -22 -146Z" fill={hair}/>}
    </g>
    {helmet && <><path d="M-30 -150 Q0 -202 30 -150 Z" fill="#c9a24a"/><path d="M-25 -188 Q0 -226 25 -188" stroke="#a8322a" strokeWidth="15" fill="none" strokeLinecap="round"/></>}
    {laurel && <path d="M-27 -168 Q0 -186 27 -168" stroke="#6f9a3a" strokeWidth="10" fill="none" strokeDasharray="9 4" strokeLinecap="round"/>}
    {crown && <path transform={wig?'translate(0,-56) scale(.75)':undefined} d="M-22 -176 L-22 -200 L-11 -186 L0 -204 L11 -186 L22 -200 L22 -176 Z" fill={GOLD}/>}
    <Face f={f} face={face} view={view} talk={talk} look={look} eyeY={eyeY}/>
    </g>
  </g>;
};
export const Column = ({x,y=600,h=900,w=70}:any) => <g fill={STONE}><rect x={x} y={y} width={w} height={h}/><rect x={x-16} y={y-26} width={w+32} height={26} fill={STONE2}/><rect x={x-16} y={y+h} width={w+32} height={26} fill={STONE2}/>
  {[0.25,0.5,0.75].map(k=><rect key={k} x={x+w*k-2} y={y} width={4} height={h} fill="#2a3350"/>)}</g>;
export const Fire = ({x,y,s=1}:any) => { const f=useCurrentFrame(); const a=Math.sin(f/3)*6, b=Math.cos(f/4)*5;
  return <g transform={`translate(${x},${y}) scale(${s})`}><ellipse cx="0" cy="-40" rx="120" ry="140" fill="url(#gold)" opacity=".8"/>
  <path d={`M-50 0 Q-60 ${-70+a} -20 ${-120+b} Q-10 -80 0 ${-150+a} Q15 -90 25 ${-115+b} Q60 ${-60+a} 50 0Z`} fill="url(#fireg)"/>
  <path d={`M-22 0 Q-25 -40 -5 ${-75+b} Q10 -45 20 0Z`} fill="#ffe7a8"/>
  <path d="M-70 0 H70 L55 30 H-55Z" fill="#4a3a2a"/></g>; };
export const Letter = ({x,y,r=0,s=1,op=1}:any) => <g transform={`translate(${x},${y}) rotate(${r}) scale(${s})`} opacity={op}>
  <rect x="-40" y="-28" width="80" height="56" rx="4" fill="#efe2c4" stroke="#b08a50" strokeWidth="3"/><path d="M-40 -28 L0 4 L40 -28" stroke="#b08a50" strokeWidth="3" fill="none"/><circle cx="0" cy="6" r="8" fill="#a8322a"/></g>;
export const Bubble = ({x,y,text,s=1,op=1,w=0,fs=48}:any) => { const ww=w||text.length*fs*0.56+60;
  return <g transform={`translate(${x},${y}) scale(${s})`} opacity={op}><rect x={-ww/2} y={-58} width={ww} height={100} rx={28} fill={CREAM}/>
  <path d="M-30 38 L-50 82 L4 38Z" fill={CREAM}/><text x="0" y="8" textAnchor="middle" fontFamily={F} fontWeight={800} fontSize={fs} fill={NAVY}>{text}</text></g>; };
export const Label = ({x,y,text,fs=44,color=GOLD,op=1,anchor='middle'}:any) => <text x={x} y={y} textAnchor={anchor} fontFamily={A} fontSize={fs} fill={color} letterSpacing="4" opacity={op} style={{paintOrder:'stroke'}} stroke="rgba(0,0,0,.55)" strokeWidth="6">{text}</text>;
export const Ud = ({x,y,s=1,r=-30}:any) => <g transform={`translate(${x},${y}) rotate(${r}) scale(${s})`}>
  <ellipse cx="0" cy="0" rx="46" ry="58" fill="#8a5a2a"/><ellipse cx="0" cy="-4" rx="14" ry="14" fill="#3a2410"/>
  <rect x="-7" y="-130" width="14" height="80" fill="#6a4420"/><path d="M-9 -130 L-14 -150 L14 -150 L9 -130Z" fill="#6a4420"/>
  {[-4,0,4].map(k=><path key={k} d={`M${k} -140 L${k} 40`} stroke="#e8dcc0" strokeWidth="1.2"/>)}</g>;
export const Notes = ({x,y,n=6,spread=300}:any) => { const f=useCurrentFrame();
  return <g>{Array.from({length:n}).map((_,i)=>{const t=(f*1.6+i*40)%240; const op=interpolate(t,[0,30,180,240],[0,1,1,0]);
   return <text key={i} x={x+Math.sin((t+i*30)/30)*spread*0.3+(i-n/2)*spread/n} y={y-t*2} fontSize={60+(i%3)*14} fill={GOLD} opacity={op}>{i%2?'♪':'♫'}</text>;})}</g>; };

export const Stage = ({children,zoom=[1,1.06],n,origin='50% 60%'}:any) => { const f=useCurrentFrame(); const z=interpolate(f,[0,n],zoom,{...cl,easing:Easing.inOut(Easing.quad)});
  return <AbsoluteFill style={{transform:`scale(${z})`,transformOrigin:origin}}><svg viewBox={`0 0 ${W} ${H}`} width={W} height={H}><Defs/>{children}</svg></AbsoluteFill>; };
export const Fade = ({n,children}:any) => { const f=useCurrentFrame(); const o=interpolate(f,[0,8,n-8,n],[0,1,1,0],cl); return <AbsoluteFill style={{opacity:o}}>{children}</AbsoluteFill>; };

export function makeCaps(L:number[][],T:string[],max=24){ return L.flatMap(([t,d],i)=>{const w=T[i].split(' ');const out:string[]=[];let c='';for(const x of w){if((c+' '+x).trim().length>max&&c){out.push(c.trim());c=x;}else c+=' '+x;}if(c.trim())out.push(c.trim());
  const tot=out.reduce((a,b)=>a+b.length,0);let acc=t;return out.map(s=>{const dd=d*s.length/tot;const r={t:acc,d:dd,text:s};acc+=dd;return r;});}); }
const Cap=({text,n}:{text:string;n:number})=>{const f=useCurrentFrame();const sp=spring({frame:f,fps:FPS,config:{damping:14,mass:0.6}});const o=interpolate(f,[n-3,n],[1,0],cl);
 return <div style={{position:'absolute',top:1170,left:60,right:60,textAlign:'center',opacity:o,transform:`scale(${0.9+0.1*sp})`}}>
 <span style={{fontFamily:F,fontWeight:800,fontSize:72,lineHeight:1.15,color:CREAM,textShadow:'0 0 18px #000, 0 6px 14px #000',WebkitTextStroke:'2px rgba(0,0,0,.6)'}}>{text}</span></div>;};
export const Captions = ({caps}:{caps:{t:number;d:number;text:string}[]}) => <>{caps.map((c,i)=>{const n=Math.max(6,Math.round(c.d*FPS));return <Sequence key={'c'+i} from={Math.round(c.t*FPS)} durationInFrames={n}><Cap text={c.text} n={n}/></Sequence>;})}</>;
export const Hook = ({lines,n=95}:{lines:[string,string,number][];n?:number}) => { const f=useCurrentFrame();const s=spring({frame:f,fps:FPS,config:{damping:10}});const o=interpolate(f,[0,4,n-15,n],[0,1,1,0],cl);
 return <div style={{position:'absolute',top:200,left:40,right:40,textAlign:'center',opacity:o,transform:`scale(${0.7+0.3*s})`}}>
  {lines.map(([t,c,fs],i)=><div key={i} style={{fontFamily:A,fontSize:fs,lineHeight:1.03,color:c,textShadow:'0 6px 26px #000'}}>{t}</div>)}</div>; };
export const BigQuote = ({text,by,n}:{text:string;by:string;n:number}) => { const f=useCurrentFrame();const s=spring({frame:f,fps:FPS,config:{damping:12}});const o=interpolate(f,[n-10,n],[1,0],cl);
 return <AbsoluteFill style={{justifyContent:'center',alignItems:'center',opacity:o,background:'rgba(10,13,24,.55)'}}>
  <div style={{textAlign:'center',padding:'0 80px',transform:`scale(${0.85+0.15*s})`,marginTop:-300}}>
   <div style={{fontFamily:C,fontSize:200,color:GOLD,lineHeight:.5}}>“</div>
   <div style={{fontFamily:C,fontStyle:'italic',fontWeight:700,fontSize:86,color:CREAM,lineHeight:1.12,textShadow:'0 6px 22px #000'}}>{text}</div>
   <div style={{fontFamily:A,fontSize:44,letterSpacing:6,color:GOLD,marginTop:26}}>{by}</div></div></AbsoluteFill>; };
export const Chrome = ({durationInFrames}:{durationInFrames:number}) => { const f=useCurrentFrame(); return <>
  <AbsoluteFill style={{background:'linear-gradient(rgba(8,10,20,.45), rgba(8,10,20,0) 25%, rgba(8,10,20,0) 60%, rgba(8,10,20,.55))'}}/>
  <div style={{position:'absolute',bottom:70,width:'100%',textAlign:'center',fontFamily:A,fontSize:40,letterSpacing:8,color:GOLD,opacity:.85}}>BALDIRAN</div></>; };
export const Scenes = ({list,end}:{list:[number,any][];end:number}) => <>{list.map(([t,Comp],i)=>{const s=Math.max(0,t-0.2);const e=i<list.length-1?list[i+1][0]+0.2:end;const n=Math.round((e-s)*FPS);
  return <Sequence key={i} from={Math.round(s*FPS)} durationInFrames={n}><Fade n={n}><Comp n={n}/></Fade></Sequence>;})}</>;
export const sp = (f:number,at:number,damping=12)=>spring({frame:f-at,fps:FPS,config:{damping}});
