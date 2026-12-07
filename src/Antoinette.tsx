// "Bu Sözü Kraliçe Hiç Söylemedi" — Marie Antoinette Shorts (7 Ara 2026).
// Eski kod çizimi tarzı (kit.tsx, iki gözlü karakterler), yapay zekâ görseli yok. Ses: Doga (public/ma1/voice.mp3).
// Efektler public/ma1/: kalabalık sesleri vidIQ ile üretildi, diğerleri vidIQ ücretsiz kütüphane.
import {AbsoluteFill, Audio, interpolate, Sequence, staticFile, useCurrentFrame, useVideoConfig, Easing} from 'remotion';
import {A,F,GOLD,CREAM,NAVY,FPS,cl,GROUND,Person,Column,Bubble,Label,Stage,makeCaps,Captions,Chrome,Fade,Fire,Letter,sp} from './kit';

// [başlangıç, süre] — vidIQ scriptLines
const L=[[0,2.691],[2.691,4.206],[6.896,3.866],[10.762,5.068],[15.830,4.127],[19.958,6.609],[26.567,6.191],[32.758,5.251],[38.008,3.318],[41.326,4.754]];
const T=["Bu sözü kraliçe hiç söylemedi.",
"Fransa'da halk açtı. Fırınlarda ekmek kalmamıştı.",
"Kraliçeye haber verdiler: Halkın yiyecek ekmeği yok.",
"O da gülerek cevap verdi: Ekmek yoksa, pasta yesinler.",
"Herkes bu hikâyeyi böyle biliyor. Ama bir sorun var.",
"Bu söz ilk kez Rousseau'nun bir kitabında geçiyor. Söyleyen kişi, adı verilmeyen büyük bir prenses.",
"Rousseau bunu yazdığında Marie Antoinette on yaşında bir çocuktu. Fransa'yı daha görmemişti bile.",
"Ama halk kraliçeden nefret ediyordu. Bu cümle de ona çok yakışıyordu.",
"Ve yalan, gerçeğinden daha çok yayıldı.",
"Sence aslında hiç söylenmemiş başka bir ünlü söz var mı? Yorumlara yaz."];
const END=47.2;
const fr=(s:number)=>Math.round(s*FPS);
const RED='#c0392b';
const QUEEN={robe:'#8a5a9e',hair:'#e2c27a',crown:true,skin:'#e6b892'};
const GIRL={robe:'#d98fa6',hair:'#e2c27a',skin:'#e6b892'};
const ROUS={robe:'#5a4632',hair:'#7a7a7a',skin:'#d9a77c'};
const SERV={robe:'#2f4a6a',hair:'#3b2a1e'};
const POOR=[{robe:'#5b5a48',hair:'#3b2a1e'},{robe:'#6a4a3a',hair:'#1e1510',beard:'short'},{robe:'#4a5a6a',hair:'#6b5a48'},{robe:'#6e5a4a',hair:'#2a1e16',beard:'dark'},{robe:'#4f4f5f',hair:'#5a4030'},{robe:'#5f4a5a',hair:'#3b2a1e'}];

// ---------- dekorlar ----------
const Palace=()=> <><rect width="1080" height="1920" fill="#2a1420"/>
 {[0,1,2,3,4,5].map(i=><rect key={i} x={i*190-20} y={0} width={120} height={1500} fill="#6e1f2a" opacity=".55"/>)}
 <path d="M0 0 H1080 V180 Q540 300 0 180Z" fill="#8a2432"/>
 <Column x={60} y={420} h={1080} w={80}/><Column x={940} y={420} h={1080} w={80}/>
 <rect y={GROUND} width="1080" height="420" fill="#3a2418"/>
 {Array.from({length:9}).map((_,i)=><rect key={i} x={i*130} y={GROUND} width={65} height={420} fill="#4a2e1e"/>)}
 <rect y={GROUND} width="1080" height="10" fill={GOLD} opacity=".6"/></>;
const Street=()=> <><rect width="1080" height="1920" fill="url(#skyN)"/>
 <path d="M0 980 L160 980 L160 880 L300 880 L300 1000 L420 1000 L420 860 L560 860 L560 960 L1080 960 V1500 H0Z" fill="#1a2034"/>
 {[[210,920],[480,900],[650,1010]].map(([x,y],i)=><rect key={i} x={x} y={y} width={30} height={40} fill={GOLD} opacity=".35"/>)}
 <rect y={GROUND} width="1080" height="420" fill="#141a2c"/><rect y={GROUND} width="1080" height="8" fill="#26304c"/></>;
