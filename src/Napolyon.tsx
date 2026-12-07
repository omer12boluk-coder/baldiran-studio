// "Napolyon Aslında Kısa Değildi" — Shorts + Reels (7 Ara 2026). Yanlış Bildiklerimiz serisi.
// Kod çizimi (kit.tsx, ilk karakter tipi, 2 göz 2 kol). Künye: docs/kunye/2026-12-07-napolyon.md
// Ses: Doga (vidIQ), v2 metin (7 Ara, Ömer'in analiz düzeltmeleri), 1.15x hızlandırıldı → public/na1/voice2.mp3. ST = faster-whisper satır başları.
import {AbsoluteFill, Audio, interpolate, Sequence, staticFile, useCurrentFrame, useVideoConfig, Easing} from 'remotion';
import {A,F,GOLD,CREAM,NAVY,FPS,cl,GROUND,Person,Bubble,Label,Stage,makeCaps,Captions,Chrome,Fade,sp} from './kit';

export const NAP_VOICE=true;
const ST=[0,2.20,8.48,15.30,21.52,26.64,32.88,39.72,48.56,53.92,58.72,62.35];
const L:number[][]=ST.slice(0,11).map((t,i)=>[t,ST[i+1]-t]);
const T=["Napolyon aslında kısa değildi.",
"Avrupa'yı savaşla dize getiren Fransa imparatoru Napolyon'u, bugün herkes bücür ve sinirli biri olarak bilir.",
"Peki gerçek boyu neydi? Öldüğünde doktoru boyunu o zamanın ölçüsüyle yazdı: beş ayak, iki inç.",
"Ayak, eskiden insan ayağından çıkmış, otuz santim kadar bir ölçüydü. Ama her ülkenin ayağı farklıydı.",
"İngilizler bu sayıyı kendi ayak ölçüleriyle hesapladı ve bir metre elli yedi buldu.",
"Oysa Fransız ayağı daha uzundu. Birçok tarihçiye göre gerçek boyu yaklaşık bir metre altmış sekizdi.",
"O yıllarda bir Fransız erkeğinin ortalaması yaklaşık bir altmış beşti. Yani Napolyon ortalamadan biraz uzundu.",
"Üstelik bu efsane o daha yaşarken başlamıştı. Napolyon'la savaşan İngiltere'nin karikatüristleri onu hep öfkeli, minicik bir adam olarak çizdi.",
"Yanındaki muhafızlar da boy şartıyla seçilmiş uzun adamlardı. Onların arasında küçük görünüyordu.",
"Yani Napolyon'u bugün hâlâ, düşmanlarının çizdiği haliyle hatırlıyoruz.",
"Sence tarihte başka kim, düşmanının anlattığı gibi biliniyor?"];
const END=63.0;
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
const Nap=({x,y,s,face='neutral',arm='down',arm2='down',talk=false,flip=false,hat=true}:any)=> <g>
 <Person x={x} y={y} s={s} {...NAP} face={face} arm={arm} arm2={arm2} talk={talk} flip={flip}/>
 <Epaulets x={x} y={y} s={s}/>{hat && <Bicorne x={x} y={y} s={s}/>}</g>;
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
// [x,y,w,h,isim] kabaca coğrafi dizilim; FRANSA altın (ev), diğerleri sırayla maviye döner
const TILES:[number,number,number,number,string][]=[
 [270,620,250,200,'FRANSA'],[300,420,170,80,'HOLLANDA'],[300,510,170,80,'BELÇİKA'],[490,440,200,190,'ALMANYA'],[710,390,220,140,'PRUSYA'],
 [870,540,170,140,'POLONYA'],[540,650,150,90,'İSVİÇRE'],[710,690,210,120,'AVUSTURYA'],[580,760,140,280,'İTALYA'],[230,840,260,180,'İSPANYA'],[90,850,130,170,'PORTE-\nKİZ']];
