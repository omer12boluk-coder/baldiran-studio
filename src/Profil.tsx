import {AbsoluteFill} from 'remotion';

// Kanal profil sembolü taslakları (800×800, kodla çizim, kredi yok).
// Ömer'in örnekleri: tek, sade, parlayan sembol (Portal halkası, Shockvoice çiçeği).
const G='#e8bf6a';
const glow={filter:`drop-shadow(0 0 10px ${G}) drop-shadow(0 0 30px rgba(232,191,106,.55))`};
const rays=(n:number,spread:number,len:number)=>Array.from({length:n},(_,i)=>{const a=(-90-spread/2+spread*i/(n-1))*Math.PI/180;return [Math.cos(a)*len,Math.sin(a)*len];});
// A: baldıran çiçeği (şemsiye): bir noktadan açılan ışınlar, uçlarında küçük şemsiyeler
const Umbel=()=><g transform="translate(400,560)" stroke={G} fill="none" strokeWidth={9} strokeLinecap="round">
 <line x1={0} y1={0} x2={0} y2={190}/>
 {rays(7,120,300).map(([x,y],i)=><g key={i}><line x1={0} y1={0} x2={x} y2={y}/>
   {rays(5,140,58).map(([a,b],j)=><g key={j}><line x1={x} y1={y} x2={x+a} y2={y+b} strokeWidth={5}/><circle cx={x+a} cy={y+b} r={9} fill={G} stroke="none"/></g>)}</g>)}
</g>;
// B: kâse + düşen tek damla
const Cup=()=><g stroke={G} fill="none" strokeWidth={12} strokeLinecap="round" strokeLinejoin="round">
 <path d="M190 360 H610 Q600 520 470 560 L470 610 Q470 640 530 650 H270 Q330 640 330 610 L330 560 Q200 520 190 360 Z"/>
 <path d="M400 170 Q440 230 440 262 A40 40 0 0 1 360 262 Q360 230 400 170 Z" fill={G} stroke="none"/>
</g>;
// C: baldıran gülü: merkezden 12 şemsiye, pusula gibi dairesel
const Rose=()=><g transform="translate(400,400)" stroke={G} fill="none" strokeWidth={7} strokeLinecap="round">
 {Array.from({length:12},(_,i)=><g key={i} transform={`rotate(${i*30})`}>
  <line x1={0} y1={0} x2={0} y2={-240}/>
  {rays(5,110,70).map(([a,b],j)=><g key={j}><line x1={0} y1={-240} x2={a} y2={-240+b} strokeWidth={4}/><circle cx={a} cy={-240+b} r={7} fill={G} stroke="none"/></g>)}
 </g>)}
 <circle r={26} fill={G} stroke="none"/>
</g>;
export const Profil=({k='A'}:{k?:string})=><AbsoluteFill style={{background:'radial-gradient(circle at 50% 45%, #15182a, #05060b 70%)'}}>
 <svg viewBox="0 0 800 800" width={800} height={800} style={glow}>{k==='A'?<Umbel/>:k==='B'?<Cup/>:<Rose/>}</svg>
</AbsoluteFill>;
