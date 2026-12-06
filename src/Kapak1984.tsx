import {AbsoluteFill, Img, staticFile} from 'remotion';
import {C} from './kit';

// 1984 kapağı (1280×720). Görsel yazısız tablo tarzı (vidIQ). Altın kutu/çizgi yok (Ömer: slop).
// t: yazı denemesi — a/b daktilo (Special Elite), c klasik serif dik büyük harf.
const IMG:Record<number,string>={1:'k84/t1.jpg',2:'k84/t2.jpg',3:'k84/t3.jpg'};
const CR='#f1e9da';
const sh='0 2px 0 rgba(0,0,0,.85), 0 0 26px rgba(0,0,0,.95), 0 0 60px rgba(0,0,0,.6)';
const T:Record<string,{font:string;small:string;lines:[string,number][];ls:number}>={
 a:{font:'Special Elite',small:'1984',lines:[['BÜYÜK BİRADER',62]],ls:4},
 b:{font:'Special Elite',small:'1984',lines:[['BÜYÜK BİRADER',62],['SENİ İZLİYOR',36]],ls:4},
 c:{font:C,small:'1984',lines:[['BÜYÜK BİRADER',62]],ls:8},
};
export const Kapak1984=({v,t='a'}:{v:number;t?:string})=>{const s=T[t];
 if(t==='none') return <AbsoluteFill style={{background:'#000'}}>
  <Img src={staticFile(IMG[v])} style={{width:1280,height:720,objectFit:'cover',objectPosition:'50% 20%',transform:'scale(1.12)',transformOrigin:'50% 22%',filter:'contrast(1.08) saturate(1.05)'}}/>
  <AbsoluteFill style={{background:'radial-gradient(ellipse 75% 70% at 50% 35%, rgba(0,0,0,0) 55%, rgba(0,0,0,.55) 100%)'}}/>
 </AbsoluteFill>;
 // 1984 duvara boyanmış gibi (p) ya da sade krem (k)
 if(t==='p'||t==='k') return <AbsoluteFill style={{background:'#000'}}>
  <Img src={staticFile(IMG[v])} style={{width:1280,height:720,objectFit:'cover',objectPosition:'50% 20%',transform:'scale(1.12)',transformOrigin:'50% 22%',filter:'contrast(1.08) saturate(1.05)'}}/>
  <AbsoluteFill style={{background:'radial-gradient(ellipse 75% 70% at 50% 35%, rgba(0,0,0,0) 55%, rgba(0,0,0,.55) 100%)'}}/>
  {t==='p'
   ?<div style={{position:'absolute',left:0,right:0,top:268,textAlign:'center',fontFamily:C,fontWeight:700,fontSize:150,letterSpacing:40,color:'#5a1a10',mixBlendMode:'multiply',opacity:.9,transform:'rotate(-1.5deg)'}}>1984</div>
   :<div style={{position:'absolute',left:0,right:0,top:322,textAlign:'center',fontFamily:C,fontWeight:700,fontSize:78,letterSpacing:34,color:'#f1e9da',textShadow:'0 2px 0 rgba(0,0,0,.8), 0 0 30px rgba(0,0,0,.95), 0 0 70px rgba(0,0,0,.7)'}}>1984</div>}
 </AbsoluteFill>;
 return <AbsoluteFill style={{background:'#000'}}>
  <Img src={staticFile(IMG[v])} style={{width:1280,height:720,objectFit:'cover'}}/>
  <AbsoluteFill style={{background:'linear-gradient(90deg, rgba(8,8,10,.8), rgba(8,8,10,.35) 42%, rgba(0,0,0,0) 62%)'}}/>
  <div style={{position:'absolute',top:440,left:56,fontFamily:s.font,color:CR,textShadow:sh}}>
   <div style={{fontSize:26,letterSpacing:12,opacity:.75,marginBottom:10}}>{s.small}</div>
   {s.lines.map(([x,fs],i)=><div key={i} style={{fontSize:fs,letterSpacing:s.ls,lineHeight:1.15,fontWeight:s.font===C?700:400,opacity:i?0.85:1}}>{x}</div>)}
  </div>
 </AbsoluteFill>;};
