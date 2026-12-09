// Zenon'un paradoksu — karma Shorts: kamu malı tablolar (public/ze) + kodla çizilen yarış.
// Görseller: Tibaldi/Carducci, "Elealı Zenon" freskosu (El Escorial, kamu malı) · Raffaello, "Atina Okulu" (kamu malı)
// · James Heath, "Kaplumbağa" gravürü (Yale Center for British Art, CC0). Ses: public/ze/voice.mp3 (vidIQ Doga).
import {AbsoluteFill, Audio, Img, interpolate, Sequence, staticFile, useCurrentFrame, useVideoConfig, Easing} from 'remotion';
import {A,C,GOLD,CREAM,NAVY,FPS,cl,Person,Column,Stage,makeCaps,Captions,Hook,Chrome,Scenes,sp} from './kit';

const L=[[0,2.926],[2.926,4.598],[7.523,3.239],[10.762,4.206],[14.968,4.676],[19.644,6.844],[26.488,6.034],[32.522,7.471],[39.993,5.564]];
const T=["En hızlı koşucu kaplumbağaya yetişemez.",
"Milattan önce beşinci yüzyılda Elealı Zenon böyle iddia etti.",
"Aşil, kaplumbağaya yüz adım avans verir.",
"Aşil o yüz adımı koştuğunda, kaplumbağa biraz ilerlemiştir.",
"Aşil o mesafeyi de koşar. Kaplumbağa yine biraz ilerlemiştir.",
"Bu sonsuza kadar sürer. Aşil aradaki farkı hep kapatır, ama hiçbir zaman yakalayamaz.",
"Herkes Aşil'in yetiştiğini bilir. Ama mantıktaki hatayı açıklamak iki bin yıl sürdü.",
"Birçok yoruma göre cevabı matematik verdi: Sonsuz sayıda küçük parçanın toplamı, sonlu bir mesafe olabilir.",
"Peki sence hareket gerçek mi, yoksa Zenon haklı mıydı? Yorumlara yaz."];
const END=46.2;
const TRACK_Y=1060, AX0=200, TX0=790, TSTEP=120;

// --- kaplumbağa (kod) ---
const Tortoise=({x,y,s=1,walk=0}:{x:number;y:number;s?:number;walk?:number})=>{const l=Math.sin(walk)*8;
 return <g transform={`translate(${x},${y}) scale(${s})`}>
  <ellipse cx="0" cy="8" rx="78" ry="10" fill="rgba(0,0,0,.35)"/>
  {[-46,-16,18,46].map((lx,i)=><rect key={i} x={lx-9+(i%2?l:-l)} y={-14} width="18" height="24" rx="8" fill="#6f7a4a"/>)}
  <path d="M60 -26 q34 -6 40 12 q-4 12 -26 10 z" fill="#7d8a52"/>
  <circle cx="88" cy="-16" r="3.5" fill="#161616"/>
  <path d="M-70 -10 Q-66 -84 0 -88 Q66 -84 70 -10 Z" fill="#8a6a3a" stroke="#4a3520" strokeWidth="5"/>
  {[[-34,-40],[0,-58],[34,-40],[-18,-22],[18,-22]].map(([hx,hy],i)=><path key={i} d={`M${hx-16} ${hy} l8 -13 h16 l8 13 l-8 13 h-16 z`} fill="#a8844a" stroke="#4a3520" strokeWidth="3"/>)}
  <path d="M-74 -10 H74" stroke="#4a3520" strokeWidth="6" strokeLinecap="round"/>
 </g>;};

// --- Aşil (kod, koşarken öne eğik ve zıplayarak) ---
const Achilles=({x,run=0}:{x:number;run?:number})=>{const b=Math.abs(Math.sin(run))*-16;
 return <g transform={`translate(0,${b})`}><Person x={x} y={TRACK_Y} s={1.9} helmet cape="#8a2a22" robe="#c9b48a" arm="point" rot={10}/></g>;};

const fmt=(v:number)=>{if(v>=1) return String(Math.round(v)); const d=Math.round(-Math.log10(v)); return v.toFixed(d).replace('.',',');};

// Mesafe şeridi: iki figür arasında altın köprü + sayı
const Gap=({ax,tx,label,op=1}:{ax:number;tx:number;label:string;op?:number})=>{const x1=ax+80,x2=Math.max(x1+4,tx-100),y=TRACK_Y-520;
 const lx=Math.min(820,Math.max(260,(x1+x2)/2)), fs=label.length>9?64:84;
 return <g opacity={op}>
  <path d={`M${x1} ${y+30} V${y} H${x2} V${y+30}`} stroke={GOLD} strokeWidth="8" fill="none" strokeLinejoin="round"/>
  <text x={lx} y={y-28} textAnchor="middle" fontFamily={A} fontSize={fs} fill={CREAM} style={{paintOrder:'stroke',stroke:'#0a0d18',strokeWidth:10}}>{label}</text>
 </g>;};

