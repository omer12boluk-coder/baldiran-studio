// 1984 uzun videosu — kodla çizilen parçalar (1920×1080, kredisiz).
// Kapakla aynı dil: koyu kâğıt/kurşun gri, pas kırmızısı, Special Elite (daktilo) + Cardo.
// Parçalar ses gelince ana kompozisyona (Orwell1984) yerleştirilecek; şimdilik "Parca1984" önizlemesinde sırayla oynar.
import React from 'react';
import {AbsoluteFill, Audio, Sequence, interpolate, spring, staticFile, useCurrentFrame} from 'remotion';
import {C, FPS, cl} from './kit';
import {loadLocalFonts} from './fonts';
loadLocalFonts();

export const TW='Special Elite';
export const BG='#15140f', PAPER='#e8dfcc', RUST='#8e2a1a', RUST2='#b8432b', ASH='#8a8577';
const sfx=(n:string)=>staticFile(`s84/sfx/${n}.mp3`);
const sp=(f:number,at:number,d=14)=>spring({frame:f-at,fps:FPS,config:{damping:d}});

// Ortak zemin: kirli kâğıt dokusu + vinyet + hafif titreşen ışık
export const Grime=({children,bg=BG}:{children?:React.ReactNode;bg?:string})=>{const f=useCurrentFrame();
 const fl=0.97+0.03*Math.sin(f*0.9)*Math.sin(f*0.37);
 return <AbsoluteFill style={{background:bg}}>
  <AbsoluteFill style={{opacity:fl}}>{children}</AbsoluteFill>
  <AbsoluteFill style={{background:'repeating-linear-gradient(0deg, rgba(255,255,255,.018) 0 2px, transparent 2px 4px)'}}/>
  <AbsoluteFill style={{background:'radial-gradient(ellipse at 50% 50%, rgba(0,0,0,0) 45%, rgba(0,0,0,.7) 100%)'}}/>
 </AbsoluteFill>;};

// 0 · Kanca: kararmış ekranda daktiloyla "2 + 2 = 5" (5 kırmızı, gecikmeli)
export const TypeHook=({text='2 + 2 = ',last='5',at=10,step=7,pause=26}:{text?:string;last?:string;at?:number;step?:number;pause?:number})=>{
 const f=useCurrentFrame();const n=Math.max(0,Math.min(text.length,Math.floor((f-at)/step)+1));
 const lastAt=at+text.length*step+pause;const showLast=f>=lastAt;const cur=Math.floor(f/15)%2===0;
 const keys=[...text].map((ch,i)=>ch===' '?null:<Sequence key={i} from={at+i*step} durationInFrames={10}><Audio src={sfx('tus')} volume={0.8}/></Sequence>);
 return <Grime>
  {keys}{<Sequence from={lastAt} durationInFrames={12}><Audio src={sfx('tus')}/></Sequence>}
  <AbsoluteFill style={{alignItems:'center',justifyContent:'center'}}>
   <div style={{fontFamily:TW,fontSize:230,color:PAPER,letterSpacing:6,whiteSpace:'pre'}}>
    {text.slice(0,n)}<span style={{color:RUST2,display:'inline-block',transform:`scale(${showLast?1+0.25*(1-sp(f,lastAt,9)):0})`}}>{showLast?last:''}</span>
    <span style={{opacity:cur&&!showLast?1:0,color:PAPER}}>_</span></div>
  </AbsoluteFill></Grime>;};

// Bölüm kartı: üstte daktilo "BÖLÜM 1", ortada Cardo başlık, altında pas çizgi; ~5 sn
export const ChapterCard=({num,title,sub,n=150}:{num:string;title:string;sub?:string;n?:number})=>{
 const f=useCurrentFrame();const o=interpolate(f,[0,12,n-14,n],[0,1,1,0],cl);const u=interpolate(f,[10,34],[0,1],cl);
 const y=interpolate(sp(f,4),[0,1],[24,0]);
 return <Grime><Sequence from={0} durationInFrames={45}><Audio src={sfx('whoosh-low')} volume={0.6}/></Sequence>
  <AbsoluteFill style={{alignItems:'center',justifyContent:'center',opacity:o}}>
   <div style={{fontFamily:TW,fontSize:44,color:RUST2,letterSpacing:14,marginBottom:22}}>{num}</div>
   <div style={{fontFamily:C,fontWeight:700,fontSize:128,color:PAPER,letterSpacing:6,transform:`translateY(${y}px)`,textAlign:'center',lineHeight:1.05}}>{title}</div>
   <div style={{height:6,width:520*u,background:RUST,marginTop:30}}/>
   {sub&&<div style={{fontFamily:C,fontStyle:'italic',fontSize:46,color:ASH,marginTop:26}}>{sub}</div>}
  </AbsoluteFill></Grime>;};

