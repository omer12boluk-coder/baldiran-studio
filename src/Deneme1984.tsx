// 1984 uzun video — 1 dakikalık deneme (Bölüm 2 · Yenisöylem), Portal düzeni.
// Anlatım sürerken arkada film (sessiz); ▶ anlarında bizim ses susar, film konuşur + Türkçe altyazı.
import React from 'react';
import {AbsoluteFill, Audio, Img, OffthreadVideo, Sequence, interpolate, spring, staticFile, useCurrentFrame} from 'remotion';
import {C, F, FPS, cl} from './kit';
import {loadLocalFonts} from './fonts';
loadLocalFonts();

const TW='Special Elite', PAPER='#e8dfcc', RUST='#a3311d', INK='#1d1a14';
const film=(n:string)=>staticFile(`s84/filmc/${n}.mp4`);
const fr=(s:number)=>Math.round(s*FPS);

// --- Ses satırları (Doga, vidIQ) ---
const DUR=[2.77,2.43,2.93,0.91,4.52,1.49,4.21,2.59,2.59,3.16,3.32,3.97,3.24,2.69];
const PAUSE=[0.5,0.6,0.4,1.0, 0.3,0.8,0.4,0.4,0.4,1.0, 0.6,0.4,0.4,1.0];
// Film konuşur anları (kesit içi saniye) ve altyazılar
const F1={src:'09-kantin-syme',a:20.7,b:34.0,subs:[[21.0,22.9,'Kelimeleri yok etmek… güzel bir şey.'],[26.2,28.1,'Sözlüğün onuncu baskısını görmedin daha, Smith.'],[29.6,30.9,'Şu kalınlıkta.'],[32.2,33.8,'On birinci baskı şu kadar olacak.']] as [number,number,string][]};
const F2={src:'09-kantin-syme',a:85.2,b:91.2,subs:[[85.5,89.0,'İnsanı umutlandırıyor: iki bin ellide'],[89.0,91.0,'tek bir kişi bile böyle bir konuşma yapamayacak.']] as [number,number,string][]};

// Zaman çizelgesi (saniye)
const CARD=4.2;
const T:number[]=[]; let t=CARD;
const F1at:number[]=[]; const F2at:number[]=[];
for(let i=0;i<DUR.length;i++){T.push(t); t+=DUR[i]+PAUSE[i];
 if(i===3){F1at.push(t); t+=F1.b-F1.a+0.5;}
 if(i===13){F2at.push(t); t+=F2.b-F2.a;}}
const END=t+1.2;
export const DENEME_FRAMES=fr(END);
const lineEnd=(i:number)=>T[i]+DUR[i]+PAUSE[i];

// --- Parçalar ---
const Bg=({src,from,n,zoom=[1.0,1.07],origin='50% 45%',volume=0,dark=0,blur=0}:{src:string;from:number;n:number;zoom?:number[];origin?:string;volume?:number;dark?:number;blur?:number})=>{
 const f=useCurrentFrame();const z=interpolate(f,[0,n],zoom,cl);
 const v=volume?interpolate(f,[0,5,n-6,n],[0,volume,volume,0],cl):0;
 return <AbsoluteFill style={{overflow:'hidden',background:'#000'}}>
  <AbsoluteFill style={{transform:`scale(${z})`,transformOrigin:origin,filter:blur?`blur(${blur}px)`:undefined}}>
   <OffthreadVideo src={film(src)} startFrom={fr(from)} volume={v} muted={!volume} style={{width:'100%',height:'100%',objectFit:'cover'}}/>
  </AbsoluteFill>
  {dark>0&&<AbsoluteFill style={{background:`rgba(0,0,0,${dark})`}}/>}
 </AbsoluteFill>;};

// Kesmelerde kısa kararma (Portal: düz kesme + siyah)
const Dip=({n,inF=6,outF=6}:{n:number;inF?:number;outF?:number})=>{const f=useCurrentFrame();
 const o=Math.max(interpolate(f,[0,inF],[1,0],cl),interpolate(f,[n-outF,n],[0,1],cl));
 return <AbsoluteFill style={{background:'#000',opacity:o}}/>;};

const Sub=({text})=>{const f=useCurrentFrame();const o=interpolate(f,[0,4],[0,1],cl);
 return <AbsoluteFill style={{justifyContent:'flex-end',alignItems:'center',paddingBottom:70}}>
  <div style={{opacity:o,fontFamily:F,fontWeight:500,fontSize:46,color:'#fff',textAlign:'center',maxWidth:1500,lineHeight:1.25,
   textShadow:'0 0 6px #000, 0 2px 3px #000, 0 0 18px rgba(0,0,0,.8)'}}>{text}</div></AbsoluteFill>;};

const Subs=({at,base,subs}:{at:number;base:number;subs:[number,number,string][]})=><>
 {subs.map(([a,b,s],i)=><Sequence key={i} from={fr(at+a-base)} durationInFrames={fr(b-a)}><Sub text={s}/></Sequence>)}</>;