const Throne=({x,y}:any)=> <g><rect x={x-110} y={y-420} width="220" height="420" rx="30" fill="#7a1f2a"/><rect x={x-110} y={y-420} width="220" height="420" rx="30" fill="none" stroke={GOLD} strokeWidth="10"/>
 <circle cx={x} cy={y-430} r="30" fill={GOLD}/></g>;
const Cake=({x,y,s=1}:any)=> <g transform={`translate(${x},${y}) scale(${s})`}>
 <ellipse cx="0" cy="8" rx="150" ry="22" fill="rgba(0,0,0,.35)"/>
 <rect x="-130" y="-90" width="260" height="90" rx="14" fill="#f0c9d4"/><rect x="-130" y="-90" width="260" height="22" rx="10" fill="#fff4f0"/>
 <rect x="-90" y="-170" width="180" height="80" rx="14" fill="#e8a9bc"/><rect x="-90" y="-170" width="180" height="20" rx="10" fill="#fff4f0"/>
 {[-60,-20,20,60].map(k=><path key={k} d={`M${k*2} -68 q10 18 20 0`} stroke="#fff4f0" strokeWidth="8" fill="none"/>)}
 <circle cx="0" cy="-184" r="18" fill={RED}/><path d="M0 -200 q8 -20 20 -24" stroke="#3a6a2a" strokeWidth="5" fill="none"/></g>;
const Bakery=({op=1}:any)=> <g opacity={op}><rect x="120" y="640" width="840" height="560" fill="#3a2a22"/><rect x="120" y="640" width="840" height="560" fill="none" stroke="#5a4232" strokeWidth="14"/>
 <rect x="320" y="560" width="440" height="110" rx="14" fill="#5a3a22" stroke={GOLD} strokeWidth="6"/><text x="540" y="638" textAnchor="middle" fontFamily={A} fontSize="72" letterSpacing="8" fill={GOLD}>FIRIN</text>
 {[760,900,1040].map(y=><rect key={y} x="180" y={y} width="720" height="14" fill="#7a5a3a"/>)}</g>;
const Fist=({x,y,s=1,ph=0}:any)=>{const f=useCurrentFrame();const u=Math.sin(f/4+ph)*14;return <g transform={`translate(${x},${y+u}) scale(${s})`}><rect x="-14" y="0" width="28" height="70" rx="12" fill="#d9a77c"/><rect x="-22" y="-22" width="44" height="34" rx="12" fill="#d9a77c"/></g>;};
const Crowd=({angry=false,up=false,y=1560,s=1.7,dim=1,still=-1}:any)=>{const f0=useCurrentFrame();const f=still>=0?Math.min(f0,still):f0;return <g opacity={dim}>{POOR.map((p,i)=>{const x=[90,260,430,650,820,990][i];
 const bob=angry?-Math.abs(Math.sin(f/5+i*1.3))*22:0;
 return <g key={i} transform={`translate(0,${bob})`}><Person x={x} y={y+(i%2)*30} s={s} {...p} flip={i>2} arm={up?'up':'down'} face={angry?'angry':'sad'}/></g>;})}</g>;};

