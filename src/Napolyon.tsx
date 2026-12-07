// "Napolyon Aslında Kısa Değildi" — Shorts + Reels (7 Ara 2026). Yanlış Bildiklerimiz serisi.
// Kod çizimi (kit.tsx, ilk karakter tipi, 2 göz 2 kol). Künye: docs/kunye/2026-12-07-napolyon.md
// Ses: Doga (vidIQ), 1.1x hızlandırıldı (public/na1/voice.mp3). L = faster-whisper satır başları.
import {AbsoluteFill, Audio, interpolate, Sequence, staticFile, useCurrentFrame, useVideoConfig, Easing} from 'remotion';
import {A,F,GOLD,CREAM,NAVY,FPS,cl,GROUND,Person,Bubble,Label,Stage,makeCaps,Captions,Chrome,Fade,sp} from './kit';

export const NAP_VOICE=true;
const ST=[0,2.42,7.58,10.94,17.72,22.14,28.30,35.72,43.84,50.20,54.34,58.4];
const L:number[][]=ST.slice(0,11).map((t,i)=>[t,ST[i+1]-t]);
const T=["Napolyon aslında kısa değildi.",
"Fransa'nın imparatoru Napolyon, Avrupa'nın yarısını savaşla ele geçirmiş bir komutandı.",
"Bugün herkes onu bücür ve sinirli biri olarak bilir.",
"Peki gerçek boyu neydi? Öldüğünde doktoru boyunu Fransız ölçüsüyle yazdı: beş ayak, iki inç.",
"İngilizler bunu kendi ölçüleriyle okudu ve bir metre elli yedi buldu.",
"Ama Fransız inçi daha uzundu. Birçok tarihçiye göre gerçek boyu yaklaşık bir metre altmış sekizdi.",
"O yıllarda bir Fransız erkeğinin ortalaması yaklaşık bir altmış beşti. Yani Napolyon ortalamadan biraz uzundu.",
"Peki efsane neden bu kadar tuttu? Napolyon'la savaşan İngiltere'nin gazeteleri, onu hep öfkeli, minicik bir adam olarak çizdi.",
"Üstelik yanındaki muhafızlar, boy şartıyla seçilmiş uzun adamlardı. Onların arasında küçük görünüyordu.",
"Yani Napolyon'u bugün hâlâ, düşmanlarının çizdiği haliyle hatırlıyoruz.",
"Sence tarihte başka kim, düşmanının anlattığı gibi biliniyor?"];
const END=59.2;
const fr=(s:number)=>Math.round(s*FPS);
const RED='#c0392b', BLUE='#2b3f7a', UKRED='#a8322a';

// ---------- karakter ekleri ----------
const NAP={robe:BLUE,hair:'#2a1e16',skin:'#e2b48a'};
// Person ile aynı koordinat sistemi: (x,y) ayak, s ölçek. İki uçlu şapka + apolet.
const Bicorne=({x,y,s}:any)=> <g transform={`translate(${x},${y}) scale(${s})`}>
 <path d="M-58 -168 Q-30 -224 0 -222 Q30 -224 58 -168 Q0 -186 -58 -168Z" fill="#141414"/>
 <path d="M-56 -170 Q0 -188 56 -170" stroke={GOLD} strokeWidth="3" fill="none"/>
 <circle cx="0" cy="-196" r="8" fill={RED}/><circle cx="0" cy="-196" r="4.5" fill={CREAM}/></g>;
const Epaulets=({x,y,s}:any)=> <g transform={`translate(${x},${y}) scale(${s})`} fill={GOLD}>
 <ellipse cx="-28" cy="-120" rx="14" ry="7"/><ellipse cx="28" cy="-120" rx="14" ry="7"/>
 <rect x="-3" y="-118" width="6" height="140" fill="#e8dcc0" opacity=".85"/></g>;
const Nap=({x,y,s,face='neutral',arm='down',arm2='down',talk=false,flip=false}:any)=> <g>
 <Person x={x} y={y} s={s} {...NAP} face={face} arm={arm} arm2={arm2} talk={talk} flip={flip}/>
 <Epaulets x={x} y={y} s={s}/><Bicorne x={x} y={y} s={s}/></g>;
