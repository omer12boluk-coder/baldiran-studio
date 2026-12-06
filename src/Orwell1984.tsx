// 2 + 2 = 5: Orwell'in Kâbusunda mı Yaşıyoruz? — uzun video (Portal düzeni).
// Anlatım (Doga) sürerken arkada film kesitleri akar (sessiz). ▶ FS anlarında bizim ses ve müzik susar,
// film konuşur + Türkçe altyazı. Grafikler gerçek karelerin üstüne bilgi katmanı.
// Senaryo: docs/senaryo/1984-senaryo-v2.md · kesitler: docs/1984-kesim-listesi.md (public/s84/filmc, git dışı)
import React from 'react';
import {AbsoluteFill, Audio, Img, OffthreadVideo, Sequence, interpolate, spring, staticFile, useCurrentFrame} from 'remotion';
import {C, F, FPS, cl} from './kit';
import {loadLocalFonts} from './fonts';
import LINES from './s84lines.json';
import DURS from './s84dur.json';
loadLocalFonts();

const TW='Special Elite', PAPER='#e8dfcc', RUST='#a3311d', INK='#1d1a14', CREAM='#efe6d4', OK_='#7fa37a';
const film=(n:string)=>staticFile(`s84/filmc/${n}.mp4`);
const fr=(s:number)=>Math.round(s*FPS);
const PAUSE:Record<number,number>={0:0.15,1:0.35,2:0.7,3:1.15};

// ---------- Zaman çizelgesi verisi ----------
type Shot={f?:string;at?:number;img?:string;z?:[number,number];o?:string;dark?:number;blur?:number;g?:string;black?:boolean;vol?:number};
type Sub=[number,number,string];
type FSv={src:string;a:number;b:number;subs:Sub[];vis?:[string,number,number][];tail?:number;vol?:number};
type Item={L:number;s?:Shot}|{FS:FSv}|{C:string;k?:string}|{H:number;s?:Shot};

const FS1:FSv={src:'08-jimnastik',a:29.2,b:42.6,subs:[[29.5,31.3,'Smith!'],[31.4,34.6,'6079 Smith W.!'],[34.7,38.6,'Evet, sen! Daha çok eğil.'],[38.7,40.6,'Denemiyorsun bile.'],[40.6,42.4,'Bana bak.']]};
const FS2:FSv={src:'09-kantin-syme',a:20.7,b:34.0,subs:[[21.0,22.9,'Kelimeleri yok etmek… güzel bir şey.'],[26.2,28.1,'Sözlüğün onuncu baskısını görmedin daha, Smith.'],[29.6,30.9,'Şu kalınlıkta.'],[32.2,33.8,'On birinci baskı şu kadar olacak.']]};
const FS3:FSv={src:'09-kantin-syme',a:85.2,b:91.2,vis:[['09-kantin-syme',80.3,7.2]],tail:1.2,subs:[[85.5,89.0,'İnsanı umutlandırıyor: iki bin ellide'],[89.0,91.0,'tek bir kişi bile böyle bir konuşma yapamayacak.']]};
const FS4:FSv={src:'02-nefret-yuzler',a:17,b:27,subs:[],vol:2.0};
const FS5:FSv={src:'22-miting-dusman',a:35.0,b:53.4,vis:[['15-nefret-bagiris',20,9.4],['22-miting-dusman',56,9.0]],
 subs:[[35.2,41.8,'Biz, Okyanusya halkı ve geleneksel müttefiklerimiz Avrasya halkı,'],[41.8,45.8,'nihai zafer kazanılana kadar durmayacağız.'],[47.2,50.5,"Okyanusya'nın ebedî düşmanına ölüm!"],[52.4,53.4,'Ölüm!']]};
const FS6:FSv={src:'24-parmaklar',a:5.0,b:14.9,subs:[[5.3,7.3,'Kaç parmak gösteriyorum, Winston?'],[8.4,9.3,'Dört.'],[9.8,14.4,'Peki Parti dört değil de beş derse… kaç?']]};
const FS7:FSv={src:'29-kafe-2arti2',a:6.9,b:16.1,subs:[[7.0,8.5,'Bütün suçlamalardan suçluyum.'],[10.5,12.0,'Yakalandığıma seviniyorum.'],[12.0,13.5,'Aklımı yitirmiştim.'],[14.7,16.0,'Artık iyileştim.']]};