const Arena=()=> <>
 <rect width="1080" height="1920" fill="url(#skyD)"/>
 <ellipse cx="540" cy="950" rx="620" ry="200" fill="url(#gold)" opacity=".6"/>
 {[60,250,770,960].map((x,i)=><Column key={i} x={x} y={380} h={680} w={70}/>)}
 <rect x="0" y={TRACK_Y+30} width="1080" height="900" fill="#2a2030"/>
 <rect x="0" y={TRACK_Y-4} width="1080" height="70" fill="#a8743e"/>
 {[0,1].map(k=><line key={k} x1="0" x2="1080" y1={TRACK_Y+8+k*44} y2={TRACK_Y+8+k*44} stroke="#efe6d4" strokeOpacity=".45" strokeWidth="4" strokeDasharray="30 22"/>)}
</>;

// Bir "adım": Aşil kaplumbağanın olduğu yere koşar, kaplumbağa biraz ilerler.
// steps: [başlangıç karesi, bitiş karesi, önceki fark, sonraki fark]
const Race=({n,steps,zoom=[1,1.04],intro=false}:{n:number;steps:[number,number,number,number][];zoom?:number[];intro?:boolean})=>{const f=useCurrentFrame();
 let ax=AX0,tx=TX0,label='',punch=0,run=f/3;
 if(intro){ax=interpolate(f,[0,n],[-140,AX0+60],cl);tx=TX0+interpolate(f,[0,n],[0,30],cl);}
 else{
  const cur=steps.find(s=>f<s[1])||steps[steps.length-1];const [s0,s1,g0,g1]=cur;
  const p=interpolate(f,[s0,s1],[0,1],{...cl,easing:Easing.inOut(Easing.cubic)});
  ax=AX0+p*(TX0-AX0); tx=TX0+p*TSTEP; label=`${fmt(g0>=10?g0+(g1-g0)*p:(p<0.6?g0:g1))} ADIM`;
  punch=interpolate(f,[s0-6,s0,s0+8],[0,1,0],cl); run=p*14;
 }
 const tw=(intro?f/4:run);
 return <Stage n={n} zoom={zoom} origin="50% 52%">
  <g transform={`translate(540,${TRACK_Y}) scale(${1+punch*0.08}) translate(-540,-${TRACK_Y})`}>
   <Arena/>
   <Tortoise x={tx} y={TRACK_Y+22} s={1.5} walk={tw}/>
   <Achilles x={ax} run={intro?f/2.5:run*2}/>
   {!intro && <Gap ax={ax} tx={tx} label={label}/>}
  </g>
  {punch>0 && <rect width="1080" height="1920" fill={GOLD} opacity={punch*0.18}/>}
 </Stage>;};

// tablo sahnesi (Ken Burns)
const lim=(s:number,v:number)=>{const m=(s-1)/(2*s)*100-0.3;return Math.max(-m,Math.min(m,v));};
const Paint=({img,n,kb,pos='50% 50%'}:{img:string;n:number;kb:number[];pos?:string})=>{const f=useCurrentFrame();
 const p=interpolate(f,[0,n],[0,1],{...cl,easing:Easing.inOut(Easing.quad)});const s=kb[0]+(kb[3]-kb[0])*p;
 const x=lim(s,kb[1]+(kb[4]-kb[1])*p),y=lim(s,kb[2]+(kb[5]-kb[2])*p);
 return <AbsoluteFill><Img src={staticFile(`ze/${img}.jpg`)} style={{width:'100%',height:'100%',objectFit:'cover',objectPosition:pos,transform:`scale(${s}) translate(${x}%,${y}%)`}}/></AbsoluteFill>;};
const Title=({lines,at=8,top=260}:{lines:[string,string,number][];at?:number;top?:number})=>{const f=useCurrentFrame();const a=sp(f,at);
 return <div style={{position:'absolute',top,width:'100%',textAlign:'center',opacity:Math.min(1,a),transform:`scale(${0.85+0.15*a})`}}>
  {lines.map(([t,c,fs],i)=><div key={i} style={{fontFamily:A,fontSize:fs,lineHeight:1.05,color:c,textShadow:'0 6px 26px #000'}}>{t}</div>)}</div>;};
const Dim=({o=.3}:{o?:number})=><AbsoluteFill style={{background:`rgba(10,13,24,${o})`}}/>;
const Credit=({text}:{text:string})=><div style={{position:'absolute',bottom:150,right:40,fontFamily:C,fontStyle:'italic',fontSize:28,color:CREAM,opacity:.7,textShadow:'0 2px 8px #000'}}>{text}</div>;

const S0=({n}:any)=><Race n={n} steps={[]} intro zoom={[1.1,1.02]}/>;
const S1=({n}:any)=>{const f=useCurrentFrame();const z=interpolate(f,[0,n],[1.0,1.18],cl);
 return <AbsoluteFill><AbsoluteFill style={{filter:'blur(28px) brightness(.45)'}}><Paint img="zenon" n={n} kb={[1.1,0,0,1.1,0,0]}/></AbsoluteFill>
 <div style={{position:'absolute',top:620,left:0,width:1080,height:470,overflow:'hidden',boxShadow:'0 20px 60px #000'}}>
  <Img src={staticFile('ze/zenon.jpg')} style={{height:470,position:'absolute',left:interpolate(f,[0,n],[-120,-760],cl),transform:`scale(${z})`,transformOrigin:'70% 40%'}}/></div>
 <Title top={230} lines={[["ELEALI",CREAM,90],["ZENON",GOLD,170]]}/>
 <Title top={1330} at={22} lines={[["MÖ 5. YÜZYIL",CREAM,64]]}/>
 <Credit text="Tibaldi / Carducci, El Escorial"/></AbsoluteFill>;};