// Muhafız: uzun ayı postu şapka
const Guard=({x,y,s}:any)=> <g><Person x={x} y={y} s={s} robe="#22305a" hair="#1e1510" beard="dark" face="neutral"/>
 <g transform={`translate(${x},${y}) scale(${s})`}><rect x="-32" y="-262" width="64" height="104" rx="30" fill="#151515"/><circle cx="20" cy="-210" r="7" fill={RED}/></g></g>;
// Boy cetveli (cm). baseY = zemin, pxcm = cm başına piksel
const Ruler=({x,baseY,pxcm,from=100,to=190,op=1}:any)=>{const Y=(cm:number)=>baseY-cm*pxcm; return <g opacity={op}>
 <rect x={x-34} y={Y(to)-24} width="110" height={Y(from)-Y(to)+48} rx="10" fill="#e9dcbc" stroke="#7a5a2a" strokeWidth="4"/>
 {Array.from({length:(to-from)/2+1}).map((_,k)=>{const cm=from+k*2;const yy=Y(cm);const big=cm%10===0;
  return <g key={cm}><rect x={x-34} y={yy-1.5} width={big?46:20} height={big?4:2.5} fill="#3a2a1a"/>
   {big && <text x={x+20} y={yy+11} fontFamily={A} fontSize="30" fill="#3a2a1a">{cm}</text>}</g>;})}</g>;};
const Room=()=> <><rect width="1080" height="1920" fill="#20182a"/>
 {[0,1,2,3,4,5].map(i=><rect key={i} x={i*190-20} y={0} width={110} height={1500} fill="#2c2238" opacity=".8"/>)}
 <rect y={GROUND} width="1080" height="420" fill="#2a1e18"/><rect y={GROUND} width="1080" height="8" fill={GOLD} opacity=".5"/></>;
const Field=()=> <><rect width="1080" height="1920" fill="url(#skyD)"/>
 <path d="M0 1260 Q300 1180 600 1240 Q860 1290 1080 1220 V1500 H0Z" fill="#3e4a2a"/><rect y={GROUND} width="1080" height="420" fill="#2f3820"/></>;

// ---------- sahneler ----------
// 0 · kanca: ilk kare dolu — Napolyon + cetvel + "KISAYDI?" → kırmızı damga "YANLIŞ"
const S0=({n}:any)=>{const f=useCurrentFrame();const st=interpolate(f,[32,38],[2.4,1],{...cl,easing:Easing.out(Easing.back(2))});const so=interpolate(f,[32,35],[0,1],cl);
 const shake=f>=38&&f<48?Math.sin(f*3)*10*(1-(f-38)/10):0;
 return <AbsoluteFill style={{transform:`translate(${shake}px,0)`}}><Stage n={n} zoom={[1,1.08]} origin="50% 70%"><Room/>
  <Ruler x={800} baseY={1500} pxcm={PX}/>
  <Nap x={470} y={1500} s={2.6} face="angry" arm="hold"/>
  <g transform="translate(540,440) rotate(-3)"><rect x="-440" y="-150" width="880" height="290" rx="26" fill="rgba(14,18,32,.9)" stroke={GOLD} strokeWidth="6"/>
   <text x="0" y="-38" textAnchor="middle" fontFamily={A} fontSize="112" fill={CREAM}>NAPOLYON</text>
   <text x="0" y="96" textAnchor="middle" fontFamily={A} fontSize="112" fill={GOLD}>KISAYDI?</text></g>
  <g opacity={so} transform={`translate(560,740) scale(${st}) rotate(-8)`}><rect x="-280" y="-100" width="560" height="200" rx="18" fill="rgba(14,18,32,.78)"/>
   <rect x="-280" y="-100" width="560" height="200" rx="18" fill="none" stroke={RED} strokeWidth="16"/>
   <text x="0" y="44" textAnchor="middle" fontFamily={A} fontSize="118" letterSpacing="6" fill={RED}>YANLIŞ</text></g>
 </Stage></AbsoluteFill>;};
