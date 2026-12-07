// Karakter/yüz denemesi (kredisiz): karşıdan iki göz, yandan tek göz + burun.
import {AbsoluteFill} from 'remotion';
import {Defs,Person,CREAM,GOLD,A} from './kit';
export const KarakterTest=()=> <AbsoluteFill style={{background:'#0e1220'}}>
 <svg width="1080" height="1920" viewBox="0 0 1080 1920"><Defs/>
  <text x="540" y="200" textAnchor="middle" fontFamily={A} fontSize="70" fill={CREAM}>KARŞIDAN · YANDAN</text>
  <Person x={270} y={700} s={2.2} robe="#8a5a9e" wig="#e9e4da" crown face="neutral"/>
  <Person x={800} y={700} s={2.2} robe="#8a5a9e" wig="#e9e4da" crown view="side" flip face="laugh"/>
  <Person x={270} y={1250} s={2.2} robe="#4a5a3a" hair="#6b5a48" face="sad"/>
  <Person x={800} y={1250} s={2.2} robe="#3a3a4a" hair="#8a8a8a" view="side" talk face="neutral"/>
  <Person x={270} y={1800} s={2.2} robe="#6a3a2a" face="angry" beard="short"/>
  <Person x={800} y={1800} s={2.2} robe="#2a4a6a" face="surprised"/>
 </svg></AbsoluteFill>;
