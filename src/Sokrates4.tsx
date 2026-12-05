// Sokrates uzun video — 2. kurgu (6 Ara 2026): kodla geçişler, bölüm kartları,
// yer/tarih damgaları, oylama grafiği, film dokusu ve arka plan müziği.
// Ses, görseller ve zamanlama Sokrates3 ile aynı (public/s3, scenes3.json).
import {AbsoluteFill, Audio, Img, interpolate, Sequence, staticFile, useCurrentFrame, Easing, random} from 'remotion';
import data from './scenes3.json';
import {TEXTS} from './Sokrates3';
import {A,C,F} from './kit';

const GOLD='#deb25c', CREAM='#efe6d4', NAVY='#0e1220';
const FPS=30;
const END=478;
export const SOKRATES4_FRAMES=END*FPS;
const cl={extrapolateLeft:'clamp' as const, extrapolateRight:'clamp' as const};
const ease=Easing.bezier(0.65,0,0.35,1);

const LINES=(data.lines as number[][]).map(([t,d],i)=>({t,d,text:TEXTS[i]}));
const IMGS=data.img as string[]; const KBS=data.kb as number[][];
const CHAPTERS=(data.chapters as [number,string,string][]);
const CH_LINES=CHAPTERS.map(c=>c[0]);

// Art arda aynı görseli kullanan satırları tek sahnede birleştir (eski kurguda aynı resim kendi üstüne yeniden açılıyordu).
type Trans='fade'|'wipe'|'zoom'|'push'|'chapter'|'first';
type Group={img:string;kb:number[];t:number;end:number;trans:Trans};
const GROUPS:Group[]=(()=>{
  const g:{img:string;kb:number[];start:number;line:number}[]=[];
  LINES.forEach((l,i)=>{ if(!g.length || g[g.length-1].img!==IMGS[i] || CH_LINES.includes(i)) g.push({img:IMGS[i],kb:KBS[i],start:l.t,line:i}); });
  const cycle:Trans[]=['fade','wipe','zoom','push'];
  let k=0;
  return g.map((x,i)=>({img:x.img,kb:x.kb,t:x.start,end:i<g.length-1?g[i+1].start:END,
    trans:(i===0?'first':CH_LINES.includes(x.line)?'chapter':cycle[(k++)%cycle.length]) as Trans}));
})();

const lim=(s:number,v:number)=>{const m=(s-1)/(2*s)*100-0.3; return Math.max(-m,Math.min(m,v));};
const TIN=24; // geçiş süresi (kare)

const Scene=({g,n}:{g:Group;n:number})=>{
  const f=useCurrentFrame();
  const p=interpolate(f,[0,n],[0,1],{...cl,easing:Easing.inOut(Easing.quad)});
  const kb=g.kb; const s=kb[0]+(kb[3]-kb[0])*p;
  const x=lim(s,kb[1]+(kb[4]-kb[1])*p), y=lim(s,kb[2]+(kb[5]-kb[2])*p);
  const q=interpolate(f,[0,g.trans==='chapter'?36:TIN],[0,1],{...cl,easing:ease});
  let style:React.CSSProperties={};
  let edge:React.ReactNode=null;
  if(g.trans==='fade') style={opacity:q};
  if(g.trans==='first') style={opacity:interpolate(f,[0,20],[0,1],cl)};
  if(g.trans==='chapter') style={opacity:q, filter:`brightness(${0.35+0.65*q})`};
  if(g.trans==='zoom') style={opacity:q, filter:`blur(${(1-q)*14}px)`, transform:`scale(${1.12-0.12*q})`};
  if(g.trans==='push') style={transform:`translateX(${(1-q)*100}%)`, boxShadow:'-30px 0 60px rgba(0,0,0,.6)'};
  if(g.trans==='wipe'){
    style={clipPath:`polygon(0 0, ${q*125}% 0, ${q*125-25}% 100%, 0 100%)`};
    if(q>0 && q<1) edge=<div style={{position:'absolute',top:0,bottom:0,left:`${q*125-25}%`,width:`${25}%`,
      background:`linear-gradient(to bottom right, transparent calc(50% - 3px), ${GOLD} 50%, transparent calc(50% + 3px))`,
      filter:'drop-shadow(0 0 12px rgba(222,178,92,.9))',opacity:Math.sin(q*Math.PI)}}/>;
  }
  return <AbsoluteFill>
    <AbsoluteFill style={{overflow:'hidden',...style}}>
      <Img src={staticFile(`s3/${g.img}.jpg`)} style={{width:'100%',height:'100%',objectFit:'cover',transform:`scale(${s}) translate(${x}%,${y}%)`}}/>
    </AbsoluteFill>
    {edge}
  </AbsoluteFill>;
};