// 2 · Büyük Birader: duvarda tele-ekran, içinde açılan dev göz; bebek izleyiciyi takip eder
export const EyeScreen=({n=240}:{n?:number})=>{const f=useCurrentFrame();
 const open=interpolate(f,[15,45],[0,1],cl)*(f>n-60&&f<n-52?0.1:1); // sonda bir kırpma
 const px=interpolate(f,[45,110,170,n],[0,-70,60,0],cl), py=interpolate(f,[45,110,170,n],[0,10,-8,0],cl);
 const lid=90*open;
 return <Grime><Sequence from={10} durationInFrames={60}><Audio src={sfx('whoosh-low')} volume={0.5}/></Sequence>
  <svg viewBox="0 0 1920 1080" width={1920} height={1080} style={{position:'absolute'}}>
   <defs><radialGradient id="scr" cx="50%" cy="50%" r="60%"><stop offset="0" stopColor="#2a3a33"/><stop offset="1" stopColor="#0b100e"/></radialGradient>
    <radialGradient id="iris" cx="50%" cy="50%" r="50%"><stop offset="0" stopColor="#1a0d08"/><stop offset=".55" stopColor="#5a2a17"/><stop offset="1" stopColor="#2a130a"/></radialGradient>
    <clipPath id="eyec"><path d={`M560 540 Q960 ${540-2.6*lid} 1360 540 Q960 ${540+2.6*lid} 560 540Z`}/></clipPath></defs>
   <rect x={360} y={150} width={1200} height={780} rx={60} fill="#2b2924" stroke="#0a0a08" strokeWidth={14}/>
   <rect x={420} y={205} width={1080} height={670} rx={40} fill="url(#scr)"/>
   <path d={`M560 540 Q960 ${540-2.6*lid} 1360 540 Q960 ${540+2.6*lid} 560 540Z`} fill={PAPER} opacity={0.92}/>
   <g clipPath="url(#eyec)"><circle cx={960+px} cy={540+py} r={150} fill="url(#iris)"/><circle cx={960+px} cy={540+py} r={62} fill="#050302"/>
    <circle cx={1000+px} cy={500+py} r={18} fill="#fff" opacity={.8}/></g>
   <path d={`M560 540 Q960 ${540-2.6*lid} 1360 540`} fill="none" stroke="#0a0a08" strokeWidth={10}/>
   <path d={`M560 540 Q960 ${540+2.6*lid} 1360 540`} fill="none" stroke="#0a0a08" strokeWidth={10}/>
   {/* ekran tarama çizgileri */}
   {Array.from({length:34},(_,i)=><rect key={i} x={420} y={205+i*20} width={1080} height={3} fill="#000" opacity={.18}/>)}
   <circle cx={1500} cy={900} r={10} fill={RUST2} opacity={Math.floor(f/20)%2?1:.25}/>
  </svg></Grime>;};