// ---------- sahneler ----------
// 0 · kanca: ilk karede taçlı kraliçe + söz (ilk kare dolu, kararmadan başlar)
const S0=({n}:any)=>{const f=useCurrentFrame();const stamp=interpolate(f,[30,36],[2.4,1],{...cl,easing:Easing.out(Easing.back(2))});const so=interpolate(f,[30,33],[0,1],cl);
 const shake=f>=36&&f<46?Math.sin(f*3)*10*(1-(f-36)/10):0;
 return <AbsoluteFill style={{transform:`translate(${shake}px,0)`}}><Stage n={n} zoom={[1.0,1.08]} origin="50% 60%"><Palace/>
  <Throne x={540} y={1490}/><Person x={540} y={1490} s={2.9} {...QUEEN} face="laugh" arm="hold"/>
  <g transform="translate(540,430) rotate(-3)"><rect x="-430" y="-150" width="860" height="290" rx="26" fill="rgba(14,18,32,.88)" stroke={GOLD} strokeWidth="6"/>
   <text x="0" y="-40" textAnchor="middle" fontFamily={A} fontSize="108" fill={CREAM}>"EKMEK YOKSA</text>
   <text x="0" y="90" textAnchor="middle" fontFamily={A} fontSize="108" fill={GOLD}>PASTA YESİNLER"</text></g>
  <g opacity={so} transform={`translate(560,720) scale(${stamp}) rotate(-8)`}><rect x="-330" y="-100" width="660" height="200" rx="18" fill="rgba(14,18,32,.75)"/>
   <rect x="-330" y="-100" width="660" height="200" rx="18" fill="none" stroke={RED} strokeWidth="16"/>
   <text x="0" y="44" textAnchor="middle" fontFamily={A} fontSize="112" letterSpacing="6" fill={RED}>SÖYLEMEDİ</text></g>
 </Stage></AbsoluteFill>;};
// 1 · aç halk, boş fırın
const S1=({n}:any)=>{const f=useCurrentFrame();const sign=sp(f,fr(L[1][0]-2.69+2.1)+0,10);
 return <Stage n={n} zoom={[1,1.07]}><Street/><Bakery/>
  <Label x={540} y={950} text="EKMEK YOK" fs={96} color={RED} op={sign}/>
  <Crowd/>
 </Stage>;};
// 2 · hizmetkâr koşarak gelir
const S2=({n}:any)=>{const f=useCurrentFrame();const x=interpolate(f,[0,18],[-120,330],{...cl,easing:Easing.out(Easing.quad)});const hop=f<18?Math.abs(Math.sin(f/2.2))*-22:0;const b=sp(f,fr(2.0),11);
 return <Stage n={n} zoom={[1,1.05]}><Palace/><Throne x={760} y={1490}/>
  <Person x={760} y={1490} s={2.6} {...QUEEN} face="neutral"/>
  <g transform={`translate(0,${hop})`}><Person x={x} y={1500} s={2.4} {...SERV} arm="point" face="sad" talk={f>fr(2.0)}/></g>
  <Bubble x={360} y={820} text="HALKIN EKMEĞİ YOK!" s={b} fs={54}/>
 </Stage>;};
// 3 · kraliçe güler, pasta belirir
const S3=({n}:any)=>{const f=useCurrentFrame();const t0=fr(13.4-L[3][0]);const b=sp(f,t0,10);const cake=sp(f,fr(14.4-L[3][0]),9);
 return <Stage n={n} zoom={[1.04,1.16]} origin="50% 62%"><Palace/><Throne x={540} y={1490}/>
  <Person x={540} y={1490} s={2.9} {...QUEEN} face="laugh" arm="up" talk={f>=t0&&f<t0+50}/>
  <Bubble x={560} y={700} text="PASTA YESİNLER!" s={b} fs={64}/>
  <g opacity={cake} transform={`translate(0,${(1-cake)*120})`}><Cake x={820} y={1560} s={1.1}/></g>
 </Stage>;};
// 4 · halk öfkelenir → plak cızırtısı, her şey donar
const FREEZE=fr(18.3-L[4][0]);
const S4=({n}:any)=>{const f0=useCurrentFrame();const f=Math.min(f0,FREEZE);const fz=f0>=FREEZE;
 const z=interpolate(f,[0,FREEZE],[1,1.12],cl);
 return <AbsoluteFill><AbsoluteFill style={{transform:`scale(${z})`,transformOrigin:'50% 70%'}}><svg viewBox="0 0 1080 1920" width={1080} height={1920}>
   <defs><linearGradient id="skyR2" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#1a0e14"/><stop offset="1" stopColor="#6e2a22"/></linearGradient></defs>
   <rect width="1080" height="1920" fill="url(#skyR2)"/>
   <rect x="300" y="520" width="480" height="330" fill="#3a2418"/><rect x="270" y="840" width="540" height="30" fill={GOLD}/>
   <g transform={`translate(${fz?0:Math.sin(f/3)*3},0)`}><Person x={540} y={840} s={1.6} {...QUEEN} face="laugh"/></g>
   <Crowd angry up y={1600} s={1.9} still={FREEZE}/>
  </svg></AbsoluteFill>
  {fz && <AbsoluteFill style={{background:'rgba(8,10,20,.62)'}}/>}
  {fz && <div style={{position:'absolute',top:300,width:'100%',textAlign:'center',fontFamily:A,fontSize:130,color:RED,transform:`scale(${interpolate(f0-FREEZE,[0,6],[1.6,1],cl)})`,textShadow:'0 6px 24px #000'}}>AMA BİR SORUN VAR</div>}
 </AbsoluteFill>;};
