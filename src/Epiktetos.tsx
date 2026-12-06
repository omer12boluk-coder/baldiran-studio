import {AbsoluteFill, Audio, interpolate, Sequence, staticFile, useCurrentFrame, useVideoConfig, Easing} from 'remotion';
import {A,C,F,GOLD,CREAM,NAVY,FPS,cl,GROUND,Person,Column,Bubble,Label,Stage,makeCaps,Captions,Hook,BigQuote,Chrome,Scenes,sp} from './kit';

// Ses: vidIQ Doga, scriptLines (6 Ara 2026). [başlangıç, süre]
const L=[[0,2.351],[2.351,3.474],[5.825,2.586],[8.411,4.598],[13.009,8.124],[21.133,5.068],[26.201,5.407],[31.608,7.811],[39.419,4.676],[44.095,4.676]];
const T=["Efendisi bacağını bükmeye başladı.",
"Köle sakin bir sesle uyardı: Kıracaksın.",
"Efendi durmadı. Kemik kırıldı.",
"Köle yine aynı sakinlikle dedi ki: Söylemiştim. Kırdın.",
"Anlatılana göre bu köle Epiktetos'tu. Milattan sonra birinci yüzyılda Roma'da yaşadı, ömrü boyunca topalladı.",
"Sonra azat edildi ve Roma'nın en çok okunan filozoflarından biri oldu.",
"Öğrettiği şey tek bir ayrımdı: Bazı şeyler senin elinde, bazıları değil.",
"Bedenin, malın, başkalarının ne yaptığı senin elinde değil. Ama onlara nasıl karşılık verdiğin, tamamen senin.",
"Ona göre bacağını kırabilirlerdi. Ama iradesini kimse kıramazdı.",
"Peki sen bugün, elinde olmayan neye öfkelendin? Yorumlara yaz."];
const END=49.6;
const SKIN='#c9976c';
const EPI={robe:'#8a7a62',hair:'#2e2218',beard:'short',skin:SKIN};
const MASTER={robe:'#6e1f3a',cape:'#3a1020',hair:'#1e1510',beard:'dark',skin:'#d9a77c'};
const Room=()=> <><rect width="1080" height="1920" fill="url(#skyN)"/><Column x={40}/><Column x={970}/>
 <rect y={GROUND} width="1080" height="420" fill="#141a2c"/><rect y={GROUND} width="1080" height="10" fill="#26304c"/></>;

// Oturan kölenin dışarı uzanan bacağı: uyluk sabit, baldır açısı (bend) değişir.
const Leg=({x,y,bend,s=1}:{x:number;y:number;bend:number;s?:number})=>{
 const kx=x+150*s, ky=y; const a=(bend*Math.PI)/180; const fx=kx+Math.cos(a)*150*s, fy=ky+Math.sin(a)*150*s;
 return <g><path d={`M${x} ${y} L${kx} ${ky}`} stroke={EPI.robe} strokeWidth={46*s} strokeLinecap="round"/>
  <path d={`M${kx} ${ky} L${fx} ${fy}`} stroke={SKIN} strokeWidth={34*s} strokeLinecap="round"/>
  <ellipse cx={fx+10*s} cy={fy+6*s} rx={26*s} ry={14*s} fill="#5a3a22"/>
  <circle cx={kx} cy={ky} r={22*s} fill={SKIN}/></g>;};
const Chain=({x1,y1,x2,y2,n=9,broken=0}:any)=><g>{Array.from({length:n}).map((_,i)=>{const p=i/(n-1);const off=i<n/2?-broken:broken;
 return <ellipse key={i} cx={x1+(x2-x1)*p+off} cy={y1+(y2-y1)*p+Math.abs(off)*0.4} rx="20" ry="12" fill="none" stroke="#8a8f9a" strokeWidth="7" transform={`rotate(${i%2?90:0} ${x1+(x2-x1)*p+off} ${y1+(y2-y1)*p})`}/>;})}</g>;

