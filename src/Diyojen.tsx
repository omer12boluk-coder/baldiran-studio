import {AbsoluteFill, Audio, Img, interpolate, Sequence, staticFile, useCurrentFrame, useVideoConfig, Easing, spring} from 'remotion';
import {loadFont as anton} from '@remotion/google-fonts/Anton';
import {loadFont as cardo} from '@remotion/google-fonts/Cardo';
import {loadFont as fira} from '@remotion/google-fonts/FiraSans';
const A = anton().fontFamily, C = cardo().fontFamily, F = fira().fontFamily;
const GOLD='#deb25c', CREAM='#efe6d4', NAVY='#0e1220'; const FPS=30;
const cl = {extrapolateLeft:'clamp' as const, extrapolateRight:'clamp' as const};
const L = [[0,7.706],[7.706,6.844],[14.55,7.079],[21.629,5.146],[26.776,4.989],[31.765,4.676],[36.441,6.191],[42.632,8.124]];
const T = ["Dünyanın en güçlü adamı, fıçıda yaşayan bir dilenciye, ne istersen vereyim dedi. Aldığı cevap tarihe geçti.",
"Adı Diyojen'di. Sinoplu bir filozoftu ve Atina sokaklarında, bir fıçının içinde yaşıyordu.",
"Hiçbir şeyi yoktu. Bir çocuğun suyu avucuyla içtiğini görünce, son eşyası olan tasını da fırlattı.",
"Gündüz ortası elinde fenerle dolaşır, soranlara İnsan arıyorum derdi.",
"Bir gün Büyük İskender karşısına dikildi ve dileğini söylemesini istedi.",
"Diyojen başını bile kaldırmadı. Gölge etme, başka ihsan istemem.",
"Anlatılana göre İskender şöyle dedi. İskender olmasaydım, Diyojen olmak isterdim.",
"Peki sence asıl özgür olan hangisiydi? Dünyaya sahip olan mı, hiçbir şeye ihtiyacı olmayan mı? Yorumlara yaz."];
const IMG = ['1','2','3','4','1','5','1','2'];
const KB = [[1.25,0,-4,1.05,0,0],[1.05,0,0,1.2,0,3],[1.12,0,5,1.04,0,2],[1.2,0,2,1.05,0,0],[1.3,0,6,1.15,0,2],[1.05,0,0,1.35,0,4],[1.05,0,0,1.18,0,-3],[1.2,0,0,1.05,0,0]];
const END=52;
const lim=(s:number,v:number)=>{const m=(s-1)/(2*s)*100-0.3; return Math.max(-m,Math.min(m,v));};
function chunks(t:number,d:number,text:string){const w=text.split(' ');const out:string[]=[];let c='';for(const x of w){if((c+' '+x).trim().length>24&&c){out.push(c.trim());c=x;}else c+=' '+x;}if(c.trim())out.push(c.trim());
 const tot=out.reduce((a,b)=>a+b.length,0);let acc=t;return out.map(s=>{const dd=d*s.length/tot;const r={t:acc,d:dd,text:s};acc+=dd;return r;});}
const CAPS=L.flatMap(([t,d],i)=>chunks(t,d,T[i]));
const Scene=({img,dur,kb}:{img:string;dur:number;kb:number[]})=>{const f=useCurrentFrame();const n=dur*FPS;
 const p=interpolate(f,[0,n],[0,1],{...cl,easing:Easing.inOut(Easing.quad)});const s=kb[0]+(kb[3]-kb[0])*p;
 const x=lim(s,kb[1]+(kb[4]-kb[1])*p),y=lim(s,kb[2]+(kb[5]-kb[2])*p);const op=interpolate(f,[0,10,n-10,n],[0,1,1,0],cl);
 return <AbsoluteFill style={{opacity:op}}><Img src={staticFile(`d1/${img}.jpg`)} style={{width:'100%',height:'100%',objectFit:'cover',transform:`scale(${s}) translate(${x}%,${y}%)`}}/></AbsoluteFill>;};