// Bölüm kartı: ekran kararır, altın çizgi açılır, büyük numara + başlık.
const ChapterCard=({num,title}:{num:string;title:string})=>{
  const f=useCurrentFrame(); const n=120;
  const bg=interpolate(f,[0,8,70,n],[0.85,0.8,0.55,0],cl);
  const o=interpolate(f,[6,22,95,n],[0,1,1,0],cl);
  const line=interpolate(f,[10,45],[0,1],{...cl,easing:ease});
  const y=interpolate(f,[6,30],[30,0],{...cl,easing:Easing.out(Easing.cubic)});
  const sp=interpolate(f,[6,60],[30,12],{...cl,easing:Easing.out(Easing.cubic)});
  return <AbsoluteFill style={{justifyContent:'center',alignItems:'center'}}>
    <AbsoluteFill style={{background:`radial-gradient(ellipse at center, rgba(10,13,24,${bg*0.75}), rgba(10,13,24,${bg}))`}}/>
    <div style={{textAlign:'center',opacity:o,transform:`translateY(${y}px)`,marginTop:-120}}>
      <div style={{fontFamily:A,fontSize:46,color:GOLD,letterSpacing:sp,textShadow:'0 4px 20px #000'}}>BÖLÜM {num}</div>
      <div style={{height:3,width:700*line,background:`linear-gradient(90deg, transparent, ${GOLD}, transparent)`,margin:'18px auto'}}/>
      <div style={{fontFamily:C,fontStyle:'italic',fontSize:96,color:CREAM,textShadow:'0 6px 26px #000'}}>{title}</div>
    </div>
  </AbsoluteFill>;
};

// Yer / tarih damgası (sol üst, daktilo).
const STAMPS:[number,string][]=[[0,'MÖ 399 · ATİNA'],[4,'MÖ 470 · ATİNA'],[6,'POTİDAİA KUŞATMASI'],[8,'DELFİ · APOLLON TAPINAĞI'],
  [22,'MÖ 423 · BULUTLAR'],[23,'MÖ 404 · OTUZ TİRAN'],[27,'MÖ 399 · MAHKEME'],[31,'ATİNA HAPİSHANESİ']];
const Stamp=({text,n}:{text:string;n:number})=>{
  const f=useCurrentFrame(); const isCh=n<0; void isCh;
  const chars=Math.floor(interpolate(f,[8,8+text.length*1.6],[0,text.length],cl));
  const o=interpolate(f,[0,8,n-15,n],[0,1,1,0],cl);
  const bar=interpolate(f,[0,14],[0,1],{...cl,easing:ease});
  return <div style={{position:'absolute',left:70,top:70,opacity:o,display:'flex',alignItems:'center',gap:18}}>
    <div style={{width:6,height:56*bar,background:GOLD,boxShadow:'0 0 12px rgba(222,178,92,.7)'}}/>
    <div style={{fontFamily:A,fontSize:44,letterSpacing:5,color:CREAM,textShadow:'0 3px 14px #000, 0 0 2px #000'}}>
      {text.slice(0,chars)}<span style={{color:GOLD,opacity:f%20<10?1:0}}>{chars<text.length?'▍':''}</span></div>
  </div>;
};

