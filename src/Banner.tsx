import {AbsoluteFill, Img, staticFile} from 'remotion';
import {C} from './kit';

// Kanal kapağı 2560×1440. Her cihazda görünen güvenli alan ortada 1546×423 (y 508–931).
// g: görsel, guide: güvenli alanı göster (kontrol için).
export const Banner=({g=1,guide=false,tx=0.5}:{g?:number;guide?:boolean;tx?:number})=>
 <AbsoluteFill style={{background:'#0b0d16'}}>
  <Img src={staticFile(`banner/b${g}.jpg`)} style={{width:2560,height:1440,objectFit:'cover'}}/>
  <AbsoluteFill style={{background:'linear-gradient(rgba(5,6,12,.35), rgba(5,6,12,0) 30%, rgba(5,6,12,0) 70%, rgba(5,6,12,.35))'}}/>
  <div style={{position:'absolute',left:507+1546*tx-550,width:1100,top:575,textAlign:'center',fontFamily:C,color:'#f1e9da',
    textShadow:'0 3px 0 rgba(0,0,0,.8), 0 0 40px rgba(0,0,0,.95), 0 0 90px rgba(0,0,0,.7)'}}>
   <div style={{fontSize:124,fontWeight:700,letterSpacing:24,lineHeight:1,marginRight:-24}}>BALDIRAN</div>
   <div style={{fontSize:46,fontStyle:'italic',marginTop:22,opacity:.9}}>Felsefe ve tarih, sorgulayarak.</div>
  </div>
  {guide&&<div style={{position:'absolute',left:507,top:508,width:1546,height:423,border:'4px dashed #f00'}}/>}
 </AbsoluteFill>;
