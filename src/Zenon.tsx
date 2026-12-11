// Zenon'un paradoksu — karma Shorts: kamu malı tablolar (public/ze) + kodla çizilen yarış.
// Görseller: Tibaldi/Carducci, "Elealı Zenon" freskosu (El Escorial, kamu malı) · Raffaello, "Atina Okulu" (kamu malı)
// · James Heath, "Kaplumbağa" gravürü (Yale Center for British Art, CC0). Ses: public/ze/voice.mp3 (vidIQ Doga).
import {AbsoluteFill, Audio, Img, interpolate, Sequence, staticFile, useCurrentFrame, useVideoConfig, Easing} from 'remotion';
import {A,C,GOLD,CREAM,NAVY,FPS,cl,Person,Column,Stage,makeCaps,Captions,Hook,Chrome,Scenes,sp} from './kit';

const L=[[0,2.847],[2.847,4.676],[7.523,5.251],[12.774,4.519],[17.293,5.068],[22.361,6.531],[28.891,6.113],[35.004,6.426],[41.430,8.202],[49.633,10.266],[59.899,5.642]];
const T=["En hızlı koşucu kaplumbağaya yetişemez.",
"Milattan önce beşinci yüzyılda Elealı Zenon böyle iddia etti.",
"Aşil kaplumbağadan iki kat hızlıdır. Yine de ona yüz adım avans verir.",
"Aşil o yüz adımı koştuğunda, kaplumbağa elli adım ilerlemiştir.",
"Aşil o elli adımı koşar. Kaplumbağa yirmi beş adım daha gitmiştir.",
"Bu sonsuza kadar sürer. Aşil aradaki farkı hep kapatır, ama hiçbir zaman yakalayamaz.",
"Herkes Aşil'in yetiştiğini bilir. Ama mantıktaki hatayı açıklamak iki bin yıl sürdü.",
"Zenon'un hatası şu: Yolu sonsuz parçaya böldü diye, yarışın da sonsuz süreceğini sandı.",
"Bir pastayı ikiye böl, sonra kalan yarıyı yine ikiye... Sonsuz dilim olur, ama hepsi yine tek bir pasta eder.",
"Aşil'in yolu da öyle: Yüz, artı elli, artı yirmi beş... Hepsi toplam iki yüz adım. Aşil, iki yüzüncü adımda kaplumbağayı yakalar.",
"Peki sence hareket gerçek mi, yoksa Zenon haklı mıydı? Yorumlara yaz."];
const END=66;
const TRACK_Y=1060, AX0=130, TX0=560;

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

const fmt=(v:number)=>{const r=Math.round(v*100)/100; return String(r).replace('.',',');};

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

// Bir "adım": Aşil kaplumbağanın olduğu yere koşar, kaplumbağa yarı yol kadar ilerler.
// steps: [başlangıç karesi, bitiş karesi, önceki fark, sonraki fark, Aşil'in o ana kadarki yolu]
type St=[number,number,number,number,number];
const Odo=({v}:{v:number})=><div style={{position:'absolute',top:1330,width:'100%',textAlign:'center'}}>
 <div style={{fontFamily:A,fontSize:46,letterSpacing:4,color:CREAM,opacity:.85}}>AŞİL'İN KOŞTUĞU YOL</div>
 <div style={{fontFamily:A,fontSize:120,lineHeight:1,color:GOLD,textShadow:'0 6px 24px #000'}}>{fmt(v)}</div></div>;
const Race=({n,steps,zoom=[1,1.04],intro=false,odo=false,hideGap=false}:{n:number;steps:St[];zoom?:number[];intro?:boolean;odo?:boolean;hideGap?:boolean})=>{const f=useCurrentFrame();
 let ax=AX0,tx=TX0,label='',punch=0,run=f/3,dist=0;
 if(intro){ax=interpolate(f,[0,n],[-140,AX0+80],cl);tx=TX0+interpolate(f,[0,n],[0,40],cl);}
 else{
  const cur=steps.find(s=>f<s[1])||steps[steps.length-1];const [s0,s1,g0,g1,base]=cur;
  const p=interpolate(f,[s0,s1],[0,1],{...cl,easing:Easing.inOut(Easing.cubic)});
  ax=AX0+p*(TX0-AX0); tx=TX0+p*(TX0-AX0)/2;
  label=`${fmt(g0>=50?Math.round(g0+(g1-g0)*p):(p<0.6?g0:g1))} ADIM`;
  punch=interpolate(f,[s0-6,s0,s0+8],[0,1,0],cl); run=p*14; dist=(p>0&&p<1)?Math.round(base+p*g0):base+p*g0;
 }
 const tw=(intro?f/4:run);
 return <AbsoluteFill><Stage n={n} zoom={zoom} origin="50% 52%">
  <g transform={`translate(540,${TRACK_Y}) scale(${1+punch*0.08}) translate(-540,-${TRACK_Y})`}>
   <Arena/>
   <Tortoise x={tx} y={TRACK_Y+22} s={1.5} walk={tw}/>
   <Achilles x={ax} run={intro?f/2.5:run*2}/>
   {!intro && !hideGap && <Gap ax={ax} tx={tx} label={label}/>}
  </g>
  {punch>0 && <rect width="1080" height="1920" fill={GOLD} opacity={punch*0.18}/>}
 </Stage>{odo && <Odo v={dist}/>}</AbsoluteFill>;};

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
const S2=({n}:any)=><AbsoluteFill><Race n={n} steps={[[9000,9001,100,100,0]]}/>
 <Title top={1330} at={10} lines={[["AŞİL",CREAM,80],["2 KAT HIZLI",GOLD,120]]}/></AbsoluteFill>;
