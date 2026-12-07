import {Composition} from 'remotion';
import {Sokrates3} from './Sokrates3';
import {Diyojen} from './Diyojen';
import {Marcus} from './Marcus';
import {Farabi} from './Farabi';
import {Mohac} from './Mohac';
import {Theseus,THESEUS_FRAMES} from './Theseus';
import {Epiktetos,EPI_FRAMES} from './Epiktetos';
import {Arsimet,ARS_FRAMES} from './Arsimet';
import {Kapak1984} from './Kapak1984';
import {Banner} from './Banner';
import {Profil} from './Profil';
import {Parca1984,PARCA_FRAMES} from './Parca1984';
import {Deneme1984,DENEME_FRAMES} from './Deneme1984';
import {Orwell1984,ORWELL_FRAMES} from './Orwell1984';
import {KarakterTest} from './KarakterTest';
import {Antoinette,ANT_FRAMES} from './Antoinette';
import {Napolyon,NAP_FRAMES} from './Napolyon';
import {Orwell1984Short,SHORT84_FRAMES} from './Orwell1984Short';
export const RemotionRoot = () => (<>
  <Composition id="Profil" component={Profil} durationInFrames={1} fps={30} width={800} height={800}/>
  <Composition id="Banner" component={Banner} durationInFrames={1} fps={30} width={2560} height={1440} defaultProps={{g:1,guide:false,tx:0.5}}/>
  <Composition id="Kapak1984" component={Kapak1984} durationInFrames={1} fps={30} width={1280} height={720} defaultProps={{v:1}}/>
  <Composition id="Antoinette" component={Antoinette} durationInFrames={ANT_FRAMES} fps={30} width={1080} height={1920}/>
  <Composition id="Napolyon" component={Napolyon} durationInFrames={NAP_FRAMES} fps={30} width={1080} height={1920}/>
  <Composition id="KarakterTest" component={KarakterTest} durationInFrames={60} fps={30} width={1080} height={1920}/>
  <Composition id="Orwell1984Short" component={Orwell1984Short} durationInFrames={SHORT84_FRAMES} fps={30} width={1080} height={1920}/>
  <Composition id="Orwell1984" component={Orwell1984} durationInFrames={ORWELL_FRAMES} fps={30} width={1920} height={1080}/>
  <Composition id="Deneme1984" component={Deneme1984} durationInFrames={DENEME_FRAMES} fps={30} width={1920} height={1080}/>
  <Composition id="Parca1984" component={Parca1984} durationInFrames={PARCA_FRAMES} fps={30} width={1920} height={1080}/>
  <Composition id="Sokrates3" component={Sokrates3} durationInFrames={14340} fps={30} width={1920} height={1080}/>
  <Composition id="Diyojen" component={Diyojen} durationInFrames={1560} fps={30} width={1080} height={1920}/>
  <Composition id="Marcus" component={Marcus} durationInFrames={1740} fps={30} width={1080} height={1920}/>
  <Composition id="Farabi" component={Farabi} durationInFrames={1788} fps={30} width={1080} height={1920}/>
  <Composition id="Mohac" component={Mohac} durationInFrames={1152} fps={30} width={1080} height={1920}/>
  <Composition id="Theseus" component={Theseus} durationInFrames={THESEUS_FRAMES} fps={30} width={1080} height={1920}/>
  <Composition id="Epiktetos" component={Epiktetos} durationInFrames={EPI_FRAMES} fps={30} width={1080} height={1920}/>
  <Composition id="Arsimet" component={Arsimet} durationInFrames={ARS_FRAMES} fps={30} width={1080} height={1920}/>
</>);