const S1=({n}:any)=>{const f=useCurrentFrame();const lab=sp(f,4,12);const home=sp(f,12,12);
 return <Stage n={n} zoom={[1,1.05]}><Field/>
  <g>{TILES.map(([x,y,w,h,name],i)=>{const t=i===0?home:sp(f,22+i*6,14);const fill=i===0?GOLD:BLUE;const lines=name.split('\n');
   return <g key={i}><rect x={x} y={y} width={w} height={h} rx="18" fill="#5a5040" stroke="#2a2418" strokeWidth="4"/>
    <rect x={x} y={y} width={w} height={h} rx="18" fill={fill} opacity={t} stroke={CREAM} strokeOpacity={t*.6} strokeWidth="4"/>
    {lines.map((ln,j)=><text key={j} x={x+w/2} y={y+h/2+12-(lines.length-1)*16+j*32} textAnchor="middle" fontFamily={A} fontSize={i===0?44:30} letterSpacing="1" fill={i===0&&t>0.5?NAVY:CREAM}>{ln}</text>)}</g>;})}</g>
  <Nap x={540} y={1500} s={2.4} face="neutral" arm="point" talk/>
  <g opacity={lab}><Label x={540} y={250} text="NAPOLYON" fs={120} color={CREAM}/><Label x={540} y={330} text="FRANSA İMPARATORU" fs={52}/></g>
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
     <text x="0" y="62" textAnchor="middle" fontFamily={F} fontWeight={800} fontSize="38" fill="#5a3a22">(O ZAMANIN ÖLÇÜSÜ)</text></g></g></g>
  <path d={`M${560+((f*9)%260)} 830 l40 -120`} stroke="#3a2a1a" strokeWidth="7" opacity={f<fr(5.1)?1:0}/>
  <g opacity={sp(f,4,12)}><Label x={540} y={330} text="GERÇEK BOYU?" fs={110} color={CREAM}/></g>
 </Stage>;};
// 3b · ayak nedir: ayak izi + cetvel, sonra iki farklı ayak
const Foot=({x,y,s=1,c=CREAM}:any)=> <g transform={`translate(${x},${y}) scale(${s})`} fill={c}>
 <path d="M0 -150 C 52 -150 64 -60 52 10 C 44 70 52 120 20 150 C -6 172 -44 160 -48 120 C -52 80 -40 40 -50 -20 C -60 -90 -46 -150 0 -150Z"/>
 {[[-26,-164,17],[2,-176,13],[24,-172,11],[42,-162,10],[56,-146,9]].map(([cx,cy,r],i)=><circle key={i} cx={cx} cy={cy} r={r}/>)}</g>;
const S3b=({n}:any)=>{const f=useCurrentFrame();const ft=sp(f,4,11);const rl=sp(f,fr(2.1),12);const two=sp(f,fr(4.2),11);
 return <Stage n={n} zoom={[1,1.05]}><Room/>
  <g opacity={sp(f,2,12)}><Label x={540} y={330} text="AYAK NEDİR?" fs={120} color={CREAM}/></g>
  <g opacity={1-two}>
   <g opacity={ft} transform={`translate(540,760) scale(${0.6+0.4*ft}) translate(-540,-760)`}><Foot x={540} y={790} s={1.25}/></g>
   <g opacity={rl}><rect x="760" y="540" width="70" height="480" rx="8" fill="#e9dcbc" stroke="#7a5a2a" strokeWidth="4"/>
    {Array.from({length:31}).map((_,k)=><rect key={k} x="760" y={1020-k*16} width={k%5===0?36:18} height="3" fill="#3a2a1a"/>)}
    <Label x={540} y={1110} text="1 AYAK ≈ 30 CM" fs={86} color={GOLD}/></g></g>
  <g opacity={two}>
   <Foot x={340} y={800} s={1.3} c={BLUE}/><Foot x={760} y={812} s={1.22} c={UKRED}/>
   <Label x={340} y={1080} text="FRANSIZ AYAĞI" fs={54} color={CREAM}/><Label x={760} y={1080} text="İNGİLİZ AYAĞI" fs={54} color={CREAM}/>
   <Label x={540} y={470} text="AYNI DEĞİL!" fs={70} color={GOLD}/></g>
 </Stage>;};
// 4 · İngilizler kendi ölçüleriyle okur → Napolyon cetvelde küçülür: 1,57
const PX=180*2.6/168, BASE=1500, NS=(cm:number)=>2.6*cm/168;
const S4=({n}:any)=>{const f=useCurrentFrame();const k=interpolate(f,[fr(3.3),fr(4.3)],[0,1],{...cl,easing:Easing.inOut(Easing.quad)});const cm=168-11*k;
 return <Stage n={n} zoom={[1,1.05]}><Room/><Ruler x={800} baseY={BASE} pxcm={PX}/>
  <rect x="760" y={BASE-cm*PX-3} width="150" height="6" fill={RED}/>
  <Nap x={470} y={1500} s={NS(cm)} face={k>0.9?'sad':'neutral'}/>
  <g opacity={sp(f,2,12)}><rect x="180" y="300" width="720" height="120" rx="16" fill={UKRED}/><Label x={540} y={384} text="İNGİLİZ HESABI" fs={76} color={CREAM}/></g>
  <g opacity={sp(f,fr(4.4),9)}><Label x={540} y={600} text={'1,57 m'} fs={170} color={RED}/></g>
 </Stage>;};
