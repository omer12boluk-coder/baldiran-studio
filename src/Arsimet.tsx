import {AbsoluteFill, Audio, Img, interpolate, Sequence, staticFile, useCurrentFrame, useVideoConfig, Easing} from 'remotion';
import {GOLD,CREAM,NAVY,FPS,cl,makeCaps,Captions,Chrome,Scenes} from './kit';
import {INK,RED2,SAND,SAND2,GridBg,Polaroid,Card,Title2,Bubble2,Person2,SandGeometry} from './kit2';

// Ses: public/ar1/voice.mp3 (vidIQ Doga, 6 Ara 2026). [başlangıç, süre]
const L=[[0,3.553],[3.553,6.844],[10.397,5.146],[15.543,6.348],[21.891,2.769],[24.660,6.766],[31.425,1.802],[33.228,8.829],[42.057,5.799]];
const T=["Asker kılıcını çekti. O başını kaldırmadı.",
"Milattan önce 212, Sirakuza. Romalılar iki yıllık kuşatmadan sonra şehre girmişti.",
"Şehrin en ünlü adamı ise sokakta, kumun üstüne çizdiği çemberlere eğilmişti.",
"Bu adam Arşimet'ti. Roma gemilerini yıllarca kendi icat ettiği makinelerle uzak tutmuştu.",
"Bir asker yaklaştı ve onu çağırdı.",
"Birçok anlatıma göre Arşimet başını bile kaldırmadan tek bir cümle söyledi: Çemberlerimi bozma.",
"Asker kılıcını indirdi.",
"Roma komutanı Marcellus, onun sağ yakalanmasını emretmişti. Ama dünyanın en büyük zihinlerinden biri, bir çizimin başında öldü.",
"Peki sen, ölüm kapıdayken bile bırakamayacağın kadar neye dalarsın? Yorumlara yaz."];
const END=48.4;
const fr=(s:number)=>Math.round(s*FPS);

// Kum zemini + çizim + iki karakter (kanca, "bozma" ve kılıç sahneleri ortak)
const Courtyard=({n,p,broken=0,pose='sword',bubble=false,zoom=[1,1.08]}:{n:number;p:number;broken?:number;pose?:'sword'|'swordDown';bubble?:boolean;zoom?:number[]})=>{
 const f=useCurrentFrame();const z=interpolate(f,[0,n],zoom,cl);const bs=interpolate(f,[10,22],[0,1],{...cl,easing:Easing.out(Easing.back(2))});
 return <AbsoluteFill style={{transform:`scale(${z})`,transformOrigin:'50% 75%'}}>
  <GridBg/>
  <svg viewBox="0 0 1080 1920" width={1080} height={1920} style={{position:'absolute'}}>
   <path d="M0 1500 Q540 1460 1080 1500 V1920 H0Z" fill={SAND} stroke={INK} strokeWidth="7"/>
   {[0,1,2,3,4].map(i=><path key={i} d={`M${80+i*210} ${1560+(i%2)*90} q30 -8 60 0`} stroke={SAND2} strokeWidth="6" fill="none" strokeLinecap="round"/>)}
   <g transform="translate(560,1760) scale(1,0.34) translate(-560,-1760)"><SandGeometry cx={560} cy={1760} r={260} p={p} broken={broken} color="#5a3416"/></g>
   <Person2 x={360} y={1730} s={1.6} kind="arsimet" pose="draw" face="focus"/>
   <Person2 x={840} y={1640} s={1.5} kind="asker" pose={pose} face="angry" flip/>
   {bubble&&<Bubble2 x={420} y={930} text="ÇEMBERLERİMİ BOZMA!" s={bs} fs={60}/>}
  </svg>
 </AbsoluteFill>;};

const S0=({n}:any)=>{const f=useCurrentFrame();const p=interpolate(f,[0,n],[0.15,0.7],cl);
 return <AbsoluteFill><Courtyard n={n} p={p} zoom={[1.12,1.02]}/>
  <Title2 y={230} lines={[["ASKER KILICINI ÇEKTİ",CREAM,96],["O BAŞINI",GOLD,140],["KALDIRMADI",GOLD,140]]}/></AbsoluteFill>;};

const S1=({n}:any)=><AbsoluteFill><GridBg/>
 <Polaroid src={staticFile('ar1/kusatma.jpg')} x={150} y={300} w={780} h={640} rot={-3} label="SİRAKUZA" enter={2} n={n}/>
 <Card x={540} y={1360} parts={[["MÖ 212",RED2],[" · ROMA KUŞATMASI"]]} fs={58} enter={30} rot={-1}/>
 <div style={{position:'absolute',left:0,right:0,top:1365}}/></AbsoluteFill>;

const S2=({n}:any)=>{const f=useCurrentFrame();const z=interpolate(f,[0,n],[1.04,1.16],cl);const p=interpolate(f,[10,n-10],[0,1],cl);
 return <AbsoluteFill style={{background:INK}}>
  <AbsoluteFill style={{transform:`scale(${z})`,transformOrigin:'55% 80%'}}>
   <Img src={staticFile('ar1/cizim.jpg')} style={{width:1080,height:1920,objectFit:'cover'}}/>
   <svg viewBox="0 0 1080 1920" width={1080} height={1920} style={{position:'absolute',left:0,top:0}}>
    <g transform="translate(590,1600) scale(1,0.29) translate(-590,-1600)"><SandGeometry cx={590} cy={1600} r={410} p={p}/></g></svg>
  </AbsoluteFill>
  <AbsoluteFill style={{background:'linear-gradient(rgba(14,18,32,.55), rgba(14,18,32,0) 30%)'}}/>
  <Card x={540} y={250} parts={[["ŞEHİR DÜŞERKEN "],["O ÇİZİYORDU",RED2]]} fs={58} enter={20} rot={-2}/>
 </AbsoluteFill>;};

