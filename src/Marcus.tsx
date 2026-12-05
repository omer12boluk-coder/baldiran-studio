import {AbsoluteFill, Audio, interpolate, Sequence, staticFile, useCurrentFrame, useVideoConfig, Easing} from 'remotion';
import {A,C,F,GOLD,CREAM,NAVY,RED,FPS,cl,GROUND,Person,Column,Fire,Letter,Bubble,Label,Stage,makeCaps,Captions,Hook,BigQuote,Chrome,Scenes,sp} from './kit';
const L=[[0,7.236],[7.236,6.766],[14.002,5.878],[19.879,5.486],[25.365,8.673],[34.038,6.687],[40.725,7.314],[48.039,5.799],[53.838,3.631]];
const T=["Roma'nın en güçlü adamına ihanet edildi. Elinde hainlerin bütün mektupları vardı. Okumadan yaktı.",
"Marcus Aurelius, MS 161'de Roma'nın imparatoru oldu. Ama tahtın keyfini hiç süremedi.",
"İmparatorluğu bir veba kasıp kavuruyordu. Sınırlarda ise bitmeyen savaşlar vardı.",
"Sonra en güvendiği komutanlardan Avidius Kassius, kendini imparator ilan etti.",
"İsyan kısa sürdü. Kassius kendi askerleri tarafından öldürüldü. Marcus'a, isyanı destekleyenlerin mektupları getirildi.",
"Herkes intikam bekliyordu. Antik kaynaklara göre Marcus, mektupları okumadan ateşe attı.",
"Savaş çadırında her gece kendine notlar yazıyordu. Bu notlar bugün Kendime Düşünceler adıyla okunuyor.",
"Ve orada şöyle yazıyordu. En iyi intikam, sana kötülük yapan gibi olmamaktır.",
"Sen olsan o mektupları okur muydun? Yorumlara yaz."];
const END=58;
const MARCUS={robe:'#e8e2d4',cape:'#6b2a6b',laurel:true,beard:'short',hair:'#5a4030',skin:'#d9a77c'};
const Night=()=> <><rect width="1080" height="1920" fill="url(#skyN)"/><rect y={GROUND} width="1080" height="420" fill="#121829"/></>;
const FlyingLetters=({from,to,start=0,count=8,gap=10}:any)=>{const f=useCurrentFrame();return <>{Array.from({length:count}).map((_,i)=>{const t0=start+i*gap;const p=interpolate(f,[t0,t0+26],[0,1],{...cl,easing:Easing.in(Easing.quad)});
 if(f<t0) return null; const x=from[0]+(to[0]-from[0])*p, y=from[1]+(to[1]-from[1])*p-Math.sin(p*Math.PI)*260;
 return <Letter key={i} x={x} y={y} r={p*360+i*30} s={1.2-0.6*p} op={p<0.95?1:interpolate(p,[0.95,1],[1,0])}/>;})}</>;};