const IT:Item[]=[
 {H:0.6,s:{f:'29-kafe-2arti2',at:27.0,z:[1.05,1.12]}},
 {L:0},{L:1},
 {L:2,s:{f:'24-parmaklar',at:9.8}},
 {L:3,s:{f:'25-hucre-bb-2',at:20}},
 {L:4,s:{f:'01-nefret-salon',at:3.6}},{L:5},
 {L:6,s:{f:'01-nefret-salon',at:5.5,dark:0.6,g:'t1984'}},{L:7},
 {L:8,s:{f:'23-hucre-bb',at:1.5}},
 {L:9,s:{f:'05-bakanlik-masalar',at:8,dark:0.62,blur:4,g:'tools'}},{L:10},{L:11},
 {C:'OKYANUSYA'},
 {L:12,s:{f:'13-pencere-helikopter',at:8,dark:0.6,blur:4,g:'map'}},{L:13},
 {L:14,s:{f:'13-pencere-helikopter',at:14}},{L:15},
 {L:16,s:{f:'28-dev-ekran',at:6,z:[1.0,1.1]}},{L:17},{L:18},
 {L:19,s:{f:'30-final',at:12.3,g:'bbYazi'}},
 {L:20,s:{f:'05-bakanlik-masalar',at:14,dark:0.25,g:'sicilW'}},{L:21},{L:22},
 {L:23,s:{f:'07-gunluk',at:3.0}},{L:24},
 {L:25,s:{f:'07-gunluk',at:18}},
 {L:26,s:{f:'07-gunluk',at:25.6,z:[1.0,1.12]}},{L:27},{L:28},
 {C:'TELE-EKRAN',k:'BÖLÜM 1'},
 {L:29,s:{f:'08-jimnastik',at:0}},{L:30},{L:31},{L:32},{L:33},
 {L:34,s:{f:'08-jimnastik',at:16}},
 {FS:FS1},
 {L:35,s:{f:'08-jimnastik',at:43}},
 {L:36,s:{img:'kart/f14.jpg',z:[1.0,1.06],g:'face'}},{L:37},
 {L:38,s:{f:'16-gunluk-2arti2',at:0,dark:0.65,blur:4,g:'quote1'}},{L:39},{L:40},
 {L:41,s:{img:'ai/telefon-gece.jpg'}},{L:42},{L:43},
 {L:44,s:{f:'23-hucre-bb',at:2}},{L:45},
 {L:46,s:{img:'ai/telefon-yuz.jpg',z:[1.08,1.0]}},{L:47},{L:48},
 {L:49,s:{f:'03-nefret-winston',at:8}},{L:50},{L:51},
 {C:'YENİSÖYLEM',k:'BÖLÜM 2'},
 {L:52,s:{f:'09-kantin-syme',at:46.8,z:[1.04,1.1],dark:0.15,g:'sicilS'}},{L:53},
 {L:54,s:{f:'09-kantin-syme',at:2,o:'40% 40%'}},{L:55},
 {FS:FS2},
 {L:56,s:{f:'19-bakanlik-2',at:4,z:[1.1,1.18],dark:0.55,blur:6,g:'sozluk'}},{L:57},{L:58},{L:59},{L:60},{L:61},
 {L:62,s:{f:'09-kantin-syme',at:52.5,z:[1.0,1.12],o:'35% 45%'}},{L:63},{L:64},{L:65},
 {FS:FS3},
 {L:66,s:{f:'12-sokak-yagmur',at:2}},{L:67},
 {L:68,s:{img:'ai/akis.jpg',z:[1.0,1.1],g:'etiket'}},{L:69},{L:70},{L:71},
 {L:72,s:{f:'12-sokak-yagmur',at:14}},{L:73},{L:74},
 {C:'HAKİKAT BAKANLIĞI',k:'BÖLÜM 3'},
 {L:75,s:{f:'06-tayin-haberi',at:6}},{L:76},
 {L:77,s:{img:'kart/gazete.jpg',z:[1.0,1.05],g:'gazete'}},
 {L:78,s:{f:'17-foto-silme',at:33.5}},
 {L:79,s:{f:'06-tayin-haberi',at:54.4}},{L:80},{L:81},
 {L:82,s:{black:true,g:'slogan2'}},{L:83},{L:84},
 {L:85,s:{f:'17-foto-silme',at:44.8,dark:0.3,g:'sovyet'}},{L:86},
 {L:87,s:{f:'10-rutherford-foto',at:53.6}},
 {L:88,s:{img:'ai/dipfeyk.jpg',z:[1.0,1.08],o:'60% 50%'}},{L:89},{L:90},
 {L:91,s:{f:'10-rutherford-foto',at:16}},{L:92},{L:93},{L:94},
 {C:'İKİ DAKİKALIK NEFRET',k:'BÖLÜM 4'},
 {L:95,s:{f:'01-nefret-salon',at:3.6,g:'sayac'}},{L:96},{L:97},
 {FS:FS4},
 {L:98,s:{f:'03-nefret-winston',at:6.5}},{L:99},{L:100},
 {L:101,s:{f:'15-nefret-bagiris',at:2}},{L:102},
 {L:103,s:{f:'15-nefret-bagiris',at:19.5,dark:0.45,g:'tepki'}},{L:104},{L:105},{L:106},
 {L:107,s:{f:'02-nefret-yuzler',at:26,dark:0.45,g:'yayilma'}},{L:108},
 {L:109,s:{f:'14-nefret-alkis',at:37.5}},{L:110},
 {L:111,s:{f:'14-nefret-alkis',at:16}},{L:112},
 {C:'ÇİFTDÜŞÜN',k:'BÖLÜM 5'},
 {L:113,s:{f:'18-savas-haberi',at:2,dark:0.6,g:'slogan3'}},{L:114},{L:115},{L:116},
 {L:117,s:{f:'18-savas-haberi',at:15.5}},{L:118},
 {L:119,s:{f:'19-bakanlik-2',at:4}},{L:120},
 {L:121,s:{f:'13-pencere-helikopter',at:14.2,dark:0.62,blur:5,g:'ittifak'}},{L:122},{L:123},{L:124},{L:125},{L:126},
 {FS:FS5},
 {L:127,s:{f:'16-gunluk-2arti2',at:1}},{L:128},
 {L:129,s:{f:'16-gunluk-2arti2',at:7.8,z:[1.0,1.15],o:'55% 40%'}},
 {L:130,s:{f:'25-hucre-bb-2',at:0}},{L:131},
 {FS:FS6},
 {L:132,s:{f:'20-obrien-ofis-a',at:9}},{L:133},
 {L:134,s:{f:'25-hucre-bb-2',at:18}},{L:135},
 {H:0.8,s:{black:true}},
 {L:136,s:{f:'11-kafe-dis',at:4}},{L:137},{L:138},
 {FS:FS7},
 {L:139,s:{f:'29-kafe-2arti2',at:26.4,z:[1.0,1.1]}},{L:140},
 {H:6.5,s:{f:'30-final',at:24,vol:1.2,z:[1.0,1.06]}},
 {L:141,s:{black:true,g:'orwell'}},{L:142},{L:143},{L:144},
 {L:145,s:{img:'ai/telefon-yuz.jpg',z:[1.0,1.08]}},
 {L:146,s:{f:'06-tayin-haberi',at:54.4}},
 {L:147,s:{f:'15-nefret-bagiris',at:2}},
 {L:148,s:{f:'26-kafe-satranc-a',at:3}},{L:149},
 {L:150,s:{f:'30-final',at:4,dark:0.6,g:'soru'}},
 {L:151,s:{f:'27-kafe-satranc-b',at:2}},{L:152,s:{f:'30-final',at:40.4}},
 {H:0.4},
 {C:'BALDIRAN',k:'END'},
];

// ---------- Çizelgeyi hesapla ----------
const CARD=3.6, END_CARD=5.0;
type Seg={t0:number;t1:number;kind:'shot'|'fs'|'card';shot?:Shot;fs?:FSv;title?:string;k?:string};
const T:number[]=[]; const segs:Seg[]=[]; const fsAt:{t:number;fs:FSv}[]=[];
let t=0; let cur:Seg|null=null;
const close=()=>{if(cur){cur.t1=t;segs.push(cur);cur=null;}};
for(const it of IT){
 if('L' in it){ if(it.s){close();cur={t0:t,t1:0,kind:'shot',shot:it.s};}
  T[it.L]=t; t+=DURS[it.L]+PAUSE[(LINES as any)[it.L].p];}
 else if('H' in it){ if(it.s){close();cur={t0:t,t1:0,kind:'shot',shot:it.s};} t+=it.H;}
 else if('FS' in it){ close(); const d=it.FS.b-it.FS.a+(it.FS.tail??0.35); segs.push({t0:t,t1:t+d,kind:'fs',fs:it.FS}); fsAt.push({t,fs:it.FS}); t+=d;}
 else { close(); const d=it.k==='END'?END_CARD:CARD; segs.push({t0:t,t1:t+d,kind:'card',title:it.C,k:it.k}); t+=d;}
}
close();
const TOTAL=t;
export const ORWELL_DEBUG={segs,T,TOTAL};
export const ORWELL_FRAMES=fr(TOTAL);
const lineEnd=(i:number)=>T[i]+DURS[i];
const fsStart=(fs:FSv)=>fsAt.find(x=>x.fs===fs)!.t;

