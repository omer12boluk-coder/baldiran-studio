import {geoMercator,geoPath} from 'd3-geo';
import {feature} from 'topojson-client';
import fs from 'fs';
// Diyojen uzun videosu için harita yolu: Natural Earth (world-atlas, kamu malı) 10m kıyı çizgisi, Mercator.
const topo=JSON.parse(fs.readFileSync('node_modules/world-atlas/land-10m.json'));
const land=feature(topo,topo.objects.land);
const proj=geoMercator().center([28.4,38.6]).scale(4300).translate([960,540]);
const path=geoPath(proj);
// clip to region via d3 clipExtent
proj.clipExtent([[-50,-50],[1970,1130]]);
const d=path(land);
const cities={Sinop:[35.15,42.03],Atina:[23.73,37.98],Egine:[23.43,37.75],Girit:[24.9,35.3],Korint:[22.93,37.91],Delfi:[22.5,38.48],Istanbul:[29.0,41.02],Canakkale:[26.4,40.15],Iraklion:[25.13,35.34],Karadeniz:[34.2,43.1],Ege:[25.3,38.9],Akdeniz:[28.5,34.4],Anadolu:[32.5,39.2],Yunanistan:[21.9,39.6]};
const pts={};for(const[k,v] of Object.entries(cities)) pts[k]=proj(v).map(x=>Math.round(x));
fs.writeFileSync('src/dymap.json',JSON.stringify({d,pts}));
console.log(d.length,pts);
