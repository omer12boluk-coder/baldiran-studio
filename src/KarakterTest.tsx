// Karakter/yüz denemesi (kredisiz).
import {AbsoluteFill} from 'remotion';
import {Defs,Person,CREAM,A,F} from './kit';
const T=({x,y,t}:any)=><text x={x} y={y} textAnchor="middle" fontFamily={F} fontWeight={700} fontSize="34" fill={CREAM}>{t}</text>;
export const KarakterTest=()=> <AbsoluteFill style={{background:'#0e1220'}}>
 <svg width="1080" height="1920" viewBox="0 0 1080 1920"><Defs/>
  <text x="540" y="150" textAnchor="middle" fontFamily={A} fontSize="64" fill={CREAM}>KRALİÇE: 3 SAÇ</text>
  <Person x={180} y={720} s={2.1} robe="#8a5a9e" wig="#e2c27a" ws={1} crown/><T x={180} y={830} t="1 · topuz + bukle"/>
  <Person x={540} y={720} s={2.1} robe="#8a5a9e" wig="#e2c27a" ws={2} crown talk/><T x={540} y={830} t="2 · uzun"/>
  <Person x={900} y={720} s={2.1} robe="#8a5a9e" wig="#e2c27a" ws={3} crown face="laugh"/><T x={900} y={830} t="3 · kısa dalgalı"/>
  <text x="540" y="1000" textAnchor="middle" fontFamily={A} fontSize="64" fill={CREAM}>YANDAN (PROFİL)</text>
  <Person x={180} y={1560} s={2.1} robe="#8a5a9e" wig="#e2c27a" ws={2} crown view="side" talk/>
  <Person x={540} y={1560} s={2.1} robe="#4a5a3a" hair="#6b5a48" beard="short" view="side" arm="point" face="angry"/>
  <Person x={900} y={1560} s={2.1} robe="#3a3a4a" hair="#5a4030" view="side" flip face="surprised"/>
 </svg></AbsoluteFill>;