// 1 · kim: Fransa imparatoru, Avrupa haritası maviye boyanır
const TILES=[[170,560,150,120],[330,520,170,150],[520,500,160,130],[700,470,200,170],[240,700,190,150],[450,650,170,170],[640,660,180,140],[830,660,150,160],[330,870,210,140],[560,840,170,150],[750,840,170,130]];
const S1=({n}:any)=>{const f=useCurrentFrame();const lab=sp(f,4,12);
 return <Stage n={n} zoom={[1,1.06]}><Field/>
  <g>{TILES.map(([x,y,w,h],i)=>{const t=sp(f,20+i*7,14);return <g key={i}><rect x={x} y={y} width={w} height={h} rx="22" fill="#5a5040" stroke="#2a2418" strokeWidth="4"/>
    <rect x={x} y={y} width={w} height={h} rx="22" fill={BLUE} opacity={t} stroke={CREAM} strokeOpacity={t*.6} strokeWidth="4"/></g>;})}</g>
  <Nap x={540} y={1500} s={2.4} face="neutral" arm="point" talk/>
  <g opacity={lab}><Label x={540} y={300} text="NAPOLYON" fs={130} color={CREAM}/><Label x={540} y={380} text="FRANSA İMPARATORU" fs={56}/></g>
 </Stage>;};
// 2 · herkesin bildiği: minik, öfkeli Napolyon tepiniyor
const S2=({n}:any)=>{const f=useCurrentFrame();const stomp=Math.abs(Math.sin(f/3))*-26;const b=sp(f,10,10);
 return <Stage n={n} zoom={[1.02,1.12]} origin="50% 75%"><Room/>
  <g transform={`translate(0,${stomp})`}><Nap x={540} y={1580} s={1.3} face="angry" arm="up" arm2="up"/></g>
  <Bubble x={800} y={1290} text="#@%&!" s={b} fs={60}/>
  <g opacity={sp(f,4,12)}><Label x={540} y={420} text="HERKESİN BİLDİĞİ:" fs={60}/><Label x={540} y={540} text="BÜCÜR VE SİNİRLİ" fs={110} color={CREAM}/></g>
 </Stage>;};
// 3 · doktor ölçer, rapora yazar: 5 ayak 2 inç
const S3=({n}:any)=>{const f=useCurrentFrame();const doc=sp(f,6,12);const w=sp(f,fr(5.1),10);const lines=Math.min(5,Math.floor(f/10));
 return <Stage n={n} zoom={[1,1.07]}><Room/>
  <Person x={300} y={1500} s={2.5} robe="#3a3a3a" hair="#7a7a7a" face="neutral" arm="hold"/>
  <g opacity={doc} transform={`translate(${(1-doc)*200},0)`}>
   <rect x="430" y="470" width="520" height="620" rx="10" fill="#efe2c4" stroke="#b08a50" strokeWidth="5" transform="rotate(4 690 780)"/>
   <g transform="rotate(4 690 780)"><text x="690" y="560" textAnchor="middle" fontFamily={A} fontSize="50" fill="#5a3a22">DOKTOR RAPORU</text>
    {Array.from({length:lines}).map((_,i)=><rect key={i} x={480} y={610+i*36} width={360+((i*53)%60)} height="7" fill="#9a8a70"/>)}
    <g opacity={w} transform={`translate(690,960) scale(${0.6+0.4*w})`}><text x="0" y="0" textAnchor="middle" fontFamily={A} fontSize="96" fill={RED}>5 AYAK 2 İNÇ</text>
     <text x="0" y="62" textAnchor="middle" fontFamily={F} fontWeight={800} fontSize="38" fill="#5a3a22">(FRANSIZ ÖLÇÜSÜ)</text></g></g></g>
  <path d={`M${560+((f*9)%260)} 830 l40 -120`} stroke="#3a2a1a" strokeWidth="7" opacity={f<fr(5.1)?1:0}/>
  <g opacity={sp(f,4,12)}><Label x={540} y={330} text="GERÇEK BOYU?" fs={110} color={CREAM}/></g>
 </Stage>;};
// 4 · İngilizler kendi ölçüleriyle okur → Napolyon cetvelde küçülür: 1,57
const PX=180*2.6/168, BASE=1500, NS=(cm:number)=>2.6*cm/168;
const S4=({n}:any)=>{const f=useCurrentFrame();const k=interpolate(f,[fr(2.6),fr(3.6)],[0,1],{...cl,easing:Easing.inOut(Easing.quad)});const cm=168-11*k;
 return <Stage n={n} zoom={[1,1.05]}><Room/><Ruler x={800} baseY={BASE} pxcm={PX}/>
  <rect x="760" y={BASE-cm*PX-3} width="150" height="6" fill={RED}/>
  <Nap x={470} y={1500} s={NS(cm)} face={k>0.9?'sad':'neutral'}/>
  <g opacity={sp(f,2,12)}><rect x="180" y="300" width="720" height="120" rx="16" fill={UKRED}/><Label x={540} y={384} text="İNGİLİZ HESABI" fs={76} color={CREAM}/></g>
  <g opacity={sp(f,fr(3.7),9)}><Label x={540} y={600} text={'1,57 m'} fs={170} color={RED}/></g>
 </Stage>;};
