// Yanlış Bilinenler #5 — "Başparmak aşağı" — karma Shorts: kamu malı tablolar (public/gl) + kodla çizim.
// Görseller: Jean-Léon Gérôme, "Pollice Verso" (1872, kamu malı) · "Pollice Verso" broşürü, Paris 1879 (kamu malı).
// Ses: public/gl/voice.mp3 (vidIQ Doga). Efektler: public/gl/sfx (kodla üretildi).
import {AbsoluteFill, Audio, Img, interpolate, Sequence, staticFile, useCurrentFrame, useVideoConfig, Easing} from 'remotion';
import {A,C,GOLD,CREAM,NAVY,FPS,cl,Person,Stage,makeCaps,Captions,sp} from './kit';

const L=[[0,2.273],[2.273,5.068],[7.340,4.206],[11.546,8.124],[19.670,8.908],[28.578,4.441],[33.019,6.426],[39.445,4.362],[43.807,4.362]];
const T=["Bu hareketi bir ressam uydurdu.",
"Filmlerde imparator başparmağını aşağı indirir ve gladyatör ölür.",
"Ama Roma kaynakları bu hareketin ne anlama geldiğini söylemiyor.",
"Latince ifade sadece \"çevrilmiş başparmak\" diyor. Aşağı mı, yukarı mı, yana mı? Kimse kesin bilmiyor.",
"Bugün bildiğimiz sahneyi 1872'de Fransız ressam Jean-Léon Gérôme çizdi. Tablonun adı: Pollice Verso.",
"Tablo o kadar etkileyiciydi ki, sinema bu hareketi gerçek sandı.",
"Üstelik gladyatörler pahalıydı. Birçok tarihçiye göre dövüşlerin çoğu ölümle bitmiyordu.",
"Yani o meşhur an, Roma'dan değil, bir tablodan geliyor.",
"Sence tarihte başka neyi bir tablodan öğrendik? Yorumlara yaz."];
const END=50.5;
const RED='#a8322a', SAND='#b98a52';

// --- kodla çizilen yumruk + başparmak (ang: 0 yukarı, 180 aşağı, 90 yana) ---
const Thumb=({x,y,s=1,ang=0,op=1}:{x:number;y:number;s?:number;ang?:number;op?:number})=>
 <g transform={`translate(${x},${y}) rotate(${ang}) scale(${s})`} opacity={op}>
  <rect x="-10" y="-150" width="58" height="120" rx="29" fill="#d9a77c" stroke="#5a3a24" strokeWidth="7"/>
  <rect x="-70" y="-50" width="150" height="150" rx="42" fill="#d9a77c" stroke="#5a3a24" strokeWidth="7"/>
  {[-8,30,68].map((yy,i)=><path key={i} d={`M-70 ${yy} q40 -8 80 0`} stroke="#5a3a24" strokeWidth="6" fill="none" strokeLinecap="round"/>)}
  <rect x="-60" y="96" width="130" height="80" rx="14" fill="#7a2a6a" stroke="#3a1430" strokeWidth="7"/>
 </g>;

const Arena=()=> <>
 <rect width="1080" height="1920" fill="url(#skyD)"/>
 {/* tribün kemerleri */}
 {[0,1,2].map(r=>Array.from({length:8}).map((_,i)=><path key={r+'-'+i} d={`M${i*140-20} ${560+r*150} v-70 a60 60 0 0 1 120 0 v70 z`} fill="#1a1626" stroke="#3a3048" strokeWidth="4" opacity={.8-r*.15}/>))}
 <rect x="0" y="1000" width="1080" height="920" fill={SAND}/>
 <ellipse cx="540" cy="1060" rx="700" ry="90" fill="#000" opacity=".25"/>
</>;

const Img2=({img,n,kb,pos='50% 50%'}:{img:string;n:number;kb:number[];pos?:string})=>{const f=useCurrentFrame();
 const p=interpolate(f,[0,n],[0,1],{...cl,easing:Easing.inOut(Easing.quad)});const s=kb[0]+(kb[3]-kb[0])*p;
 return <AbsoluteFill><Img src={staticFile(`gl/${img}.jpg`)} style={{width:'100%',height:'100%',objectFit:'cover',objectPosition:pos,transform:`scale(${s}) translate(${kb[1]+(kb[4]-kb[1])*p}%,${kb[2]+(kb[5]-kb[2])*p}%)`}}/></AbsoluteFill>;};