// Bükülme sahnesi (0 → 13 sn boyunca tek sahne, kırılma anında sarsıntı)
const BREAK=Math.round(L[2][0]*FPS)+20;
const S0=({n}:any)=>{const f=useCurrentFrame();
 const bend=f<BREAK?interpolate(f,[0,BREAK],[70,25],cl):interpolate(f,[BREAK,BREAK+4],[25,-35],cl);
 const shake=f>=BREAK&&f<BREAK+14?Math.sin(f*2.7)*16*(1-(f-BREAK)/14):0;
 const flash=interpolate(f,[BREAK,BREAK+3,BREAK+12],[0,0.7,0],cl);
 const b1=sp(f,Math.round(L[1][0]*FPS)+30), b2=sp(f,Math.round(L[3][0]*FPS)+50);
 const hide1=interpolate(f,[BREAK-6,BREAK],[1,0],cl);
 const legX=470, legY=1330;
 const a=(bend*Math.PI)/180; const footX=legX+150+Math.cos(a)*150, footY=legY+Math.sin(a)*150;
 return <AbsoluteFill style={{transform:`translate(${shake}px,${shake*0.4}px)`}}>
 <Stage n={n} zoom={[1.12,1]} origin="50% 70%"><Room/>
  <rect x="170" y="1360" width="330" height="40" fill="#4a3424"/><rect x="190" y="1400" width="22" height="100" fill="#4a3424"/><rect x="460" y="1400" width="22" height="100" fill="#4a3424"/>
  <Person x={330} y={1330} s={2.3} {...EPI} arm="down" face={f>=BREAK&&f<BREAK+20?'sad':'neutral'}/>
  <Leg x={legX} y={legY} bend={bend}/>
  <Person x={850} y={1490} s={2.5} {...MASTER} flip arm="hold" face="angry"/>
  <path d={`M${850-64*2.5*0.4} ${1490-70*2.5} L${footX+10} ${footY}`} stroke={MASTER.robe} strokeWidth="26" strokeLinecap="round"/>
  <circle cx={footX+10} cy={footY} r="22" fill={MASTER.skin}/>
  {f>=BREAK&&f<BREAK+40&&<g stroke={CREAM} strokeWidth="8" strokeLinecap="round" opacity={interpolate(f,[BREAK,BREAK+40],[1,0],cl)}>
   {[0,60,120,180,240,300].map(r=>{const rr=r*Math.PI/180;return <path key={r} d={`M${legX+150+Math.cos(rr)*50} ${legY+Math.sin(rr)*50} L${legX+150+Math.cos(rr)*110} ${legY+Math.sin(rr)*110}`}/>;})}</g>}
  {f>=BREAK&&<Label x={620} y={1180} text="ÇAT!" fs={150} color="#e0533c" op={interpolate(f,[BREAK,BREAK+3,BREAK+45,BREAK+60],[0,1,1,0],cl)}/>}
  <g opacity={hide1}><Bubble x={360} y={760} text="KIRACAKSIN." s={b1} fs={62}/></g>
  <Bubble x={360} y={760} text="SÖYLEMİŞTİM. KIRDIN." s={b2} fs={54}/>
 </Stage>
 <AbsoluteFill style={{background:'#b8341f',opacity:flash}}/>
 </AbsoluteFill>;};

// Epiktetos tanıtımı: topallayarak yürür
const S1=({n}:any)=>{const f=useCurrentFrame();const x=interpolate(f,[0,n],[200,760]);const limp=Math.abs(Math.sin(f/8))*14;const a=sp(f,10),b=sp(f,90);
 return <Stage n={n} zoom={[1,1.08]}><rect width="1080" height="1920" fill="url(#skyD)"/>
  <path d="M0 1240 L120 1240 L120 1100 L160 1060 L200 1100 L200 1240 L380 1240 L380 1140 L470 1060 L560 1140 L560 1240 L1080 1240 V1500 H0Z" fill="#3a2a2a" opacity=".85"/>
  <rect y={GROUND} width="1080" height="420" fill="#2a1e20"/>
  <g transform={`translate(0,${limp})`}><Person x={x} y={1480} s={2.6} {...EPI} arm="hold"/></g>
  <path d={`M${x+64*2.6*0.95} ${1480-70*2.6+limp} L${x+70*2.6} ${1500}`} stroke="#6a4420" strokeWidth="14" strokeLinecap="round"/>
  <g opacity={a} transform={`translate(0,${(1-a)*40})`}><Label x={540} y={520} text="EPİKTETOS" fs={150}/><Label x={540} y={610} text="MİLATTAN SONRA 1. YÜZYIL · ROMA" fs={46} color={CREAM}/></g>
  <g opacity={b}><rect x="300" y="670" width="480" height="96" rx="20" fill="#6e1f1f"/><Label x={540} y={740} text="ÖMÜR BOYU TOPAL" fs={62} color={CREAM}/></g>
 </Stage>;};

// Azat ediliş: zincir kopar, öğrenciler etrafında
const S2=({n}:any)=>{const f=useCurrentFrame();const br=interpolate(f,[10,30],[0,160],{...cl,easing:Easing.out(Easing.quad)});const st=sp(f,55);const lb=sp(f,70);
 return <Stage n={n} zoom={[1.05,1]}><Room/>
  <ellipse cx="540" cy="1150" rx="380" ry="470" fill="url(#gold)" opacity={0.3+0.4*st}/>
  <Person x={540} y={1480} s={2.8} {...EPI} arm="up"/>
  <Chain x1={420} y1={1300} x2={660} y2={1300} broken={br}/>
  {[0,1,2,3].map(i=><g key={i} opacity={st}><Person x={[150,300,780,930][i]} y={1560} s={1.5} flip={i>1} robe={['#5b7aa6','#7a8a5b','#a6655b','#8a6ba6'][i]} hair="#3b2a1e"/></g>)}
  <g opacity={lb}><Label x={540} y={520} text="AZAT EDİLDİ" fs={120} color={CREAM}/><Label x={540} y={610} text="ROMA'NIN EN ÇOK OKUNAN FİLOZOFU" fs={44}/></g>
 </Stage>;};