// Oylama grafiği (satır 28): birçok anlatıma göre yaklaşık 280'e 220.
const Vote=({n}:{n:number})=>{
  const f=useCurrentFrame();
  const o=interpolate(f,[0,15,n-15,n],[0,1,1,0],cl);
  const p=interpolate(f,[15,90],[0,1],{...cl,easing:Easing.out(Easing.cubic)});
  const diff=interpolate(f,[100,120],[0,1],cl);
  const Bar=({label,val,col}:{label:string;val:number;col:string})=>
    <div style={{display:'flex',alignItems:'center',gap:24,marginBottom:22}}>
      <div style={{width:230,textAlign:'right',fontFamily:A,fontSize:46,letterSpacing:4,color:CREAM}}>{label}</div>
      <div style={{width:900*(val/300)*p,height:58,background:col,borderRadius:6,boxShadow:'0 6px 24px rgba(0,0,0,.5)'}}/>
      <div style={{fontFamily:A,fontSize:52,color:col,minWidth:140}}>~{Math.round(val*p)}</div>
    </div>;
  return <AbsoluteFill style={{justifyContent:'center',alignItems:'center',opacity:o}}>
    <AbsoluteFill style={{background:'rgba(10,13,24,.62)'}}/>
    <div style={{marginTop:-100,position:"relative"}}>
      <div style={{fontFamily:C,fontStyle:'italic',fontSize:54,color:GOLD,textAlign:'center',marginBottom:36}}>Birinci oylama · 500 jüri üyesi</div>
      <Bar label="SUÇLU" val={280} col="#c9573f"/>
      <Bar label="SUÇSUZ" val={220} col={GOLD}/>
      <div style={{opacity:diff,textAlign:'center',fontFamily:F,fontWeight:700,fontSize:40,color:CREAM,marginTop:18}}>Fark: yaklaşık <span style={{color:GOLD}}>30 oy</span></div>
    </div>
  </AbsoluteFill>;
};

const Title=({n}:{n:number})=>{ const f=useCurrentFrame(); const o=interpolate(f,[0,20,n-20,n],[0,1,1,0],cl);
  const s=interpolate(f,[0,90],[1.1,1],{...cl,easing:Easing.out(Easing.cubic)}); const sp=interpolate(f,[0,90],[40,6],{...cl,easing:Easing.out(Easing.cubic)});
  const line=interpolate(f,[20,60],[0,1],{...cl,easing:ease});
  return <AbsoluteFill style={{justifyContent:'center',alignItems:'center',opacity:o,background:'radial-gradient(circle, rgba(10,13,24,.25), rgba(10,13,24,.8))'}}>
    <div style={{transform:`scale(${s})`,textAlign:'center',marginTop:-140}}>
      <div style={{fontFamily:A,fontSize:190,color:GOLD,letterSpacing:sp,textShadow:'0 6px 30px #000'}}>SOKRATES</div>
      <div style={{height:3,width:820*line,background:`linear-gradient(90deg, transparent, ${GOLD}, transparent)`,margin:'4px auto 14px'}}/>
      <div style={{fontFamily:C,fontStyle:'italic',fontSize:60,color:CREAM,textShadow:'0 4px 18px #000'}}>Soru sorduğu için idam edilen adam</div></div></AbsoluteFill>; };