const Dim=({o=.3}:{o?:number})=><AbsoluteFill style={{background:`rgba(10,13,24,${o})`}}/>;
const Credit=({text}:{text:string})=><div style={{position:'absolute',bottom:150,right:40,left:40,textAlign:'right',fontFamily:C,fontStyle:'italic',fontSize:30,color:CREAM,opacity:.75,textShadow:'0 2px 8px #000'}}>{text}</div>;
const Title=({lines,at=6,top=260,instant=false}:{lines:[string,string,number][];at?:number;top?:number;instant?:boolean})=>{const f=useCurrentFrame();const a=instant?1:Math.min(1,sp(f,at));
 return <div style={{position:'absolute',top,width:'100%',textAlign:'center',opacity:a,transform:`scale(${0.85+0.15*a})`}}>
  {lines.map(([t,c,fs],i)=><div key={i} style={{fontFamily:A,fontSize:fs,lineHeight:1.04,color:c,textShadow:'0 6px 26px #000'}}>{t}</div>)}</div>;};

// S0 — kapak gibi açılır (ilk kare dolu, kararmadan)
const S0=({n}:any)=>{const f=useCurrentFrame();const K=1080/550,X0=1250,Y0=60;
 const z=interpolate(f,[0,n],[1,1.12],cl);const ring=1+Math.sin(f/4)*0.06;
 const hx=(1688-X0)*K, hy=(135-Y0)*K;
 return <AbsoluteFill>
 <AbsoluteFill style={{filter:'blur(26px) brightness(.4)'}}><Img2 img="pollice" n={n} kb={[1.3,0,0,1.3,0,0]} pos="80% 20%"/></AbsoluteFill>
 <Title instant top={150} lines={[["BU HAREKETİ",CREAM,110],["BİR RESSAM UYDURDU",GOLD,104]]}/>
 <div style={{position:'absolute',top:430,left:0,width:1080,height:706,overflow:'hidden',boxShadow:'0 20px 60px #000',borderTop:`5px solid ${GOLD}`,borderBottom:`5px solid ${GOLD}`}}>
  <div style={{position:'absolute',inset:0,transform:`scale(${z})`,transformOrigin:`${hx}px ${hy}px`}}>
   <Img src={staticFile('gl/pollice.jpg')} style={{position:'absolute',width:1920*K,left:-X0*K,top:-Y0*K}}/>
   <div style={{position:'absolute',left:hx-150,top:hy-130,width:300,height:260,borderRadius:'50%',border:`8px solid ${GOLD}`,boxShadow:'0 0 30px #deb25c, inset 0 0 30px #deb25c',transform:`scale(${ring})`}}/>
  </div></div>
 <div style={{position:'absolute',top:1330,width:'100%',textAlign:'center',fontFamily:A,fontSize:96,color:GOLD,textShadow:'0 6px 26px #000'}}>"BAŞPARMAK AŞAĞI"</div>
</AbsoluteFill>;};

// S1 — imparator başparmağı indirir, gladyatör düşer
const S1=({n}:any)=>{const f=useCurrentFrame();const down=interpolate(f,[35,60],[0,180],{...cl,easing:Easing.inOut(Easing.cubic)});
 const fall=interpolate(f,[62,85],[0,-88],{...cl,easing:Easing.in(Easing.quad)});const flash=interpolate(f,[60,64,80],[0,1,0],cl);
 return <AbsoluteFill><Stage n={n} zoom={[1,1.06]} origin="50% 50%"><Arena/>
  <rect x="80" y="330" width="420" height="230" fill="#2a1e30" stroke={GOLD} strokeWidth="6"/>
  <rect x="80" y="330" width="420" height="40" fill={RED}/>
  <Person x={290} y={560} s={1.25} robe="#efe6d4" cape="#6a2a6a" laurel/>
  <Thumb x={430} y={400} s={.55} ang={down}/>
  <Person x={420} y={1180} s={1.9} helmet cape={RED} robe="#c9b48a" arm="up"/>
  <g transform={`translate(700,1180) rotate(${fall})`}><Person x={0} y={0} s={1.9} helmet robe="#9aa0a8" flip/></g>
  {flash>0 && <rect width="1080" height="1920" fill={RED} opacity={flash*0.25}/>}
 </Stage>
 <Title top={150} at={4} lines={[["FİLMLERDE",CREAM,110]]}/></AbsoluteFill>;};

