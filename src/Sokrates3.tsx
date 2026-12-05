import {AbsoluteFill, Audio, Img, interpolate, Sequence, staticFile, useCurrentFrame, useVideoConfig, Easing} from 'remotion';
import {loadFont as anton} from '@remotion/google-fonts/Anton';
import {loadFont as cardo} from '@remotion/google-fonts/Cardo';
import {loadFont as fira} from '@remotion/google-fonts/FiraSans';
import data from './scenes3.json';
const A = anton().fontFamily, C = cardo().fontFamily, F = fira().fontFamily;
const GOLD='#deb25c', CREAM='#efe6d4', NAVY='#0e1220';
const FPS=30;
const cl = {extrapolateLeft:'clamp' as const, extrapolateRight:'clamp' as const};
export const TEXTS = [
"MÖ 399, Atina. Beş yüz kişilik bir jüri, yetmiş yaşındaki bir adamın kaderini oyluyor.",
"Bu adam kimseyi öldürmedi. Hiçbir şey çalmadı. Tek bir kitap bile yazmadı. Ama birazdan ölüme mahkûm edilecek.",
"Suçlama ağır: tanrılara saygısızlık ve gençleri yoldan çıkarmak. Oysa birçok tarihçiye göre asıl suçu çok daha basitti. Soru sormak.",
"Bu videoda, tarihin en rahatsız edici adamı Sokrates'in hikâyesini baştan sona anlatacağız. Ve sonunda, onun sorularının neden bugün hâlâ tehlikeli olduğunu, senin hayatınla ne ilgisi olduğunu göreceğiz.",
"Sokrates, MÖ 470 civarında Atina'da doğdu. Babası bir taş ustasıydı, annesi ise bir ebe. Bu ikinci detayı aklında tut, ileride çok önemli olacak.",
"Antik kaynaklara göre yakışıklı bir adam değildi. Basık bir burnu, patlak gözleri ve göbekli bir gövdesi vardı. Çoğu zaman yalınayak dolaşır, hep aynı eski pelerini giyerdi. Paraya da, şöhrete de hiç ilgisi yoktu.",
"Ama bu sakin adam bir korkak da değildi. Atina ordusunda ağır piyade olarak savaştı. Potidaia kuşatmasında, yaralanan genç Alkibiades'i ölümden kurtardığı anlatılır.",
"Arkadaşları onun kışın donmuş topraklarda bile yalınayak yürüdüğünü, açlığa ve soğuğa herkesten iyi dayandığını yazar. Sokrates için beden, ruhun yanında hep ikinci plandaydı.",
"Hayatını değiştiren olay ise bir kehanetti. Sokrates'in çocukluk arkadaşı Khairephon, bir gün Delfi'deki Apollon Tapınağı'na gitti ve kâhine bir soru sordu.",
"Atina'da Sokrates'ten daha bilge biri var mı? Kâhinin cevabı kısaydı. Hayır, yok.",
"Bu cevap Sokrates'i çok şaşırttı. Çünkü kendini hiç de bilge saymıyordu. Tanrı yalan söyleyemezdi, ama kendisi de hiçbir şey bilmiyordu. Bu bilmeceyi çözmek için bir karar verdi.",
"Atina'nın en bilge sayılan insanlarını tek tek bulacak ve onlarla konuşacaktı. Kendisinden daha bilge birini bulursa, kehanetin yanıldığını göstermiş olacaktı.",
"İlk önce politikacılara gitti. Adalet nedir, cesaret nedir, iyi bir yönetici kimdir diye sordu. Hepsi kendinden emin cevaplar verdi.",
"Ama birkaç soru sonra cevaplar birbirini çürütmeye başladı. Bu insanlar bildiklerini sanıyordu, ama aslında bilmiyorlardı.",
"Sonra şairlere gitti. Muhteşem dizeler yazıyorlardı, ama yazdıklarının anlamını sorduğunda açıklayamıyorlardı. Sonra zanaatkârlara gitti. Kendi işlerini gerçekten biliyorlardı, ama tam da bu yüzden her konuyu bildiklerini sanıyorlardı.",
"Ve Sokrates sonunda kehanetin anlamını çözdü. Ben de hiçbir şey bilmiyorum, dedi, ama en azından bilmediğimi biliyorum. Onlar ise bilmediklerini bile bilmiyor.",
"İşte bilgelik buydu. Bütün cevaplara sahip olmak değil, kendi cehaletinin farkında olmak.",
"Sokrates'in yöntemi basitti. Ders vermezdi, sadece soru sorardı. Karşısındakinin cevabını alır, onu yeni bir soruyla sınar, ta ki çelişki ortaya çıkana kadar.",
"Bu yönteme ebelik adını verdi. Tıpkı annesi gibi, o da kendisi bir şey doğurmuyordu. Sadece başkalarının zihnindeki fikirleri dünyaya getirmelerine yardım ediyordu.",
"Gençler bu sohbetlere bayılıyordu. Arkasından gruplar halinde dolaşıyor, şehrin en ünlü adamlarının herkesin önünde nasıl çuvalladığını izliyorlardı. Bu gençlerden biri, ileride Batı felsefesinin temelini atacak olan Platon'du.",
"Ama küçük düşürülen o ünlü adamlar Sokrates'i asla affetmedi. Sokrates kendini bir at sineğine benzetiyordu. Atina büyük, soylu ama tembel bir attı. O da bu atı ısırıp uyandıran sinekti.",
"Sorun şu ki, atlar sinekleri sevmez. Ve fırsat bulduklarında onları ezerler.",
"Sokrates'e karşı öfke yıllar içinde birikti. MÖ 423'te ünlü komedi yazarı Aristofanes, Bulutlar adlı oyununda onu havada bir sepetin içinde asılı duran, gençlerin kafasını karıştıran bir şarlatan olarak sahneledi. Bütün Atina gülüyordu.",
"Sonra işler ciddileşti. Atina, Peloponez Savaşı'nı Sparta'ya kaybetti. Şehirde Otuz Tiran denen kanlı bir yönetim kuruldu. Ve bu tiranların lideri Kritias, bir zamanlar Sokrates'in sohbetlerine katılan biriydi.",
"Atinalılar ister istemez bir bağlantı kurdu. Alkibiades Sparta'nın tarafına geçmişti, Kritias ise bir tirandı. İkisi de Sokrates'in çevresindendi. Acaba bu adam gençleri gerçekten zehirliyor muydu?",
"Oysa Sokrates tiranlara da boyun eğmemişti. Ondan masum bir adamı, Salamisli Leon'u tutuklaması istendiğinde emri reddetti ve sessizce evine gitti. Bu itaatsizlik ona hayatına mal olabilirdi.",
"Demokrasi geri geldiğinde bir af ilan edildi. Eski siyasi suçlar için kimse yargılanamıyordu. Ama dine karşı suçlar başka meseleydi. Ve MÖ 399'da Meletos, Anytos ve Lykon adlı üç adam Sokrates'i mahkemeye verdi.",
"Sokrates savunmasında özür dilemedi, ağlamadı, çocuklarını acındırmak için mahkemeye getirmedi. Bunun yerine jüriye, tam da onları kızdıran şeyi yaptı. Sorular sordu.",
"Oylama yapıldı. Sokrates suçlu bulundu. Ama fark sadece otuz oy kadardı. Kendi sözlerine göre, otuz kişi fikrini değiştirseydi beraat edecekti.",
"Atina hukukuna göre, suçlu bulunan kişi kendi cezasını önerebilirdi. Herkes onun sürgünü seçmesini bekliyordu. Sokrates ise şehre yaptığı iyilikler için devletin ona ömür boyu bedava yemek vermesini önerdi.",
"Jüri çıldırdı. Antik kaynaklara göre ikinci oylamada ölüm cezası, ilkinden çok daha büyük bir farkla kabul edildi. Sokrates bir kâse baldıran zehri içerek ölecekti.",
"Ama infaz hemen gerçekleşmedi. O sırada Delos adasına kutsal bir gemi gönderilmişti ve gemi dönene kadar Atina'da kimse idam edilemezdi. Sokrates yaklaşık bir ay hapiste bekledi.",
"Bir sabah eski dostu Kriton hücresine geldi. Gardiyanlarla anlaşılmıştı, kaçış planı hazırdı. Sokrates'in tek yapması gereken kapıdan çıkıp gitmekti.",
"Sokrates reddetti. Bütün hayatım boyunca bu şehrin yasaları altında yaşadım, dedi. Haksızlığa uğradım diye şimdi yasaları çiğnersem, bütün söylediklerim yalan olur.",
"Gemi döndü. Sokrates son gününü dostlarıyla ruhun ölümsüzlüğünü tartışarak geçirdi. Akşam olduğunda zehri getirdiler. Kâseyi sakin bir şekilde aldı ve tek yudumda içti.",
"Dostları ağlamaya başladığında onları azarladı. Ölmekte olan oydu, ama en sakin olan da oydu. Son sözleri neredeyse bir şakaydı. Kriton, Asklepios'a bir horoz borçluyuz. Ödemeyi unutma.",
"Atina Sokrates'i susturduğunu sandı. Ama yanıldı. Öğrencisi Platon onun sorularını yazıya geçirdi. Platon'un öğrencisi Aristoteles oldu, Aristoteles'in öğrencisi ise Büyük İskender. O sorular bütün dünyaya yayıldı.",
"Sokrates mahkemede unutulmaz bir cümle söylemişti. Sorgulanmamış bir hayat, yaşanmaya değmez.",
"Peki sen en son ne zaman, kesin doğru bildiğin bir şeyi sorguladın? Belki de asıl tehlikeli olan, soru sormak değil, hiç sorgulamadan yaşamaktır.",
"Bu hikâye seni düşündürdüyse yorumlara yaz. Felsefe ve tarihi sorgulayarak anlattığımız Baldıran'a abone olmayı unutma. Bir sonraki hikâyede görüşmek üzere."];
const LINES = (data.lines as number[][]).map(([t,d],i)=>({t,d,text:TEXTS[i]}));
const END = 478;
function chunks(line:{t:number;d:number;text:string}) {
  const words=line.text.split(' '); const out:string[]=[]; let cur='';
  for (const w of words) { if ((cur+' '+w).trim().length>46 && cur) {out.push(cur.trim()); cur=w;} else cur+=' '+w; }
  if (cur.trim()) out.push(cur.trim());
  const total=out.reduce((a,b)=>a+b.length,0); let acc=line.t;
  return out.map(c=>{const d=line.d*c.length/total; const r={t:acc,d,text:c}; acc+=d; return r;});
}
const QS = LINES[37].t+2.2, QE = LINES[37].t+LINES[37].d+0.2;
const CAPS = LINES.flatMap(chunks).filter(c=>!(c.t>=QS-0.3 && c.t<QE));
const lim=(s:number,v:number)=>{const m=(s-1)/(2*s)*100-0.3; return Math.max(-m,Math.min(m,v));};
const Scene = ({img,dur,kb}:{img:string;dur:number;kb:number[]}) => {
  const f=useCurrentFrame(); const n=dur*FPS;
  const p=interpolate(f,[0,n],[0,1],{...cl,easing:Easing.inOut(Easing.quad)});
  const s=kb[0]+(kb[3]-kb[0])*p; const x=lim(s,kb[1]+(kb[4]-kb[1])*p), y=lim(s,kb[2]+(kb[5]-kb[2])*p);
  const op=interpolate(f,[0,18,n-18,n],[0,1,1,0],cl);
  return <AbsoluteFill style={{opacity:op}}><Img src={staticFile(`s3/${img}.jpg`)} style={{width:'100%',height:'100%',objectFit:'cover',transform:`scale(${s}) translate(${x}%,${y}%)`}}/></AbsoluteFill>;
};
const Caption = ({text,n}:{text:string;n:number}) => { const f=useCurrentFrame(); const o=interpolate(f,[0,5,n-4,n],[0,1,1,0],cl);
  return <div style={{position:'absolute',bottom:64,left:0,right:0,textAlign:'center',opacity:o}}>
    <span style={{fontFamily:F,fontWeight:600,fontSize:48,color:CREAM,background:'rgba(10,13,24,.66)',padding:'8px 22px',borderRadius:10}}>{text}</span></div>; };