const QUOTE='Sorgulanmamış bir hayat, yaşanmaya değmez.';
const Quote=({n}:{n:number})=>{ const f=useCurrentFrame(); const o=interpolate(f,[0,20,n-15,n],[0,1,1,0],cl);
  const words=QUOTE.split(' ');
  return <AbsoluteFill style={{justifyContent:'center',alignItems:'center',opacity:o,background:'rgba(10,13,24,.62)'}}>
    <div style={{textAlign:'center',maxWidth:1400,marginTop:-120}}>
      <div style={{fontFamily:C,fontSize:160,color:GOLD,lineHeight:0.6}}>“</div>
      <div style={{fontFamily:C,fontStyle:'italic',fontSize:84,color:CREAM,lineHeight:1.15,textShadow:'0 4px 20px #000'}}>
        {words.map((w,i)=>{const a=interpolate(f,[10+i*7,24+i*7],[0,1],cl); return <span key={i} style={{opacity:a,display:'inline-block',transform:`translateY(${(1-a)*16}px)`,marginRight:22}}>{w}</span>;})}</div>
      <div style={{fontFamily:A,fontSize:40,color:GOLD,letterSpacing:6,marginTop:24,opacity:interpolate(f,[60,80],[0,1],cl)}}>SOKRATES · SAVUNMA</div></div></AbsoluteFill>; };

const EndCard=()=>{ const f=useCurrentFrame(); const o=interpolate(f,[0,20],[0,1],cl);
  const pop=interpolate(f,[30,40,46],[0,1.12,1],cl);
  return <AbsoluteFill style={{justifyContent:'center',alignItems:'center',opacity:o,background:'radial-gradient(circle, rgba(10,13,24,.3), rgba(10,13,24,.88))'}}>
    <div style={{textAlign:'center',marginTop:-140}}>
      <div style={{fontFamily:A,fontSize:150,color:GOLD,letterSpacing:8}}>BALDIRAN</div>
      <div style={{fontFamily:C,fontStyle:'italic',fontSize:52,color:CREAM}}>Felsefe ve tarih, sorgulayarak.</div>
      <div style={{display:'inline-block',marginTop:30,transform:`scale(${pop})`,fontFamily:F,fontWeight:700,fontSize:40,color:NAVY,background:GOLD,padding:'12px 38px',borderRadius:99}}>ABONE OL</div></div></AbsoluteFill>; };

function chunks(line:{t:number;d:number;text:string}){
  const words=line.text.split(' '); const out:string[]=[]; let cur='';
  for(const w of words){ if((cur+' '+w).trim().length>46 && cur){out.push(cur.trim()); cur=w;} else cur+=' '+w; }
  if(cur.trim()) out.push(cur.trim());
  const total=out.reduce((a,b)=>a+b.length,0); let acc=line.t;
  return out.map(c=>{const d=line.d*c.length/total; const r={t:acc,d,text:c}; acc+=d; return r;});
}
const QS=LINES[37].t+2.2, QE=LINES[37].t+LINES[37].d+0.2;
const VS=LINES[28].t+0.3, VE=LINES[28].t+LINES[28].d;
const CAPS=LINES.flatMap(chunks).filter(c=>!(c.t>=QS-0.3 && c.t<QE));
const Caption=({text,n}:{text:string;n:number})=>{ const f=useCurrentFrame(); const o=interpolate(f,[0,5,n-4,n],[0,1,1,0],cl);
  const y=interpolate(f,[0,6],[10,0],cl);
  return <div style={{position:'absolute',bottom:64,left:0,right:0,textAlign:'center',opacity:o,transform:`translateY(${y}px)`}}>
    <span style={{fontFamily:F,fontWeight:600,fontSize:48,color:CREAM,background:'rgba(10,13,24,.66)',padding:'8px 22px',borderRadius:10}}>{text}</span></div>; };

// Film dokusu: küçük gürültü dokusu, her 2 karede kaydırılır.
const NOISE=`url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='220' height='220'><filter id='n'><feTurbulence type='fractalNoise' baseFrequency='.9' numOctaves='2' stitchTiles='stitch'/><feColorMatrix values='0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  0 0 0 .9 0'/></filter><rect width='100%' height='100%' filter='url(%23n)'/></svg>")`;
const Grain=()=>{ const f=Math.floor(useCurrentFrame()/2);
  return <AbsoluteFill style={{backgroundImage:NOISE,backgroundPosition:`${Math.floor(random('x'+f)*220)}px ${Math.floor(random('y'+f)*220)}px`,opacity:.07,mixBlendMode:'overlay'}}/>; };