// S2 — Roma kaynakları: parşömen, "POLLICE VERSO" + soru işareti
const S2=({n}:any)=>{const f=useCurrentFrame();const q=sp(f,50,8);
 return <AbsoluteFill><Stage n={n} zoom={[1.04,1]}><rect width="1080" height="1920" fill="url(#skyN)"/>
  <g transform={`translate(540,800) scale(${Math.min(1,sp(f,4))})`}>
   <rect x="-380" y="-300" width="760" height="600" fill="#e9dcbc" stroke="#6a5030" strokeWidth="8"/>
   <rect x="-420" y="-330" width="840" height="60" rx="30" fill="#c9b48a" stroke="#6a5030" strokeWidth="8"/>
   <rect x="-420" y="270" width="840" height="60" rx="30" fill="#c9b48a" stroke="#6a5030" strokeWidth="8"/>
   {[-180,-120,-60,120,180].map((yy,i)=><rect key={i} x="-300" y={yy} width={[560,480,520,500,380][i]} height="14" rx="7" fill="#6a5030" opacity=".35"/>)}
   <text x="0" y="40" textAnchor="middle" fontFamily={C} fontWeight={700} fontSize="80" fill="#3a2416">POLLICE VERSO</text>
  </g>
  <text x="540" y="1660" textAnchor="middle" fontFamily={A} fontSize="300" fill={GOLD} opacity={Math.min(1,q)} transform={`translate(540,1560) scale(${q}) translate(-540,-1560)`} style={{paintOrder:'stroke',stroke:'#0a0d18',strokeWidth:14}}>?</text>
 </Stage>
 <Title top={150} at={4} lines={[["ROMA KAYNAKLARI",CREAM,100]]}/></AbsoluteFill>;};

// S3 — başparmak döner: aşağı? yukarı? yana?
const S3=({n}:any)=>{const f=useCurrentFrame();
 const keys=[0,30,95,125,150,175,200,225];const angs=[0,0,180,180,0,0,90,90];
 const ang=interpolate(f,keys,angs,{...cl,easing:Easing.inOut(Easing.cubic)})+(f>235?Math.sin(f/2)*30:0);
 const lab=(t:string,at:number,c:string,x:number,y:number)=><text x={x} y={y} textAnchor="middle" fontFamily={A} fontSize="96" fill={c} opacity={Math.min(1,sp(f,at))} style={{paintOrder:'stroke',stroke:'#0a0d18',strokeWidth:12}}>{t}</text>;
 return <AbsoluteFill><Stage n={n} zoom={[1,1.05]}><rect width="1080" height="1920" fill="url(#skyD)"/>
  <ellipse cx="540" cy="820" rx="420" ry="420" fill="url(#gold)" opacity=".45"/>
  <text x="540" y="380" textAnchor="middle" fontFamily={C} fontStyle="italic" fontSize="70" fill={CREAM} opacity={Math.min(1,sp(f,4))}>"çevrilmiş başparmak"</text>
  <Thumb x={540} y={860} s={1.6} ang={ang}/>
  {lab('AŞAĞI?',112,RED,250,1440)}{lab('YUKARI?',140,'#7fb069',830,1440)}{lab('YANA?',190,GOLD,540,1590)}
 </Stage>
 {f>225 && <div style={{position:'absolute',top:150,width:'100%',textAlign:'center',fontFamily:A,fontSize:110,color:CREAM,textShadow:'0 6px 26px #000',transform:`scale(${Math.min(1,sp(f,226))})`}}>KİMSE BİLMİYOR</div>}
</AbsoluteFill>;};

// S4 — Gérôme'un tablosu, 1872 damgası
const S4=({n}:any)=>{const f=useCurrentFrame();const t='1872';const k=Math.floor(interpolate(f,[20,44],[0,4],cl));
 return <AbsoluteFill><Img2 img="pollice" n={n} kb={[1.0,0,0,1.25,8,4]} pos="72% 45%"/><Dim o={.22}/>
 <div style={{position:'absolute',top:200,width:'100%',textAlign:'center'}}>
  <div style={{display:'inline-block',padding:'10px 34px',border:`5px solid ${GOLD}`,fontFamily:A,fontSize:130,letterSpacing:10,color:GOLD,background:'rgba(10,13,24,.55)'}}>{t.slice(0,k)}<span style={{opacity:k<4?1:0}}>|</span></div>
  <div style={{fontFamily:A,fontSize:64,color:CREAM,marginTop:20,opacity:Math.min(1,sp(f,120)),textShadow:'0 4px 18px #000'}}>JEAN-LÉON GÉRÔME</div>
  <div style={{fontFamily:C,fontStyle:'italic',fontSize:84,color:GOLD,opacity:Math.min(1,sp(f,170)),textShadow:'0 4px 18px #000'}}>Pollice Verso</div></div>
 <Credit text="Jean-Léon Gérôme, Pollice Verso (1872), Phoenix Art Museum"/></AbsoluteFill>;};

