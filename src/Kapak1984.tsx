import {AbsoluteFill, Img, staticFile} from 'remotion';
import {C} from './kit';

// 1984 kapak seçenekleri (1280×720). Görsel yazısız tablo tarzı (vidIQ); yazı ince serif, ortada.
const V:Record<number,{img:string;main:string;sub:string;top:number}>={
 1:{img:'k84/t1.jpg',main:'Seni İzliyor',sub:'1984 · Bir Kullanım Kılavuzu',top:345},
 2:{img:'k84/t2.jpg',main:'Her Şeyi Gören Göz',sub:'1984 · Bir Kullanım Kılavuzu',top:330},
 3:{img:'k84/t3.jpg',main:'Kullanım Kılavuzu',sub:'1984 · Her Şeyi Gören Göz',top:250},
};
const sh='0 3px 0 rgba(0,0,0,.85), 0 0 24px rgba(0,0,0,.9), 0 0 60px rgba(0,0,0,.6)';
export const Kapak1984=({v}:{v:number})=>{const c=V[v];
 return <AbsoluteFill style={{background:'#000'}}>
  <Img src={staticFile(c.img)} style={{width:1280,height:720,objectFit:'cover'}}/>
  <AbsoluteFill style={{background:'radial-gradient(ellipse 60% 30% at 50% 50%, rgba(0,0,0,.45), rgba(0,0,0,0))'}}/>
  <div style={{position:'absolute',left:0,right:0,top:c.top,textAlign:'center',color:'#f4ede0',fontFamily:C}}>
   <div style={{fontSize:92,fontStyle:'italic',fontWeight:700,lineHeight:1,textShadow:sh}}>{c.main}</div>
   <div style={{fontSize:40,fontStyle:'italic',fontWeight:700,marginTop:14,textShadow:sh}}>{c.sub}</div>
  </div>
 </AbsoluteFill>;};
