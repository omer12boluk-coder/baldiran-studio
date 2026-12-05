import {AbsoluteFill, Audio, interpolate, Sequence, staticFile, useCurrentFrame, useVideoConfig, Easing} from 'remotion';
import {A,C,F,GOLD,CREAM,NAVY,FPS,cl,GROUND,Person,Bubble,Label,Stage,makeCaps,Captions,Hook,Chrome,Scenes,sp,Ud,Notes} from './kit';
const L=[[0,8.829],[8.829,6.426],[15.256,8.829],[24.085,7.314],[31.399,6.113],[37.512,7.549],[45.061,9.404],[54.465,4.441]];
const T=["Bir müzisyen sarayda sazını çaldı. Önce herkes güldü. Sonra herkes ağladı. Sonra herkes uyudu.",
"Anlatılana göre bu müzisyen, İslam dünyasının en büyük filozoflarından biriydi. Farabi.",
"Farabi, yaklaşık 870 yılında Orta Asya'da, Farab'da doğdu. Bağdat'a gitti ve Aristoteles'i yıllarca okudu.",
"Onu o kadar iyi anladı ki, kendisine Aristoteles'ten sonra İkinci Öğretmen, Muallim-i Sani dendi.",
"Müzik üzerine dev bir kitap yazdı. Müziğin insan ruhunu nasıl etkilediğini anlatıyordu.",
"Efsaneye göre Halep'te Seyfüddevle'nin sarayına geldiğinde, kimse onu tanımadı. Sonra sazını çıkardı.",
"Önce herkes güldü, sonra ağladı, sonra derin bir uykuya daldı. Farabi uyuyanları bırakıp sessizce çıktı.",
"Sence müzik, insanı gerçekten değiştirebilir mi? Yorumlara yaz."];
const END=59.6;
const FAR={turban:'#ece6d8',robe:'#2f5a5a',beard:'dark',skin:'#c99872'};
const COURT=['#8a3a3a','#3a5a8a','#7a6a3a','#5a3a7a'];
const Palace=()=> <><rect width="1080" height="1920" fill="url(#skyN)"/>
 {[0,1,2].map(i=><g key={i}><path d={`M${60+i*340} 1500 V820 Q${200+i*340} 640 ${340+i*340} 820 V1500`} fill="#1a2238" stroke="#46547a" strokeWidth="10"/>
   <path d={`M${110+i*340} 1500 V860 Q${200+i*340} 740 ${290+i*340} 860 V1500`} fill="#0e1424"/></g>)}
 <ellipse cx="540" cy="380" rx="200" ry="150" fill="#2a3350"/><rect x="530" y="200" width="20" height="60" fill={GOLD}/><circle cx="540" cy="190" r="14" fill={GOLD}/>
 <rect y={GROUND} width="1080" height="420" fill="#2a1818"/><rect x="120" y={GROUND} width="840" height="420" fill="#6e2424"/>
 <path d={`M120 ${GROUND+30} H960`} stroke={GOLD} strokeWidth="6" strokeDasharray="20 14"/></>;
const faceAt=(f:number,laugh:number,cry:number,sleep:number)=> f<laugh?'neutral':f<cry?'laugh':f<sleep?'cry':'sleep';
const Zs=({x,y,on}:any)=>{const f=useCurrentFrame();if(!on)return null;return <g>{[0,1,2].map(i=>{const t=(f+i*20)%60;return <text key={i} x={x+t*0.8} y={y-t*1.5} fontFamily={A} fontSize={36+i*8} fill={CREAM} opacity={1-t/60}>Z</text>;})}</g>;};
const Court=({f,laugh,cry,sleep,farX=300,showFar=true,playing=true}:any)=> <>
 {showFar && <><Person x={farX} y={1580} s={2.6} {...FAR} arm={playing?'play':'down'}/>{playing&&<Ud x={farX+72} y={1352} s={2.5} r={-35}/>}</>}
 {[0,1,2,3].map(i=>{const fc=faceAt(f,laugh,cry,sleep);return <g key={i}><Person x={600+i*135} y={1660+(i%2)*45} s={2.0} flip robe={COURT[i]} turban={i%2?'#d9c9a8':'#a8322a'} beard={i%2?'dark':'short'} hair="#2a1e14" skin="#c99872" face={fc} rot={fc==='sleep'?-12:0}/>
  <Zs x={580+i*135} y={1300+(i%2)*45} on={fc==='sleep'}/></g>;})}
 {playing && <Notes x={farX+120} y={1100} n={6} spread={360}/>}</>;