// S5 — 1879 broşürü + film şeridi
const S5=({n}:any)=>{const f=useCurrentFrame();const x=interpolate(f,[30,n],[1080,-900],cl);
 return <AbsoluteFill style={{background:NAVY}}>
  <AbsoluteFill style={{filter:'blur(24px) brightness(.4)'}}><Img2 img="pollice" n={n} kb={[1.2,0,0,1.2,0,0]}/></AbsoluteFill>
  <div style={{position:'absolute',top:300,left:240,width:600,transform:`rotate(-3deg) scale(${Math.min(1,sp(f,2))})`,boxShadow:'0 20px 60px #000'}}>
   <Img src={staticFile('gl/brosur.jpg')} style={{width:600}}/></div>
  <svg width="1080" height="1920" style={{position:'absolute'}}><g transform={`translate(${x},1180)`}>
   <rect width="1900" height="260" fill="#111"/>
   {Array.from({length:24}).map((_,i)=><rect key={i} x={20+i*80} y="14" width="40" height="26" rx="4" fill="#ddd"/>)}
   {Array.from({length:24}).map((_,i)=><rect key={'b'+i} x={20+i*80} y="220" width="40" height="26" rx="4" fill="#ddd"/>)}
   {[0,1,2,3,4].map(i=><g key={i}><rect x={40+i*380} y="54" width="340" height="152" fill="#2a1e30" stroke="#555" strokeWidth="4"/>
    <g transform={`translate(${210+i*380},170) scale(.42)`}><Thumb x={0} y={0} ang={180}/></g></g>)}
  </g></svg>
  <Title top={140} at={4} lines={[["SİNEMA GERÇEK SANDI",GOLD,96]]}/>
  <Credit text="&quot;Pollice Verso&quot; broşürü, Paris 1879"/></AbsoluteFill>;};

// S6 — gladyatör pahalıydı: altınlar yığılır
const S6=({n}:any)=>{const f=useCurrentFrame();
 return <AbsoluteFill><Stage n={n} zoom={[1,1.05]}><Arena/>
  <Person x={540} y={1150} s={2.3} helmet cape={RED} robe="#c9b48a" arm="up"/>
  {Array.from({length:14}).map((_,i)=>{const k=Math.min(1,sp(f,4+i*5,9));const col=i%2,row=Math.floor(i/2);
   return <g key={i} opacity={k} transform={`translate(${col?860:220},${940-row*34-(1-k)*300})`}>
    <ellipse cx="0" cy="0" rx="80" ry="22" fill="#b8892e" stroke="#6a4a14" strokeWidth="5"/><ellipse cx="0" cy="-6" rx="80" ry="22" fill={GOLD} stroke="#6a4a14" strokeWidth="5"/></g>;})}
 </Stage>
 <Title top={150} at={4} lines={[["GLADYATÖR",CREAM,110],["PAHALIYDI",GOLD,150]]}/>
 <div style={{position:'absolute',top:1480,width:'100%',textAlign:'center',opacity:Math.min(1,sp(f,85)),fontFamily:A,fontSize:76,lineHeight:1.1,color:CREAM,textShadow:'0 4px 18px #000'}}>ÇOĞU DÖVÜŞ<br/><span style={{color:GOLD}}>ÖLÜMLE BİTMEDİ</span></div></AbsoluteFill>;};

// S7 — Roma'dan değil, bir tablodan
const S7=({n}:any)=>{const f=useCurrentFrame();const cut=interpolate(f,[24,44],[0,1],cl);
 return <AbsoluteFill><Img2 img="pollice-dik" n={n} kb={[1.25,0,0,1.05,0,0]} pos="50% 30%"/><Dim o={.45}/>
  <div style={{position:'absolute',top:300,width:'100%',textAlign:'center',fontFamily:A,fontSize:140,color:CREAM,textShadow:'0 6px 26px #000'}}>
   <span style={{position:'relative'}}>ROMA'DAN<span style={{position:'absolute',left:0,top:'52%',height:14,width:`${cut*100}%`,background:RED}}/></span></div>
  <div style={{position:'absolute',top:520,width:'100%',textAlign:'center',fontFamily:A,fontSize:150,color:GOLD,textShadow:'0 6px 26px #000',transform:`scale(${Math.min(1,sp(f,48))})`}}>BİR TABLODAN</div>
 </AbsoluteFill>;};