// 3 · Yenisöylem: sözlük sayfası, kelimeler tek tek çizilir; sayfa sayısı azalır
export const Dictionary=({n=300}:{n?:number})=>{const f=useCurrentFrame();
 const words=[['kötü','iyi değil'],['harika','artı iyi'],['muhteşem','çift artı iyi'],['özgür',''],['adalet',''],['onur',''],['bilim',''],['merak','']];
 const per=Math.max(20,Math.floor((n-60)/words.length));
 const pages=Math.round(interpolate(f,[20,n-30],[1200,180],cl));
 return <Grime bg="#1b1912">
  {words.map((_,i)=><Sequence key={i} from={20+i*per} durationInFrames={20}><Audio src={sfx('sayfa')} volume={0.45}/></Sequence>)}
  <div style={{position:'absolute',left:300,top:110,width:1320,height:860,background:PAPER,boxShadow:'0 30px 60px rgba(0,0,0,.6)',padding:'50px 90px',boxSizing:'border-box'}}>
   <div style={{display:'flex',justifyContent:'space-between',fontFamily:TW,fontSize:34,color:'#3a352a',borderBottom:`3px solid ${RUST}`,paddingBottom:14}}>
    <span>YENİSÖYLEM SÖZLÜĞÜ</span><span>{['ON BİRİNCİ BASKI'][0]} · {pages} sayfa</span></div>
   <div style={{display:'grid',gridTemplateColumns:'1fr 1fr',columnGap:80,rowGap:18,marginTop:36}}>
    {words.map(([w,r],i)=>{const t=20+i*per;const s=interpolate(f,[t,t+12],[0,1],cl);const ro=interpolate(f,[t+10,t+20],[0,1],cl);
     return <div key={i} style={{fontFamily:C,fontSize:62,color:'#221d14',height:84,whiteSpace:'nowrap',gridColumn:r?'span 2':undefined}}>
      <span style={{opacity:1-0.55*s,position:'relative',display:'inline-block'}}>{w}<div style={{position:'absolute',left:-6,top:40,height:7,width:`calc(${s*100}% + 12px)`,background:RUST2}}/></span>
      {r&&<span style={{fontFamily:TW,fontSize:40,color:RUST,marginLeft:24,opacity:ro}}>→ {r}</span>}
     </div>;})}
   </div>
  </div></Grime>;};

// 4a · Hakikat Bakanlığı: gazete satırı çizilir, daktiloyla yenisi yazılır
export const Rewrite=({oldT='Tayınlar otuz gramdan yirmi grama düşürüldü.',newT='Çikolata tayınları yirmi grama yükseltildi.',n=240}:{oldT?:string;newT?:string;n?:number})=>{
 const f=useCurrentFrame();const st=interpolate(f,[40,70],[0,1],cl);const k=Math.max(0,Math.floor((f-90)/2));
 return <Grime bg="#1b1912">
  <Sequence from={30} durationInFrames={60}><Audio src={sfx('evrak')} volume={0.5}/></Sequence>
  <Sequence from={90} durationInFrames={Math.min(n-90,newT.length*2+10)}><Audio src={sfx('daktilo')} volume={0.45}/></Sequence>
  <div style={{position:'absolute',left:260,top:120,width:1400,height:840,background:'#ddd3bd',padding:'46px 80px',boxSizing:'border-box',transform:'rotate(-1deg)',boxShadow:'0 30px 60px rgba(0,0,0,.6)'}}>
   <div style={{fontFamily:C,fontWeight:700,fontSize:96,textAlign:'center',color:'#1c1810',borderBottom:'4px double #1c1810',paddingBottom:10}}>The Times</div>
   <div style={{fontFamily:TW,fontSize:30,textAlign:'center',color:'#4a4436',marginTop:10}}>17 MART · SAYI 1984</div>
   <div style={{marginTop:70,position:'relative',fontFamily:C,fontSize:58,color:'#2b251a',lineHeight:1.3}}>
    <span style={{opacity:1-0.5*st,position:'relative',display:'inline-block',whiteSpace:'nowrap'}}>{oldT}<div style={{position:'absolute',left:-6,top:40,height:8,width:`calc(${st*100}% + 12px)`,background:RUST2}}/></span>
   </div>
   <div style={{marginTop:60,fontFamily:TW,fontSize:58,color:RUST,lineHeight:1.3}}>{newT.slice(0,k)}<span style={{opacity:Math.floor(f/12)%2&&k<newT.length?1:0}}>_</span></div>
  </div></Grime>;};