// 5 · Rousseau mum ışığında yazar
const S5=({n}:any)=>{const f=useCurrentFrame();const lines=Math.min(6,Math.floor(f/12));const q=sp(f,fr(23.3-L[5][0]),11);const lab=sp(f,6,12);
 return <Stage n={n} zoom={[1.02,1.12]} origin="50% 55%"><rect width="1080" height="1920" fill="#1a1410"/>
  <ellipse cx="760" cy="1120" rx="420" ry="420" fill="url(#gold)" opacity=".55"/>
  <Person x={380} y={1480} s={2.7} {...ROUS} arm="hold" face="neutral"/>
  <rect x="300" y="1240" width="620" height="40" fill="#5a3a22"/><rect x="330" y="1280" width="24" height="220" fill="#5a3a22"/><rect x="866" y="1280" width="24" height="220" fill="#5a3a22"/>
  <rect x="520" y="1130" width="240" height="112" fill="#efe2c4" transform="rotate(-6 640 1186)"/>
  {Array.from({length:lines}).map((_,i)=><rect key={i} x={540} y={1148+i*15} width={150+((i*37)%50)} height="5" fill="#6a5a44" transform="rotate(-6 640 1186)"/>)}
  <path d={`M${548+((f*7)%160)} 1135 l40 -110`} stroke="#efe6d4" strokeWidth="6"/>
  <Fire x={850} y={1235} s={0.35}/><rect x="838" y="1235" width="24" height="10" fill="#efe6d4"/>
  <g opacity={lab}><Label x={540} y={420} text="ROUSSEAU" fs={140} color={CREAM}/><Label x={540} y={500} text="FİLOZOF · İTİRAFLAR" fs={50}/></g>
  <g opacity={q} transform={`translate(540,700) scale(${0.7+0.3*q}) translate(-540,-700)`}><rect x="150" y="610" width="780" height="170" rx="24" fill="rgba(14,18,32,.9)" stroke={GOLD} strokeWidth="5"/>
   <Label x={540} y={685} text="SÖYLEYEN:" fs={52} color={GOLD}/><Label x={540} y={755} text={'"BÜYÜK BİR PRENSES"'} fs={66} color={CREAM}/></g>
 </Stage>;};
// 6 · o sırada Marie Antoinette 10 yaşında, Avusturya'da
const S6=({n}:any)=>{const f=useCurrentFrame();const a=sp(f,6,11);const age=sp(f,fr(29.0-L[6][0]),9);const map=sp(f,fr(30.9-L[6][0]),11);
 const swing=Math.sin(f/9)*6;
 return <Stage n={n} zoom={[1,1.06]}><rect width="1080" height="1920" fill="url(#skyDay)"/>
  <path d="M0 1200 Q270 1120 540 1180 Q810 1240 1080 1160 V1500 H0Z" fill="#6f8a4a"/><rect y={GROUND} width="1080" height="420" fill="#4f6a34"/>
  <g transform={`rotate(${swing} 540 1500)`}><Person x={540} y={1500} s={2.2} {...GIRL} face="neutral" arm="hold"/></g>
  <g transform={`translate(${540+64*2.2},${1500-70*2.2}) rotate(${swing*2})`}><circle cx="0" cy="-34" r="16" fill="#e6b892"/><rect x="-14" y="-20" width="28" height="44" rx="8" fill="#7ab0d9"/></g>
  <g opacity={a}><Label x={540} y={400} text="MARIE ANTOINETTE" fs={104} color={CREAM}/></g>
  <g opacity={age} transform={`translate(540,560) scale(${0.6+0.4*age}) translate(-540,-560)`}><circle cx="540" cy="560" r="110" fill={RED}/><Label x={540} y={590} text="10" fs={110} color={CREAM}/><Label x={540} y={720} text="YAŞINDA" fs={60} color={CREAM}/></g>
  <g opacity={map}><rect x="90" y="790" width="380" height="120" rx="20" fill="#2f4a6a" stroke={CREAM} strokeWidth="4"/><Label x={280} y={872} text="AVUSTURYA" fs={58} color={CREAM}/>
   <rect x="610" y="790" width="380" height="120" rx="20" fill="#3a2a2a" stroke={CREAM} strokeWidth="4" strokeDasharray="14 10"/><Label x={800} y={872} text="FRANSA" fs={58} color={CREAM} op={0.6}/>
   <path d="M480 850 L600 850" stroke={CREAM} strokeWidth="8" strokeDasharray="14 10"/><path d="M655 800 L945 900 M945 800 L655 900" stroke={RED} strokeWidth="12" strokeLinecap="round" opacity={sp(f,fr(31.6-L[6][0]),10)}/></g>
 </Stage>;};
