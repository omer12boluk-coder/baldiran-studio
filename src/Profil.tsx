import {AbsoluteFill} from 'remotion';

// Kanal profil taslağı (800×800, kodla, kredisiz).
// Örneklerden (Portal, Shockvoice, Multiplayer, Evrim Ağacı): halka + konuyu anlatan tek işaret + tek güçlü renk + ışık.
// Deneme 5: neon kırmızı halka, içinde baldıran çiçeği (şemsiye) — katmanlı ışıma.
const R='#ff3b30';
const rays=(n:number,spread:number,len:number)=>Array.from({length:n},(_,i)=>{const a=(-90-spread/2+spread*i/(n-1))*Math.PI/180;return [Math.cos(a)*len,Math.sin(a)*len] as const;});

const Emblem=({w=1}:{w?:number})=><g fill="none" stroke="currentColor" strokeLinecap="round" strokeLinejoin="round">
 <circle cx={400} cy={400} r={300} strokeWidth={34*w}/>
 <g transform="translate(400,470)">
  <line x1={0} y1={0} x2={0} y2={150} strokeWidth={26*w}/>
  {rays(7,130,215).map(([x,y],i)=><g key={i}>
   <line x1={0} y1={0} x2={x} y2={y} strokeWidth={16*w}/>
   <circle cx={x} cy={y} r={26} fill="currentColor" stroke="none"/>
  </g>)}
  <circle r={22} fill="currentColor" stroke="none"/>
 </g>
</g>;

export const Profil=()=><AbsoluteFill style={{background:'radial-gradient(circle at 50% 50%, #2a0605 0%, #0a0202 45%, #000 70%)'}}>
 {/* geniş ışıma */}
 <svg viewBox="0 0 800 800" width={800} height={800} style={{position:'absolute',color:R,filter:'blur(28px)',opacity:.9}}><Emblem w={1.6}/></svg>
 {/* yakın ışıma */}
 <svg viewBox="0 0 800 800" width={800} height={800} style={{position:'absolute',color:R,filter:'blur(8px)'}}><Emblem w={1.2}/></svg>
 {/* ana çizgi */}
 <svg viewBox="0 0 800 800" width={800} height={800} style={{position:'absolute',color:R}}><Emblem/></svg>
 {/* sıcak çekirdek (neon tüpün beyazımsı ortası) */}
 <svg viewBox="0 0 800 800" width={800} height={800} style={{position:'absolute',color:'#ffd9d2',opacity:.85}}><Emblem w={0.35}/></svg>
</AbsoluteFill>;