const S0=({n}:any)=>{const f=useCurrentFrame();return <Stage n={n} zoom={[1.08,1]}><Palace/><Court f={f} laugh={85} cry={150} sleep={215}/></Stage>;};
const S1=({n}:any)=>{const f=useCurrentFrame();const a=sp(f,10);return <AbsoluteFill><Stage n={n} zoom={[1,1.1]}><rect width="1080" height="1920" fill="url(#skyN)"/>
 <ellipse cx="540" cy="1150" rx="380" ry="480" fill="url(#gold)"/><rect y={GROUND} width="1080" height="420" fill="#121829"/>
 <Person x={540} y={1480} s={3.2} {...FAR}/></Stage>
 <div style={{position:'absolute',top:380,width:'100%',textAlign:'center',opacity:a,transform:`translateY(${(1-a)*30}px)`}}>
  <div style={{fontFamily:A,fontSize:170,color:GOLD,letterSpacing:6,textShadow:'0 6px 26px #000'}}>FARABİ</div>
  <div style={{fontFamily:C,fontStyle:'italic',fontSize:54,color:CREAM,textShadow:'0 4px 16px #000'}}>İslam dünyasının büyük filozofu</div></div></AbsoluteFill>;};
const S2=({n}:any)=>{const f=useCurrentFrame();const p=interpolate(f,[20,110],[0,1],{...cl,easing:Easing.inOut(Easing.quad)});const b=interpolate(f,[140,165],[0,1],cl);
 const path="M860 720 Q620 640 520 860 T240 1080"; const len=900;
 return <Stage n={n} zoom={[1,1.06]}><rect width="1080" height="1920" fill="#101626"/>
 <path d="M80 520 Q300 460 520 560 T1000 520 L1000 1300 Q760 1360 540 1280 T80 1320Z" fill="#2a3350" opacity=".6"/>
 <path d={path} stroke={GOLD} strokeWidth="10" fill="none" strokeDasharray={len} strokeDashoffset={len*(1-p)} strokeLinecap="round"/>
 <circle cx="860" cy="720" r="22" fill={GOLD}/><Label x={860} y={660} text="FARAB" fs={60} color={CREAM}/>
 <circle cx="240" cy="1080" r="22" fill={GOLD} opacity={p>0.95?1:0.3}/><Label x={260} y={1170} text="BAĞDAT" fs={60} color={CREAM} op={p>0.9?1:0}/>
 <Label x={540} y={480} text="~870" fs={110}/>
 <g opacity={b}><rect x="560" y="1300" width="380" height="60" fill="#8a5a2a"/><rect x="580" y="1240" width="340" height="60" fill="#5a3a7a"/><rect x="600" y="1180" width="300" height="60" fill="#3a5a8a"/>
  <Label x={750} y={1150} text="ARİSTOTELES" fs={54}/><Person x={330} y={1480} s={2.2} {...FAR} arm="hold"/></g>
 <rect y={GROUND} width="1080" height="420" fill="#0b1020" opacity={b}/>
</Stage>;};
const S3=({n}:any)=>{const f=useCurrentFrame();const a=sp(f,10),b=sp(f,70),c=sp(f,120);return <Stage n={n} zoom={[1,1.05]}><rect width="1080" height="1920" fill="url(#skyN)"/><rect y={GROUND} width="1080" height="420" fill="#121829"/>
 <g opacity={a}><Person x={290} y={1480} s={2.3} beard="grey" hair="#8a8070" robe={CREAM} skin="#d9a77c"/><Label x={290} y={1000} text="1" fs={200} color={CREAM}/><Label x={290} y={1560} text="ARİSTOTELES" fs={50} color={CREAM}/></g>
 <g opacity={b}><ellipse cx="790" cy="1150" rx="230" ry="380" fill="url(#gold)"/><Person x={790} y={1480} s={2.5} {...FAR}/><Label x={790} y={980} text="2" fs={240}/><Label x={790} y={1560} text="FARABİ" fs={56}/></g>
 <g opacity={c} transform={`translate(0,${(1-c)*30})`}><Label x={540} y={520} text="İKİNCİ ÖĞRETMEN" fs={92} color={CREAM}/><Label x={540} y={620} text="MUALLİM-İ SANİ" fs={84}/></g>
</Stage>;};
const S4=({n}:any)=>{const f=useCurrentFrame();const a=sp(f,6);return <Stage n={n} zoom={[1,1.12]} origin="50% 55%"><rect width="1080" height="1920" fill="url(#skyN)"/>
 <ellipse cx="540" cy="1000" rx="420" ry="420" fill="url(#gold)"/>
 <g transform={`translate(540,1050) scale(${a})`}><path d="M-300 -200 Q0 -240 0 -200 Q0 -240 300 -200 L300 200 Q0 160 0 200 Q0 160 -300 200Z" fill="#efe2c4" stroke="#b08a50" strokeWidth="6"/>
  <path d="M0 -200 V200" stroke="#b08a50" strokeWidth="4"/>
  {[-130,-80,-30,20,70].map(y=><path key={y} d={`M-260 ${y} H-40 M40 ${y} H260`} stroke="#b9a37a" strokeWidth="5"/>)}</g>
 <Label x={540} y={560} text="KİTABÜ'L-MUSİKİ" fs={84}/><Label x={540} y={640} text="EL-KEBİR" fs={64} color={CREAM}/>
 <Notes x={540} y={1250} n={8} spread={600}/>
</Stage>;};
const S5=({n}:any)=>{const f=useCurrentFrame();const walk=interpolate(f,[0,70],[-150,300],{...cl,easing:Easing.out(Easing.quad)});const b=sp(f,75);const u=sp(f,170);
 return <Stage n={n} zoom={[1,1.06]}><Palace/>
 <rect x="440" y="1180" width="200" height="320" rx="16" fill="#c9a24a"/><Person x={540} y={1400} s={2} robe="#8a1e1e" turban={GOLD} beard="dark" hair="#2a1e14" skin="#c99872"/>
 <Label x={540} y={560} text="HALEP · SEYFÜDDEVLE'NİN SARAYI" fs={50} color={CREAM}/>
 {[0,1].map(i=><Person key={i} x={760+i*140} y={1480} s={1.8} flip robe={COURT[i]} turban="#d9c9a8" beard="dark" hair="#2a1e14" skin="#c99872"/>)}
 <Bubble x={830} y={1000} text="Bu da kim?" s={b} fs={50}/>
 <Person x={walk} y={1480} s={2.4} turban="#9a9488" robe="#5a5650" beard="dark" skin="#c99872" arm={u>0.5?'play':'down'}/>
 {u>0.05 && <g transform={`scale(1)`} opacity={u}><Ud x={walk+70} y={1270} s={2.3*u} r={-35}/></g>}
</Stage>;};
const S6=({n}:any)=>{const f=useCurrentFrame();const leave=interpolate(f,[200,280],[300,-200],cl);const playing=f<200;
 return <Stage n={n} zoom={[1,1.06]}><Palace/><Court f={f} laugh={10} cry={75} sleep={145} farX={leave} playing={playing}/></Stage>;};