// 7 · halk kraliçeden nefret ediyordu, söz ona yapışır
const S7=({n}:any)=>{const f=useCurrentFrame();const t=fr(35.8-L[7][0]);const fly=interpolate(f,[t-14,t],[0,1],{...cl,easing:Easing.in(Easing.quad)});const stuck=f>=t;
 const sx=interpolate(fly,[0,1],[540,540]),sy=interpolate(fly,[0,1],[260,760]),ss=interpolate(fly,[0,1],[1.25,0.8]);
 const shake=stuck&&f<t+10?Math.sin(f*3)*9*(1-(f-t)/10):0;
 return <AbsoluteFill style={{transform:`translate(${shake}px,0)`}}><Stage n={n} zoom={[1,1.08]}><Palace/>
  <rect x="300" y="650" width="480" height="40" fill={GOLD}/>
  <Person x={540} y={650} s={1.7} {...QUEEN} face={stuck?'sad':'neutral'}/>
  <Crowd angry up y={1620} s={2.0}/>
  {(f>=t-14) && <g transform={`translate(${sx},${sy}) scale(${ss}) rotate(${stuck?-6:0})`}><rect x="-420" y="-90" width="840" height="170" rx="20" fill={CREAM} stroke={RED} strokeWidth="8"/>
   <text x="0" y="22" textAnchor="middle" fontFamily={A} fontSize="84" fill={NAVY}>"PASTA YESİNLER"</text></g>}
 </Stage></AbsoluteFill>;};
// 8 · yalan yayılır: söz ekranı kaplar
const S8=({n}:any)=>{const f=useCurrentFrame();
 const spots=[[540,520,0,1.0],[260,760,8,.7],[820,820,13,.75],[400,1040,18,.65],[760,1110,22,.7],[220,1330,26,.6],[860,1380,30,.65],[540,1600,34,.7],[300,560,38,.55],[820,600,41,.55],[560,880,44,.6],[180,1060,47,.5],[940,1000,50,.5],[560,1340,53,.6]];
 return <Stage n={n} zoom={[1,1.1]}><rect width="1080" height="1920" fill="#120c12"/>
  {spots.map(([x,y,d,s],i)=>{const a=sp(f,d,9);return <g key={i} opacity={a} transform={`translate(${x},${y}) rotate(${(i%2?1:-1)*(4+i%5)}) scale(${s*(0.5+0.5*a)})`}>
   <rect x="-330" y="-62" width="660" height="118" rx="16" fill={i===0?RED:'#2a1a24'} stroke={CREAM} strokeOpacity=".5" strokeWidth="4"/>
   <text x="0" y="22" textAnchor="middle" fontFamily={A} fontSize="70" fill={CREAM}>"PASTA YESİNLER"</text></g>;})}
  <g opacity={interpolate(f,[0,10,50,70],[0,1,1,0.25],cl)}><rect x="330" y="230" width="420" height="70" rx="12" fill="#2a3350"/><Label x={540} y={280} text="GERÇEĞİ: ROUSSEAU" fs={38} color={CREAM}/></g>
 </Stage>;};