// S8 — kapanış: soru + takip kartı
const S8=({n}:any)=>{const f=useCurrentFrame();const card=sp(f,60,11);
 return <AbsoluteFill><Img2 img="pollice" n={n} kb={[1.1,0,0,1.2,0,0]} pos="30% 50%"/><Dim o={.6}/>
  <Title top={300} at={4} lines={[["SENCE?",GOLD,170]]}/>
  <div style={{position:'absolute',top:1300,left:120,right:120,padding:'40px 20px',textAlign:'center',background:'rgba(10,13,24,.85)',border:`5px solid ${GOLD}`,borderRadius:24,opacity:Math.min(1,card),transform:`scale(${0.8+0.2*Math.min(1,card)})`}}>
   <div style={{fontFamily:A,fontSize:84,color:CREAM}}>HER GÜN 19:30</div>
   <div style={{fontFamily:A,fontSize:96,color:GOLD}}>TAKİP ET</div></div></AbsoluteFill>;};

const SCENES:[number,any][]=[[0,S0],[L[1][0],S1],[L[2][0],S2],[L[3][0],S3],[L[4][0],S4],[L[5][0],S5],[L[6][0],S6],[L[7][0],S7],[L[8][0],S8]];
// İlk sahne kararmadan başlar (Reels kapağı için ilk kare dolu olmalı)
const Fd=({n,first,children}:any)=>{const f=useCurrentFrame();const o=interpolate(f,[0,8,n-8,n],[first?1:0,1,1,first?1:0],cl);return <AbsoluteFill style={{opacity:o}}>{children}</AbsoluteFill>;};
const Scenes=()=><>{SCENES.map(([t,Comp],i)=>{const s=Math.max(0,t-0.2);const e=i<SCENES.length-1?SCENES[i+1][0]+0.2:END;const n=Math.round((e-s)*FPS);
 return <Sequence key={i} from={Math.round(s*FPS)} durationInFrames={n}><Fd n={n} first={i===0||i===SCENES.length-1}><Comp n={n}/></Fd></Sequence>;})}</>;

const SFX:[number,string,number][]=[[0,'crowd',.18],[L[1][0],'whoosh',.25],[L[1][0]+2.0,'swish',.3],[L[2][0],'paper',.35],
 [L[3][0],'whoosh',.22],[L[3][0]+3.2,'swish',.25],[L[3][0]+5.0,'swish',.25],[L[3][0]+6.7,'swish',.25],[L[4][0]-0.15,'riser',.18],
 ...[0.7,0.9,1.1,1.3].map(t=>[L[4][0]+t,'tick',.35] as [number,string,number]),
 [L[5][0],'paper',.35],[L[6][0],'whoosh',.22],...Array.from({length:7}).map((_,i)=>[L[6][0]+0.2+i*0.33,'coin',.16] as [number,string,number]),[L[7][0]+0.8,'scratch',.3],[L[8][0]+2.0,'ding',.3]];

const CAPS=makeCaps(L,T);
export const GLADYATOR_FRAMES=Math.round(END*FPS);
export const Gladyator=()=>{const {durationInFrames}=useVideoConfig();const f=useCurrentFrame();
 return <AbsoluteFill style={{background:NAVY}}>
  <Scenes/>
  <Captions caps={CAPS}/>
  <AbsoluteFill style={{background:'linear-gradient(rgba(8,10,20,.45), rgba(8,10,20,0) 22%, rgba(8,10,20,0) 60%, rgba(8,10,20,.55))'}}/>
  <div style={{position:'absolute',top:0,left:0,height:12,width:`${(f/durationInFrames)*100}%`,background:GOLD}}/>
  <div style={{position:'absolute',top:60,width:'100%',textAlign:'center',fontFamily:A,fontSize:44,letterSpacing:6,color:GOLD,textShadow:'0 3px 10px #000'}}>TARİHTE YANLIŞ BİLİNENLER #5</div>
  <div style={{position:'absolute',bottom:70,width:'100%',textAlign:'center',fontFamily:A,fontSize:40,letterSpacing:8,color:GOLD,opacity:.85}}>BALDIRAN</div>
  <Audio src={staticFile('gl/voice.mp3')}/>
  {SFX.map(([t,s,v],i)=><Sequence key={'s'+i} from={Math.round(t*FPS)}><Audio src={staticFile(`gl/sfx/${s}.wav`)} volume={v}/></Sequence>)}
 </AbsoluteFill>;};