const S2=({n}:any)=>{const f=useCurrentFrame();return <AbsoluteFill><Race n={n} steps={[[9000,9001,100,100]]}/>
 {void f}</AbsoluteFill>;};
const S3=({n}:any)=><Race n={n} steps={[[14,100,100,10]]}/>;
const S4=({n}:any)=><Race n={n} steps={[[8,62,10,1],[76,128,1,0.1]]}/>;
const S5=({n}:any)=>{const f=useCurrentFrame();
 const st:[number,number,number,number][]=[];let g=0.1;for(let k=0;k<7;k++){st.push([4+k*20,20+k*20,g,g/10]);g/=10;}
 const inf=sp(f,150,9);
 return <AbsoluteFill><Race n={n} steps={st} zoom={[1,1.12]}/>
  {f>140 && <div style={{position:'absolute',top:200,width:'100%',textAlign:'center',transform:`scale(${inf})`}}>
   <div style={{fontFamily:C,fontSize:300,lineHeight:.9,color:GOLD,textShadow:'0 6px 30px #000'}}>∞</div>
   <div style={{fontFamily:A,fontSize:96,color:CREAM,textShadow:'0 6px 26px #000'}}>ASLA YETİŞEMEZ?</div></div>}</AbsoluteFill>;};
const S6=({n}:any)=><AbsoluteFill><Paint img="kaplumbaga" n={n} kb={[1.05,0,2,1.2,0,-2]}/><Dim o={.25}/>
 <Title top={230} at={10} lines={[["2.000 YIL",GOLD,170],["KİMSE ÇÖZEMEDİ",CREAM,80]]}/>
 <Credit text="James Heath, Yale Center for British Art"/></AbsoluteFill>;
// toplam: 100 + 10 + 1 + 0,1 + ... = 111,1...
const S7=({n}:any)=>{const f=useCurrentFrame();const parts=['100','+ 10','+ 1','+ 0,1','+ 0,01','+ …'];
 const tot=sp(f,150,10);
 return <AbsoluteFill><Paint img="atina" n={n} kb={[1.15,0,0,1.3,0,2]}/><Dim o={.55}/>
  <div style={{position:'absolute',top:210,width:'100%',textAlign:'center'}}>
   {parts.map((t,i)=>{const a=sp(f,14+i*18,14);return <div key={i} style={{fontFamily:A,fontSize:88,lineHeight:1.02,color:CREAM,opacity:Math.min(1,a),transform:`translateX(${(1-Math.min(1,a))*60}px)`,textShadow:'0 4px 18px #000'}}>{t}</div>;})}
   <div style={{height:6,width:520*Math.min(1,tot),background:GOLD,margin:'16px auto'}}/>
   <div style={{fontFamily:A,fontSize:150,lineHeight:1,color:GOLD,transform:`scale(${tot})`,textShadow:'0 6px 26px #000'}}>= 111,1…</div>
   <div style={{fontFamily:C,fontStyle:'italic',fontSize:52,color:CREAM,opacity:Math.min(1,sp(f,175)),marginTop:10,textShadow:'0 4px 18px #000'}}>sonsuz parça, sonlu mesafe</div></div>
  <Credit text="Raffaello, Atina Okulu"/></AbsoluteFill>;};
const S8=({n}:any)=><AbsoluteFill><Paint img="zenon" n={n} kb={[1.12,0,0,1.0,0,0]} pos="74% 50%"/><Dim o={.35}/>
 <Title top={1320} at={4} lines={[["HAREKET",CREAM,130],["GERÇEK Mİ?",GOLD,150]]}/></AbsoluteFill>;

const CAPS=makeCaps(L,T);
export const ZENON_FRAMES=Math.round(END*FPS);
export const Zenon=()=>{const {durationInFrames}=useVideoConfig();
 return <AbsoluteFill style={{background:NAVY}}>
  <Scenes list={[[0,S0],[L[1][0],S1],[L[2][0],S2],[L[3][0],S3],[L[4][0],S4],[L[5][0],S5],[L[6][0],S6],[L[7][0],S7],[L[8][0],S8]]} end={END}/>
  <Sequence from={0} durationInFrames={88}><Hook n={88} lines={[["EN HIZLI KOŞUCU",CREAM,110],["KAPLUMBAĞAYA",GOLD,120],["YETİŞEMEZ",CREAM,150]]}/></Sequence>
  <Captions caps={CAPS}/>
  <Audio src={staticFile('ze/voice.mp3')}/>
  <Chrome durationInFrames={durationInFrames}/>
 </AbsoluteFill>;};