// 5 · ama Fransız ayağı daha uzun → büyür: ~1,68
const S5=({n}:any)=>{const f=useCurrentFrame();const bars=sp(f,4,12);const k=interpolate(f,[fr(4.5),fr(5.3)],[0,1],{...cl,easing:Easing.out(Easing.back(1.6))});const cm=157+11*k;
 return <Stage n={n} zoom={[1,1.05]}><Room/><Ruler x={800} baseY={BASE} pxcm={PX}/>
  <rect x="760" y={BASE-cm*PX-3} width="150" height="6" fill="#4caf50"/>
  <Nap x={470} y={1500} s={NS(cm)} face={k>0.5?'laugh':'neutral'}/>
  <g opacity={bars} transform={`translate(0,${(1-bars)*-60})`}>
   <Label x={130} y={330} text="İNGİLİZ AYAĞI" fs={46} color={CREAM} anchor="start"/><rect x="130" y="350" width={305*1.5} height="40" rx="8" fill={UKRED}/><Label x={130+305*1.5+16} y={384} text="30,5 cm" fs={42} color={CREAM} anchor="start"/>
   <Label x={130} y={460} text="FRANSIZ AYAĞI" fs={46} color={CREAM} anchor="start"/><rect x="130" y="480" width={325*1.5} height="40" rx="8" fill={BLUE} stroke={CREAM} strokeWidth="3"/><Label x={130+325*1.5+16} y={514} text="32,5 cm" fs={42} color={GOLD} anchor="start"/></g>
  <g opacity={sp(f,fr(5.4),9)}><Label x={540} y={720} text={'≈ 1,68 m'} fs={170} color="#7fd07f"/></g>
 </Stage>;};
// 6 · ortalama Fransız ~1,65; Napolyon biraz uzun
const MEN=[{robe:'#5b5a48',hair:'#3b2a1e'},{robe:'#6a4a3a',hair:'#1e1510',beard:'short'},{robe:'#4a5a6a',hair:'#6b5a48'},{robe:'#6e5a4a',hair:'#2a1e16'}];
const S6=({n}:any)=>{const f=useCurrentFrame();const line=sp(f,fr(1.6),12);const hl=sp(f,fr(4.1),9);const s65=1.55*165/168, s68=1.55;
 const GY=1620; const headTop=(s:number)=>GY-180*s;
 return <Stage n={n} zoom={[1,1.05]}><Field/>
  {MEN.map((m,i)=><Person key={i} x={[130,300,780,950][i]} y={GY} s={s65} {...m} flip={i>1} face="neutral"/>)}
  <g transform={`translate(540,${GY}) scale(${1+0.05*hl}) translate(-540,${-GY})`}><Nap x={540} y={GY} s={s68} face="laugh" hat={false}/></g>
  <g opacity={line}><path d={`M40 ${headTop(s65)} H1040`} stroke={GOLD} strokeWidth="5" strokeDasharray="20 14"/>
   <rect x="60" y={headTop(s65)-90} width="440" height="70" rx="12" fill="rgba(14,18,32,.85)"/><Label x={280} y={headTop(s65)-38} text="ORTALAMA ≈ 1,65" fs={46} color={GOLD}/></g>
  <g opacity={hl}><Label x={540} y={1060} text="NAPOLYON ≈ 1,68" fs={64} color="#7fd07f"/></g>
  <g opacity={sp(f,fr(5.7),10)}><Label x={540} y={430} text="ORTALAMADAN" fs={110} color={CREAM}/><Label x={540} y={550} text="BİRAZ UZUN" fs={110} color={GOLD}/></g>
 </Stage>;};