// ---------- Ortak parçalar ----------
const Bg=({src,from,n,zoom=[1.0,1.06],origin='50% 45%',volume=0,dark=0,blur=0}:{src:string;from:number;n:number;zoom?:number[];origin?:string;volume?:number;dark?:number;blur?:number})=>{
 const f=useCurrentFrame();const z=interpolate(f,[0,n],zoom,cl);
 const v=volume?interpolate(f,[0,5,n-6,n],[0,volume,volume,0],cl):0;
 return <AbsoluteFill style={{overflow:'hidden',background:'#000'}}>
  <AbsoluteFill style={{transform:`scale(${z})`,transformOrigin:origin,filter:blur?`blur(${blur}px)`:undefined}}>
   <OffthreadVideo src={film(src)} startFrom={fr(from)} volume={v} muted={!volume} style={{width:'100%',height:'100%',objectFit:'cover'}}/>
  </AbsoluteFill>
  {dark>0&&<AbsoluteFill style={{background:`rgba(0,0,0,${dark})`}}/>}
 </AbsoluteFill>;};
const Still=({src,n,zoom=[1.0,1.06],origin='50% 50%',dark=0,children}:{src:string;n:number;zoom?:number[];origin?:string;dark?:number;children?:React.ReactNode})=>{
 const f=useCurrentFrame();const z=interpolate(f,[0,n],zoom,cl);
 return <AbsoluteFill style={{overflow:'hidden',background:'#000'}}>
  <AbsoluteFill style={{transform:`scale(${z})`,transformOrigin:origin}}>
   <Img src={staticFile(`s84/${src}`)} style={{width:'100%',height:'100%',objectFit:'cover',filter:'saturate(.85) contrast(1.05)'}}/>
   {children}
  </AbsoluteFill>
  {dark>0&&<AbsoluteFill style={{background:`rgba(0,0,0,${dark})`}}/>}
 </AbsoluteFill>;};
const Dip=({n,inF=5,outF=5}:{n:number;inF?:number;outF?:number})=>{const f=useCurrentFrame();
 const o=Math.max(interpolate(f,[0,inF],[1,0],cl),interpolate(f,[n-outF,n],[0,1],cl));
 return <AbsoluteFill style={{background:'#000',opacity:o}}/>;};
const Grain=()=>{const f=useCurrentFrame();return <AbsoluteFill style={{pointerEvents:'none',opacity:0.06,mixBlendMode:'overlay',
 backgroundImage:'repeating-radial-gradient(circle at '+(f*37%100)+'% '+(f*53%100)+'%, #fff 0 1px, transparent 1px 3px)'}}/>;};
const Vignette=()=><AbsoluteFill style={{pointerEvents:'none',background:'radial-gradient(ellipse at center, transparent 55%, rgba(0,0,0,.55) 100%)'}}/>;

const SubT=({text}:{text:string})=>{const f=useCurrentFrame();const o=interpolate(f,[0,4],[0,1],cl);
 return <AbsoluteFill style={{justifyContent:'flex-end',alignItems:'center',paddingBottom:70}}>
  <div style={{opacity:o,fontFamily:F,fontWeight:500,fontSize:46,color:'#fff',textAlign:'center',maxWidth:1500,lineHeight:1.25,
   textShadow:'0 0 6px #000, 0 2px 3px #000, 0 0 18px rgba(0,0,0,.8)'}}>{text}</div></AbsoluteFill>;};

const Typed=({text,start=0,cps=14,style}:{text:string;start?:number;cps?:number;style?:React.CSSProperties})=>{const f=useCurrentFrame();
 const k=Math.max(0,Math.floor((f-start)*cps/FPS));
 return <div style={{whiteSpace:'pre',...style}}>{text.slice(0,k)}<span style={{opacity:0}}>{text.slice(k)}</span></div>;};

const ChapterCard=({n,title,k}:{n:number;title:string;k?:string})=>{const f=useCurrentFrame();const o=interpolate(f,[4,14,n-10,n],[0,1,1,0],cl);
 if(k==='END') return <AbsoluteFill style={{background:'#000',alignItems:'center',justifyContent:'center',opacity:interpolate(f,[6,20],[0,1],cl)}}>
  <Typed text="BALDIRAN" start={10} cps={10} style={{fontFamily:TW,fontSize:140,color:'#f2eee6',letterSpacing:18}}/>
  <div style={{fontFamily:C,fontStyle:'italic',fontSize:44,color:'#9a9488',marginTop:20,opacity:interpolate(f,[45,60],[0,1],cl)}}>Felsefe ve tarih, sorgulayarak.</div>
 </AbsoluteFill>;
 return <AbsoluteFill style={{background:'#000',alignItems:'center',justifyContent:'center',opacity:o}}>
  {k&&<div style={{fontFamily:TW,fontSize:38,color:'#9a9488',letterSpacing:12,marginBottom:18}}>{k}</div>}
  <Typed text={title} start={12} cps={Math.max(10,title.length*30/40)} style={{fontFamily:TW,fontSize:title.length>14?96:120,color:'#f2eee6',letterSpacing:10}}/>
 </AbsoluteFill>;};

// ---------- Grafikler (gerçek karelerin üstüne) ----------
type GP={n:number;t0:number};
const at=(i:number,t0:number,off=0)=>fr(T[i]-t0+off); // satırın grafik içi karesi
const fadeOut=(f:number,n:number)=>interpolate(f,[n-8,n],[1,0],cl);

const T1984=({n,t0}:GP)=>{const f=useCurrentFrame();const s0=at(6,t0,0.3);
 return <AbsoluteFill style={{alignItems:'center',justifyContent:'center',opacity:fadeOut(f,n)}}>
  <Typed text="1984" start={s0} cps={7} style={{fontFamily:TW,fontSize:260,color:'#f2eee6',letterSpacing:30,textShadow:'0 0 40px rgba(0,0,0,.8)'}}/>
  <div style={{fontFamily:TW,fontSize:40,color:'#c9c1b0',letterSpacing:8,opacity:interpolate(f,[s0+30,s0+45],[0,1],cl)}}>GEORGE ORWELL · 1949</div>
  <div style={{width:interpolate(f,[at(7,t0),at(7,t0)+40],[0,520],cl),height:4,background:RUST,marginTop:26}}/>
 </AbsoluteFill>;};