// Üstte bölüm ilerleme çubuğu (8 parça).
const Progress=()=>{ const t=useCurrentFrame()/FPS;
  const starts=CHAPTERS.map(c=>LINES[c[0]].t); const ends=[...starts.slice(1),END];
  return <div style={{position:'absolute',top:0,left:0,right:0,height:6,display:'flex',gap:4,opacity:.9}}>
    <div style={{flex:starts[0],background:'rgba(239,230,212,.18)',position:'relative'}}><div style={{position:'absolute',inset:0,width:`${Math.min(1,t/starts[0])*100}%`,background:GOLD}}/></div>
    {starts.map((s,i)=>{const p=Math.max(0,Math.min(1,(t-s)/(ends[i]-s)));
      return <div key={i} style={{flex:ends[i]-s,background:'rgba(239,230,212,.18)',position:'relative'}}><div style={{position:'absolute',inset:0,width:`${p*100}%`,background:GOLD}}/></div>;})}
  </div>; };

const MUSIC_VOL=(f:number)=>{const t=f/FPS; return interpolate(t,[0,3,474.6,476,END-0.5,END],[0,0.13,0.13,0.3,0.3,0],cl);};

export const Sokrates4=()=>{
  return <AbsoluteFill style={{background:NAVY}}>
    {GROUPS.map((g,i)=>{const pre=g.trans==='first'?0:(g.trans==='chapter'?0.2:0.45); const s=Math.max(0,g.t-pre);
      const e=i<GROUPS.length-1?GROUPS[i+1].t+0.6:END; const n=Math.round((e-s)*FPS);
      return <Sequence key={i} name={`Sahne ${i+1} (${g.img}, ${g.trans})`} from={Math.round(s*FPS)} durationInFrames={n}><Scene g={g} n={n}/></Sequence>;})}
    <AbsoluteFill style={{background:'radial-gradient(ellipse at center, rgba(0,0,0,0) 55%, rgba(6,8,16,.78) 100%)'}}/>
    <Grain/>
    {STAMPS.map(([li,txt])=>{const n=Math.round(Math.min(5.5,LINES[li].d+1)*FPS);
      return <Sequence key={'st'+li} name={`Damga: ${txt}`} from={Math.round((LINES[li].t+(CH_LINES.includes(li)?4.2:0.4))*FPS)} durationInFrames={n}><Stamp text={txt} n={n}/></Sequence>;})}
    {CHAPTERS.map(([li,num,title])=><Sequence key={'ch'+li} name={`Bölüm ${num}`} from={Math.round((LINES[li].t-0.2)*FPS)} durationInFrames={120}><ChapterCard num={num} title={title}/></Sequence>)}
    <Sequence name="Başlık" from={Math.round(LINES[3].t*FPS)} durationInFrames={Math.round(LINES[3].d*FPS)}><Title n={Math.round(LINES[3].d*FPS)}/></Sequence>
    <Sequence name="Oylama" from={Math.round(VS*FPS)} durationInFrames={Math.round((VE-VS)*FPS)}><Vote n={Math.round((VE-VS)*FPS)}/></Sequence>
    <Sequence name="Alıntı" from={Math.round(QS*FPS)} durationInFrames={Math.round((LINES[37].d-2.0)*FPS)}><Quote n={Math.round((LINES[37].d-2.0)*FPS)}/></Sequence>
    <Sequence name="Kapanış" from={Math.round(LINES[39].t*FPS)}><EndCard/></Sequence>
    {CAPS.map((c,i)=>{const n=Math.max(8,Math.round(c.d*FPS)); return <Sequence key={'c'+i} from={Math.round(c.t*FPS)} durationInFrames={n} layout="none"><Caption text={c.text} n={n}/></Sequence>;})}
    <Audio src={staticFile('s3/voice.mp3')}/>
    <Audio src={staticFile('s3/music.mp3')} volume={MUSIC_VOL}/>
    <Progress/>
  </AbsoluteFill>;
};