// İkiye bölünmüş dünya
const Split=({n,items,mine}:{n:number;items:boolean;mine:boolean})=>{const f=useCurrentFrame();const d=interpolate(f,[0,18],[0,1],cl);
 const L1=['BEDENİN','MALIN','BAŞKALARI'];
 return <Stage n={n} zoom={[1,1.05]}><rect width="1080" height="1920" fill={NAVY}/>
  <rect x="0" y="0" width="540" height="1920" fill="#1a2238"/>
  <path d={`M540 ${960-760*d} L540 ${960+760*d}`} stroke={GOLD} strokeWidth="6"/>
  <Label x={270} y={560} text="SENİN ELİNDE" fs={64} color={GOLD}/>
  <Label x={810} y={560} text="ELİNDE DEĞİL" fs={64} color={CREAM}/>
  {items&&L1.map((t,i)=>{const a=sp(f,8+i*28);return <g key={t} opacity={a} transform={`translate(${(1-a)*200},0)`}>
   <rect x="610" y={760+i*170} width="400" height="120" rx="22" fill="#2a3350" stroke={CREAM} strokeOpacity=".4" strokeWidth="3"/>
   <Label x={810} y={842+i*170} text={t} fs={60} color={CREAM}/></g>;})}
  {mine&&(()=>{const a=sp(f,items?150:0,9);return <g opacity={a} transform={`translate(270,1010) scale(${0.6+0.4*a}) translate(-270,-1010)`}>
   <ellipse cx="270" cy="1010" rx="230" ry="230" fill="url(#gold)"/>
   <rect x="60" y="930" width="420" height="160" rx="26" fill="#3a2e14" stroke={GOLD} strokeWidth="5"/>
   <Label x={270} y={1000} text="NASIL" fs={62} color={GOLD}/><Label x={270} y={1066} text="KARŞILIK VERDİĞİN" fs={44} color={CREAM}/></g>;})()}
 </Stage>;};
const S3=({n}:any)=><Split n={n} items={false} mine={false}/>;
const S4=({n}:any)=><Split n={n} items mine/>;
const S5=({n}:any)=><AbsoluteFill><Stage n={n} zoom={[1.08,1.15]}><Room/><Person x={540} y={1480} s={2.8} {...EPI} arm="hold"/></Stage>
 <BigQuote n={n} text="Bacağımı zincire vurabilirsin. Ama irademi Zeus bile yenemez." by="EPİKTETOS"/></AbsoluteFill>;
const S6=({n}:any)=>{const f=useCurrentFrame();const a=sp(f,3,9);return <AbsoluteFill><Stage n={n} zoom={[1,1.06]}><Room/>
  <Person x={540} y={1480} s={2.8} {...EPI} arm="point"/></Stage>
 <div style={{position:'absolute',top:330,width:'100%',textAlign:'center',transform:`scale(${a})`}}>
  <div style={{fontFamily:A,fontSize:112,lineHeight:1.05,color:CREAM,textShadow:'0 6px 24px #000'}}>ELİNDE OLMAYAN</div>
  <div style={{fontFamily:A,fontSize:112,lineHeight:1.05,color:GOLD,textShadow:'0 6px 24px #000'}}>NEYE ÖFKELENDİN?</div></div></AbsoluteFill>;};

const CAPS=makeCaps(L,T);
export const EPI_FRAMES=Math.round(END*FPS);
export const Epiktetos=()=>{const {durationInFrames}=useVideoConfig();
 return <AbsoluteFill style={{background:NAVY}}>
  <Scenes list={[[0,S0],[L[4][0],S1],[L[5][0],S2],[L[6][0],S3],[L[7][0],S4],[L[8][0],S5],[L[9][0],S6]]} end={END}/>
  <Sequence from={0} durationInFrames={70}><Hook n={70} lines={[["BACAĞINI KIRDILAR",CREAM,104],["TEK CÜMLE",GOLD,150],["SÖYLEDİ",GOLD,150]]}/></Sequence>
  <Captions caps={CAPS.filter(c=>!(c.t>=L[8][0]&&c.t<L[9][0]))}/>
  <Audio src={staticFile('ep1/voice.mp3')}/>
  <Chrome durationInFrames={durationInFrames}/>
 </AbsoluteFill>;};