const Tools=({n,t0}:GP)=>{const f=useCurrentFrame();const W=['TELE-EKRAN','YENİSÖYLEM','HAFIZA DELİĞİ','NEFRET','ÇİFTDÜŞÜN'];
 return <AbsoluteFill style={{justifyContent:'center',paddingLeft:260,opacity:fadeOut(f,n)}}>
  {W.map((w,i)=>{const s=at(9,t0,0.9+i*0.42);const e=spring({frame:f-s,fps:FPS,config:{damping:14}});
   const hi=f>at(10,t0)&&f<at(11,t0)? (Math.floor((f-at(10,t0))/8)%5===i?1:0.55):1;
   return <div key={i} style={{display:'flex',alignItems:'baseline',gap:30,marginBottom:18,opacity:e*hi,transform:`translateX(${(1-e)*-60}px)`}}>
    <span style={{fontFamily:TW,fontSize:34,color:RUST}}>0{i+1}</span>
    <span style={{fontFamily:TW,fontSize:84,color:'#f2eee6',letterSpacing:6}}>{w}</span></div>;})}
 </AbsoluteFill>;};

const StateCard=({name,sub,x,y,e,tag,tagC,glitch=0}:{name:string;sub:string;x:number;y:number;e:number;tag?:string;tagC?:string;glitch?:number})=>
 <div style={{position:'absolute',left:x,top:y,width:470,opacity:e,transform:`translateY(${(1-e)*40}px) translateX(${glitch}px)`,
  background:'rgba(232,223,204,.94)',padding:'22px 26px',boxShadow:'0 26px 50px rgba(0,0,0,.6)'}}>
  <div style={{fontFamily:TW,fontSize:52,color:INK,letterSpacing:4}}>{name}</div>
  <div style={{fontFamily:F,fontSize:24,color:'#5d574d',marginTop:6}}>{sub}</div>
  {tag&&<div style={{position:'absolute',right:18,top:-26,fontFamily:TW,fontSize:30,color:'#fff',background:tagC,padding:'4px 14px',letterSpacing:3}}>{tag}</div>}
 </div>;
const MapG=({n,t0}:GP)=>{const f=useCurrentFrame();const s=at(12,t0,0.2);const e=(k:number)=>spring({frame:f-s-k*9,fps:FPS,config:{damping:15}});
 const w=at(13,t0,1.6);const war=interpolate(f,[w,w+20],[0,1],cl);const fl=Math.floor(f/4)%2?1:0.7;
 return <AbsoluteFill style={{opacity:fadeOut(f,n)}}>
  <div style={{position:'absolute',top:120,width:'100%',textAlign:'center',fontFamily:TW,fontSize:34,color:'#c9c1b0',letterSpacing:10}}>DÜNYA · 1984</div>
  <StateCard name="OKYANUSYA" sub="Amerika · Britanya · Avustralya" x={140} y={380} e={e(0)}/>
  <StateCard name="AVRASYA" sub="Rusya · Avrupa kıtası" x={725} y={600} e={e(1)}/>
  <StateCard name="DOĞU ASYA" sub="Çin · Japonya · çevresi" x={1310} y={380} e={e(2)}/>
  <svg width={1920} height={1080} style={{position:'absolute',inset:0,opacity:war*fl}}>
   {[[610,470,725,650],[1195,650,1310,470],[610,430,1310,430]].map(([a,b,c,d],i)=><line key={i} x1={a} y1={b} x2={c} y2={d} stroke={RUST} strokeWidth={6} strokeDasharray="18 12"/>)}
  </svg>
  <div style={{position:'absolute',top:880,width:'100%',textAlign:'center',fontFamily:TW,fontSize:44,color:RUST,letterSpacing:12,opacity:war}}>SÜREKLİ SAVAŞ</div>
 </AbsoluteFill>;};

const BBYazi=({n,t0}:GP)=>{const f=useCurrentFrame();const s=at(19,t0,1.2);
 return <AbsoluteFill style={{justifyContent:'flex-end',alignItems:'center',paddingBottom:110,opacity:fadeOut(f,n)}}>
  <div style={{background:'rgba(0,0,0,.6)',padding:'14px 34px',opacity:interpolate(f,[s-4,s],[0,1],cl)}}>
   <Typed text="BÜYÜK BİRADER SENİ İZLİYOR" start={s} cps={20} style={{fontFamily:TW,fontSize:64,color:'#f2eee6',letterSpacing:8}}/></div>
 </AbsoluteFill>;};

const Sicil=({n,photo,rows,no,from=6}:{n:number;photo:string;rows:[string,string][];no:string;from?:number})=>{const f=useCurrentFrame();
 const e=spring({frame:f-from,fps:FPS,config:{damping:15}});const st=spring({frame:f-from-30,fps:FPS,config:{damping:9}});const o=fadeOut(f,n);
 return <div style={{position:'absolute',right:120,top:150,width:580,opacity:o,transform:`translateX(${(1-e)*120}px) rotate(${1.5-e*0.5}deg)`,
  background:'#e9e1cf',padding:'26px 28px 86px',boxShadow:'0 30px 60px rgba(0,0,0,.65)'}}>
  <div style={{fontFamily:TW,fontSize:22,color:'#55504a',letterSpacing:4,borderBottom:`2px solid ${INK}`,paddingBottom:8,display:'flex',justifyContent:'space-between'}}>
   <span>DÜŞÜNCE POLİSİ</span><span>SİCİL {no}</span></div>
  <div style={{display:'flex',gap:22,marginTop:18}}>
   <Img src={staticFile(`s84/kart/${photo}`)} style={{width:210,height:250,objectFit:'cover',border:`3px solid ${INK}`,filter:'sepia(.25)'}}/>
   <div style={{flex:1,fontFamily:TW,fontSize:22,color:INK,lineHeight:1.35}}>
    {rows.map(([k,v],i)=><div key={i} style={{marginBottom:10,opacity:interpolate(f,[from+8+i*8,from+14+i*8],[0,1],cl)}}><div style={{fontSize:16,color:'#77705f',letterSpacing:3}}>{k}</div>{v}</div>)}
   </div></div>
  <div style={{position:'absolute',right:30,bottom:20,fontFamily:TW,fontSize:32,color:RUST,border:`4px solid ${RUST}`,padding:'4px 12px',letterSpacing:3,
   transform:`rotate(-12deg) scale(${2-st})`,opacity:Math.min(1,st*1.5),mixBlendMode:'multiply'}}>GÖZETİM ALTINDA</div>
 </div>;};