const S0=({n}:any)=>{const f=useCurrentFrame(); return <Stage n={n} zoom={[1.08,1]}><Night/><Column x={40}/><Column x={970}/>
 <ellipse cx="540" cy="1420" rx="420" ry="80" fill="url(#gold)" opacity=".5"/>
 <Fire x={660} y={1460} s={1.5+0.15*Math.sin(f/5)}/>
 <Person x={330} y={1480} s={2.7} {...MARCUS} arm="hold"/>
 <FlyingLetters from={[520,1270]} to={[660,1360]} start={10} count={10} gap={11}/>
 {Array.from({length:5}).map((_,i)=><Letter key={i} x={480+i*6} y={1290-i*8} r={-10+i*4} s={1.1}/>)}
</Stage>;};
const S1=({n}:any)=>{const f=useCurrentFrame();const a=sp(f,8);return <Stage n={n} zoom={[1,1.1]}><rect width="1080" height="1920" fill="url(#skyD)"/>
 <Column x={60} y={500} h={1000}/><Column x={950} y={500} h={1000}/>
 <rect x="300" y={GROUND} width="480" height="420" fill="#7a1f1f"/><rect y={GROUND} width="1080" height="12" fill="#2a2030"/>
 <path d="M360 1500 V1080 Q540 980 720 1080 V1500Z" fill="#c9a24a" opacity=".85"/>
 <ellipse cx="540" cy="1150" rx="330" ry="420" fill="url(#gold)"/>
 <Person x={540} y={1480} s={3} {...MARCUS} arm="down"/>
 <g opacity={a} transform={`translate(0,${(1-a)*40})`}><Label x={540} y={560} text="MS 161" fs={150}/><Label x={540} y={650} text="ROMA İMPARATORU" fs={60} color={CREAM}/></g>
</Stage>;};
const S2=({n}:any)=>{const f=useCurrentFrame();const a=sp(f,6),b=sp(f,70);return <Stage n={n} zoom={[1.05,1]}><rect width="1080" height="1920" fill="url(#skyR)"/>
 <path d="M0 1150 Q300 1060 540 1110 T1080 1080 V1920 H0Z" fill="#2a1418"/><rect y={GROUND} width="1080" height="420" fill="#1a0e12"/>
 {[0,1,2].map(i=><Person key={i} x={140+i*170} y={1490} s={1.5} rot={-90} robe="#6a5a50" hair="#2a1e14" face="sleep" dim={0.85}/>)}
 {Array.from({length:7}).map((_,i)=>{const x=((640+i*80+f*1.2)%560)+520;return <Person key={'s'+i} x={x} y={1130} s={0.9} helmet robe="#5a2a2a" cape="#3a1414" dim={0.7}/>;})}
 <Person x={540} y={1480} s={2.4} {...MARCUS} face="sad"/>
 <g opacity={a}><rect x="80" y="470" width="300" height="120" rx="20" fill="#8a1e1e"/><Label x={230} y={560} text="VEBA" fs={90} color={CREAM}/></g>
 <g opacity={b}><rect x="700" y="470" width="320" height="120" rx="20" fill={STONE_D}/><Label x={860} y={560} text="SAVAŞ" fs={90} color={CREAM}/></g>
</Stage>;};
const STONE_D='#2a3350';
const S3=({n}:any)=>{const f=useCurrentFrame();const c=sp(f,45,9);const b=sp(f,70);return <Stage n={n} zoom={[1,1.12]} origin="50% 70%"><rect width="1080" height="1920" fill="url(#skyR)"/>
 <rect y={GROUND} width="1080" height="420" fill="#1a0e12"/>
 {[0,1,2,3].map(i=><Person key={i} x={120+i*280} y={1250} s={1} helmet robe="#5a2a2a" cape="#3a1414" dim={0.5}/>)}
 <ellipse cx="540" cy="1150" rx="360" ry="450" fill="url(#redg)"/>
 <Person x={540} y={1480} s={3} helmet cape="#a8322a" robe="#b08a3e" skin="#c99872" arm="up" face="angry"/>
 <g transform={`translate(540,${1480-3*204}) scale(${c})`}><path d="M-60 -10 L-60 -70 L-30 -40 L0 -80 L30 -40 L60 -70 L60 -10Z" fill={GOLD}/></g>
 <Label x={540} y={520} text="AVİDİUS KASSİUS" fs={84}/>
 <Bubble x={560} y={720} text="İMPARATOR BENİM!" s={b} fs={52}/>
</Stage>;};
const S4=({n}:any)=>{const f=useCurrentFrame();const fall=interpolate(f,[15,45],[0,82],{...cl,easing:Easing.in(Easing.quad)});const o1=interpolate(f,[95,115],[1,0],cl);const o2=interpolate(f,[105,125],[0,1],cl);
 const walk=interpolate(f,[120,190],[1250,720],{...cl,easing:Easing.out(Easing.quad)});
 return <Stage n={n} zoom={[1,1.05]}><Night/>
 <g opacity={o1}><Person x={540} y={1480} s={3} helmet cape="#a8322a" robe="#b08a3e" skin="#c99872" rot={fall} face="sleep" dim={1-fall/200}/>
  <Label x={540} y={560} text="İSYAN BİTTİ" fs={110} color={CREAM} op={interpolate(f,[40,55],[0,1],cl)}/></g>
 <g opacity={o2}><Column x={40}/><Column x={970}/>
  <Person x={300} y={1480} s={2.7} {...MARCUS}/>
  <Person x={walk} y={1480} s={2.4} flip helmet robe="#7a5a3a" cape="#5a2a2a" arm="hold"/>
  <g transform={`translate(${walk-150},1330)`}><rect x="-80" y="-60" width="160" height="110" rx="10" fill="#6a4420" stroke={GOLD} strokeWidth="5"/>
   {[0,1,2,3].map(i=><Letter key={i} x={-40+i*26} y={-70-i*6} r={-15+i*10} s={0.8}/>)}</g>
  <Label x={540} y={560} text="HAİNLERİN MEKTUPLARI" fs={72} op={interpolate(f,[150,170],[0,1],cl)}/></g>
</Stage>;};
const S5=({n}:any)=>{const f=useCurrentFrame();const b1=sp(f,5),b2=sp(f,20);const throwAt=105;
 return <Stage n={n} zoom={[1.05,1]}><Night/><Column x={40}/><Column x={970}/>
 <Fire x={700} y={1460} s={1.5+interpolate(f,[throwAt+20,throwAt+60],[0,0.5],cl)+0.12*Math.sin(f/5)}/>
 <Person x={330} y={1480} s={2.7} {...MARCUS} arm={f>throwAt?'point':'hold'}/>
 {f<=throwAt+10 && Array.from({length:4}).map((_,i)=><Letter key={i} x={500+i*5} y={1290-i*8} r={-10+i*4} s={1.1}/>)}
 <FlyingLetters from={[560,1260]} to={[700,1350]} start={throwAt} count={10} gap={6}/>
 <g opacity={interpolate(f,[throwAt-10,throwAt+5],[1,0],cl)}>
  {[0,1,2,3,4,5].map(i=><Person key={i} x={80+i*190} y={1900} s={1.6} robe={['#5b7aa6','#a6655b','#7a8a5b','#8a6ba6','#a68a5b','#5ba69a'][i]} face="angry" flip={i>2}/>)}
  <Bubble x={300} y={1080} text="İNTİKAM!" s={b1} fs={60}/><Bubble x={760} y={980} text="CEZALANDIR!" s={b2} fs={56}/></g>
 <Label x={540} y={560} text="OKUMADAN YAKTI" fs={120} op={interpolate(f,[throwAt+30,throwAt+45],[0,1],cl)}/>
</Stage>;};
const Tent=({n,z=[1,1.08]}:any)=>{const f=useCurrentFrame();const glow=0.5+0.12*Math.sin(f/7);return <Stage n={n} zoom={z}><rect width="1080" height="1920" fill="#0a0d18"/>
 <path d="M60 1500 L540 520 L1020 1500Z" fill="#3a2a1e"/><path d="M540 520 L540 1500" stroke="#2a1e14" strokeWidth="6"/><path d="M200 1500 L540 520 L880 1500Z" fill="#4a3424" opacity=".6"/>
 <ellipse cx="640" cy="1280" rx="360" ry="300" fill="url(#gold)" opacity={glow}/>
 <rect x="560" y="1330" width="320" height="24" fill="#6a4420"/><rect x="600" y="1354" width="18" height="146" fill="#6a4420"/><rect x="820" y="1354" width="18" height="146" fill="#6a4420"/>
 <rect x="770" y="1260" width="20" height="70" fill="#efe2c4"/><path d={`M780 ${1250+Math.sin(f/4)*3} q-10 -20 0 -40 q10 20 0 40z`} fill="#ffd27a"/>
 <rect x="620" y="1312" width="120" height="18" rx="4" fill="#efe2c4"/>
 <Person x={440} y={1480} s={2.6} {...MARCUS} arm="hold"/>
</Stage>;};
const S6=({n}:any)=>{const f=useCurrentFrame();const a=sp(f,40);return <AbsoluteFill><Tent n={n}/>
 <AbsoluteFill style={{opacity:a}}><div style={{position:'absolute',top:380,width:'100%',textAlign:'center'}}>
  <div style={{fontFamily:A,fontSize:92,color:GOLD,textShadow:'0 6px 24px #000'}}>KENDİME</div><div style={{fontFamily:A,fontSize:92,color:GOLD,textShadow:'0 6px 24px #000'}}>DÜŞÜNCELER</div>
  <div style={{fontFamily:C,fontStyle:'italic',fontSize:50,color:CREAM}}>Marcus Aurelius</div></div></AbsoluteFill></AbsoluteFill>;};
