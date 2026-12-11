import {Composition} from 'remotion';
import {Sokrates3} from './Sokrates3';
import {Sokrates4,SOKRATES4_FRAMES} from './Sokrates4';
import {Diyojen} from './Diyojen';
import {Marcus} from './Marcus';
import {Farabi} from './Farabi';
import {Mohac} from './Mohac';
import {Theseus,THESEUS_FRAMES} from './Theseus';
import {Zenon,ZENON_FRAMES} from './Zenon';
import {Gladyator,GLADYATOR_FRAMES} from './Gladyator';
import {DiyojenUzun,DIYOJEN_UZUN_FRAMES} from './DiyojenUzun';
import {Satranc,SATRANC_FRAMES} from './Satranc';
export const RemotionRoot = () => (<>
  <Composition id="Sokrates3" component={Sokrates3} durationInFrames={14340} fps={30} width={1920} height={1080}/>
  <Composition id="Sokrates4" component={Sokrates4} durationInFrames={SOKRATES4_FRAMES} fps={30} width={1920} height={1080}/>
  <Composition id="Diyojen" component={Diyojen} durationInFrames={1560} fps={30} width={1080} height={1920}/>
  <Composition id="Marcus" component={Marcus} durationInFrames={1740} fps={30} width={1080} height={1920}/>
  <Composition id="Farabi" component={Farabi} durationInFrames={1788} fps={30} width={1080} height={1920}/>
  <Composition id="Mohac" component={Mohac} durationInFrames={1152} fps={30} width={1080} height={1920}/>
  <Composition id="Theseus" component={Theseus} durationInFrames={THESEUS_FRAMES} fps={30} width={1080} height={1920}/>
  <Composition id="Satranc" component={Satranc} durationInFrames={SATRANC_FRAMES} fps={30} width={1920} height={1080}/>
  <Composition id="DiyojenUzun" component={DiyojenUzun} durationInFrames={DIYOJEN_UZUN_FRAMES} fps={30} width={1920} height={1080}/>
  <Composition id="Gladyator" component={Gladyator} durationInFrames={GLADYATOR_FRAMES} fps={30} width={1080} height={1920}/>
  <Composition id="Zenon" component={Zenon} durationInFrames={ZENON_FRAMES} fps={30} width={1080} height={1920}/>
</>);