const SicilW=({n,t0}:GP)=><Sicil n={n} photo="winston.jpg" no="6079-W" from={at(20,t0,0.4)} rows={[['AD','WINSTON SMITH'],['YAŞ','39'],['BİRİM','Hakikat Bakanlığı · Arşiv'],['NOT','Sessiz. Fazla sessiz.']]}/>;
const SicilS=({n}:GP)=><Sicil n={n} photo="syme.jpg" no="6079-S" rows={[['AD','SYME'],['BİRİM','Araştırma Dairesi'],['GÖREV','Yenisöylem Sözlüğü, 11. baskı'],['NOT','Zeki. Fazla zeki.']]}/>;

const BOX:[number,number,number,number][]=[[690,110,260,300],[1310,60,280,300],[30,470,420,470],[1140,500,430,460],[960,0,190,200]];
const FaceRec=({n,t0}:GP)=>{const f=useCurrentFrame();const sec=Math.floor(f/FPS);
 return <AbsoluteFill style={{opacity:fadeOut(f,n)}}>
  <div style={{position:'absolute',left:60,top:50,fontFamily:F,fontWeight:600,fontSize:30,color:'#fff',display:'flex',gap:14,alignItems:'center'}}>
   <span style={{width:22,height:22,borderRadius:11,background:'#d3302a',opacity:Math.floor(f/15)%2?1:0.25}}/>KAYIT · 12:0{4+Math.floor(sec/60)}:{String(10+sec).padStart(2,'0')}</div>
 </AbsoluteFill>;};
const FaceBoxes=({t0}:{t0:number})=>{const f=useCurrentFrame();
 return <>{BOX.map(([x,y,w,h],i)=>{const s=at(36,t0,0.4+i*0.55);const e=spring({frame:f-s,fps:FPS,config:{damping:12}});const lock=f>s+12;
  return <div key={i} style={{position:'absolute',left:x,top:y,width:w,height:h,opacity:Math.min(1,e*1.4),transform:`scale(${1.35-0.35*e})`,
   border:`3px solid ${lock?'#e9473f':'#e9e1cf'}`,boxShadow:'0 0 12px rgba(0,0,0,.6)'}}>
   <div style={{position:'absolute',left:-3,top:-34,background:lock?'#e9473f':'rgba(0,0,0,.6)',color:'#fff',fontFamily:F,fontWeight:600,fontSize:20,padding:'3px 10px',whiteSpace:'nowrap'}}>
    {lock?`EŞLEŞTİ · %${91+i*2}`:'TARANIYOR…'}</div></div>;})}</>;};

const Quote=({n,t0,lines,src,starts}:{n:number;t0:number;lines:string[];src:string;starts:number[]})=>{const f=useCurrentFrame();
 return <AbsoluteFill style={{alignItems:'center',justifyContent:'center',padding:'0 220px',opacity:fadeOut(f,n)}}>
  <div style={{fontFamily:C,fontSize:110,color:RUST,lineHeight:0.6,alignSelf:'flex-start',opacity:interpolate(f,[starts[0]-10,starts[0]],[0,1],cl)}}>“</div>
  {lines.map((l,i)=><div key={i} style={{fontFamily:C,fontStyle:'italic',fontSize:62,color:CREAM,lineHeight:1.3,textAlign:'center',marginBottom:16,
   opacity:interpolate(f,[starts[i],starts[i]+12],[0,1],cl),transform:`translateY(${interpolate(f,[starts[i],starts[i]+12],[14,0],cl)}px)`}}>{l}</div>)}
  <div style={{fontFamily:TW,fontSize:28,color:'#9a9488',letterSpacing:6,marginTop:20,opacity:interpolate(f,[starts[0]+20,starts[0]+35],[0,1],cl)}}>{src}</div>
 </AbsoluteFill>;};
const Quote1=({n,t0}:GP)=><Quote n={n} t0={t0} src="— 1984, BİRİNCİ KISIM" starts={[at(39,t0),at(40,t0)]}
 lines={['Herhangi bir anda izlenip izlenmediğini bilmenin hiçbir yolu yoktu.','Bu yüzden insanlar, her an izleniyormuş gibi yaşamak zorundaydı.']}/>;

type W={w:string;r?:string;at:number};
const Sozluk=({n,t0}:GP)=>{const f=useCurrentFrame();
 const words:W[]=[{w:'kötü',r:'iyi değil',at:T[58]+0.6-t0},{w:'harika',r:'artı iyi',at:T[60]+0.3-t0},{w:'muhteşem',r:'çift artı iyi',at:T[61]+0.9-t0},
  {w:'özgür',at:T[57]+0.1-t0},{w:'onur',at:T[57]+0.35-t0},{w:'merak',at:T[57]+0.6-t0}];
 const e=spring({frame:f,fps:FPS,config:{damping:16}});const pg=Math.round(interpolate(f,[0,n-20],[1240,310],cl));
 return <AbsoluteFill style={{alignItems:'center',justifyContent:'center',opacity:fadeOut(f,n)}}>
  <div style={{width:1100,background:'#e6dcc6',padding:'40px 70px 50px',boxShadow:'0 40px 80px rgba(0,0,0,.7)',transform:`translateY(${(1-e)*80}px) rotate(-0.8deg)`,
   backgroundImage:'radial-gradient(ellipse at 50% 40%, rgba(255,255,255,.25), rgba(120,95,50,.18))'}}>
   <div style={{display:'flex',justifyContent:'space-between',fontFamily:TW,fontSize:26,color:'#3b352a',borderBottom:`3px solid ${RUST}`,paddingBottom:10}}>
    <span>YENİSÖYLEM SÖZLÜĞÜ · 11. BASKI</span><span>{pg} sayfa</span></div>
   <div style={{marginTop:24}}>
    {words.map(({w,r,at:a},i)=>{const s=interpolate(f,[fr(a),fr(a)+10],[0,1],cl);const ro=interpolate(f,[fr(a)+8,fr(a)+16],[0,1],cl);
     return <div key={i} style={{fontFamily:C,fontSize:54,color:INK,height:74,display:'flex',alignItems:'center',gap:28,whiteSpace:'nowrap'}}>
      <span style={{position:'relative',opacity:1-0.6*s}}>{w}<span style={{position:'absolute',left:-6,top:'52%',height:6,width:`calc((100% + 12px) * ${s})`,background:RUST}}/></span>
      {r&&<span style={{fontFamily:TW,fontSize:38,color:RUST,opacity:ro}}>→ {r}</span>}</div>;})}
   </div></div></AbsoluteFill>;};