const S3=({n}:any)=>{const f=useCurrentFrame();return <AbsoluteFill><GridBg/>
 <Polaroid src={staticFile('ar1/pence.jpg')} x={170} y={330} w={760} h={640} rot={3} label="ARŞİMET'İN PENÇESİ" enter={60} n={n}/>
 <Card x={540} y={170} parts={[["ARŞİMET",GOLD]]} fs={120} enter={2} bg={NAVY}/>
 <Card x={540} y={1380} parts={[["MATEMATİKÇİ · MUCİT"]]} fs={54} enter={90} rot={1}/>
</AbsoluteFill>;};

const S4=({n}:any)=>{const f=useCurrentFrame();const z=interpolate(f,[0,n],[1.18,1.04],{...cl,easing:Easing.out(Easing.quad)});
 return <AbsoluteFill style={{background:INK}}><AbsoluteFill style={{transform:`scale(${z})`,transformOrigin:'50% 40%'}}>
  <Img src={staticFile('ar1/asker.jpg')} style={{width:1080,height:1920,objectFit:'cover'}}/></AbsoluteFill>
  <AbsoluteFill style={{background:'radial-gradient(ellipse at 50% 40%, rgba(0,0,0,0) 45%, rgba(0,0,0,.6) 100%)'}}/></AbsoluteFill>;};

const S5=({n}:any)=><Courtyard n={n} p={0.8} bubble zoom={[1,1.1]}/>;

const S6=({n}:any)=>{const f=useCurrentFrame();const dark=interpolate(f,[8,14],[0,0.88],cl);const br=interpolate(f,[10,n],[0,1],cl);
 const shake=f>=10&&f<22?Math.sin(f*2.5)*14*(1-(f-10)/12):0;
 return <AbsoluteFill style={{transform:`translate(${shake}px,0)`}}><Courtyard n={n} p={0.8} broken={br} pose={f<9?'sword':'swordDown'} zoom={[1.1,1.14]}/>
  <AbsoluteFill style={{background:'#000',opacity:dark}}/></AbsoluteFill>;};

const S7=({n}:any)=>{const f=useCurrentFrame();const strike=interpolate(f,[fr(3.6),fr(4.2)],[0,1],cl);
 return <AbsoluteFill><GridBg/>
  <svg viewBox="0 0 1080 1920" width={1080} height={1920} style={{position:'absolute'}}>
   <g opacity={0.35} transform="translate(540,1760) scale(1,0.34) translate(-540,-1760)"><SandGeometry cx={540} cy={1760} r={300} p={1} broken={1}/></g>
   <Person2 x={540} y={1840} s={1.45} kind="marcellus" pose="point" face="shock"/>
  </svg>
  <Card x={540} y={240} parts={[["MARCELLUS'UN EMRİ",GOLD]]} fs={70} enter={4} bg={NAVY}/>
  <div style={{position:'absolute',left:0,right:0,top:400}}>
   <Card x={540} y={0} parts={[["\"SAĞ YAKALAYIN\""]]} fs={84} enter={22} rot={-2}/>
   <div style={{position:'absolute',left:170,top:66,height:16,width:740*strike,background:RED2,border:`4px solid ${INK}`,borderRadius:8,transform:'rotate(-6deg)'}}/>
  </div>
  <Card x={540} y={620} parts={[["BİR ÇİZİMİN BAŞINDA ",CREAM],["ÖLDÜ",RED2]]} fs={62} enter={fr(5.2)} bg={NAVY} rot={1}/>
 </AbsoluteFill>;};

const S8=({n}:any)=><AbsoluteFill><GridBg/>
 <svg viewBox="0 0 1080 1920" width={1080} height={1920} style={{position:'absolute'}}>
  <g transform="translate(540,1500) scale(1,0.34) translate(-540,-1500)"><SandGeometry cx={540} cy={1500} r={330} p={interpolate(useCurrentFrame(),[0,n],[0,1],cl)}/></g></svg>
 <Title2 y={330} lines={[["ÖLÜM KAPIDAYKEN",CREAM,104],["NEYE",GOLD,150],["DALARSIN?",GOLD,150]]}/>
 <Card x={540} y={1430} parts={[["YORUMLARA YAZ 👇"]]} fs={60} enter={fr(3.4)} rot={-1}/>
</AbsoluteFill>;

const CAPS=makeCaps(L,T);
export const ARS_FRAMES=fr(END);
export const Arsimet=()=>{const {durationInFrames}=useVideoConfig();
 return <AbsoluteFill style={{background:NAVY}}>
  <Scenes list={[[0,S0],[L[1][0],S1],[L[2][0],S2],[L[3][0],S3],[L[4][0],S4],[L[5][0],S5],[L[6][0],S6],[L[7][0],S7],[L[8][0],S8]]} end={END}/>
  <Captions caps={CAPS.filter(c=>c.t>=L[1][0]-0.01)}/>
  <Audio src={staticFile('ar1/voice.mp3')}/>
  <Chrome durationInFrames={durationInFrames}/>
 </AbsoluteFill>;};
