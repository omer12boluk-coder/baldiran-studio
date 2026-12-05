// Yazı tipleri projenin içinden yüklenir (public/fonts, latin + latin-ext = Türkçe).
// Render sırasında Google Fonts'a bağlanmaya gerek kalmaz.
import {loadFont} from '@remotion/fonts';
import {staticFile} from 'remotion';
import list from '../public/fonts/fonts.json';
let started=false;
export const loadLocalFonts=()=>{if(started) return; started=true;
 for(const x of list as {family:string;style:string;weight:string;file:string;range:string}[])
  loadFont({family:x.family,url:staticFile(`fonts/${x.file}`),weight:x.weight,style:x.style,unicodeRange:x.range,format:'woff2'});};