const sozlukTicks=()=>[T[58]+0.6,T[60]+0.3,T[61]+0.9,T[57]+0.1,T[57]+0.35,T[57]+0.6];

const Sticker=({text,x,y,r,s,c='#e9473f'}:{text:string;x:number;y:number;r:number;s:number;c?:string})=>
 <div style={{position:'absolute',left:x,top:y,transform:`rotate(${r}deg) scale(${s})`,opacity:Math.min(1,s*1.5),background:c,color:'#fff',
  fontFamily:F,fontWeight:800,fontSize:64,padding:'8px 26px',letterSpacing:2,boxShadow:'0 12px 30px rgba(0,0,0,.6)'}}>{text}</div>;
const Etiket=({n,t0}:GP)=>{const f=useCurrentFrame();const sp=(k:number)=>spring({frame:f-k,fps:FPS,config:{damping:10}});
 const c0=at(71,t0,0.3);const cnt=Math.round(interpolate(f,[c0,c0+fr(2.8)],[1240,2],{...cl,easing:(x)=>1-Math.pow(1-x,3)}));
 return <AbsoluteFill style={{opacity:fadeOut(f,n)}}>
  <Sticker text="#SLOGAN" x={1180} y={210} r={-6} s={sp(at(69,t0,0.6))}/>
  <Sticker text="ETİKET" x={1260} y={430} r={5} s={sp(at(70,t0,1.4))} c={INK}/>
  <div style={{position:'absolute',left:120,bottom:120,background:'rgba(232,223,204,.95)',padding:'18px 34px',opacity:interpolate(f,[c0-6,c0],[0,1],cl),
   fontFamily:TW,fontSize:56,color:INK}}>{cnt.toLocaleString('tr-TR')} kelime</div>
 </AbsoluteFill>;};

const Gazete=({n,t0}:GP)=>{const f=useCurrentFrame();const s=at(77,t0,1.2);const k=interpolate(f,[s,s+14],[0,1],cl);
 const c=at(77,t0,0.2);const st=spring({frame:f-s-30,fps:FPS,config:{damping:9}});
 return <AbsoluteFill style={{opacity:fadeOut(f,n)}}>
  <div style={{position:'absolute',left:20,top:330,width:1500*k,height:12,background:RUST,transform:'rotate(10deg)',transformOrigin:'0 50%',boxShadow:'0 0 6px rgba(0,0,0,.4)'}}/>
  <div style={{position:'absolute',left:110,bottom:110,width:760,background:'#e9e1cf',padding:'22px 28px',boxShadow:'0 20px 40px rgba(0,0,0,.6)',
   opacity:interpolate(f,[c,c+10],[0,1],cl)}}>
   <div style={{fontFamily:TW,fontSize:20,color:'#77705f',letterSpacing:4}}>MANŞET · TÜRKÇESİ</div>
   <div style={{fontFamily:C,fontSize:40,color:INK,lineHeight:1.2,marginTop:6}}>“Bolluk Bakanlığı söz veriyor: çikolata tayını 30 gramdan aşağı inmeyecek.”</div>
   <div style={{position:'absolute',right:24,top:-30,fontFamily:TW,fontSize:40,color:RUST,border:`4px solid ${RUST}`,background:'rgba(233,225,207,.9)',padding:'2px 14px',
    transform:`rotate(-8deg) scale(${2-st})`,opacity:Math.min(1,st*1.5)}}>DÜZELTİLDİ</div>
  </div></AbsoluteFill>;};

const Slogan2=({n,t0}:GP)=>{const f=useCurrentFrame();
 return <AbsoluteFill style={{alignItems:'center',justifyContent:'center',opacity:fadeOut(f,n)}}>
  <div style={{fontFamily:TW,fontSize:30,color:'#9a9488',letterSpacing:10,marginBottom:40,opacity:interpolate(f,[at(82,t0),at(82,t0)+12],[0,1],cl)}}>PARTİ SLOGANI</div>
  <Typed text="Geçmişi kontrol eden, geleceği kontrol eder." start={at(83,t0)} cps={18} style={{fontFamily:TW,fontSize:62,color:'#f2eee6',marginBottom:26}}/>
  <Typed text="Bugünü kontrol eden, geçmişi kontrol eder." start={at(84,t0)} cps={18} style={{fontFamily:TW,fontSize:62,color:'#f2eee6'}}/>
 </AbsoluteFill>;};

const Sovyet=({n,t0}:GP)=>{const f=useCurrentFrame();const e=spring({frame:f-at(86,t0,0.2),fps:FPS,config:{damping:15}});
 const rows:[string,string][]=[['YER','Sovyetler Birliği, 1930\'lar'],['YÖNTEM','Makas, rötuş, boya fırçası'],['ÖRNEK','Nikolay Yejov — 1940\'ta kurşuna dizildi; Stalin\'in yanındaki resmî fotoğraflardan silindi']];
 return <AbsoluteFill style={{opacity:fadeOut(f,n)}}>
  <div style={{position:'absolute',left:110,top:170,width:640,background:'#e9e1cf',padding:'26px 30px 34px',boxShadow:'0 30px 60px rgba(0,0,0,.65)',
   opacity:e,transform:`translateX(${(1-e)*-100}px) rotate(-1deg)`}}>
   <div style={{fontFamily:TW,fontSize:24,color:RUST,letterSpacing:5,borderBottom:`2px solid ${INK}`,paddingBottom:8}}>GERÇEK TARİH</div>
   {rows.map(([k,v],i)=><div key={i} style={{marginTop:16,opacity:interpolate(f,[at(86,t0,0.6+i*0.9),at(86,t0,0.9+i*0.9)],[0,1],cl)}}>
    <div style={{fontFamily:TW,fontSize:17,color:'#77705f',letterSpacing:3}}>{k}</div>
    <div style={{fontFamily:C,fontSize:34,color:INK,lineHeight:1.2}}>{v}</div></div>)}
   <div style={{fontFamily:F,fontSize:18,color:'#77705f',marginTop:18}}>Kaynak: David King, The Commissar Vanishes (1997)</div>
  </div></AbsoluteFill>;};

const Sayac=({n,t0}:GP)=>{const f=useCurrentFrame();const left=Math.max(0,120-Math.floor(f/FPS));
 return <div style={{position:'absolute',right:90,top:70,opacity:Math.min(interpolate(f,[at(95,t0,1),at(95,t0,1.4)],[0,1],cl),fadeOut(f,n)),
  background:'rgba(0,0,0,.55)',border:`3px solid ${RUST}`,padding:'10px 30px',fontFamily:TW,fontSize:96,color:'#e9473f',letterSpacing:6}}>
  {String(Math.floor(left/60)).padStart(2,'0')}:{String(left%60).padStart(2,'0')}</div>;};