// 5 · ama Fransız inçi daha uzun → büyür: ~1,68
const S5=({n}:any)=>{const f=useCurrentFrame();const bars=sp(f,4,12);const k=interpolate(f,[fr(4.4),fr(5.4)],[0,1],{...cl,easing:Easing.out(Easing.back(1.6))});const cm=157+11*k;
 return <Stage n={n} zoom={[1,1.05]}><Room/><Ruler x={800} baseY={BASE} pxcm={PX}/>
  <rect x="760" y={BASE-cm*PX-3} width="150" height="6" fill="#4caf50"/>
  <Nap x={470} y={1500} s={NS(cm)} face={k>0.5?'laugh':'neutral'}/>
  <g opacity={bars} transform={`translate(0,${(1-bars)*-60})`}>
   <Label x={130} y={330} text="İNGİLİZ İNÇİ" fs={46} color={CREAM} anchor="start"/><rect x="130" y="350" width={254} height="40" rx="8" fill={UKRED}/><Label x={400} y={384} text="2,54 cm" fs={42} color={CREAM} anchor="start"/>
   <Label x={130} y={460} text="FRANSIZ İNÇİ" fs={46} color={CREAM} anchor="start"/><rect x="130" y="480" width={271} height="40" rx="8" fill={BLUE} stroke={CREAM} strokeWidth="3"/><Label x={420} y={514} text="2,71 cm" fs={42} color={GOLD} anchor="start"/></g>
  <g opacity={sp(f,fr(5.5),9)}><Label x={540} y={720} text={'≈ 1,68 m'} fs={170} color="#7fd07f"/></g>
 </Stage>;};
// 6 · ortalama Fransız ~1,65; Napolyon biraz uzun
const MEN=[{robe:'#5b5a48',hair:'#3b2a1e'},{robe:'#6a4a3a',hair:'#1e1510',beard:'short'},{robe:'#4a5a6a',hair:'#6b5a48'},{robe:'#6e5a4a',hair:'#2a1e16'}];
const S6=({n}:any)=>{const f=useCurrentFrame();const line=sp(f,fr(2.0),12);const hl=sp(f,fr(4.6),9);const s65=1.55*165/168, s68=1.55;
 const GY=1620; const headTop=(s:number)=>GY-180*s;
 return <Stage n={n} zoom={[1,1.05]}><Field/>
  {MEN.map((m,i)=><Person key={i} x={[130,300,780,950][i]} y={GY} s={s65} {...m} flip={i>1} face="neutral"/>)}
  <g transform={`translate(540,${GY}) scale(${1+0.05*hl}) translate(-540,${-GY})`}><Nap x={540} y={GY} s={s68} face="laugh"/></g>
  <g opacity={line}><path d={`M40 ${headTop(s65)} H1040`} stroke={GOLD} strokeWidth="5" strokeDasharray="20 14"/>
   <rect x="60" y={headTop(s65)-90} width="440" height="70" rx="12" fill="rgba(14,18,32,.85)"/><Label x={280} y={headTop(s65)-38} text="ORTALAMA ≈ 1,65" fs={46} color={GOLD}/></g>
  <g opacity={hl}><Label x={540} y={1060} text="NAPOLYON ≈ 1,68" fs={64} color="#7fd07f"/></g>
  <g opacity={sp(f,fr(6.2),10)}><Label x={540} y={430} text="ORTALAMADAN" fs={110} color={CREAM}/><Label x={540} y={550} text="BİRAZ UZUN" fs={110} color={GOLD}/></g>
 </Stage>;};