// 4b · Fotoğraftan bir kişi silinir (Sovyet fotoğrafları anlatısı). 4 siluet, 3. si solar
export const PhotoErase=({n=210}:{n?:number})=>{const f=useCurrentFrame();const g=interpolate(f,[60,130],[1,0],cl);
 const P=({x,o=1,h=1}:{x:number;o?:number;h?:number})=><g transform={`translate(${x},0)`} opacity={o}>
  <circle cx={0} cy={330/h+40} r={62} fill="#2b2822"/><path d={`M-110 760 Q-110 470 0 450 Q110 470 110 760Z`} fill="#2b2822"/></g>;
 return <Grime bg="#1b1912"><Sequence from={60} durationInFrames={40}><Audio src={sfx('glitch')} volume={0.35}/></Sequence>
  <div style={{position:'absolute',left:460,top:120,width:1000,height:820,background:'#f1ead9',padding:30,boxSizing:'border-box',transform:'rotate(1.5deg)',boxShadow:'0 30px 60px rgba(0,0,0,.6)'}}>
   <svg viewBox="0 0 940 760" width={940} height={700} style={{background:'linear-gradient(#a9a08c,#7d7565)',filter:'grayscale(1) contrast(1.05)'}}>
    <rect x={0} y={560} width={940} height={200} fill="#6b6455"/>
    <P x={170}/><P x={370}/><P x={570} o={g}/><P x={770}/>
    {/* silinen yerde rötuş lekesi */}
    <ellipse cx={570} cy={560} rx={140} ry={260} fill="#8e8673" opacity={(1-g)*0.35}/>
   </svg>
   <div style={{fontFamily:TW,fontSize:30,color:'#4a4436',textAlign:'center',marginTop:8}}>{f<100?'1936 · dört yoldaş':'1936 · üç yoldaş'}</div>
  </div></Grime>;};

// 5 · İki Dakikalık Nefret: 02:00'dan hızlı geri sayım, kırmızı nabız
export const Countdown=({n=180}:{n?:number})=>{const f=useCurrentFrame();
 const s=Math.max(0,Math.round(interpolate(f,[10,n-30],[120,0],cl)));const mm=String(Math.floor(s/60)).padStart(2,'0'),ss=String(s%60).padStart(2,'0');
 const pulse=0.5+0.5*Math.abs(Math.sin(f/6));
 return <Grime><Sequence from={n-30} durationInFrames={40}><Audio src={sfx('boom')} volume={0.7}/></Sequence>
  <AbsoluteFill style={{background:`radial-gradient(circle at 50% 50%, rgba(142,42,26,${0.15+0.25*pulse}) 0%, rgba(0,0,0,0) 60%)`}}/>
  <AbsoluteFill style={{alignItems:'center',justifyContent:'center'}}>
   <div style={{fontFamily:TW,fontSize:40,color:ASH,letterSpacing:16,marginBottom:50}}>İKİ DAKİKALIK NEFRET</div>
   <div style={{fontFamily:TW,fontSize:300,color:s===0?RUST2:PAPER,letterSpacing:10}}>{mm}:{ss}</div>
  </AbsoluteFill></Grime>;};

// 6 · Üç slogan tek tek
export const Slogans=({n=240,at=[15,60,105]}:{n?:number;at?:number[]})=>{const f=useCurrentFrame();
 const L=['SAVAŞ BARIŞTIR','ÖZGÜRLÜK KÖLELİKTİR','CEHALET GÜÇTÜR'];
 return <Grime>{at.map((t,i)=><Sequence key={i} from={t} durationInFrames={30}><Audio src={sfx('boom')} volume={0.35}/></Sequence>)}
  <AbsoluteFill style={{alignItems:'center',justifyContent:'center',gap:34}}>
   {L.map((t,i)=>{const e=sp(f,at[i],16);return <div key={i} style={{fontFamily:C,fontWeight:700,fontSize:110,letterSpacing:14,color:PAPER,opacity:e,transform:`scale(${1.25-0.25*e})`,filter:`blur(${(1-e)*6}px)`}}>{t}</div>;})}
  </AbsoluteFill></Grime>;};