const S3=({n}:any)=><Race n={n} odo steps={[[12,110,100,50,0]]}/>;
const S4=({n}:any)=><Race n={n} odo steps={[[10,120,50,25,100]]}/>;
const S5=({n}:any)=>{const f=useCurrentFrame();
 const st:St[]=[];let g=25,base=150;for(let k=0;k<6;k++){st.push([4+k*22,22+k*22,g,g/2,base]);base+=g;g/=2;}
 const inf=sp(f,150,9);
 return <AbsoluteFill><Race n={n} odo steps={st} zoom={[1,1.1]} hideGap={f>140}/>
  {f>140 && <div style={{position:'absolute',top:150,width:'100%',textAlign:'center',transform:`scale(${inf})`}}>
   <div style={{fontFamily:C,fontSize:260,lineHeight:.9,color:GOLD,textShadow:'0 6px 30px #000'}}>∞</div>
   <div style={{fontFamily:A,fontSize:90,color:CREAM,textShadow:'0 6px 26px #000'}}>ASLA YETİŞEMEZ?</div></div>}</AbsoluteFill>;};
const S6=({n}:any)=><AbsoluteFill><Paint img="kaplumbaga" n={n} kb={[1.05,0,2,1.2,0,-2]}/><Dim o={.25}/>
 <Title top={230} at={10} lines={[["2.000 YIL",GOLD,170],["TARTIŞILDI",CREAM,90]]}/>
 <Credit text="James Heath, Yale Center for British Art"/></AbsoluteFill>;
const S7=({n}:any)=>{const f=useCurrentFrame();return <AbsoluteFill><Paint img="atina" n={n} kb={[1.15,0,0,1.3,0,2]}/><Dim o={.5}/>
 <Title top={230} at={6} lines={[["ZENON'UN",CREAM,100],["HATASI",GOLD,160]]}/>
 <div style={{position:'absolute',top:1330,width:'100%',textAlign:'center',opacity:Math.min(1,sp(f,70)),fontFamily:A,fontSize:66,lineHeight:1.15,color:CREAM,textShadow:'0 4px 18px #000'}}>
  SONSUZ PARÇA<br/><span style={{color:GOLD}}>≠ SONSUZ YOL</span></div>
 <Credit text="Raffaello, Atina Okulu"/></AbsoluteFill>;};
// pasta: ½, ¼, ⅛ ... dilimleri tek tek ayrılır, sonunda tek pasta
const wedge=(a0:number,a1:number,r:number)=>{const p=(a:number)=>[540+r*Math.sin(a*2*Math.PI),720-r*Math.cos(a*2*Math.PI)];const [x0,y0]=p(a0),[x1,y1]=p(a1);
 return `M540 720 L${x0} ${y0} A${r} ${r} 0 ${a1-a0>0.5?1:0} 1 ${x1} ${y1} Z`;};