const Chapter = ({num,title}:{num:string;title:string}) => { const f=useCurrentFrame(); const o=interpolate(f,[0,15,135,150],[0,1,1,0],cl); const x=interpolate(f,[0,20],[-30,0],cl);
  return <div style={{position:'absolute',top:50,left:60,opacity:o,transform:`translateX(${x}px)`,textShadow:'0 4px 18px #000',background:'linear-gradient(90deg, rgba(10,13,24,.82), rgba(10,13,24,.55) 75%, rgba(10,13,24,0))',padding:'18px 90px 20px 30px',borderRadius:12}}>
    <div style={{fontFamily:A,fontSize:40,color:GOLD,letterSpacing:6}}>BÖLÜM {num}</div>
    <div style={{fontFamily:C,fontStyle:'italic',fontSize:58,color:CREAM,marginTop:-4}}>{title}</div></div>; };
const Title = ({n}:{n:number}) => { const f=useCurrentFrame(); const o=interpolate(f,[0,20,n-20,n],[0,1,1,0],cl); const s=interpolate(f,[0,60],[1.08,1],cl);
  return <AbsoluteFill style={{justifyContent:'center',alignItems:'center',opacity:o,background:'radial-gradient(circle, rgba(10,13,24,.2), rgba(10,13,24,.75))'}}>
    <div style={{transform:`scale(${s})`,textAlign:'center',marginTop:-140}}>
      <div style={{fontFamily:A,fontSize:190,color:GOLD,letterSpacing:6,textShadow:'0 6px 30px #000'}}>SOKRATES</div>
      <div style={{fontFamily:C,fontStyle:'italic',fontSize:60,color:CREAM,marginTop:-8,textShadow:'0 4px 18px #000'}}>Soru sorduğu için idam edilen adam</div></div></AbsoluteFill>; };