const Tepki=({n,t0}:GP)=>{const f=useCurrentFrame();const r2=at(106,t0,0.1);const second=f>=r2;
 const base=second?r2:at(103,t0,0.5);const g=(k:number)=>Math.round(interpolate(f-base,[0,fr(4)],[0,k],{...cl,easing:(x)=>x*x}));
 const C3:[string,number][]=[['BEĞENİ',184200],['PAYLAŞIM',61300],['YORUM',27900]];
 return <AbsoluteFill style={{opacity:fadeOut(f,n)}}>
  <div style={{position:'absolute',left:110,top:120,fontFamily:TW,fontSize:44,color:'#f2eee6',background:'rgba(163,49,29,.92)',padding:'8px 24px',letterSpacing:5,
   opacity:interpolate(f,[at(104,t0),at(104,t0)+6],[0,1],cl)}}>{second?'GÜNÜN HEDEFİ · #2':'GÜNÜN HEDEFİ · #1'}</div>
  <div style={{position:'absolute',left:110,bottom:110,display:'flex',gap:28,opacity:interpolate(f,[at(103,t0,0.3),at(103,t0,0.6)],[0,1],cl)}}>
   {C3.map(([k,v],i)=><div key={i} style={{background:'rgba(232,223,204,.94)',padding:'14px 26px',minWidth:280}}>
    <div style={{fontFamily:TW,fontSize:20,color:'#77705f',letterSpacing:4}}>{k}</div>
    <div style={{fontFamily:F,fontWeight:700,fontSize:64,color:INK}}>{g(v).toLocaleString('tr-TR')}</div></div>)}
  </div></AbsoluteFill>;};

const Yayilma=({n,t0}:GP)=>{const f=useCurrentFrame();const s=at(107,t0,1.2);const p=(k:number)=>interpolate(f,[s,s+fr(4)],[0,k],{...cl,easing:(x)=>1-Math.pow(1-x,2)});
 const Bar=({label,v,c}:{label:string;v:number;c:string})=><div style={{marginBottom:26}}>
  <div style={{fontFamily:TW,fontSize:30,color:'#f2eee6',letterSpacing:4,marginBottom:8}}>{label}</div>
  <div style={{width:1100,height:54,background:'rgba(255,255,255,.12)'}}><div style={{width:1100*v,height:54,background:c}}/></div></div>;
 return <AbsoluteFill style={{justifyContent:'center',paddingLeft:260,opacity:fadeOut(f,n)}}>
  <div style={{opacity:interpolate(f,[s-8,s],[0,1],cl)}}>
   <div style={{fontFamily:TW,fontSize:34,color:'#c9c1b0',letterSpacing:8,marginBottom:34}}>YAYILMA HIZI</div>
   <Bar label="ÖFKE UYANDIRAN" v={p(0.95)} c="#d3402f"/>
   <Bar label="SAKİN" v={p(0.5)} c="#9a9488"/>
   <div style={{fontFamily:F,fontSize:22,color:'#9a9488',marginTop:10}}>Temsilî gösterim · birçok araştırmaya göre (ör. Brady vd., PNAS 2017)</div>
  </div></AbsoluteFill>;};

const Slogan3=({n,t0}:GP)=>{const f=useCurrentFrame();const S:[number,string][]=[[114,'SAVAŞ BARIŞTIR'],[115,'ÖZGÜRLÜK KÖLELİKTİR'],[116,'CEHALET GÜÇTÜR']];
 return <AbsoluteFill style={{alignItems:'center',justifyContent:'center',opacity:fadeOut(f,n)}}>
  {S.map(([i,s],k)=>{const e=spring({frame:f-at(i,t0,-0.05),fps:FPS,config:{damping:13}});
   return <div key={k} style={{fontFamily:TW,fontSize:104,color:'#f2eee6',letterSpacing:10,marginBottom:20,opacity:e,transform:`scale(${1.25-0.25*e})`}}>{s}</div>;})}
 </AbsoluteFill>;};

const Ittifak=({n,t0}:GP)=>{const f=useCurrentFrame();const e=(k:number)=>spring({frame:f-at(121,t0,0.3)-k*8,fps:FPS,config:{damping:15}});
 const flip=at(124,t0,-0.1);const fl=f>=flip;const gl=f>flip&&f<flip+10?Math.sin(f*3)*18:0;
 return <AbsoluteFill style={{opacity:fadeOut(f,n)}}>
  <div style={{position:'absolute',top:130,width:'100%',textAlign:'center',fontFamily:TW,fontSize:36,color:'#c9c1b0',letterSpacing:10}}>{fl?'BUGÜN':'DÜN'}</div>
  <StateCard name="OKYANUSYA" sub="Parti" x={725} y={300} e={e(0)}/>
  <StateCard name="AVRASYA" sub="" x={260} y={620} e={e(1)} tag={fl?'MÜTTEFİK':'DÜŞMAN'} tagC={fl?OK_:RUST} glitch={gl}/>
  <StateCard name="DOĞU ASYA" sub="" x={1190} y={620} e={e(2)} tag={fl?'DÜŞMAN':'MÜTTEFİK'} tagC={fl?RUST:OK_} glitch={-gl}/>
  <div style={{position:'absolute',bottom:110,width:'100%',textAlign:'center',fontFamily:C,fontStyle:'italic',fontSize:44,color:CREAM,
   opacity:interpolate(f,[at(126,t0),at(126,t0)+12],[0,1],cl)}}>“Okyanusya her zaman Doğu Asya ile savaştaydı.”</div>
 </AbsoluteFill>;};

const Orwell=({n,t0}:GP)=><Quote n={n} t0={t0} src="— GEORGE ORWELL · HAZİRAN 1949" starts={[at(143,t0),at(144,t0)]} lines={['Bunun olmasına izin vermeyin.','Bu size bağlı.']}/>;