// Bölüm kartı: siyah zemin, daktilo
const ChapterCard=({n})=>{const f=useCurrentFrame();const o=interpolate(f,[6,18,n-12,n],[0,1,1,0],cl);
 const k=Math.max(0,Math.floor((f-14)/3));const T2='YENİSÖYLEM';
 return <AbsoluteFill style={{background:'#000',alignItems:'center',justifyContent:'center',opacity:o}}>
  <div style={{fontFamily:TW,fontSize:38,color:'#9a9488',letterSpacing:12,marginBottom:18}}>BÖLÜM 2</div>
  <div style={{fontFamily:TW,fontSize:120,color:'#f2eee6',letterSpacing:10,whiteSpace:'pre'}}>{T2.slice(0,k)}<span style={{opacity:0}}>{T2.slice(k)}</span></div>
 </AbsoluteFill>;};

// Düşünce Polisi sicil kartı (gerçek kareden kırpılmış yüz)
const Sicil=({n})=>{const f=useCurrentFrame();const e=spring({frame:f-6,fps:FPS,config:{damping:15}});
 const st=spring({frame:f-34,fps:FPS,config:{damping:9}});const o=interpolate(f,[n-10,n],[1,0],cl);
 const rows:[string,string][]=[['AD','SYME'],['BİRİM','Araştırma Dairesi'],['GÖREV','Yenisöylem Sözlüğü, 11. baskı'],['NOT','Zeki. Fazla zeki.']];
 return <div style={{position:'absolute',right:120,top:150,width:560,opacity:o,transform:`translateX(${(1-e)*120}px) rotate(${1.5-e*0.5}deg)`,
  background:'#e9e1cf',padding:'26px 28px 86px',boxShadow:'0 30px 60px rgba(0,0,0,.65)'}}>
  <div style={{fontFamily:TW,fontSize:22,color:'#55504a',letterSpacing:4,borderBottom:`2px solid ${INK}`,paddingBottom:8,display:'flex',justifyContent:'space-between'}}>
   <span>DÜŞÜNCE POLİSİ</span><span>SİCİL 6079-S</span></div>
  <div style={{display:'flex',gap:22,marginTop:18}}>
   <Img src={staticFile('s84/kart/syme.jpg')} style={{width:210,height:250,objectFit:'cover',border:`3px solid ${INK}`,filter:'sepia(.25)'}}/>
   <div style={{flex:1,fontFamily:TW,fontSize:22,color:INK,lineHeight:1.35}}>
    {rows.map(([k,v],i)=><div key={i} style={{marginBottom:10,opacity:interpolate(f,[14+i*5,20+i*5],[0,1],cl)}}><div style={{fontSize:16,color:'#77705f',letterSpacing:3}}>{k}</div>{v}</div>)}
   </div></div>
  <div style={{position:'absolute',right:30,bottom:20,fontFamily:TW,fontSize:32,color:RUST,border:`4px solid ${RUST}`,padding:'4px 12px',letterSpacing:3,
   transform:`rotate(-12deg) scale(${2-st})`,opacity:Math.min(1,st*1.5),mixBlendMode:'multiply'}}>GÖZETİM ALTINDA</div>
 </div>;};

// Sözlük sayfası: kelimeler satırlarla eş zamanlı silinir
type W={w:string;r?:string;at:number};
const Sozluk=({n,words,pages}:{n:number;words:W[];pages:[number,number]})=>{const f=useCurrentFrame();
 const e=spring({frame:f,fps:FPS,config:{damping:16}});const o=interpolate(f,[n-10,n],[1,0],cl);
 const pg=Math.round(interpolate(f,[0,n-20],pages,cl));
 return <AbsoluteFill style={{alignItems:'center',justifyContent:'center',opacity:o}}>
  <div style={{width:1100,background:'#e6dcc6',padding:'40px 70px 50px',boxShadow:'0 40px 80px rgba(0,0,0,.7)',transform:`translateY(${(1-e)*80}px) rotate(-0.8deg)`,
   backgroundImage:'radial-gradient(ellipse at 50% 40%, rgba(255,255,255,.25), rgba(120,95,50,.18))'}}>
   <div style={{display:'flex',justifyContent:'space-between',fontFamily:TW,fontSize:26,color:'#3b352a',borderBottom:`3px solid ${RUST}`,paddingBottom:10}}>
    <span>YENİSÖYLEM SÖZLÜĞÜ · 11. BASKI</span><span>{pg} sayfa</span></div>
   <div style={{marginTop:24}}>
    {words.map(({w,r,at},i)=>{const s=interpolate(f,[fr(at),fr(at)+10],[0,1],cl);const ro=interpolate(f,[fr(at)+8,fr(at)+16],[0,1],cl);
     return <div key={i} style={{fontFamily:C,fontSize:54,color:INK,height:74,display:'flex',alignItems:'center',gap:28,whiteSpace:'nowrap'}}>
      <span style={{position:'relative',opacity:1-0.6*s}}>{w}<span style={{position:'absolute',left:-6,top:'52%',height:6,width:`calc((100% + 12px) * ${s})`,background:RUST}}/></span>
      {r&&<span style={{fontFamily:TW,fontSize:38,color:RUST,opacity:ro}}>→ {r}</span>}</div>;})}
   </div></div></AbsoluteFill>;};