// 7 · İngiliz gazeteleri: minicik öfkeli Napolyon karikatürleri uçuşur
const Paper=({x,y,r,s,op}:any)=> <g transform={`translate(${x},${y}) rotate(${r}) scale(${s})`} opacity={op}>
 <rect x="-220" y="-280" width="440" height="560" fill="#ece3cf" stroke="#3a2a1a" strokeWidth="4"/>
 <text x="0" y="-220" textAnchor="middle" fontFamily={C2} fontSize="44" fill="#1a1a1a">LONDRA GAZETESİ</text>
 <rect x="-190" y="-200" width="380" height="5" fill="#1a1a1a"/>
 <rect x="-180" y="-170" width="360" height="330" fill="#f6efdd" stroke="#1a1a1a" strokeWidth="3"/>
 <text x="0" y="230" textAnchor="middle" fontFamily={F} fontWeight={800} fontSize="34" fill="#1a1a1a">"LITTLE BONEY"</text></g>;
const C2='Cardo';
const S7=({n}:any)=>{const f=useCurrentFrame();
 const P=[[300,760,-8,1.0,fr(4.3)],[780,820,7,0.95,fr(5.0)],[540,1520,-3,0.85,fr(5.8)]];
 const stomp=Math.abs(Math.sin(f/3))*-14;
 return <Stage n={n} zoom={[1,1.06]}><rect width="1080" height="1920" fill="#16121a"/>
  <g opacity={sp(f,3,12)}><rect x="140" y="250" width="800" height="120" rx="16" fill={UKRED}/><Label x={540} y={334} text="DÜŞMANIN GAZETELERİ" fs={66} color={CREAM}/></g>
  {P.map(([x,y,r,s,t],i)=>{const a=sp(f,t,11);const xx=x+(1-a)*(i%2?700:-700);return <g key={i}>
   <Paper x={xx} y={y} r={r} s={s} op={a}/>
   <g opacity={a} transform={`translate(${xx},${y+stomp}) rotate(${r})`}><Nap x={0} y={130*s} s={0.95*s} face="angry" arm="up" arm2="up"/></g></g>;})}
 </Stage>;};
// 8 · uzun boylu muhafızların arasında küçük görünür
const S8=({n}:any)=>{const f=useCurrentFrame();const march=Math.sin(f/4)*4;const lab=sp(f,fr(2.0),11);
 return <Stage n={n} zoom={[1.0,1.1]} origin="50% 75%"><Field/>
  {[150,330,750,930].map((x,i)=><g key={i} transform={`translate(0,${i%2?march:-march})`}><Guard x={x} y={1500} s={2.75}/></g>)}
  <Nap x={540} y={1500} s={2.3} face="neutral" arm="hold"/>
  <g opacity={lab}><Label x={540} y={380} text="MUHAFIZLAR" fs={120} color={CREAM}/><Label x={540} y={470} text="BOY ŞARTIYLA SEÇİLİRDİ" fs={56}/></g>
 </Stage>;};
// 9 · anlam: karikatür çerçevesinden gerçek Napolyon çıkar
const S9=({n}:any)=>{const f=useCurrentFrame();const k=interpolate(f,[fr(1.2),fr(2.6)],[0,1],{...cl,easing:Easing.inOut(Easing.cubic)});
 return <Stage n={n} zoom={[1,1.06]}><Room/>
  <rect x="200" y="620" width="680" height="880" rx="8" fill="#ece3cf" stroke="#8a6a3a" strokeWidth="22"/>
  <text x="540" y="720" textAnchor="middle" fontFamily={C2} fontSize="54" fill="#1a1a1a">DÜŞMANIN ÇİZDİĞİ</text>
  <g opacity={1-k}><Nap x={540} y={1470} s={0.9} face="angry" arm="up" arm2="up"/></g>
  <g opacity={k}><Nap x={540+k*0} y={1520} s={1.2+1.4*k} face="neutral" arm="hold"/></g>
  <g opacity={sp(f,fr(2.8),10)}><Label x={540} y={360} text="BUGÜN HÂLÂ" fs={90} color={CREAM}/><Label x={540} y={470} text="O RESMİ HATIRLIYORUZ" fs={74} color={GOLD}/></g>
 </Stage>;};