const Quote = ({n}:{n:number}) => { const f=useCurrentFrame(); const o=interpolate(f,[0,20,n-15,n],[0,1,1,0],cl);
  return <AbsoluteFill style={{justifyContent:'center',alignItems:'center',opacity:o,background:'rgba(10,13,24,.55)'}}>
    <div style={{textAlign:'center',maxWidth:1400,marginTop:-120}}>
      <div style={{fontFamily:C,fontSize:160,color:GOLD,lineHeight:0.6}}>“</div>
      <div style={{fontFamily:C,fontStyle:'italic',fontSize:84,color:CREAM,lineHeight:1.15,textShadow:'0 4px 20px #000'}}>Sorgulanmamış bir hayat, yaşanmaya değmez.</div>
      <div style={{fontFamily:A,fontSize:40,color:GOLD,letterSpacing:6,marginTop:24}}>SOKRATES · SAVUNMA</div></div></AbsoluteFill>; };
const EndCard = () => { const f=useCurrentFrame(); const o=interpolate(f,[0,20],[0,1],cl);
  return <AbsoluteFill style={{justifyContent:'center',alignItems:'center',opacity:o,background:'radial-gradient(circle, rgba(10,13,24,.3), rgba(10,13,24,.85))'}}>
    <div style={{textAlign:'center',marginTop:-140}}>
      <div style={{fontFamily:A,fontSize:150,color:GOLD,letterSpacing:8}}>BALDIRAN</div>
      <div style={{fontFamily:C,fontStyle:'italic',fontSize:52,color:CREAM}}>Felsefe ve tarih, sorgulayarak.</div>
      <div style={{display:'inline-block',marginTop:30,fontFamily:F,fontWeight:700,fontSize:40,color:NAVY,background:GOLD,padding:'12px 38px',borderRadius:99}}>ABONE OL</div></div></AbsoluteFill>; };