const Soru=({n,t0}:GP)=>{const f=useCurrentFrame();const s=at(150,t0);
 return <AbsoluteFill style={{alignItems:'center',justifyContent:'center',opacity:fadeOut(f,n)}}>
  <div style={{fontFamily:TW,fontSize:200,color:'#f2eee6',letterSpacing:24,opacity:interpolate(f,[0,10],[0,1],cl)}}>1984</div>
  <div style={{display:'flex',gap:60,marginTop:10}}>
   <div style={{fontFamily:TW,fontSize:62,color:'#f2eee6',opacity:interpolate(f,[s+fr(1.2),s+fr(1.5)],[0,1],cl)}}>uyarı mı?</div>
   <div style={{fontFamily:TW,fontSize:62,color:'#e9473f',opacity:interpolate(f,[s+fr(3.6),s+fr(3.9)],[0,1],cl)}}>kullanım kılavuzu mu?</div>
  </div></AbsoluteFill>;};

const GFX:Record<string,React.FC<GP>>={t1984:T1984,tools:Tools,map:MapG,bbYazi:BBYazi,sicilW:SicilW,sicilS:SicilS,face:FaceRec,quote1:Quote1,
 sozluk:Sozluk,etiket:Etiket,gazete:Gazete,slogan2:Slogan2,sovyet:Sovyet,sayac:Sayac,tepki:Tepki,yayilma:Yayilma,slogan3:Slogan3,ittifak:Ittifak,orwell:Orwell,soru:Soru};

// ---------- Sahne çizimi ----------
const ShotView=({sg}:{sg:Seg})=>{const n=fr(sg.t1)-fr(sg.t0);const s=sg.shot!;const G=s.g?GFX[s.g]:null;
 return <>
  {s.black?<AbsoluteFill style={{background:'#000'}}/>:
   s.img?<Still src={s.img} n={n} zoom={s.z} origin={s.o} dark={s.dark}>{s.g==='face'&&<FaceBoxes t0={sg.t0}/>}</Still>:
   <Bg src={s.f!} from={s.at!} n={n} zoom={s.z} origin={s.o} dark={s.dark} blur={s.blur} volume={s.vol}/>}
  {!s.black&&<Vignette/>}
  {G&&<G n={n} t0={sg.t0}/>}
  <Dip n={n} inF={4} outF={4}/>
 </>;};
const FSView=({sg}:{sg:Seg})=>{const fs=sg.fs!;const n=fr(sg.t1)-fr(sg.t0);const vol=fs.vol??2.8;
 return <>
  {fs.vis?<>{(()=>{let o=0;return fs.vis!.map(([src,from,d],i)=>{const a=o;o+=d;const dn=Math.min(fr(d),n-fr(a));
    return <Sequence key={i} from={fr(a)} durationInFrames={dn}><Bg src={src} from={from} n={dn} zoom={[1,1.05]}/><Vignette/><Dip n={dn} inF={i?2:3} outF={2}/></Sequence>;});})()}
    <Audio src={film(fs.src)} startFrom={fr(fs.a)} endAt={fr(fs.b)} volume={(f)=>interpolate(f,[0,5],[0,vol],cl)}/></>:
   <><Bg src={fs.src} from={fs.a} n={n} zoom={[1,1.03]} volume={vol}/><Vignette/></>}
  {fs.subs.map(([a,b,s],i)=><Sequence key={'s'+i} from={fr(a-fs.a)} durationInFrames={fr(b-a)}><SubT text={s}/></Sequence>)}
  <Dip n={n} inF={3} outF={fs.tail?fr(1.4):6}/>
 </>;};

// müzik: [dosya, başlangıç sn (video), bitiş sn, ses, dosya içi başlangıç]
const MUS:[string,number,number,number,number][]=[
 ['s84/m1.mp3',0,lineEnd(11)+1.5,0.11,0],
 ['s84/m2.mp3',fsStart(FS4)-0.5,lineEnd(112)+2.0,0.07,0],
 ['s84/m3.mp3',T[130]-0.3,fsStart(FS6),0.08,0],
 ['s84/m3.mp3',fsStart(FS6)+FS6.b-FS6.a,lineEnd(135)+2.5,0.08,6],
 ['s84/m3.mp3',T[148]-0.5,TOTAL,0.08,30],
];
const SFX:[string,number,number][]=[
 ['tus',0.6,0.8],['tus',T[140]+0.1,0.8],['tus',T[140]+1.4,0.8],
 ...segs.filter(s=>s.kind==='card').map(s=>['whoosh-low',s.t0,0.45] as [string,number,number]),
 ['boom',T[27]+0.1,0.45],['glitch',T[124]-0.1,0.6],['kagit-yirt',T[78]+0.4,0.5],['sayfa',T[56]+0.1,0.5],
 ...sozlukTicks().map(x=>['tus',x,0.7] as [string,number,number]),
 ['evrak',T[77]+1.0,0.5],['tus',T[83],0.6],['tus',T[84],0.6],
];
const TYPE:[number,number][]=[[T[6]+0.3,0.6],...segs.filter(s=>s.kind==='card'&&s.k!=='END').map(s=>[s.t0+0.4,1.4] as [number,number]),[segs[segs.length-1].t0+0.33,1.2]];

export const Orwell1984=()=>{const f0=0;
 return <AbsoluteFill style={{background:'#000'}}>
  {segs.map((sg,i)=>{const d=fr(sg.t1)-fr(sg.t0);if(d<=0) return null;
   return <Sequence key={i} from={fr(sg.t0)} durationInFrames={d}>
    {sg.kind==='shot'?<ShotView sg={sg}/>:sg.kind==='fs'?<FSView sg={sg}/>:<ChapterCard n={d} title={sg.title!} k={sg.k}/>}
   </Sequence>;})}
  <Grain/>
  {MUS.map(([src,a,b,v,off],i)=>{const d=fr(b-a);return <Sequence key={'m'+i} from={fr(a)} durationInFrames={d}>
   <Audio src={staticFile(src)} startFrom={fr(off)} volume={(f)=>interpolate(f,[0,30,d-45,d],[0,v,v,0],cl)}/></Sequence>;})}
  {SFX.map(([n,s,v],i)=><Sequence key={'x'+i} from={fr(s)} durationInFrames={fr(2.5)}><Audio src={staticFile(`s84/sfx/${n}.mp3`)} volume={v}/></Sequence>)}
  {TYPE.map(([s,d],i)=><Sequence key={'ty'+i} from={fr(s)} durationInFrames={fr(d)}><Audio src={staticFile('s84/sfx/daktilo.mp3')} startFrom={fr(2)} volume={(f)=>interpolate(f,[0,4,fr(d)-6,fr(d)],[0,0.45,0.45,0],cl)}/></Sequence>)}
  {T.map((s,i)=><Sequence key={'v'+i} from={fr(s)} durationInFrames={fr(DURS[i])+4}><Audio src={staticFile(`s84/ses/all/${String(i).padStart(3,'0')}.mp3`)}/></Sequence>)}
 </AbsoluteFill>;};