// 9 · soru
const S9=({n}:any)=>{const f=useCurrentFrame();const a=sp(f,3,9);const b=sp(f,fr(45.2-L[9][0]),10);
 return <AbsoluteFill><Stage n={n} zoom={[1,1.06]}><Palace/><Person x={540} y={1490} s={2.8} {...QUEEN} face="neutral" arm="up"/>
  <Letter x={760} y={1130} s={2.2} r={-10} op={b}/></Stage>
  <div style={{position:'absolute',top:300,width:'100%',textAlign:'center',transform:`scale(${a})`}}>
   <div style={{fontFamily:A,fontSize:104,lineHeight:1.05,color:CREAM,textShadow:'0 6px 24px #000'}}>HİÇ SÖYLENMEMİŞ</div>
   <div style={{fontFamily:A,fontSize:104,lineHeight:1.05,color:GOLD,textShadow:'0 6px 24px #000'}}>BAŞKA BİR ÜNLÜ SÖZ?</div>
   <div style={{fontFamily:F,fontWeight:800,fontSize:54,marginTop:24,color:CREAM,opacity:b,textShadow:'0 4px 14px #000'}}>Yorumlara yaz 👇</div></div></AbsoluteFill>;};

// Sahneler: ilki fade-in OLMADAN (ilk kare dolu), diğerleri kısa geçişle
const LIST:[number,any][]=[[0,S0],[L[1][0],S1],[L[2][0],S2],[L[3][0],S3],[L[4][0],S4],[L[5][0],S5],[L[6][0],S6],[L[7][0],S7],[L[8][0],S8],[L[9][0],S9]];
const Scenes2=()=> <>{LIST.map(([t,Comp],i)=>{const s=i===0?0:Math.max(0,t-0.15);const e=i<LIST.length-1?LIST[i+1][0]+0.15:END;const n=Math.round((e-s)*FPS);
 return <Sequence key={i} from={Math.round(s*FPS)} durationInFrames={n}>{i===0?<Comp n={n}/>:<Fade n={n}><Comp n={n}/></Fade>}</Sequence>;})}</>;

// Ses efektleri: [dosya, saniye, ses, (kesme sn)]
const SFX:[string,number,number,number?][]=[
 ['stamp.wav',0.95,0.9],['boom.wav',1.0,0.45],
 ['boom.wav',4.75,0.35],
 ['whoosh.wav',6.9,0.8],['pop.wav',8.9,0.7],
 ['pop.wav',13.4,0.7],['pop.wav',14.4,0.6],
 ['kalabalik-ofke.wav',15.0,0.55,3.25],
 ['scratch.wav',18.15,0.9],
 ['typewriter.wav',20.2,0.18,5.6],['pop.wav',23.3,0.6],
 ['pop.wav',26.8,0.5],['pop.wav',29.0,0.7],['pop.wav',30.9,0.6],['stamp.wav',31.6,0.6],
 ['kalabalik-homurtu.wav',32.6,0.4,5.4],['stamp.wav',35.8,0.85],
 ['boom.wav',38.1,0.5],
 ...[0,8,13,18,22,26,30,34].map(d=>['pop.wav',38.0+d/30,0.45] as [string,number,number]),
 ['whoosh.wav',41.3,0.7],['pop.wav',45.2,0.6],
];
const SFXV=0.5; // 7 Ara: Ömer efektleri yüksek buldu, hepsi yarıya
const Sfx=()=> <>{SFX.map(([file,t,v,cut],i)=><Sequence key={i} from={fr(t)} durationInFrames={cut?fr(cut):fr(6)}>
 <Audio src={staticFile(`ma1/${file}`)} volume={(f)=>SFXV*(cut?v*interpolate(f,[0,6,fr(cut)-10,fr(cut)],[0,1,1,0],cl):v)}/></Sequence>)}</>;

const CAPS=makeCaps(L,T);
export const ANT_FRAMES=fr(END);
export const Antoinette=()=>{const {durationInFrames}=useVideoConfig();
 return <AbsoluteFill style={{background:NAVY}}>
  <Scenes2/>
  <Captions caps={CAPS.filter(c=>c.t>=L[1][0]-0.01&&!(c.t>=L[9][0]))}/>
  <Audio src={staticFile('ma1/voice.mp3')}/>
  <Sfx/>
  <Chrome durationInFrames={durationInFrames}/>
 </AbsoluteFill>;};
