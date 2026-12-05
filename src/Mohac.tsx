import {AbsoluteFill, Audio, Img, interpolate, Sequence, staticFile, useCurrentFrame, useVideoConfig, Easing} from 'remotion';
import {A,C,GOLD,CREAM,NAVY,cl,Label,Stage,makeCaps,Captions,Hook,Chrome,Scenes,sp} from './kit';
const L=[[0,2.508],[2.508,7.967],[10.475,5.068],[15.543,6.609],[22.152,3.396],[25.548,5.146],[30.694,6.687]];
const T=["İki saatte bir krallık yok oldu.",
"Yıl 1526, Mohaç Ovası. Kanuni Sultan Süleyman'ın ordusu, Macar Kralı Layoş'un karşısında.",
"Macar şövalyeleri ağır zırhlarıyla Osmanlı ordusunun ortasına hücum etti.",
"Birçok anlatıma göre Osmanlı önsafları çekilir gibi yaptı ve şövalyeleri topların önüne çekti.",
"Toplar ve yeniçeri tüfekleri aynı anda ateş açtı.",
"Savaş yaklaşık iki saat sürdü. Kral, kaçarken bir derede boğuldu.",
"Macaristan'ın kapıları Osmanlı'ya açıldı. Sence bu zaferin asıl sırrı neydi? Yorumlara yaz."];
const END=38.4;
const OTT='#b8341f', HUN='#3a6ab0';
const lim=(s:number,v:number)=>{const m=(s-1)/(2*s)*100-0.3;return Math.max(-m,Math.min(m,v));};
const Pic=({src,n,kb,shake=0}:any)=>{const f=useCurrentFrame();const p=interpolate(f,[0,n],[0,1],{...cl,easing:Easing.inOut(Easing.quad)});
 const s=kb[0]+(kb[3]-kb[0])*p;const x=lim(s,kb[1]+(kb[4]-kb[1])*p),y=lim(s,kb[2]+(kb[5]-kb[2])*p);const sx=shake?Math.sin(f*2.7)*shake:0,sy=shake?Math.cos(f*3.3)*shake:0;
 return <AbsoluteFill><Img src={staticFile(`mo/${src}.jpg`)} style={{width:'100%',height:'100%',objectFit:'cover',transform:`translate(${sx}px,${sy}px) scale(${s}) translate(${x}%,${y}%)`}}/></AbsoluteFill>;};
const Medal=({x,y,r=110,who,color,op=1,s=1,label,top=false}:any)=> <g transform={`translate(${x},${y}) scale(${s})`} opacity={op}>
 <defs><clipPath id={`c-${who}`}><circle r={r}/></clipPath></defs>
 <circle r={r+12} fill={color}/><image href={staticFile(`mo/m_${who}.jpg`)} x={-r} y={-r} width={r*2} height={r*2} clipPath={`url(#c-${who})`}/>
 <circle r={r+6} fill="none" stroke={GOLD} strokeWidth="6"/>
 {label && <text y={top?-r-34:r+70} textAnchor="middle" fontFamily={A} fontSize="46" fill={CREAM} stroke="rgba(0,0,0,.6)" strokeWidth="6" style={{paintOrder:'stroke'}}>{label}</text>}</g>;
// schematic map (not to scale)
const P={ist:[900,1420],bel:[640,1060],moh:[470,800],bud:[420,520]};
const Danube="M300 300 Q400 420 420 520 Q450 660 470 800 Q520 940 640 1060 Q820 1150 1080 1120";
const MapBase=()=> <><rect width="1080" height="1920" fill="#101626"/>
 <path d="M0 0 H1080 V1920 H0Z" fill="#1a2238"/>
 <path d="M960 1300 Q1000 1500 1080 1560 V1920 H700 Q760 1700 820 1600Z" fill="#0b1020" opacity=".9"/>
 <path d={Danube} stroke="#4a7ab0" strokeWidth="14" fill="none" opacity=".8" strokeLinecap="round"/>
 <text x="560" y="990" fontFamily={C} fontStyle="italic" fontSize="40" fill="#6a9ad0" transform="rotate(38 560 990)">Tuna</text>
 {Object.entries({İSTANBUL:P.ist,BELGRAD:P.bel,MOHAÇ:P.moh,BUDİN:P.bud}).map(([k,[x,y]])=><g key={k}><circle cx={x} cy={y} r="14" fill={CREAM}/><text x={k==='İSTANBUL'?x-26:x+26} y={y+12} textAnchor={k==='İSTANBUL'?'end':'start'} fontFamily={A} fontSize="40" fill={CREAM} letterSpacing="3">{k}</text></g>)}
 <text x="40" y="1880" fontFamily={C} fontStyle="italic" fontSize="28" fill="#6a7090">temsili harita</text></>;
