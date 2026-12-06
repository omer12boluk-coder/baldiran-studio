import {AbsoluteFill} from 'remotion';

// Kanal profil taslağı (800×800, kodla, kredisiz).
// Ömer'in 4 örneğinden (Portal, Shockvoice, Multiplayer, Evrim Ağacı) çıkan ortak dil:
// kalın renkli halka çerçeve + içinde konuyu anlatan TEK sade işaret + tek güçlü renk.
// Fikir: soru işareti ("sorgulayarak") — noktası bir zehir damlası (baldıran).
const RED='#d6322b', CR='#f3ece0', DARK='#0b0b0d';

const Mark=({c}:{c:string})=><g>
 <path d="M292 318 C292 214 360 168 404 168 C470 168 516 214 516 282 C516 352 470 380 434 404 C412 420 404 438 404 470 V498"
  fill="none" stroke={c} strokeWidth={74} strokeLinecap="round" strokeLinejoin="round"/>
 <path d="M404 548 C428 584 446 612 446 636 A42 42 0 0 1 362 636 C362 612 380 584 404 548 Z" fill={c}/>
</g>;

export const Profil=({k='1'}:{k?:string})=>{
 const dark=k==='2';const bg=dark?DARK:CR;const mark=dark?CR:RED;
 return <AbsoluteFill style={{background:dark?'#000':'#000'}}>
  <svg viewBox="0 0 800 800" width={800} height={800}>
   <circle cx={400} cy={400} r={400} fill={RED}/>
   <circle cx={400} cy={400} r={330} fill={bg}/>
   <g transform="translate(0,-4)"><Mark c={mark}/></g>
  </svg>
 </AbsoluteFill>;};
