import {AbsoluteFill, Img, staticFile} from 'remotion';
import {A,GOLD,CREAM} from './kit';
import {INK,RED2} from './kit2';

// 1984 kapak seçenekleri (1280×720). Görsel yazısız (vidIQ), yazı kit2 stilinde bizden.
type L=[string,string,number];
const V:Record<number,{img:string;lines:L[];x:number;w:number;top:number;pos?:string;mask?:boolean}>={
 1:{img:'k84/k1.jpg',lines:[["ARTIK",CREAM,96],["CEBİNDE",GOLD,150]],x:40,w:640,top:200},
 2:{img:'k84/k2.jpg',lines:[["SENİ",CREAM,110],["İZLİYOR",GOLD,150]],x:40,w:620,top:290},
 3:{img:'k84/k3.jpg',lines:[["2+2=5",GOLD,200]],x:40,w:640,top:260,mask:true},
 4:{img:'k84/k4.jpg',lines:[["KULLANIM",GOLD,120],["KILAVUZU",GOLD,120]],x:30,w:640,top:210},
};
export const Kapak1984=({v}:{v:number})=>{const c=V[v];
 return <AbsoluteFill style={{background:'#000'}}>
  <Img src={staticFile(c.img)} style={{width:1280,height:720,objectFit:'cover',objectPosition:c.pos||'center'}}/>
  {c.mask&&<div style={{position:'absolute',left:150,top:0,width:260,height:240,background:'#0b0806',filter:'blur(18px)'}}/>}
  <AbsoluteFill style={{background:'linear-gradient(90deg, rgba(0,0,0,.75), rgba(0,0,0,.35) 50%, rgba(0,0,0,0) 65%)'}}/>
  <div style={{position:'absolute',left:c.x+10,top:c.top-130,transform:'rotate(-4deg)',background:RED2,border:`6px solid ${INK}`,borderRadius:18,boxShadow:`0 9px 0 ${INK}`,
   padding:'4px 26px',fontFamily:A,fontSize:76,color:CREAM,letterSpacing:4}}>1984</div>
  <div style={{position:'absolute',left:c.x,top:c.top,width:c.w}}>
   {c.lines.map(([t,col,fs],i)=><div key={i} style={{fontFamily:A,fontSize:fs,lineHeight:1,color:col,WebkitTextStroke:`7px ${INK}`,paintOrder:'stroke fill',textShadow:`0 10px 0 ${INK}`}}>{t}</div>)}
  </div>
 </AbsoluteFill>;};