const S0=({n}:any)=> <Pic src="3" n={n} kb={[1.35,0,4,1.12,0,0]}/>;
const S1=({n}:any)=>{const f=useCurrentFrame();const path="M900 1420 Q800 1250 640 1060 Q540 930 470 800";const len=820;const p=interpolate(f,[10,110],[0,1],{...cl,easing:Easing.inOut(Easing.quad)});
 const ms=sp(f,Math.round((4.3-2.5)*30)),ml=sp(f,Math.round((8.0-2.5)*30));
 const ox=interpolate(p,[0,0.5,1],[900,640,470]),oy=interpolate(p,[0,0.5,1],[1420,1060,820]);
 return <Stage n={n} zoom={[1,1.05]} origin="45% 45%"><MapBase/>
 <path d={path} stroke={OTT} strokeWidth="12" fill="none" strokeDasharray={`${len}`} strokeDashoffset={len*(1-p)} strokeLinecap="round"/>
 <circle cx={ox} cy={oy} r="26" fill={OTT} stroke={GOLD} strokeWidth="5"/>
 <circle cx={P.bud[0]+40} cy={P.bud[1]+150} r={26*ml} fill={HUN} stroke={CREAM} strokeWidth="5"/>
 <Label x={540} y={240} text="1526 · MOHAÇ" fs={110}/>
 <Medal x={290} y={1540} who="sul" color={OTT} s={ms} op={ms} label="KANUNİ SULTAN SÜLEYMAN" top/>
 <Medal x={250} y={330} who="laj" color={HUN} s={ml} op={ml} label="KRAL LAYOŞ"/>
 <Label x={720} y={700} text="VS" fs={90} color={CREAM} op={ml}/>
</Stage>;};
const S2=({n}:any)=>{const f=useCurrentFrame();const a=sp(f,15);return <AbsoluteFill><Pic src="3" n={n} kb={[1.05,0,0,1.3,0,4]}/>
 <svg viewBox="0 0 1080 1920" style={{position:'absolute',inset:0}}><g opacity={a}><Label x={540} y={300} text="AĞIR SÜVARİ HÜCUMU" fs={88}/></g></svg></AbsoluteFill>;};
const Block=({x,y,w=150,h=70,c,icon=''}:any)=> <g transform={`translate(${x},${y})`}><rect x={-w/2} y={-h/2} width={w} height={h} rx="8" fill={c} stroke="rgba(0,0,0,.4)" strokeWidth="4"/>
 {icon==='cross'&&<path d="M0 -24 V24 M-14 -8 H14" stroke={CREAM} strokeWidth="7"/>}{icon==='moon'&&<path d="M-6 -20 a20 20 0 1 0 0 40 a15 15 0 1 1 0 -40z" fill={CREAM}/>}</g>;
const S3=({n}:any)=>{const f=useCurrentFrame();const adv=interpolate(f,[0,170],[0,1],{...cl,easing:Easing.inOut(Easing.quad)});const split=interpolate(f,[40,110],[0,1],{...cl,easing:Easing.inOut(Easing.quad)});
 const reveal=interpolate(f,[80,120],[0,1],cl);const lab=sp(f,20);const FY=1320;
 return <Stage n={n} zoom={[1,1.04]}><rect width="1080" height="1920" fill="#3a4a2a"/><rect width="1080" height="1920" fill="#101626" opacity=".55"/>
 {[0,1,2,3,4].map(i=><Block key={'h'+i} x={180+i*180} y={560+adv*520} c={HUN} icon="cross"/>)}
 {[0,1,2].map(i=><Block key={'h2'+i} x={270+i*270} y={460+adv*520} c={HUN} icon="cross"/>)}
 {[0,1,2,3,4].map(i=>{const base=180+i*180;const dx=i<2?-split*170:i>2?split*170:0;const dy=i===2?split*90:0;const o=i===2?1-split*0.7:1;
   return <g key={'o'+i} opacity={o}><Block x={base+dx+(i===2?-split*0:0)} y={FY+dy} c={OTT} icon="moon"/></g>;})}
 <g opacity={reveal}>{[0,1,2,3,4,5,6].map(i=><g key={'c'+i}><circle cx={180+i*120} cy={FY+150} r="26" fill="#2a2a2a" stroke={GOLD} strokeWidth="4"/><rect x={170+i*120} y={FY+90} width="20" height="50" fill="#2a2a2a"/></g>)}
  <path d={`M150 ${FY+150} H930`} stroke="#777" strokeWidth="6" strokeDasharray="10 8"/>
  {[0,1,2,3,4,5].map(i=><Block key={'j'+i} x={200+i*136} y={FY+260} w={110} h={50} c="#d97a2a"/>)}
  <Label x={540} y={FY+360} text="TOPLAR + YENİÇERİLER" fs={50} color={CREAM}/></g>
 <defs><marker id="ar" markerWidth="6" markerHeight="6" refX="3" refY="3" orient="auto"><path d="M0 0 L6 3 L0 6Z" fill={CREAM}/></marker></defs>
 <path d={`M540 ${640+adv*520} V${760+adv*520}`} stroke={CREAM} strokeWidth="10" markerEnd="url(#ar)"/>
 <g opacity={lab}><Label x={540} y={250} text="SAHTE GERİ ÇEKİLME" fs={92}/><text x="540" y="320" textAnchor="middle" fontFamily={C} fontStyle="italic" fontSize="44" fill={CREAM}>birçok anlatıma göre</text></g>
 <Medal x={110} y={1790} r={58} who="sul" color={OTT}/><Medal x={970} y={420} r={58} who="laj" color={HUN}/>
</Stage>;};
const S4=({n}:any)=>{const f=useCurrentFrame();const flash=[6,16,26,40,52,66].some(t=>f>=t&&f<t+3)?0.55:0;
 return <AbsoluteFill><Pic src="4" n={n} kb={[1.25,0,-12,1.38,0,-14]} shake={6}/><AbsoluteFill style={{background:'#fff3d0',opacity:flash}}/>
 <svg viewBox="0 0 1080 1920" style={{position:'absolute',inset:0}}><Label x={540} y={300} text="ATEŞ!" fs={150} op={interpolate(f,[0,6],[0,1],cl)}/></svg></AbsoluteFill>;};
