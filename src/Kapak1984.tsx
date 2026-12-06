import {AbsoluteFill, Img, staticFile} from 'remotion';
import {F} from './kit';

// 1984 kapak seçenekleri (1280×720). Görsel yazısız tablo tarzı (vidIQ).
// Yazı: sade krem, seyrek aralıklı büyük harf, yanda (ortada değil). Altın kutu/çizgi yok (Ömer: slop).
const V:Record<number,{img:string;main:string[];side:'left'|'right';top:number}>={
 1:{img:'k84/t1.jpg',main:['SENİ','İZLİYOR'],side:'left',top:420},
 2:{img:'k84/t2.jpg',main:['HER ŞEYİ','GÖREN GÖZ'],side:'left',top:400},
 3:{img:'k84/t3.jpg',main:['KULLANIM','KILAVUZU'],side:'right',top:400},
};
export const Kapak1984=({v}:{v:number})=>{const c=V[v];const L=c.side==='left';
 return <AbsoluteFill style={{background:'#000'}}>
  <Img src={staticFile(c.img)} style={{width:1280,height:720,objectFit:'cover'}}/>
  <AbsoluteFill style={{background:`linear-gradient(${L?'90deg':'270deg'}, rgba(8,10,20,.8), rgba(8,10,20,.35) 40%, rgba(0,0,0,0) 60%)`}}/>
  <div style={{position:'absolute',top:c.top,[L?'left':'right']:56,textAlign:L?'left':'right',fontFamily:F}}>
   <div style={{color:'rgba(244,237,224,.75)',fontWeight:400,fontSize:26,letterSpacing:14,marginBottom:10,textShadow:'0 0 20px rgba(0,0,0,.9)'}}>1984</div>
   {c.main.map((t,i)=><div key={i} style={{color:'#f4ede0',fontWeight:700,fontSize:64,letterSpacing:10,lineHeight:1.1,textShadow:'0 3px 0 rgba(0,0,0,.8), 0 0 30px rgba(0,0,0,.9)'}}>{t}</div>)}
  </div>
 </AbsoluteFill>;};