const S8=({n}:any)=>{const f=useCurrentFrame();const fr=['½','¼','⅛','1/16','1/32','1/64','1/128'];
 let a=0;const slices=fr.map((t,i)=>{const sz=1/2**(i+1);const r={a0:a,a1:a+sz,t,at:10+i*22};a+=sz;return r;});
 const whole=sp(f,190,10);
 return <AbsoluteFill><Stage n={n} zoom={[1,1.04]}><rect width="1080" height="1920" fill="url(#skyN)"/>
  <ellipse cx="540" cy="720" rx="420" ry="420" fill="url(#gold)" opacity=".5"/>
  <circle cx="540" cy="720" r="330" fill="none" stroke={CREAM} strokeOpacity=".25" strokeWidth="6" strokeDasharray="14 12"/>
  {slices.map((s,i)=>{const k=Math.min(1,sp(f,s.at,12));if(k<=0.01) return null;const mid=(s.a0+s.a1)/2;
   const off=(1-whole)*28;const dx=Math.sin(mid*2*Math.PI)*off,dy=-Math.cos(mid*2*Math.PI)*off;
   const lx=540+Math.sin(mid*2*Math.PI)*(i<3?190:380),ly=720-Math.cos(mid*2*Math.PI)*(i<3?190:380);
   return <g key={i} opacity={k} transform={`translate(${dx*k},${dy*k})`}>
    <path d={wedge(s.a0,s.a1,320)} fill={i%2?'#e9c98a':'#c98a4a'} stroke="#3a2416" strokeWidth="6"/>
    {i<5 && <text x={lx} y={ly+18} textAnchor="middle" fontFamily={A} fontSize={i<3?72:44} fill={i<3?'#2a1a10':CREAM}>{s.t}</text>}</g>;})}
 </Stage>
 <Title top={150} at={4} lines={[["SONSUZ DİLİM",CREAM,100]]}/>
 <div style={{position:'absolute',top:1330,width:'100%',textAlign:'center',transform:`scale(${whole})`,fontFamily:A,fontSize:120,color:GOLD,textShadow:'0 6px 24px #000'}}>= 1 PASTA</div></AbsoluteFill>;};
// toplam 200: Aşil koşar, kaplumbağa yarı hızla; 200. adımda buluşurlar
const S9=({n}:any)=>{const f=useCurrentFrame();const X=(st:number)=>80+st*3.7;
 const t=interpolate(f,[20,n-50],[0,1],cl);const aS=t*250, tS=100+aS/2;
 const caught=aS>=200;const flash=interpolate(aS,[198,202,214],[0,1,0],cl);
 const parts=['100','+ 50','+ 25','+ 12,5','+ …'];
 return <AbsoluteFill><Stage n={n} zoom={[1,1.03]} origin="50% 52%"><Arena/>
  <line x1={X(200)} x2={X(200)} y1={TRACK_Y-420} y2={TRACK_Y+60} stroke={GOLD} strokeWidth="8" strokeDasharray="22 14"/>
  <text x={X(200)} y={TRACK_Y-440} textAnchor="middle" fontFamily={A} fontSize="70" fill={GOLD} style={{paintOrder:'stroke',stroke:'#0a0d18',strokeWidth:10}}>200</text>
  <Tortoise x={X(tS)} y={TRACK_Y+22} s={1.5} walk={f/4}/>
  <Achilles x={X(aS)} run={f/2.5}/>
  {flash>0 && <rect width="1080" height="1920" fill={GOLD} opacity={flash*0.3}/>}
 </Stage>
 <div style={{position:'absolute',top:150,width:'100%',textAlign:'center',fontFamily:A,fontSize:76,color:CREAM,textShadow:'0 4px 18px #000'}}>
  {parts.map((p,i)=><span key={i} style={{opacity:Math.min(1,sp(f,8+i*14)),marginRight:14}}>{p}</span>)}
  <div style={{fontFamily:A,fontSize:130,color:GOLD,transform:`scale(${Math.min(1,sp(f,85))})`}}>= 200</div></div>
 <div style={{position:'absolute',top:1330,width:'100%',textAlign:'center',transform:`scale(${caught?sp(f,Math.round(20+(200/250)*(n-70))):0})`,fontFamily:A,fontSize:120,color:GOLD,textShadow:'0 6px 24px #000'}}>YAKALADI!</div></AbsoluteFill>;};
const S10=({n}:any)=><AbsoluteFill><Paint img="zenon" n={n} kb={[1.12,0,0,1.0,0,0]} pos="74% 50%"/><Dim o={.35}/>
 <Title top={1320} at={4} lines={[["HAREKET",CREAM,130],["GERÇEK Mİ?",GOLD,150]]}/></AbsoluteFill>;

const CAPS=makeCaps(L,T);
export const ZENON_FRAMES=Math.round(END*FPS);
export const Zenon=()=>{const {durationInFrames}=useVideoConfig();
 return <AbsoluteFill style={{background:NAVY}}>
  <Scenes list={[[0,S0],[L[1][0],S1],[L[2][0],S2],[L[3][0],S3],[L[4][0],S4],[L[5][0],S5],[L[6][0],S6],[L[7][0],S7],[L[8][0],S8],[L[9][0],S9],[L[10][0],S10]]} end={END}/>
  <Sequence from={0} durationInFrames={88}><Hook n={88} lines={[["EN HIZLI KOŞUCU",CREAM,110],["KAPLUMBAĞAYA",GOLD,120],["YETİŞEMEZ",CREAM,150]]}/></Sequence>
  <Captions caps={CAPS}/>
  <Audio src={staticFile('ze/voice.mp3')}/>
  <Chrome durationInFrames={durationInFrames}/>
 </AbsoluteFill>;};