const S7=({n}:any)=><AbsoluteFill><Tent n={n} z={[1.08,1.15]}/><BigQuote n={n} text="En iyi intikam, sana kötülük yapan gibi olmamaktır." by="MARCUS AURELIUS"/></AbsoluteFill>;
const S8=({n}:any)=>{const f=useCurrentFrame();const a=sp(f,3,9);return <AbsoluteFill><Stage n={n} zoom={[1,1.06]}><Night/><Fire x={540} y={1460} s={1.7}/>
 {Array.from({length:6}).map((_,i)=><Letter key={i} x={380+i*65} y={1260-((f*2+i*40)%200)} r={i*40+f*3} s={1} op={0.8}/>)}</Stage>
 <div style={{position:'absolute',top:330,width:'100%',textAlign:'center',transform:`scale(${a})`}}>
  <div style={{fontFamily:A,fontSize:118,lineHeight:1.05,color:CREAM,textShadow:'0 6px 24px #000'}}>SEN OLSAN</div>
  <div style={{fontFamily:A,fontSize:118,lineHeight:1.05,color:GOLD,textShadow:'0 6px 24px #000'}}>OKUR MUYDUN?</div></div></AbsoluteFill>;};
const CAPS=makeCaps(L,T);
export const Marcus=()=>{const {durationInFrames}=useVideoConfig();
 return <AbsoluteFill style={{background:NAVY}}>
  <Scenes list={[[0,S0],[L[1][0],S1],[L[2][0],S2],[L[3][0],S3],[L[4][0],S4],[L[5][0],S5],[L[6][0],S6],[L[7][0],S7],[L[8][0],S8]]} end={END}/>
  <Sequence from={0} durationInFrames={110}><Hook n={110} lines={[["ROMA İMPARATORU",CREAM,96],["HAİNLERİN MEKTUPLARINI",CREAM,80],["OKUMADAN YAKTI",GOLD,132]]}/></Sequence>
  <Captions caps={CAPS.filter(c=>!(c.t>=L[7][0]+1.2&&c.t<L[8][0]))}/>
  <Audio src={staticFile('m1/voice.mp3')}/>
  <Chrome durationInFrames={durationInFrames}/>
 </AbsoluteFill>;};