export const Deneme1984=()=>{
 // görüntü kesimleri (saniye)
 const A0=CARD-0.2, A1=lineEnd(1);            // Syme tanıtımı + sicil
 const B0=A1, B1=F1at[0];                       // sözlük büyümüyor… küçülüyor
 const C0=F1at[0]+(F1.b-F1.a)+0.5-0.3, C1=lineEnd(9); // sözlük grafiği
 const D0=C1, D1=F2at[0];                       // Syme'nin amacı
 const cs=C0; // sözlük olayları sözlük sahnesine göre
 const words:W[]=[
  {w:'kötü',r:'iyi değil',at:T[6]+0.6-cs},
  {w:'harika',r:'artı iyi',at:T[8]+0.3-cs},
  {w:'muhteşem',r:'çift artı iyi',at:T[9]+0.9-cs},
  {w:'özgür',at:T[5]+0.1-cs},{w:'onur',at:T[5]+0.35-cs},{w:'merak',at:T[5]+0.6-cs},
 ];
 return <AbsoluteFill style={{background:'#000'}}>
  {/* müzik: sadece kart altında, sonra söner */}
  <Audio src={staticFile('s84/m1.mp3')} volume={(f)=>interpolate(f,[0,15,fr(CARD),fr(CARD+3)],[0,0.32,0.18,0],cl)}/>
  <Sequence durationInFrames={fr(CARD)}><ChapterCard n={fr(CARD)}/></Sequence>
  <Sequence from={fr(0.4)} durationInFrames={40}><Audio src={staticFile('s84/sfx/sayfa.mp3')} volume={0.5}/></Sequence>

  <Sequence from={fr(A0)} durationInFrames={fr(A1-A0)}><Bg src="09-kantin-syme" from={46.8} n={fr(A1-A0)} zoom={[1.04,1.1]} dark={0.15}/><Sicil n={fr(A1-A0)}/><Dip n={fr(A1-A0)} outF={1}/></Sequence>
  <Sequence from={fr(B0)} durationInFrames={fr(B1-B0)}><Bg src="09-kantin-syme" from={2} n={fr(B1-B0)} zoom={[1.0,1.08]} origin="40% 40%"/><Dip n={fr(B1-B0)} inF={1} outF={4}/></Sequence>

  {/* ▶ film konuşur 1 */}
  <Sequence from={fr(F1at[0])} durationInFrames={fr(F1.b-F1.a)}><Bg src={F1.src} from={F1.a} n={fr(F1.b-F1.a)} zoom={[1,1]} volume={2.8}/></Sequence>
  <Subs at={F1at[0]} base={F1.a} subs={F1.subs}/>

  <Sequence from={fr(C0)} durationInFrames={fr(C1-C0)}>
   <Bg src="05-bakanlik-masalar" from={3} n={fr(C1-C0)} zoom={[1.1,1.18]} dark={0.55} blur={6}/>
   <Sozluk n={fr(C1-C0)} words={words} pages={[1240,310]}/>
   <Dip n={fr(C1-C0)} inF={8} outF={1}/></Sequence>
  {words.map((w,i)=><Sequence key={i} from={fr(cs+w.at)} durationInFrames={20}><Audio src={staticFile('s84/sfx/tus.mp3')} volume={0.7}/></Sequence>)}

  <Sequence from={fr(D0)} durationInFrames={fr(D1-D0)}><Bg src="09-kantin-syme" from={52.5} n={fr(D1-D0)} zoom={[1.0,1.12]} origin="35% 45%"/><Dip n={fr(D1-D0)} inF={1} outF={3}/></Sequence>

  {/* ▶ film konuşur 2 */}
  <Sequence from={fr(F2at[0])} durationInFrames={fr(F2.b-F2.a)+fr(1.2)}><Bg src={F2.src} from={80.3} n={fr(F2.b-F2.a)+fr(1.2)} zoom={[1,1.06]}/><Audio src={film(F2.src)} startFrom={fr(F2.a)} endAt={fr(F2.b)} volume={(f)=>interpolate(f,[0,5],[0,2.8],cl)}/><Dip n={fr(F2.b-F2.a)+fr(1.2)} inF={1} outF={fr(1.4)}/></Sequence>
  <Subs at={F2at[0]} base={F2.a} subs={F2.subs}/>

  {/* anlatım */}
  {T.map((s,i)=><Sequence key={'v'+i} from={fr(s)} durationInFrames={fr(DUR[i])+6}><Audio src={staticFile(`s84/ses/y/${String(i).padStart(2,'0')}.mp3`)}/></Sequence>)}
 </AbsoluteFill>;};