const S5=({n}:any)=>{const f=useCurrentFrame();const t=interpolate(f,[0,60],[0,1],cl);const sw=interpolate(f,[60,80],[1,0],cl);
 return <AbsoluteFill><Pic src="5" n={n} kb={[1.05,0,0,1.22,0,6]}/>
 <AbsoluteFill style={{opacity:sw,background:'rgba(10,13,24,.88)'}}><svg viewBox="0 0 1080 1920">
  <circle cx="540" cy="760" r="230" fill="none" stroke="#2a3350" strokeWidth="30"/>
  <circle cx="540" cy="760" r="230" fill="none" stroke={GOLD} strokeWidth="30" strokeDasharray={2*Math.PI*230} strokeDashoffset={2*Math.PI*230*(1-t)} transform="rotate(-90 540 760)"/>
  <text x="540" y="800" textAnchor="middle" fontFamily={A} fontSize="140" fill={CREAM}>~2 SAAT</text></svg></AbsoluteFill>
 <svg viewBox="0 0 1080 1920" style={{position:'absolute',inset:0}}><Medal x={540} y={420} r={100} who="laj" color="#444" op={interpolate(f,[70,90],[0,0.9],cl)}/></svg></AbsoluteFill>;};
const S6=({n}:any)=>{const f=useCurrentFrame();const fill=interpolate(f,[10,70],[0,0.55],cl);const q=sp(f,Math.round((33.6-30.7)*30),10);
 return <AbsoluteFill><Stage n={n} zoom={[1,1.05]}><MapBase/>
  <path d="M200 260 Q420 180 640 300 Q720 520 640 760 Q560 900 420 880 Q260 820 220 640 Q160 460 200 260Z" fill={OTT} opacity={fill} stroke={OTT} strokeWidth="6"/>
  <Label x={430} y={600} text="MACARİSTAN" fs={64} color={CREAM} op={1-q}/>
  <Medal x={300} y={1550} r={95} who="sul" color={OTT}/><Medal x={780} y={1550} r={95} who="laj" color="#444" op={0.7}/></Stage>
 <div style={{position:'absolute',top:300,width:'100%',textAlign:'center',transform:`scale(${q})`,opacity:q}}>
  <div style={{fontFamily:A,fontSize:104,lineHeight:1.05,color:CREAM,textShadow:'0 6px 24px #000'}}>SENCE ZAFERİN</div>
  <div style={{fontFamily:A,fontSize:116,lineHeight:1.05,color:GOLD,textShadow:'0 6px 24px #000'}}>SIRRI NEYDİ?</div></div></AbsoluteFill>;};
const CAPS=makeCaps(L,T);
export const Mohac=()=>{const {durationInFrames}=useVideoConfig();
 return <AbsoluteFill style={{background:NAVY}}>
  <Scenes list={[[0,S0],[L[1][0],S1],[L[2][0],S2],[L[3][0],S3],[L[4][0],S4],[L[5][0],S5],[L[6][0],S6]]} end={END}/>
  <Sequence from={0} durationInFrames={80}><Hook n={80} lines={[["2 SAATTE",GOLD,190],["YOK OLAN",CREAM,120],["KRALLIK",CREAM,120]]}/></Sequence>
  <Captions caps={CAPS.filter(c=>c.t>2.4)}/>
  <Audio src={staticFile('mo/voice.mp3')}/>
  <Chrome durationInFrames={durationInFrames}/>
 </AbsoluteFill>;};