const Cap=({text,n}:{text:string;n:number})=>{const f=useCurrentFrame();const sp=spring({frame:f,fps:FPS,config:{damping:14,mass:0.6}});const o=interpolate(f,[n-3,n],[1,0],cl);
 return <div style={{position:'absolute',top:1240,left:60,right:60,textAlign:'center',opacity:o,transform:`scale(${0.9+0.1*sp})`}}>
 <span style={{fontFamily:F,fontWeight:800,fontSize:72,lineHeight:1.15,color:CREAM,textShadow:'0 0 18px #000, 0 6px 14px #000',WebkitTextStroke:'2px rgba(0,0,0,.6)'}}>{text}</span></div>;};
const Hook=()=>{const f=useCurrentFrame();const s=spring({frame:f,fps:FPS,config:{damping:10}});const o=interpolate(f,[0,4,80,95],[0,1,1,0],cl);
 return <div style={{position:'absolute',top:230,left:50,right:50,textAlign:'center',opacity:o,transform:`scale(${0.7+0.3*s})`}}>
 <div style={{fontFamily:A,fontSize:118,lineHeight:1.02,color:CREAM,textShadow:'0 6px 26px #000'}}>BÜYÜK İSKENDER'E</div>
 <div style={{fontFamily:A,fontSize:150,lineHeight:1.02,color:GOLD,textShadow:'0 6px 26px #000'}}>"GÖLGE ETME"</div>
 <div style={{fontFamily:A,fontSize:118,lineHeight:1.02,color:CREAM,textShadow:'0 6px 26px #000'}}>DİYEN ADAM</div></div>;};
const Quote=({n}:{n:number})=>{const f=useCurrentFrame();const s=spring({frame:f,fps:FPS,config:{damping:9}});const o=interpolate(f,[n-8,n],[1,0],cl);
 return <div style={{position:'absolute',top:300,left:60,right:60,textAlign:'center',opacity:o,transform:`scale(${s})`}}>
 <div style={{fontFamily:C,fontStyle:'italic',fontWeight:700,fontSize:96,color:GOLD,textShadow:'0 6px 26px #000',lineHeight:1.08}}>“Gölge etme,<br/>başka ihsan istemem.”</div></div>;};
export const Diyojen=()=>{const f=useCurrentFrame();const {durationInFrames}=useVideoConfig();
 return <AbsoluteFill style={{background:NAVY}}>
 {L.map(([t,d],i)=>{const s=Math.max(0,t-0.25);const e=i<L.length-1?L[i+1][0]+0.25:END;return <Sequence key={i} from={Math.round(s*FPS)} durationInFrames={Math.round((e-s)*FPS)}><Scene img={IMG[i]} dur={e-s} kb={KB[i]}/></Sequence>;})}
 <AbsoluteFill style={{background:'linear-gradient(rgba(8,10,20,.55), rgba(8,10,20,0) 30%, rgba(8,10,20,0) 55%, rgba(8,10,20,.7))'}}/>
 <Sequence from={0} durationInFrames={95}><Hook/></Sequence>
 <Sequence from={Math.round(33.4*FPS)} durationInFrames={Math.round(3.1*FPS)}><Quote n={Math.round(3.1*FPS)}/></Sequence>
 {CAPS.map((c,i)=>{const n=Math.max(6,Math.round(c.d*FPS));return <Sequence key={'c'+i} from={Math.round(c.t*FPS)} durationInFrames={n}><Cap text={c.text} n={n}/></Sequence>;})}
 <Audio src={staticFile('d1/voice.mp3')}/>
 <div style={{position:'absolute',top:0,left:0,height:12,width:`${(f/durationInFrames)*100}%`,background:GOLD}}/>
 <div style={{position:'absolute',bottom:70,width:'100%',textAlign:'center',fontFamily:A,fontSize:40,letterSpacing:8,color:GOLD,opacity:.85}}>BALDIRAN</div>
 </AbsoluteFill>;};