// 7 · İngiliz karikatürleri (London Gazette resmî gazeteydi, karikatür basmazdı → 'İNGİLİZ KARİKATÜRÜ'): minicik öfkeli Napolyon karikatürleri uçuşur
const Paper=({x,y,r,s,op}:any)=> <g transform={`translate(${x},${y}) rotate(${r}) scale(${s})`} opacity={op}>
 <rect x="-220" y="-280" width="440" height="560" fill="#ece3cf" stroke="#3a2a1a" strokeWidth="4"/>
 <text x="0" y="-220" textAnchor="middle" fontFamily={C2} fontSize="40" fill="#1a1a1a">İNGİLİZ KARİKATÜRÜ</text>
 <rect x="-190" y="-200" width="380" height="5" fill="#1a1a1a"/>
 <rect x="-180" y="-170" width="360" height="330" fill="#f6efdd" stroke="#1a1a1a" strokeWidth="3"/>
 <text x="0" y="230" textAnchor="middle" fontFamily={F} fontWeight={800} fontSize="34" fill="#1a1a1a">"LITTLE BONEY"</text></g>;
const C2='Cardo';
const S7=({n}:any)=>{const f=useCurrentFrame();
 const P=[[300,760,-8,1.0,fr(4.8)],[780,820,7,0.95,fr(5.8)],[540,1520,-3,0.85,fr(6.8)]];
 const stomp=Math.abs(Math.sin(f/3))*-14;
 return <Stage n={n} zoom={[1,1.06]}><rect width="1080" height="1920" fill="#16121a"/>
  <g opacity={sp(f,3,12)}><rect x="140" y="250" width="800" height="120" rx="16" fill={UKRED}/><Label x={540} y={334} text="DÜŞMANIN KARİKATÜRLERİ" fs={62} color={CREAM}/></g>
  <g opacity={interpolate(f,[8,18,fr(4.4),fr(4.9)],[0,1,1,0],cl)}><Label x={540} y={760} text="EFSANE" fs={120} color={CREAM}/><Label x={540} y={880} text="O YAŞARKEN BAŞLADI" fs={80} color={GOLD}/><Label x={540} y={980} text="1803'TEN İTİBAREN" fs={52} color={CREAM}/></g>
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

const LIST:[number,any][]=[[0,S0],[ST[1],S1],[5.32,S2],[ST[2],S3],[ST[3],S3b],[ST[4],S4],[ST[5],S5],[ST[6],S6],[ST[7],S7],[ST[8],S8],[ST[9],S9],[ST[10],S10]];
const Scenes2=()=> <>{LIST.map(([t,Comp],i)=>{const s=i===0?0:Math.max(0,t-0.15);const e=i<LIST.length-1?LIST[i+1][0]+0.15:END;const nn=Math.round((e-s)*FPS);
 return <Sequence key={i} from={Math.round(s*FPS)} durationInFrames={nn}>{i===0?<Comp n={nn}/>:<Fade n={nn}><Comp n={nn}/></Fade>}</Sequence>;})}</>;


// Ses efektleri: [dosya, saniye, ses, (kesme sn)] — Antoinette dersi: hepsi kısık (SFXV)
const SFX:[string,number,number,number?][]=[
 ['stamp.wav',1.1,0.9],['boom.wav',1.15,0.4],
 ['drumroll.wav',2.25,0.35,2.9],['ding.wav',2.5,0.5],
 ...[1,3,5,7,9].map(i=>['pop.wav',2.05+(22+6*i)/30,0.35] as [string,number,number]),
 ['whoosh.wav',5.2,0.5],['pop.wav',5.6,0.5],['pop.wav',6.3,0.5],
 ['rustle.wav',8.6,0.45,2.6],['stamp.wav',13.6,0.7],
 ['pop.wav',15.4,0.6],['pop.wav',17.4,0.5],['whoosh.wav',19.4,0.6],
 ['slide.wav',24.8,0.55],['pop.wav',25.9,0.6],
 ['pop.wav',27.0,0.4],['slide-rev.wav',31.1,0.55],['ding.wav',32.0,0.7],
 ['pop.wav',34.4,0.5],['pop.wav',36.9,0.5],['ding.wav',38.5,0.6],
 ['boom.wav',39.9,0.3],['whoosh.wav',44.4,0.7],['whoosh.wav',45.4,0.7],['whoosh.wav',46.4,0.7],['laugh.wav',46.6,0.3,3.0],
 ['marching.wav',48.6,0.5],['marching.wav',51.3,0.45],
 ['whoosh.wav',55.1,0.7],['boom.wav',55.2,0.3],
 ['pop.wav',58.9,0.6],['pop.wav',61.1,0.5],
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
  {NAP_VOICE && <Audio src={staticFile('na1/voice2.mp3')}/>}
  <Sfx/>
  <Chrome durationInFrames={durationInFrames}/>
 </AbsoluteFill>;};