export const Sokrates3 = () => { const f=useCurrentFrame(); const {durationInFrames}=useVideoConfig();
  const imgs=data.img as string[]; const kbs=data.kb as number[][];
  return <AbsoluteFill style={{background:NAVY}}>
    {LINES.map((l,i)=>{const s=Math.max(0,l.t-0.35); const e=i<LINES.length-1?LINES[i+1].t+0.35:END; return <Sequence key={i} from={Math.round(s*FPS)} durationInFrames={Math.round((e-s)*FPS)}><Scene img={imgs[i]} dur={e-s} kb={kbs[i]}/></Sequence>;})}
    <AbsoluteFill style={{background:'radial-gradient(ellipse at center, rgba(0,0,0,0) 58%, rgba(6,8,16,.72) 100%)'}}/>
    {(data.chapters as any[]).map(([li,num,title])=><Sequence key={'ch'+li} from={Math.round((LINES[li].t+0.4)*FPS)} durationInFrames={150}><Chapter num={num} title={title}/></Sequence>)}
    <Sequence from={Math.round(LINES[3].t*FPS)} durationInFrames={Math.round(LINES[3].d*FPS)}><Title n={Math.round(LINES[3].d*FPS)}/></Sequence>
    <Sequence from={Math.round((LINES[37].t+2.2)*FPS)} durationInFrames={Math.round((LINES[37].d-2.0)*FPS)}><Quote n={Math.round((LINES[37].d-2.0)*FPS)}/></Sequence>
    <Sequence from={Math.round(LINES[39].t*FPS)}><EndCard/></Sequence>
    {CAPS.map((c,i)=>{const n=Math.max(8,Math.round(c.d*FPS)); return <Sequence key={'c'+i} from={Math.round(c.t*FPS)} durationInFrames={n}><Caption text={c.text} n={n}/></Sequence>;})}
    <Audio src={staticFile('s3/voice.mp3')}/>
    <div style={{position:'absolute',top:0,left:0,height:6,width:`${(f/durationInFrames)*100}%`,background:GOLD,opacity:.85}}/>
  </AbsoluteFill>; };
