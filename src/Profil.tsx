import {AbsoluteFill} from 'remotion';
import {C} from './kit';

// Kanal profil taslakları (800×800, kodla, kredisiz). Örnekler: Portal halkası, Shockvoice çiçeği — tek, dolu, parlayan şekil.
const GR='#7CFF6B'; // baldıran zehri yeşili
const CR='#efe6d4';
const glow=(c:string)=>({filter:`drop-shadow(0 0 14px ${c}) drop-shadow(0 0 42px ${c}88)`});
const BG=({c}:{c:string})=><AbsoluteFill style={{background:`radial-gradient(circle at 50% 48%, ${c}33, #050607 62%)`}}/>;

// 1 Logo: dolu kâse silueti + üstünde zehir damlası
const L1=()=><><BG c={GR}/><svg viewBox="0 0 800 800" width={800} height={800} style={{position:'absolute',...glow(GR)}}>
 <path d="M170 350 H630 C620 480 540 545 455 560 V600 C455 625 500 640 560 648 V668 H240 V648 C300 640 345 625 345 600 V560 C260 545 180 480 170 350 Z" fill={GR}/>
 <path d="M400 130 C440 190 462 228 462 262 A62 62 0 0 1 338 262 C338 228 360 190 400 130 Z" fill={GR}/>
</svg></>;

// 2 Monogram: büyük serif B + köşede yeşil damla
const L2=()=><><AbsoluteFill style={{background:'#060606'}}/>
 <div style={{position:'absolute',inset:0,display:'flex',alignItems:'center',justifyContent:'center',fontFamily:C,fontWeight:700,fontSize:620,lineHeight:1,color:CR,paddingBottom:40}}>B</div>
 <svg viewBox="0 0 800 800" width={800} height={800} style={{position:'absolute',...glow(GR)}}>
  <path d="M590 175 C612 208 624 229 624 248 A34 34 0 0 1 556 248 C556 229 568 208 590 175 Z" fill={GR}/>
 </svg></>;

// 3 Siluet: sağa bakan sakallı filozof profili (kel kafa, basık burun, gür sakal)
const L3=()=><><BG c={GR}/><svg viewBox="0 0 800 800" width={800} height={800} style={{position:'absolute'}}>
 <path d="M300 690 C290 640 270 600 250 560 C225 510 215 455 222 400 C230 330 265 250 330 205 C390 165 470 160 530 190
  C575 212 600 250 606 300 C609 322 606 340 600 352 L630 410 C636 422 630 430 618 432 L600 434 C606 446 606 456 596 462
  C604 470 602 482 592 488 C596 506 590 520 576 526 C600 560 606 600 590 640 C578 668 552 688 520 696 C470 708 420 700 380 690 Z"
  fill={CR} style={glow(GR)}/>
</svg></>;

// 4 Logo: dolu baldıran şemsiyesi — kalın ışınlar, uçta dolu yuvarlaklar
const L4=()=>{const n=7;return <><BG c={GR}/><svg viewBox="0 0 800 800" width={800} height={800} style={{position:'absolute',...glow(GR)}}>
 <g transform="translate(400,600)" fill={GR} stroke={GR} strokeLinecap="round">
  <line x1={0} y1={0} x2={0} y2={150} strokeWidth={30}/>
  {Array.from({length:n},(_,i)=>{const a=(-150+120*i/(n-1))*Math.PI/180;const x=Math.cos(a)*330,y=Math.sin(a)*330;
   return <g key={i}><line x1={0} y1={0} x2={x} y2={y} strokeWidth={22}/><circle cx={x} cy={y} r={46} stroke="none"/></g>;})}
  <circle r={30} stroke="none"/>
 </g></svg></>;};

export const Profil=({k='1'}:{k?:string})=><AbsoluteFill>{k==='1'?<L1/>:k==='2'?<L2/>:k==='3'?<L3/>:<L4/>}</AbsoluteFill>;