// 10 · soru
const S10=({n}:any)=>{const f=useCurrentFrame();const a=sp(f,3,9);const b=sp(f,fr(2.4),10);
 return <AbsoluteFill><Stage n={n} zoom={[1,1.06]}><Room/><Nap x={540} y={1500} s={2.6} face="neutral" arm="point"/></Stage>
  <div style={{position:'absolute',top:290,width:'100%',textAlign:'center',transform:`scale(${a})`}}>
   <div style={{fontFamily:A,fontSize:96,lineHeight:1.05,color:CREAM,textShadow:'0 6px 24px #000'}}>BAŞKA KİM</div>
   <div style={{fontFamily:A,fontSize:96,lineHeight:1.05,color:GOLD,textShadow:'0 6px 24px #000'}}>DÜŞMANININ GÖZÜYLE</div>
   <div style={{fontFamily:A,fontSize:96,lineHeight:1.05,color:CREAM,textShadow:'0 6px 24px #000'}}>BİLİNİYOR?</div>
   <div style={{fontFamily:F,fontWeight:800,fontSize:54,marginTop:24,color:CREAM,opacity:b,textShadow:'0 4px 14px #000'}}>Yorumlara yaz 👇</div></div></AbsoluteFill>;};

const LIST:[number,any][]=[[0,S0],[L[1][0],S1],[L[2][0],S2],[L[3][0],S3],[L[4][0],S4],[L[5][0],S5],[L[6][0],S6],[L[7][0],S7],[L[8][0],S8],[L[9][0],S9],[L[10][0],S10]];
const Scenes2=()=> <>{LIST.map(([t,Comp],i)=>{const s=i===0?0:Math.max(0,t-0.15);const e=i<LIST.length-1?LIST[i+1][0]+0.15:END;const nn=Math.round((e-s)*FPS);
 return <Sequence key={i} from={Math.round(s*FPS)} durationInFrames={nn}>{i===0?<Comp n={nn}/>:<Fade n={nn}><Comp n={nn}/></Fade>}</Sequence>;})}</>;


// Ses efektleri: [dosya, saniye, ses, (kesme sn)] — Antoinette dersi: hepsi kısık (SFXV)
const SFX:[string,number,number,number?][]=[
 ['stamp.wav',1.1,0.9],['boom.wav',1.15,0.4],
 ['drumroll.wav',2.45,0.35,3.0],
 ...[0,2,4,6,8,10].map(i=>['pop.wav',2.27+(20+7*i)/30,0.35] as [string,number,number]),
 ['whoosh.wav',7.5,0.5],['pop.wav',7.9,0.5],['pop.wav',8.6,0.5],
 ['rustle.wav',11.0,0.45,2.6],['stamp.wav',16.05,0.7],
 ['slide.wav',20.2,0.55],['pop.wav',21.3,0.6],
 ['slide-rev.wav',26.4,0.55],['ding.wav',27.5,0.7],
 ['pop.wav',30.2,0.5],['pop.wav',32.8,0.5],['ding.wav',34.4,0.6],
 ['whoosh.wav',39.85,0.7],['whoosh.wav',40.55,0.7],['whoosh.wav',41.35,0.7],['laugh.wav',41.5,0.3,3.2],
 ['marching.wav',43.85,0.5],['marching.wav',46.6,0.45],
 ['whoosh.wav',51.5,0.7],['boom.wav',51.6,0.3],
 ['pop.wav',54.5,0.6],['pop.wav',56.7,0.5],
];
const SFXV=0.5;
const Sfx=()=> <>{SFX.map(([file,t,v,cut],i)=><Sequence key={i} from={fr(t)} durationInFrames={cut?fr(cut):fr(5)}>
 <Audio src={staticFile(`na1/${file}`)} volume={(f)=>SFXV*(cut?v*interpolate(f,[0,6,fr(cut)-10,fr(cut)],[0,1,1,0],cl):v)}/></Sequence>)}</>;

const CAPS=makeCaps(L,T);
export const NAP_FRAMES=fr(END);
export const Napolyon=()=>{const {durationInFrames}=useVideoConfig();
 return <AbsoluteFill style={{background:NAVY}}>
  <Scenes2/>
  <Captions caps={CAPS.filter(c=>c.t>=L[1][0]-0.01&&!(c.t>=L[10][0]))}/>
  {NAP_VOICE && <Audio src={staticFile('na1/voice.mp3')}/>}
  <Sfx/>
  <Chrome durationInFrames={durationInFrames}/>
 </AbsoluteFill>;};
