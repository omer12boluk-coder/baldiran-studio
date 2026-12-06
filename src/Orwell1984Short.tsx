// 1984 tanıtım Shorts'u: uzun videodan (public/s84/tam.mp4, git dışı) kesitler, dikey düzen.
// Amaç: Shorts izleyicisini "2 + 2 = 5: Orwell'in Kâbusunda mı Yaşıyoruz?" uzun videosuna taşımak.
import React from 'react';
import {AbsoluteFill, OffthreadVideo, Sequence, interpolate, staticFile, useCurrentFrame} from 'remotion';
import {loadLocalFonts} from './fonts';
loadLocalFonts();

const FPS=30, CREAM='#efe6d4', RUST='#c2412a', TW='Special Elite';
// [kaynak başı, kaynak sonu] (uzun videonun saniyeleri)
const SEGS:[number,number][]=[[0.15,11.2],[572.95,594.1],[11.25,13.75],[624.7,628.3],[677.2,680.9]];
// altyazı: [kaynak sn başı, bitişi, metin] (film konuşması 577.5–587.8 dahil; büyük puntoyla tekrar)
const CAPS:[number,number,string][]=[
 [0.6,2.8,'İki artı iki, beş eder.'],
 [3.9,6.2,'Bu cümle size saçma gelebilir.'],
 [6.55,8.4,'Ama bir romanda, bir adam'],[8.4,10.8,'buna inanana kadar sorgulandı.'],
 [573.3,576.9,"Sorgucusu O'Brien, dört parmağını kaldırıyor."],
 [577.8,579.8,'Kaç parmak gösteriyorum, Winston?'],[580.9,581.8,'Dört.'],[582.3,584.6,'Peki Parti dört değil de'],[584.6,586.9,'beş derse… kaç?'],
 [587.7,591.5,"O'Brien'ın istediği, Winston'ın yalan söylemesi değil."],
 [591.8,593.8,'Gerçekten beş görmesi.'],
 [11.45,13.4,'Ve sonunda inandı.'],
 [625.0,627.8,'İki artı iki… beş.'],
 [677.45,680.6,'İki artı ikinin dört ettiğini unutma.'],
];
const fr=(s:number)=>Math.round(s*FPS);
const starts:number[]=[];{let t=0;for(const [a,b] of SEGS){starts.push(t);t+=fr(b-a);} }
export const SHORT84_FRAMES=SEGS.reduce((n,[a,b])=>n+fr(b-a),0);
const src=staticFile('s84/tam.mp4'), srcBg=staticFile('s84/tam-blur.mp4'); // arka plan önceden bulanık (CSS blur karo bozulması yapıyordu)

const Seg:React.FC<{a:number;b:number;bg?:boolean}>=({a,b,bg})=>{
  const n=fr(b-a);
  const vol=(f:number)=>interpolate(f,[0,3,n-4,n],[0,1,1,0],{extrapolateLeft:'clamp',extrapolateRight:'clamp'});
  return <OffthreadVideo src={bg?srcBg:src} startFrom={fr(a)} endAt={fr(b)} volume={bg?0:vol} muted={bg}
    style={bg?{width:'100%',height:'100%',objectFit:'cover',opacity:0.5}:{width:'100%',height:'100%'}}/>;
};

const Caption:React.FC=()=>{
  const f=useCurrentFrame();
  let i=0; while(i<SEGS.length-1 && f>=starts[i+1]) i++;
  const t=SEGS[i][0]+(f-starts[i])/FPS;
  const c=CAPS.find(([a,b])=>t>=a&&t<b);
  if(!c) return null;
  const k=interpolate(t,[c[0],c[0]+0.12],[0.9,1],{extrapolateRight:'clamp'});
  return <div style={{position:'absolute',top:1350,left:60,right:60,textAlign:'center',fontFamily:'Fira Sans',fontWeight:800,
    fontSize:66,lineHeight:1.15,color:CREAM,transform:`scale(${k})`,textShadow:'0 4px 18px #000, 0 0 4px #000'}}>{c[2]}</div>;
};

export const Orwell1984Short:React.FC=()=>{
  const f=useCurrentFrame();
  const end=interpolate(f,[SHORT84_FRAMES-fr(3.7),SHORT84_FRAMES-fr(3.2)],[0,1],{extrapolateLeft:'clamp',extrapolateRight:'clamp'});
  return <AbsoluteFill style={{background:'#0b0b0b'}}>
    {SEGS.map(([a,b],i)=><Sequence key={'b'+i} from={starts[i]} durationInFrames={fr(b-a)}><Seg a={a} b={b} bg/></Sequence>)}
    <div style={{position:'absolute',top:200,left:0,right:0,textAlign:'center'}}>
      <div style={{fontFamily:TW,fontSize:44,letterSpacing:12,color:RUST}}>GEORGE ORWELL · 1984</div>
      <div style={{fontFamily:'Anton',fontSize:190,lineHeight:1.05,color:CREAM,textShadow:'0 6px 30px #000'}}>2 + 2 = 5</div>
    </div>
    <div style={{position:'absolute',top:540,left:0,width:1080,height:760,overflow:'hidden',boxShadow:'0 20px 60px #000',borderTop:`3px solid ${RUST}`,borderBottom:`3px solid ${RUST}`}}>
      {SEGS.map(([a,b],i)=><Sequence key={'f'+i} from={starts[i]} durationInFrames={fr(b-a)}><div style={{position:'absolute',left:-135,top:0,width:1350,height:760}}><Seg a={a} b={b}/></div></Sequence>)}
    </div>
    <Caption/>
    <div style={{position:'absolute',top:1580,left:0,right:0,textAlign:'center',fontFamily:TW,fontSize:36,color:CREAM,opacity:0.55+0.45*end}}>
      Tamamı kanalda: <span style={{color:RUST}}>Orwell'in Kâbusunda mı Yaşıyoruz?</span>
    </div>
  </AbsoluteFill>;
};