const S7=({n}:any)=>{const f=useCurrentFrame();const a=sp(f,3,9);return <AbsoluteFill><Stage n={n} zoom={[1,1.06]}><rect width="1080" height="1920" fill="url(#skyN)"/>
 <ellipse cx="540" cy="1250" rx="380" ry="380" fill="url(#gold)"/><Ud x={540} y={1300} s={3.4} r={-20}/><Notes x={540} y={1150} n={8} spread={600}/></Stage>
 <div style={{position:'absolute',top:300,width:'100%',textAlign:'center',transform:`scale(${a})`,padding:'0 40px',boxSizing:'border-box'}}>
  <div style={{fontFamily:A,fontSize:104,lineHeight:1.05,color:CREAM,textShadow:'0 6px 24px #000'}}>SENCE MÜZİK</div>
  <div style={{fontFamily:A,fontSize:104,lineHeight:1.05,color:GOLD,textShadow:'0 6px 24px #000'}}>İNSANI DEĞİŞTİREBİLİR Mİ?</div></div></AbsoluteFill>;};
const CAPS=makeCaps(L,T);
export const Farabi=()=>{const {durationInFrames}=useVideoConfig();
 return <AbsoluteFill style={{background:NAVY}}>
  <Scenes list={[[0,S0],[L[1][0],S1],[L[2][0],S2],[L[3][0],S3],[L[4][0],S4],[L[5][0],S5],[L[6][0],S6],[L[7][0],S7]]} end={END}/>
  <Sequence from={0} durationInFrames={80}><Hook n={80} lines={[["SAZIYLA BİR SARAYI",CREAM,92],["ÖNCE GÜLDÜRDÜ",GOLD,112],["SONRA UYUTTU",CREAM,112]]}/></Sequence>
  <Captions caps={CAPS}/>
  <Audio src={staticFile('f1/voice.mp3')}/>
  <Chrome durationInFrames={durationInFrames}/>
 </AbsoluteFill>;};