// 6b · "Kaç parmak?": dört parmak, sonra rakam 4 → 5'e titreyerek döner
export const Fingers=({n=240,flip=120}:{n?:number;flip?:number})=>{const f=useCurrentFrame();const e=sp(f,5,15);
 const glitch=f>flip-12&&f<flip+6;const num=f<flip?'4':'5';const jit=glitch?(Math.sin(f*7)*14):0;
 const finger=(x:number,h:number,r:number)=><g transform={`rotate(${r} ${x} 640)`}><rect x={x-38} y={640-h} width={76} height={h+40} rx={38} fill="#cfae8c" stroke="#3a2a1d" strokeWidth={8}/>
  <rect x={x-24} y={640-h+14} width={48} height={40} rx={16} fill="#e9d3bb" opacity={.8}/></g>;
 return <Grime><Sequence from={flip-12} durationInFrames={20}><Audio src={sfx('glitch')} volume={0.4}/></Sequence>
  <svg viewBox="0 0 1920 1080" width={1920} height={1080} style={{position:'absolute'}}>
   <g transform={`translate(560,${-40+(1-e)*300})`}>
    {finger(-120,330,-8)}{finger(-30,390,-2)}{finger(60,370,3)}{finger(145,290,9)}
    {/* başparmak kıvrık */}<path d="M-190 700 Q-260 640 -200 600 Q-150 590 -110 660" fill="#cfae8c" stroke="#3a2a1d" strokeWidth={8}/>
    <rect x={-200} y={620} width={400} height={330} rx={90} fill="#cfae8c" stroke="#3a2a1d" strokeWidth={8}/>
   </g>
  </svg>
  <div style={{position:'absolute',left:1150,top:250,width:560,textAlign:'center',fontFamily:TW,fontSize:420,lineHeight:1,color:f<flip?PAPER:RUST2,transform:`translateX(${jit}px)`,opacity:interpolate(f,[20,35],[0,1],cl)}}>{num}</div>
  <div style={{position:'absolute',left:1150,top:740,width:560,textAlign:'center',fontFamily:C,fontStyle:'italic',fontSize:52,color:ASH,opacity:interpolate(f,[30,45],[0,1],cl)}}>{f<flip?'Kaç parmak, Winston?':'Parti öyle diyorsa.'}</div>
  </Grime>;};

// Kapanış kartı: BALDIRAN · alt yazı
export const EndCard84=()=>{const f=useCurrentFrame();const o=interpolate(f,[0,20],[0,1],cl);
 return <Grime><Sequence from={0} durationInFrames={240}><Audio src={sfx('satirsonu')} volume={0.5}/></Sequence>
  <AbsoluteFill style={{alignItems:'center',justifyContent:'center',opacity:o}}>
   <div style={{fontFamily:C,fontWeight:700,fontSize:150,letterSpacing:30,color:PAPER}}>BALDIRAN</div>
   <div style={{height:5,width:420,background:RUST,margin:'26px 0'}}/>
   <div style={{fontFamily:C,fontStyle:'italic',fontSize:54,color:ASH}}>Felsefe ve tarih, sorgulayarak.</div>
  </AbsoluteFill></Grime>;};

// Önizleme: bütün parçalar art arda (ses/görsel gelmeden önce bakmak için)
const REEL:[number,React.FC<any>,any][]=[
 [120,TypeHook,{}],
 [150,ChapterCard,{num:'BÖLÜM 1',title:'BÜYÜK BİRADER',sub:'Seni izliyor.'}],
 [240,EyeScreen,{}],
 [150,ChapterCard,{num:'BÖLÜM 2',title:'YENİSÖYLEM'}],
 [300,Dictionary,{}],
 [150,ChapterCard,{num:'BÖLÜM 3',title:'HAKİKAT BAKANLIĞI'}],
 [240,Rewrite,{}],
 [210,PhotoErase,{}],
 [150,ChapterCard,{num:'BÖLÜM 4',title:'İKİ DAKİKALIK NEFRET'}],
 [180,Countdown,{}],
 [150,ChapterCard,{num:'BÖLÜM 5',title:'ÇİFTDÜŞÜN'}],
 [180,Slogans,{}],
 [240,Fingers,{}],
 [150,EndCard84,{}],
];
export const PARCA_FRAMES=REEL.reduce((a,[d])=>a+d,0);
export const Parca1984=()=>{let t=0;return <AbsoluteFill style={{background:BG}}>
 {REEL.map(([d,Comp,p],i)=>{const from=t;t+=d;return <Sequence key={i} from={from} durationInFrames={d}><Comp n={d} {...p}/></Sequence>;})}
</AbsoluteFill>;};
