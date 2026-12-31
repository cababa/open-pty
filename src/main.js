import {channel} from './north.js'
import {districtTile} from './centro.js'
import {stairsByTile} from './hills.js'
import {cover} from './west.js'
import {stadiumPads,crossingMeshes,tideMask} from './crossings.js'
import {buildRoad} from './roadway.js'
import {buildWoodland} from './canopy.js'
import {cutTerrain,tunnelRoofs,locate,driveHeight} from './centenario.js'
import {roadDecks} from './decks.js'
import inspections from '../inspections.json'
import * as T from 'three'
import {OrbitControls} from 'three/addons/controls/OrbitControls.js'
import {makeTerrain,terrainMesh} from './relief.js'
import {tileMeshes,ocean,coveredOutlines} from './geometry.js'
import {nativeSites,controller} from './native.js'
import {creditCamera} from './credit_camera.js'
import {tiles as skylineTiles,terrainBytes} from '#scene-list'
import {skyline,screenDemand} from './skyline.js'
import {binary} from './binary.js'
import {tour} from './tour.js'
import {stationPads,nativePads,prepareMetro} from './metro.js'

const $ = selector => document.querySelector(selector)
const canvas = $('#city')
const renderer = new T.WebGLRenderer({canvas,antialias:true})
renderer.shadowMap.enabled = true
renderer.shadowMap.type = T.PCFShadowMap
const scene = new T.Scene()
scene.background = new T.Color(0xd6ebee)
scene.fog = new T.FogExp2(0xd6ebee,.000245)
// At ordinary fog densities, 15.5 km transmits under 0.01% of the
// shaded colour. Extend the clipping plane for the clearer lake view.
const camera = new T.PerspectiveCamera(43,1,2,15500)
const controls = new OrbitControls(camera,canvas)
controls.maxPolarAngle = Math.PI*.465
controls.minDistance = 80
controls.maxDistance = 5800
controls.screenSpacePanning = false
controls.zoomToCursor = true
controls.mouseButtons = {LEFT:T.MOUSE.PAN,MIDDLE:T.MOUSE.DOLLY,RIGHT:T.MOUSE.ROTATE}
controls.touches = {ONE:T.TOUCH.PAN,TWO:T.TOUCH.DOLLY_ROTATE}
controls.listenToKeyEvents(window)
const sun = new T.DirectionalLight(0xfff0d7,2.45)
sun.castShadow = true
sun.shadow.mapSize.set(2048,2048)
sun.shadow.normalBias = 1
sun.shadow.bias = -.00018
scene.add(sun,sun.target,new T.HemisphereLight(0xf1faff,0xb5c7d2,1.75))
async function load(file) {
  const res = await fetch('./city/'+file)
  if (!res.ok) throw Error(file)
  return res.json()
}
async function resource(file){
  if(file==='relief/heights.bin')return binary('./'+file,terrainBytes)
  const res=await fetch('./'+file)
  if(!res.ok)throw Error('Missing geography '+file)
  return res.json()
}
const [manifest,corridors,grid,samples,route,crossings,west,east,north,pacora,avenidas,bridges]=
  await Promise.all(['city/manifest.json','corridors.json','relief/grid.json','relief/heights.bin',
    'centenario.json','crossings.json','west.json','east.json','north.json','pacora.json',
    'avenidas.json','decks.json'].map(resource))
const models=nativeSites()
const inView=screenDemand(models)
const wake=()=>requestAnimationFrame(()=>{lastUpdate=-Infinity;dirty=true})
const updateSkyline=skyline(skylineTiles,models,wake)
const project=(lon,lat)=>[(lon-manifest.origin[0])*manifest.scale[0],(manifest.origin[1]-lat)*manifest.scale[1]]
const bridgeRoads=new Set(models.flatMap(m=>m.suppressedRoads))
const {ways:decks,ties}=roadDecks(bridges)
const raw=makeTerrain(grid,samples)
const platforms=[...nativePads(),...stationPads(raw),...stadiumPads(raw)]
const roadwayY=driveHeight(route)
const flatIds=new Set(crossings.outlet.flats.map(f=>'w'+f.id))
const streams={'-1_-7':channel(north.stream)}
for(const [tile,river] of Object.entries(pacora.streams)) streams[tile]=channel(river)
const hillside=new Set(pacora.slopes.ways)
const paths=new Map(pacora.walks.map(w=>[w.id,w]))
for(const w of west.ways)w.width=avenidas.widths[w.id]??w.width
const elevation=cutTerrain(makeTerrain(grid,samples,[...platforms,...ties,...north.waterLevels,...pacora.waterLevels,...pacora.slopes.anchors]),[...route.ways,...crossings.ways,...east.ways,...west.ways,...north.ways,...pacora.ways,...avenidas.ways,...Object.values(streams)])
for(const w of crossings.ways) bridgeRoads.add(w.id)
scene.add(ocean(tideMask(crossings)),...crossingMeshes(crossings,elevation))
for(const w of [...decks,...route.ways,...west.ways,...east.ways,...east.curbs,...north.ways,...pacora.ways,...avenidas.ways]) {
  bridgeRoads.add(w.id)
  if(avenidas.openings[w.id]) w.openEdges=avenidas.openings[w.id]
  w.groundY=w.points.map(([x,,z])=>elevation(x,z))
  w.elevation=elevation
}
scene.add(buildRoad(T,decks),buildRoad(T,north.ways),buildRoad(T,pacora.ways),buildRoad(T,avenidas.ways))
scene.add(buildRoad(T,west.ways),cover(T,west.ways,elevation))
scene.add(buildRoad(T,[...east.ways,...east.curbs]),buildRoad(T,route.ways,route.obstacles),tunnelRoofs(T,route.ways))
const offTrack=prepareMetro(corridors,elevation)
const replaced = new Set([...coveredOutlines,...models.flatMap(m=>m.replaces || []),...models.flatMap(m=>m.coveredParts || [])])
// These two mapped storey layers share their roof elevation. Keep the
// larger envelope in the scene and both source rows in the database.
if (manifest.timestamp==='2026-12-26T21:21:21Z') replaced.add('w388733604')
function place(m) {
  const [x,z]=project(m.lon,m.lat)
  m.object.position.set(x,m.groundM ?? elevation(x,z),z)
  m.object.traverse(child=>{
    if(child.isMesh) {
      child.receiveShadow = true
      child.castShadow = true
      child.userData.landmark = m
    }
  })
  scene.add(m.object)
}

for(const m of models) if(m.object) place(m)

const updateSites=controller(models,(m,incoming)=>{
  scene.remove(m.object)
  m.object=incoming
  place(m)
},wake)

const views = [
  ['Bayfront',-575,-818,1840,22,22],
  ['Casco Viejo',-1645,1930,330,66,33],
  ['Av. Balboa',-473,-855,1050,52,22],
  ['Downtown',91,-1540,790,34,27],
  ['Punta Pacífica',1145,-528,1010,104,23],
  ['Costa del Este',5975,-4810,1110,15,25],
  ['San Felipe',-1815,1978,315,-93,40],
  ['Teatro',-1440,1935,186,143,34],
  ['Las Américas',-4957,2860,1040,32,14],
  ['Centenario',-12670,-6820,1260,67,15],
  ['Biomuseo',-2725,4204,229,-68,21],
  ['Panamá Pacífico',-8255,5570,181,95,23],
  ['Arraiján',-14665,2033,214,19,32],
  ['Miraflores',-7866,-2933,296,100,26],
  ['Panamá Viejo',3825,-4070,210,-74,27],
  ['Tocumen',14240,-10230,1170,65,39],
]
const inspectionViews = []
for (const [code,item] of Object.entries(inspections)) {
  const [lat,lon]=item.at
  const [x,z]=project(lon,lat)
  inspectionViews.push([code,item.name,x,z,item.radius*1.8,18,45])
  item.streets.forEach(({at:[lat,lon],bearing},j)=>{
    const [eyeX,eyeZ]=project(lon,lat)
    const heading=bearing*Math.PI/180
    inspectionViews.push([code+'-'+(j+1),item.name+' · '+(j+1),
      eyeX+Math.sin(heading)*80,eyeZ-Math.cos(heading)*80,80,-bearing,7])
  })
}
const crossingViews = [
  ['E1-stadium','Rommel Fernández',5557,-7285,405,148,39],
  ['E1-gate','Rommel · Entrance',5470,-7288,94,-92,3],
  ['E1-bowl','Rommel · Stands',5556,-7303,80,18,5],
  ['E1-pitch','Rommel · Pitch',5557,-7285,132,-5,26],
  ['Carew-park','Rod Carew',-2794,-7914,410,-27,42],
  ['Carew-stands','Rod Carew · Stands',-2794,-7914,320,154.5,36],
  ['Carew-diamond','Rod Carew · Diamond',-2794,-7914,153,-22,24],
  ['C4-estuary','Río Abajo · Estuary',4140,-4210,1120,10,51],
  ['C4-river','Río Abajo · Banks',3960,-4730,452,49,38],
  ['C4-bay','Corredor Sur · Viaduct',3630,-3420,807,-7,15],
  ['C4-road','Corredor Sur · Eastbound',3700,-3475,100,-54.84,4],
  ['E1-shore','Costa del Este · Approach',4480,-4206,393,-31,12],
  ['E1-access','Costa del Este · Overpass',4955,-5052,422,36,36],
  ['C3-norte','Corredor Norte · Loops',-1402,-7640,665,-31,47],
  ['C3-deck','Corredor Norte · Crossing',-1402,-7640,151,-27,13]
]
const skylineViews=[
  ['C1-bayfront','Bayfront Tower',-145,-679,159,57,16,51],
  ['street-centro-bayfront','Bayfront Tower · Calle',-149,-670,111,45,-21],
  ['street-centro-bayfront-detail','Bayfront Tower · Fachada',-148,-645,25,29,-7],
  ['C1-grandbay','Grandbay Tower',20,-658,213,51,16,64],
  ['street-centro-grandbay','Grandbay Tower · Calle',22,-652,117,61,-24.9],
  ['street-centro-grandbay-detail','Grandbay Tower · Fachada',20,-633,32,-28,-7],
  ['C1-balboaportal','Avenida Balboa · Galería oeste',-190,-681,117,28,39,9],
  ['street-centro-balboaportal','Avenida Balboa · Galería oeste · Calle',-188,-662,34,29,-7.7],
  ['street-centro-balboaportal-detail','Avenida Balboa · Galería oeste · Fachada',-182,-662,15,-32,-6],
  ['C1-innova','Innova Soft Latama',-119,-680,116,16,39,9],
  ['street-centro-innova','Innova Soft Latama · Calle',-120,-644,25,-24,-6],
  ['street-centro-innova-detail','Innova Soft Latama · Fachada',-115,-642,12.6,-28,-4],
  ['C1-baymall','PH Bay Mall',68,-651,123,24,39,10],
  ['street-centro-baymall','PH Bay Mall · Calle',64,-633,38,31,-8],
  ['street-centro-baymall-detail','PH Bay Mall · Fachada',57,-630,15,33,-6],
  ['C1-skybiz','Sky Business Center',158,-640,166,26,39,10],
  ['street-centro-skybiz','Sky Business Center · Calle',150,-610,26,19,-7],
  ['street-centro-skybiz-detail','Sky Business Center · Fachada',150,-610,14.4,-33,-5],
  ['C1-balboavelo','Marbella · Terraza comercial',-77,-675,113,22,43,11],
  ['street-centro-balboavelo','Marbella · Terraza comercial · Calle',-68,-651,35,-21,-7],
  ['street-centro-balboavelo-detail','Marbella · Terraza comercial · Fachada',-62,-649,15,20,-13],
  ['C1-abeja','Edificio La Abeja',-1332,133,76,88,24,9],
  ['street-centro-abeja','Edificio La Abeja · Calle',-1322,134,44,101,-8.6],
  ['street-centro-abeja-detail','Edificio La Abeja · Fachada',-1329.7,155.6,21.2,14,-10.5],
  ['H4-bancocentral','Banco Nacional · Avenida Central',-2273,1421,45,-149,29,23.9],
  ['street-centro-bancocentral','Banco Nacional · Avenida Central · Calle',-2276,1416,26,171,-13.8],
  ['street-centro-bancocentral-detail','Banco Nacional · Avenida Central · Fachada',-2277,1413,13.8,-160,-11.4],
  ['H4-esquinacentral','Balboa · Esquina de Avenida Central',-2301,1367,39,111,42,15.4],
  ['street-centro-esquinacentral','Balboa · Esquina de Avenida Central · Calle',-2296,1365,17,78,-8.4],
  ['street-centro-esquinacentral-detail','Balboa · Esquina de Avenida Central · Fachada',-2294.6,1364,12.5,124,-7],
  ['H4-centralgaleria','Avenida Central · Galería angosta',-2292,1375,32,121,44,14.2],
  ['street-centro-centralgaleria','Avenida Central · Galería angosta · Calle',-2289,1374.5,15.5,134,-10],
  ['street-centro-centralgaleria-detail','Avenida Central · Galería angosta · Fachada',-2289,1374.5,12.3,100,-6],
  ['H4-vendela','Vendela Central',-2259,1313,98,-46,43,25],
  ['street-centro-vendela','Vendela Central · Calle',-2287.5,1334,18,-108,-23],
  ['street-centro-vendela-detail','Vendela Central · Fachada',-2284,1341,12.4,-69,-6],
  ['H4-balboacinco','Balboa · Cinco niveles',-2268,1354,60,-55,44,22.4],
  ['street-centro-balboacinco','Balboa · Cinco niveles · Calle',-2279,1360,13.1,-36,-22],
  ['street-centro-balboacinco-detail','Balboa · Cinco niveles · Fachada',-2279,1357,12,-64,-4],
  ['H4-textura','Textura Telas y Costura',-2260,1365,48,45,31,13.5],
  ['street-centro-textura','Textura Telas y Costura · Calle',-2257,1367,18,60,-10],
  ['street-centro-textura-detail','Textura Telas y Costura · Fachada',-2264,1370,11.7,-18,-11],
  ['H4-pantera','Pantera',-2238,1354,48,52,31,14.8],
  ['street-centro-pantera','Pantera · Calle',-2239,1359,14,52,-13],
  ['street-centro-pantera-detail','Pantera · Fachada',-2242,1360,12,20,-8],
  ['H4-kodak','Edificio Kodak',-2229,1378,65,-123,40,13.6],
  ['street-centro-kodak','Edificio Kodak · Calle',-2228,1371,18,-111,-9],
  ['street-centro-kodak-detail','Edificio Kodak · Fachada',-2232,1374,12,-132,-6],
  ['H4-centralapart','Avenida Balboa · Apartamentos',-2219,1343,53,48,33,16.7],
  ['street-centro-centralapart','Avenida Balboa · Apartamentos · Calle',-2215,1349,21,65,-17],
  ['street-centro-centralapart-detail','Avenida Balboa · Apartamentos · Fachada',-2218,1349,12,19,-7],
  ['H4-chichi','Chichi',-2204,1334,57,42,32,16.8],
  ['street-centro-chichi','Chichi · Calle',-2198,1341,20,-12,-16],
  ['street-centro-chichi-detail','Chichi · Fachada',-2200,1340,12,32,-8],
  ['H4-plazacentral','Plaza La Central',-2179,1321,67,48,30,17.4],
  ['street-centro-plazacentral','Plaza La Central · Calle',-2176,1327,26,61,-15],
  ['street-centro-plazacentral-detail','Plaza La Central · Fachada',-2176.5,1327.9,22,19,-11.5],
  ['H4-plazalulu','Plaza Lulu',-2153,1315,38,33,33,12.6],
  ['street-centro-plazalulu','Plaza Lulu · Calle',-2151,1319,19,53,-10],
  ['street-centro-plazalulu-detail','Plaza Lulu · Fachada',-2150.3,1319.5,15.9,25,-8],
  ['H4-gemelas','Las Gemelas 1',-2088,1272,111,53,29,26],
  ['street-centro-gemelas','Las Gemelas 1 · Calle',-2066,1267,38,63,-26],
  ['street-centro-gemelas-detail','Las Gemelas 1 · Fachada',-2063.5,1267.8,12.5,31,-4.8],
  ['H4-costasur','Costa Sur',-1997,1155,96,143,29,12],
  ['street-centro-costasur','Costa Sur · Calle',-1975,1166,30,68,-12],
  ['street-centro-costasur-detail','Costa Sur · Fachada',-1972,1169,19,47,-12],
  ['C1-bahiabalboa','PH Bahía Balboa',269,-547,171,83,25,51],
  ['street-centro-bahiabalboa','PH Bahía Balboa · Calle',274,-548,92,55,-23],
  ['street-centro-bahiabalboa-detail','PH Bahía Balboa · Fachada',290,-556,21.5,114,-9],
  ['C1-bahia-elevado','PH Bahía Balboa · Paso elevado',268,-548,150.077927,131.153139,-12.862829,52],
  ['C2-artimuebles','Arti Muebles',-1237,-881,46,93,24,13.73],
  ['street-centro-artimuebles','Arti Muebles · Calle',-1229.6,-878,22,109,-9.5],
  ['street-centro-artimuebles-detail','Arti Muebles · Fachada',-1230,-878,15.7,61,-10.5],
  ['C2-justocalle','Justo Arosemena · Esquina de Calle 50',-1180,-914,54,-16,30,17.12],
  ['street-centro-justocalle','Justo Arosemena · Esquina de Calle 50 · Calle',-1179,-911,25,-24,-12],
  ['street-centro-justocalle-detail','Justo Arosemena · Esquina de Calle 50 · Fachada',-1179,-911,15,33,-12],
  ['C2-cincuentapatio','Calle 50 · Edificio en L',-1160,-869,63,-132,33,17.9],
  ['street-centro-cincuentapatio','Calle 50 · Edificio en L · Calle',-1170,-883.6,30,-128,-10.8],
  ['street-centro-cincuentapatio-detail','Calle 50 · Edificio en L · Fachada',-1173,-883,16,174,-8],
  ['C2-koroni','P.H. Koroni 23',-1059,-938,41,50,57,18.01],
  ['street-centro-koroni','P.H. Koroni 23 · Calle',-1058.68,-934.65,29,40.8,-7.5],
  ['street-centro-koroni-detail','P.H. Koroni 23 · Fachada',-1056,-935,15,4,-8],
  ['C2-cincuentaalas','Calle 50 · Las dos alas',-855.23,-919.03,72,-130.4,42,24.9],
  ['street-centro-cincuentaalas','Calle 50 · Las dos alas · Calle',-856.47,-944.1,20.06,-139.38,-9.75],
  ['street-centro-cincuentaalas-detail','Calle 50 · Las dos alas · Fachada',-856.47,-944.1,13.17,178.62,-9.13],
  ['C2-galindo','Fundación Gabriel Lewis Galindo',-850,-1002,70,68,29,21.8],
  ['street-centro-galindo','Fundación Gabriel Lewis Galindo · Calle',-842,-1001,31,80,-12],
  ['street-centro-galindo-detail','Fundación Gabriel Lewis Galindo · Fachada',-841,-1002,17,117,-14.6],
  ['C2-pedrechi','Edificio Pedrechi & Pedrechi',-771,-966,53,-132,27,15],
  ['street-centro-pedrechi','Edificio Pedrechi & Pedrechi · Calle',-777,-969.6,27,-122,-7.8],
  ['street-centro-pedrechi-detail','Edificio Pedrechi & Pedrechi · Fachada',-776,-969.6,16,-165,-9.5],
  ['C2-pacificocalle','Edificio Pacifico',-701,-976,52,160,24,14.41],
  ['street-centro-pacificocalle','Edificio Pacifico · Calle',-702,-982,26,-152,-10.1],
  ['street-centro-pacificocalle-detail','Edificio Pacifico · Fachada',-702,-982,17,161,-14],
  ['C2-galeriacincuenta','Galería 50',-544,-995,55,-137,31,12.48],
  ['street-centro-galeriacincuenta','Galería 50 · Calle',-547,-1002,26,-131,-8.5],
  ['street-centro-galeriacincuenta-detail','Galería 50 · Fachada',-547,-1002,16,159,-11],
  ['C2-grupotova','Edificio Grupo Tova',-469,-1015,106,177,32,13.4],
  ['street-centro-grupotova','Edificio Grupo Tova · Calle',-458,-1020,23.7,102,-7],
  ['street-centro-grupotova-detail','Edificio Grupo Tova · Fachada',-442,-977,22,24,-9],
  ['C2-cincuentaesquina','Calle 50 · Esquina comercial',-394,-1165,42,71,43,15.17],
  ['street-centro-cincuentaesquina','Calle 50 · Esquina comercial · Calle',-389,-1158,20,54,-9],
  ['street-centro-cincuentaesquina-detail','Calle 50 · Esquina comercial · Fachada',-389,-1158,11,15,-12.5],
  ['C2-cincuentainterior','Calle 50 · Galería interior',-373,-1101,60,-162,57,15.2],
  ['street-centro-cincuentainterior','Calle 50 · Galería interior · Calle',-379,-1108,31,-133,-6.4],
  ['street-centro-cincuentainterior-detail','Calle 50 · Galería interior · Fachada',-377,-1109,17,-167,-10.5],
  ['C2-cincuentaanexo','Calle 50 · Local con anexo',-371,-1172,45,51,42,15.9],
  ['street-centro-cincuentaanexo','Calle 50 · Local con anexo · Calle',-370,-1169,19,60,-10],
  ['street-centro-cincuentaanexo-detail','Calle 50 · Local con anexo · Fachada',-371,-1168,11,22,-15],
  ['C2-madison','Madison 50',-339,-1119,52,-101,38,20.3],
  ['street-centro-madison','Madison 50 · Calle',-345,-1131,25,-115,-14],
  ['street-centro-madison-detail','Madison 50 · Fachada',-345,-1131,16,-169,-19],
  ['C2-pichincha','Banco Pichincha Panamá',-320,-1215,68,-9,29,18],
  ['street-centro-pichincha','Banco Pichincha Panamá · Calle',-318,-1199,42,46,-5.6],
  ['street-centro-pichincha-detail','Banco Pichincha Panamá · Fachada',-343,-1207,16,-60,-11.7],
  ['C2-frontenac','Edificio Frontenac',54,-1360,51,-110,34,20.45],
  ['street-centro-frontenac','Edificio Frontenac · Calle',54,-1371,28,-149,-13.3],
  ['street-centro-frontenac-detail','Edificio Frontenac · Fachada',52,-1369,17,-104,-14],
  ['C2-materiales','Casa de Materiales · Calle 50',551,-1629,87,-104,39,15.7],
  ['street-centro-materiales','Casa de Materiales · Calle 50 · Calle',536,-1656,24,-147,-11],
  ['street-centro-materiales-detail','Casa de Materiales · Calle 50 · Fachada',534,-1654,14,-107,-15],
  ['C2-cincuentatemplo','Calle 50 · Templo',1144,-2393,53,-98,34,21.37],
  ['street-centro-cincuentatemplo','Calle 50 · Templo · Calle',1130,-2391,25,-55,-8],
  ['street-centro-cincuentatemplo-detail','Calle 50 · Templo · Fachada',1129,-2396,11,-105,-18],
  ['C2-multibank','Edificio MultiBank 50',2217,-2676,74,-33,32,19.8],
  ['street-centro-multibank','Edificio MultiBank 50 · Calle',2219,-2665,36,-10,-7.6],
  ['street-centro-multibank-detail','Edificio MultiBank 50 · Fachada',2194,-2671,18,-77,-12],
  ['C2-leda','Condominio Leda',2218.47,-2603.06,44,-39.9,42,19.25],
  ['street-centro-leda','Condominio Leda · Calle',2208.45,-2603.31,18.32,-48.93,-10.69],
  ['street-centro-leda-detail','Condominio Leda · Fachada',2208.45,-2603.31,13.17,-90.93,-9.13],
  ['C2-ledanorte','Calle 50 · Edificio norte',2236.63,-2625.47,44,-130.6,42,22.39],
  ['street-centro-ledanorte','Calle 50 · Edificio norte · Calle',2234.86,-2634.19,26.02,-139.63,-15.13],
  ['street-centro-ledanorte-detail','Calle 50 · Edificio norte · Fachada',2234.86,-2634.19,13.17,178.37,-9.13],
  ['C2-ledasur','Calle 50 · Edificio sur',2246.18,-2609.77,44,28.9,42,22.08],
  ['street-centro-ledasur','Calle 50 · Edificio sur · Calle',2247.95,-2600.99,5.44,10.86,-24.3],
  ['street-centro-ledasur-detail','Calle 50 · Edificio sur · Fachada',2251.72,-2601.68,5.51,-24.8,-11.32],
  ['C2-oldy','P.H. Oldy',2322.65,-2691.31,44,49.1,42,17.91],
  ['street-centro-oldy','P.H. Oldy · Calle',2325.22,-2678.43,20.73,40.12,-14.22],
  ['street-centro-oldy-detail','P.H. Oldy · Fachada',2325.22,-2678.43,13.17,-1.88,-9.13],
  ['C2-monitat','Condominio Monitat',2332.35,-2637.82,44,-131.1,42,17.18],
  ['street-centro-monitat','Condominio Monitat · Calle',2329.86,-2650.61,20.73,-140.1,-14.22],
  ['street-centro-monitat-detail','Condominio Monitat · Fachada',2329.86,-2650.61,13.17,177.9,-9.13],
  ['C2-terraras','Terraras del Mar',324.86,-49.98,70,14.1,43,5.88],
  ['street-centro-terraras','Terraras del Mar · Calle',311.27,-53.42,18.32,-30.79,-10.69],
  ['street-centro-terraras-detail','Terraras del Mar · Fachada',311.27,-53.42,13.17,-72.79,-9.13],
  ['C2-paitillaesquina','Paitilla · Edificio de esquina',338.89,-78.84,44,82.8,42,5.72],
  ['street-centro-paitillaesquina','Paitilla · Edificio de esquina · Calle',346.24,-71.53,18.32,73.8,-10.69],
  ['street-centro-paitillaesquina-detail','Paitilla · Edificio de esquina · Fachada',346.24,-71.53,13.17,31.8,-9.13],
  ['C2-paitillaorilla','Paitilla · Edificio de cuatro pisos',290.98,-27.31,103,-49,36.5,7.36],
  ['street-centro-paitillaorilla','Paitilla · Edificio de cuatro pisos · Calle',291.67,1.73,20.73,-7.75,-14.22],
  ['street-centro-paitillaorilla-detail','Paitilla · Edificio de cuatro pisos · Fachada',281.18,-21.1,22.1,-52,-13.1],
  ['C2-oceanveintisiete','P.H. Ocean 27',1992.96,397.07,68,-40.5,38.2,8.8],
  ['street-centro-oceanveintisiete','P.H. Ocean 27 · Calle',1976.82,396.85,26.02,-53.06,-15.13],
  ['street-centro-oceanveintisiete-detail','P.H. Ocean 27 · Fachada',1976.82,396.85,17.14,-112,-18.7],
  ['C1-decapolis','Decapolis Hotel Panama City',328,-822,190,32,24,52],
  ['street-centro-decapolis','Decapolis Hotel Panama City · Calle',323,-827,95,51,-25],
  ['street-centro-decapolis-detail','Decapolis Hotel Panama City · Fachada',336,-810,46,72,-10],
  ['C1-goldentower','Hotel Las Américas Golden Tower Panamá',334,-866,178,171,24,49],
  ['street-centro-goldentower','Hotel Las Américas Golden Tower Panamá · Calle',332,-866,96,174,-26],
  ['street-centro-goldentower-detail','Hotel Las Américas Golden Tower Panamá · Fachada',326,-874,30,-151,-17],
  ['C2-ffbella','F&F Tower',176,-1423,366,56,18,139],
  ['street-centro-ffbella','F&F Tower · Calle',176,-1423,103,-137,-34],
  ['street-centro-ffbella-detail','F&F Tower · Fachada',165,-1441,25,-165,-7],
  ['C1-plazapaitilla','Plaza Paitilla',479,-795,157,-31,25,32],
  ['street-centro-plazapaitilla','Plaza Paitilla · Calle',474,-786,71,-42,-24],
  ['street-centro-plazapaitilla-detail','Plaza Paitilla · Fachada',441,-788,22,-132,-15],
  ['C1-paitillanorte','Plaza Paitilla · edificio norte',451,-856,106,-119,27,24],
  ['street-centro-paitillanorte','Plaza Paitilla · edificio norte · Calle',450,-855,65,-157,-18],
  ['street-centro-paitillanorte-detail','Plaza Paitilla · edificio norte · Fachada',435,-859,18,-63,-16],
  ['C1-cintacanchas','Bella Vista · Parque junto a las canchas',-780,-423,322,34,52,4.4],
  ['street-cinta-canchas','Bella Vista · Canchas de baloncesto',-807.9,-446.5,17,174.3,-3.6],
  ['street-cinta-canchas-detail','Bella Vista · Senderos',-764.7,-379.2,37.95,-53.18,0.15],
  ['C1-cintamiramar','Miramar · Frente al mar',-491,-496,370,23,46,3.1],
  ['street-cinta-miramar','Miramar · Paseo',-335.1,-526.9,37.9,-86.48,0.08],
  ['street-cinta-miramar-detail','Miramar · Palmas y ciclovía',-506.9,-499.3,38,103.99,0.18],
  ['C1-cintamarbella','Marbella · Parque y pasarela',-106,-551,391,-23,47,3.8],
  ['street-cinta-marbella','Marbella · Ciclovía',-150.7,-512.5,38,83.32,0.2],
  ['street-cinta-marbella-detail','Marbella · Sobre la pasarela',-244.42,-546,40,175.87,2.4,10.73],
  ['C1-cintaplaza','Plaza de la Democracia · Vista de la costa',234,-457,211,-36,67,3.5],
  ['street-cinta-plaza','Plaza de la Democracia · Fuentes',248.2,-436.54,13,-98,-1.45],
  ['street-cinta-plaza-detail','Plaza de la Democracia · Anfiteatro',269.5,-445.2,18,-55,-5.75],
  ['C1-clubdeyates','Club de Yates y Pesca · Desde la bahía',-764,-146,613,28,49,0.6],
  ['street-cinta-yates','Club de Yates y Pesca · Pantalanes',-818,-161,35,31,0.65,0.95],
  ['street-cinta-yates-detail','Club de Yates y Pesca · Lanchas',-901,-44,36,85,0.4,1.055],
  ['C1-yates-miramar','Muelle de Miramar · Club de Yates y Pesca',-577,-275,161,-151,38,0.36],
  ['C1-puertofiscal','Puerto Fiscal y Mercado de Mariscos',-1739,1258,378,108,43,1.88],
  ['street-cinta-puerto','Puerto Fiscal · Muelle',-1738,1253,44,38,-1.47,0.97],
  ['street-cinta-puerto-detail','Mercado de Mariscos · Entrada',-1945,1218,42,-148,-7.25],
  ['C1-puerto-lanchas','Puerto Fiscal · Lanchas',-1723,1255,128,24,32,0.5],
  ['sky-centro-infante','Hospital del Niño · Obra desde arriba',-1243,-60,213,23,26,30],
  ['street-centro-infante','Hospital del Niño · Obra desde la calle',-1226,-44,136,52,-13.5],
  ['sky-centro-outlets','Megapolis Outlets · Desde arriba',251,-705,344,-31,38,17],
  ['street-centro-outlets','Megapolis Outlets · Desde la calle',270,-649,51,-21,-11.6],
  ['sky-centro-financial','Tower Financial Center · Desde arriba',-427,-1169,322,-49,44,101],
  ['street-centro-financial','Tower Financial Center · Desde la calle',-427,-1169,68,24,-19],
  ['sky-centro-skypoint','P.H. Sky Point Towers · Desde arriba',169,-6274,265,-25,46,120],
  ['street-centro-skypoint','P.H. Sky Point Towers · Desde la calle',169,-6274,86,65,-16],
  ['sky-centro-regent','P.H. The Regent · Desde arriba',4676,-4439,324,26,40,84],
  ['street-centro-regent','P.H. The Regent · Desde la calle',4676,-4439,108,18,-17],
  ['sky-centro-marriott','JW Marriott Panama · Desde arriba',1431,-609,545,63,32,141],
  ['sky-centro-fenacota','Fenacota · Desde arriba',-1506,-2128,112,100,55,32],
  ['sky-centro-roque','P.H. San Roque · Desde arriba',1052,-4044,227,26,49,85],
  ['sky-centro-milenio','P.H. Millennials Torre 100 · Desde arriba',3657,-6194,256,39,50,83],
  ['sky-balboa','Avenida Balboa · YOO',-385,-716,448,-10,9,131],
  ['street-balboa','Balboa · frontage',-385,-716,110,38,-8],
  ['sky-calle50','Calle 50 · Obarrio',364,-1556,370,110,21,92],
  ['street-calle50','Calle 50 · Global Bank',364,-1556,116,-71,-8],
  ['sky-coco','Coco del Mar · shoreline',2482,-2485,432,49,16,74],
  ['street-coco','Coco del Mar · Le Mare',2429,-2481,116,-38,-8],
  ['sky-paitilla','Punta Paitilla · bay',272,-131,489,26,14,124],
  ['sky-point','Punta Paitilla · The Point',238,-126,510,-51,12,127],
  ['sky-point-top','The Point · Crown',237,-126,149,-74,21,239],
  ['street-point','The Point · Approach',244,-138,58,136,-6],
  ['street-paitilla','Paitilla · Punta Roca',260,-142,37,146,-7],
  ['sky-ocean','Costa del Este · Ocean Two',6134,-4472,486,-12,11,122],
  ['sky-ocean-top','Ocean Two · Setbacks',6134,-4472,128,-22,18,225],
  ['street-ocean','Ocean Two · Entrance',6136,-4463,54,16,-5],
  ['sky-costa','Costa del Este · Vitri',6197,-4487,514,16,11,150],
  ['street-costa','Costa del Este · frontage',6197,-4487,117,80,-8],
  ['sky-podium','Santa María · Terrace',8358,-6615,88,57,7,15],
  ['sky-santa','Santa María · east',8331,-6617,442,51,19,93],
  ['street-santa','Santa María · podium',8331,-6617,116,55,-8],
  ['sky-rivage','Balboa · Rivage',-1489,311,428,35,13,123],
  ['street-rivage','Rivage · frontage',-1489,311,87,54,-8],
  ['sky-white','Balboa · White Tower',-1044,-371,392,26,12,115],
  ['street-white','White Tower · frontage',-1019,-364,59,46,-6],
  ['sky-steps','Balboa · stepped block',-973,-1017,173,20,46,33],
  ['sky-coco-block','Coco del Mar · paired roofs',2212,-2732,168,-4,46,32],
  ['sky-costa-block','Costa del Este · setbacks',4943,-4394,174,129,48,28],
  ['sky-terraces','Calle 50 area · stepped block',-229,-2269,152,-20,52,25],
  ['sky-century','Century Tower',-1386,-3681,245,51,23,74],
  ['sky-hills','Pacific Hills',-1653,-3721,383,4,22,87],
  ['sky-condado','Condado Gardens',-676,-6293,344,24,19,102],
  ['sky-north','North · paired blocks',-765,-7227,481,82,37,86],
  ['sky-lefevre','Lefevre 75',2667,-5098,263,74,22,69],
  ['sky-alba','Torres de Alba',-983,-1632,288,14,27,68],
  ['sky-vivendi','Vivendi Green',-1203,-2840,316,-39,24,85],
  ['sky-sabana','Sabana Tower',1193,-4210,261,94,32,70]
]
const avenueViews=[
  ['C1-cinta-calidonia','Cinta Costera · Calidonia',-1241,224,548,54,61,4],
  ['C1-cintanorte','Calidonia · Canchas del norte',-934.62,-209.65,133,54,51,3],
  ['street-cinta-cancha','Canchas · Paseo peatonal',-934.62,-209.65,19.85,61,-0.8],
  ['C1-cinta-monumento','Monumento a Vasco Núñez de Balboa',-1209.19,130.35,46,64,20,7.5],
  ['street-cinta-balboa','Balboa · Plaza',-1209.19,130.35,22,55,-8.8],
  ['C1-cinta-fuente','Fuente Anayansi · Parque',-1294.42,304.27,85,33,45,4],
  ['street-cinta-fuente','Fuente Anayansi · Estanque',-1294.42,304.27,15.4,95,-1],
  ['C1-cintapaseo','Cinta Costera · Pasarela',-1484.35,466.06,172,142,36,8],
  ['street-cinta-paseo','Paseo de la bahía',-1470.76,534.16,29.1,-35,1.4],
  ['C1-cintasur','Centro Atheyna Bylon · Canchas',-1651,908,228,92,53,5],
  ['C1-cinta-atheyna','Centro de Entrenamiento Atheyna Bylon',-1618.52,812.89,141,113,33,6],
  ['C1-cinta-gazebo','Cinta Costera · Gazebo 1',-1755.2,988.87,41.5043,-45.89413,42.98893,3.7],
  ['street-cinta-gazebo','Gazebo 1 · Bancas y alero',-1755.2,988.87,16.95065,66.97451,0.29407],
  ['street-cinta-atheyna','Atheyna Bylon · Acceso sur',-1617.07,846.52,14.4913,-3.87792,-6.88033],
  ['C1-cinta-puente-sur','Cinta Costera · Pasarela sur',-1694,835,76.05919,-6.00901,41.10057,5],
  ['street-cinta-puente-sur','Pasarela sur · Sobre la avenida',-1690,839.33,25.981,-120.69098,4.50123],
  ['street-cinta-bajo-sur','Pasarela sur · Desde el andén',-1696.5,835,16.53098,-77.90035,-8.1622],
  ['C1-cintamirador','Mirador del Pacífico',-1514.93,1060.8,49,120,31,1.2],
  ['street-cinta-mirador','Mirador · Bahía de Panamá',-1507.04,1066.73,13.4,-118.5,3.7],
  ['C1-calidonia','Calidonia · Avenida Perú',-1913,175,333,13,61,22],
  ['C1-loteria','Lotería Nacional · Tower',-1875.05,205.28,220,89,32,54],
  ['street-loteria','Lotería Nacional · Calle 31',-1872,213.7,24,-43,-7.5],
  ['C1-archivo','Archivo Nacional · Calidonia',-1971,136.2,70,55,19,24],
  ['street-archivo','Archivo Nacional · Avenida Perú',-1963.736,140.342,29.25,60,-9.25],
  ['C1-urraca','Bella Vista · Parque Urracá',-882,-584,323,-9,67,9],
  ['C1-balboa','Avenida Balboa · Pasarela',-863.6475,-500.3425,107,-51,13,13.05],
  ['C1-ramp','Urracá · Park approach',-895,-522,42,42,8,8.7],
  ['C1-miramar','Torres Miramar · Bayfront',-737,-549,362,18,12,79],
  ['C1-miramar-entry','Miramar · Street entrance',-765,-550,58,-123,6,12],
  ['C1-calidonia-maranon','Calidonia · Marañón',-2042,1017,445,22,39,36],
  ['C1-espana','Palacio de España · La Exposición',-1855,52,56.932,140.4774,24.3792,23.5],
  ['street-espana','Palacio de España · Arcos',-1851,45,14.8119,151.6992,-4.5693],
  ['C1-gobernacion','Palacio Dr. Belisario Porras',-1798,-57,46.6824,-40.3141,22.0165,23.5],
  ['street-gobernacion','Gobernación · Galería',-1797,-57,26.7286,-29.4759,-8.7195],
  ['C1-artes','Antiguo Palacio de Arte',-1745,-28,40.9145,-30.6997,24.5508,23],
  ['street-artes','Palacio de Arte · Reloj',-1745,-27,25.0047,-30.2062,-9.7102],
  ['C1-porras','Parque Belisario Porras',-1802.15,11.94,186.6999,-37.7883,56.6748,18],
  ['street-porras','Parque Porras · Plaza',-1802.15,11.94,25.9472,-29.8854,-6.3224],
  ['C1-glorieta','Edificio circular · La Exposición',-1771.1,-42.4,25.9653,-29.3297,31.0178,19.62],
  ['street-glorieta','Cubierta de tejas · La Exposición',-1771.1,-42.4,16.4373,-28.7497,-2.2454],
  ['C1-marina','Marina Terraces · Calle 42',-1066.2,-415,100.5527,143.1728,57.7071,58],
  ['street-marina','Marina Terraces · Acceso',-1062.1,-427.45,19.0266,160.8337,-12.4395],
  ['C1-nuovo','Nuovo · Calle 42',-1121,-422,161.1087,-153.4349,56.2776,63],
  ['street-nuovo','Nuovo · Entrada',-1116.52,-437.27,18.751,165.6979,-12.6329],
  ['C1-aquazul','Aquazul · Calle 42',-1166.5,-429,102.7582,-136.8012,56.8159,43],
  ['street-aquazul','Aquazul · Esquina',-1164.95,-447.27,23.3303,-169.8971,-8.2656],
  ['C1-vista','Vista Balboa · Calle 40 Este',-1207,-232,162.071,-163.6731,50.4678,56],
  ['street-vista','Vista Balboa · Entrada',-1202,-245,17.4674,151.9275,-13.2843],
  ['C1-southbeach','South Beach · Calle 39 Este',-1234,-160,134.0373,-163.0339,62.5996,51],
  ['street-southbeach','South Beach · Acceso',-1229.6,-173.5,21.831,150.1885,-12.4019],
  ['C1-balboabay','Balboa Bay · Calle 40 Este',-1318,-293,145,133.6028,53.1301,55],
  ['street-balboabay','Balboa Bay · Pórtico',-1318,-309,20.1745,149.5345,-12.1437],
  ['C1-alexa','Alexa · Calle 39 Este',-1341,-223,99.4082,120.7841,56.6097,36],
  ['street-alexa','Alexa · Fachada',-1334.8,-234,18.7389,151.1892,-12.977],
  ['C1-bonanza','Bonanza Plaza · Calle 41',-1409,-432,83.3847,119.6384,36.8435,47],
  ['street-bonanza','Bonanza Plaza · Acceso',-1401,-445,14.1135,149.7436,-10.1535],
  ['C1-habana','Torre Habana · Avenida Cuba',-1498,-457,83.3906,6.2419,39.4617,43],
  ['street-habana','Torre Habana · Entrada',-1484.4,-447.3,15.8365,61.4195,-15.5146],
  ['C1-tarraco','Tarraco · Calidonia',-1529,-415,79.5864,68.8952,39.8525,38],
  ['street-tarraco','Tarraco · Pórtico',-1528.2,-406.9,6.9813,29.5388,-8.9459],
  ['C1-americana','Escuela Americana · Calle 41',-1370,-418,52.9528,147.7244,31.9226,23],
  ['street-americana','Escuela Americana · Fachada',-1371,-429.3,9.9661,151.1134,-4.4312],
  ['C1-hatillo','Edificio Hatillo · Alcaldía',-1605,-99,140.9752,-100.1093,21.6453,34],
  ['street-hatillo','Edificio Hatillo · Avenida Cuba',-1622,-109,58.1016,-118.951,-22.4141],
  ['C1-gorgas','Facultad Gorgas · Calle 35',-1598,-22,66.0076,37.5686,41.8044,22],
  ['street-gorgas','Facultad Gorgas · Entrada',-1584,-15.5,13.1828,59.4208,-14.2545],
  ['C1-latino','Hotel Latino · Calle 36',-1643,-188,63.7103,-15.4612,40.0562,25],
  ['street-latino','Hotel Latino · Portal',-1651.6,-176.8,13.5333,-28.4742,-7.2931],
  ['C1-cristorey','Iglesia Cristo Rey · Cubiertas',-1474.3,-117.5,75.3202,-132.9682,32.0775,18],
  ['street-cristorey','Cristo Rey · Avenida Justo Arosemena',-1485.2,-133.3,24.5086,-120.5792,-20.218],
  ['street-cristorey-detail','Cristo Rey · Portada',-1487.8,-129.5,9.0393,-120.2564,-22.7596],
  ['C1-escuela','Escuela Latinoamericana · Vista aérea',-1514.8,-147.5,37.8852,50.4224,31.8644,14],
  ['street-escuela','Escuela Latinoamericana · Avenida',-1511,-146,16.8286,57.2648,-8.5089],
  ['street-escuela-detail','Escuela Latinoamericana · Celosía',-1515.9,-137.94,12.5641,61.4116,-8.8825],
  ['C1-referencia','Laboratorio Central · Vista aérea',-1478.6,-51.5,48.514,142.6137,29.6501,16],
  ['street-referencia','Laboratorio Central · Calle 36',-1476,-55,13.7636,153.4349,-12.8969],
  ['street-referencia-detail','Laboratorio Central · Parasoles',-1473,-54,14.1595,126.0274,-16.1394],
  ['C1-esquina','Junto a Cristo Rey · Dos cubiertas',-1490,-91,48.0208,-9.6888,29.9857,15],
  ['street-esquina','Junto a Cristo Rey · Calle 36',-1487,-82,11.4152,-15.2551,-2.7818],
  ['street-esquina-detail','Junto a Cristo Rey · Esquina',-1506,-100,13.212,-98.7462,-5.4202],
  ['C1-mundial','Torre Mundial · Cubierta en T',-1077,-296,94.6256,-143.1301,54.4623,28],
  ['street-mundial','Torre Mundial · Avenida Balboa',-1067,-290,40.5669,26.5651,-20.4384],
  ['street-mundial-detail','Torre Mundial · Entrada',-1061.5,-287,13.8508,68.1986,-13.5919],
  ['C1-supreme','Supreme Storage · Vista aérea',-1153,-287,89.8721,106.1645,36.9311,30],
  ['street-supreme','Supreme Storage · Calle 41',-1146,-287,41.3884,111.8014,-24.3851],
  ['street-supreme-detail','Supreme Storage · Accesos',-1141,-290,15.2856,47.7263,-13.4554],
  ['C1-anayansi','Condominio Anayansi · Vista aérea',-1242,-132,83.7496,58.0791,30.8929,25],
  ['street-anayansi','Condominio Anayansi · Avenida 5a Sur',-1236,-130,41.1681,52.5238,-23.3301],
  ['street-anayansi-detail','Condominio Anayansi · Balcones',-1235,-129,13.2556,71.5651,-17.3992],
  ['C1-bellavista','P.H. Bella Vista · Dos cubiertas',-1596,-717,121.3136,24.5377,33.5241,55],
  ['street-bellavista','P.H. Bella Vista · Torre',-1596,-720,69.1362,-15.9454,-18.6108],
  ['street-bellavista-detail','P.H. Bella Vista · Entrada',-1601,-704,18.4132,3.1798,-11.7446],
  ['C1-carmana','Condominio Carmana · Terraza',-1690,-517,92.3038,107.4472,37.3507,43],
  ['street-carmana','Condominio Carmana · Avenida Central',-1688,-517,48.027,92.4896,-16.5244],
  ['street-carmana-detail','Condominio Carmana · Pórtico',-1675,-504,18.525,63.4349,-15.0621],
  ['C1-connie','P.H. Connie · Vista aérea',-1706,-479,86.7756,56.7456,32.7945,37],
  ['street-connie','P.H. Connie · Avenida Central',-1704,-479,33.8351,28.1786,-20.1473],
  ['street-connie-detail','P.H. Connie · Galería',-1696,-477,18.0733,47.2906,-11.7938],
  ['C1-clinicabv','Clínica Bella Vista · Ala baja',-1590,-418,87.241,-73.706,39.0824,29],
  ['street-clinicabv','Clínica Bella Vista · Vista de esquina',-1594,-416,27.6479,-63.4349,-13.9474],
  ['street-clinicabv-detail','Clínica Bella Vista · Calle 39 Este',-1596,-406,20.7287,-53.1301,-15.2377],
  ['C1-integral','Centro Médico Integral · Vista aérea',-1457,-272,100.005,-11.8887,39.0478,28],
  ['street-integral','Centro Médico Integral · Justo Arosemena',-1456,-267,45.5288,23.0255,-17.3275],
  ['street-integral-detail','Centro Médico Integral · Entrada',-1446,-264,25.5457,73.7398,-11.8642],
  ['C1-nacional','Hospital Nacional · Vista aérea',-1502,-294,116.8289,-138.1798,29.2022,18],
  ['street-nacional','Hospital Nacional · Avenida Cuba',-1529,-312,23.2479,-94.9697,-6.7488],
  ['street-nacional-detail','Hospital Nacional · Marquesina',-1526,-311,16.5763,-115.0169,-3.0431],
  ['C1-maternidad','Hospital Maternidad · Vista aérea',-1437,95,100.6827,-168.8453,44.0474,21],
  ['street-maternidad','Hospital Maternidad · Calle 34 Este',-1438,93,44.6447,-60.9454,-22.713],
  ['street-maternidad-detail','Hospital Maternidad · Calle 35 Este',-1435,77,15.1864,143.1301,-8.986],
  ['C1-nino','Hospital del Niño · Dos alas',-1439,158,98.4327,-109.708,43.6956,14],
  ['street-nino','Hospital del Niño · Calle 34 Este',-1436,153,39.3602,-152.1027,-12.2033],
  ['street-nino-detail','Hospital del Niño · Entrada',-1440.55,138.12,16.5082,148.8041,-0.7358],
  ['C1-escuelapanama','Escuela Panamá · Vista aérea',-1522,239,91.1427,-62.354,38.711,11],
  ['street-escuelapanama','Escuela Panamá · Calle 33',-1524,245,33.1401,-88.2643,-4.9768],
  ['street-escuelapanama-detail','Escuela Panamá · Galería',-1526,244,18.5821,-29.3578,-8.9161],
  ['C1-innfiniti','Hotel Innfiniti · Vista aérea',-1619,237,91.4221,75.3432,42.701,36],
  ['street-innfiniti','Hotel Innfiniti · Calle 33',-1619,234,51.4314,88.7811,-23.9295],
  ['street-innfiniti-detail','Hotel Innfiniti · Entrada',-1613,225,17.7919,159.444,-16.1699],
  ['C1-dunas','Residencial Las Dunas · Vista aérea',-1592,198,83.9985,18.1048,31.8614,15],
  ['street-dunas','Residencial Las Dunas · Calle 33',-1600,212,26.5553,9.0903,-17.559],
  ['street-dunas-detail','Residencial Las Dunas · Acceso',-1602,210,15.7811,-31.6075,-14.7024],
  ['C1-cancun','Residencial Turístico Cancún · Vista aérea',-1602,195,84.0047,-62.4479,43.9388,14],
  ['street-cancun','Residencial Turístico Cancún · Calle 33',-1608,207,21.4402,-58.5704,-10.2958],
  ['street-cancun-detail','Residencial Turístico Cancún · Galería',-1607.5,201.5,13.0926,-25.56,-13.1833],
  ['C1-mexico','Residencial México · Vista aérea',-1590,165,84.0008,-142.2224,44.0741,16],
  ['street-mexico','Residencial México · Avenida Ecuador',-1590,165,37.7809,152.7447,-10.7206],
  ['street-mexico-detail','Residencial México · Acceso',-1591,163,22.0265,152.2415,-12.8962],
  ['C1-ecuadoroeste','Avenida Ecuador · Isleta oeste',-1563.35,148.515,83.0185,148.0693,40.5761,14],
  ['street-ecuadoroeste','Avenida Ecuador · Palmeras',-1554.45,153.52,18.6061,88.5097,-7.2765],
  ['street-ecuadoroeste-detail','Avenida Ecuador · Setos',-1554.45,153.52,23.7053,48.4236,-10.2539],
  ['C1-basilica','Basílica Don Bosco · Vista aérea',-1984,-91,103.9519,59.8399,34.581,28],
  ['street-basilica','Basílica Don Bosco · Fachada',-1972.5,-81.7,56.8104,63.9363,-8.2889],
  ['street-basilica-detail','Basílica Don Bosco · Portal',-1969,-85,20.6877,63.4349,-13.399],
  ['C1-central34','Edificio Central · Vista aérea',-1919,-80,87.8009,-146.1038,28.578,30],
  ['street-central34','Edificio Central · Avenida Central',-1918,-80,37.5846,-149.3003,-8.0358],
  ['street-central34-detail','Edificio Central · Galería',-1924,-79,24.934,-34.992,-11.7321],
  ['C1-granja','Edificio La Granja · Vista aérea',-1963,-141,97.1648,176.8636,41.1989,27],
  ['street-granja','Edificio La Granja · Avenida Central',-1944,-132,31.7796,114.9048,-13.736],
  ['street-granja-detail','Edificio La Granja · Entrada',-1942,-128,17.6757,59.0362,-8.2489],
  ['C1-saloon','Edificio Saloon · Vista aérea',-1930,-40,87.5157,-158.9625,37.2724,29],
  ['street-saloon','Edificio Saloon · Calle Basílica',-1934,-42,33.0358,-106.1892,-12.2794],
  ['street-saloon-detail','Edificio Saloon · Detalle',-1925,-49,13.2294,-175.6013,-9.7483],
  ['C1-bac','Torre BAC · Vista aérea',-963.316,-480.694,196,18,32,69.63],
  ['street-bac','Torre BAC · Avenida Balboa',-948.033,-465.917,33.4621,72.4022,-17],
  ['street-bac-detail','Torre BAC · Autocajero',-948.033,-465.917,13.0841,51.4022,-6.5],
  ['C1-rocamar','P.H. Roca Mar · Vista aérea',-1028.644,-452.181,142,26,36,52.16],
  ['street-rocamar','P.H. Roca Mar · Desde la calle',-1031.036,-438.327,33.4621,11.0579,-17],
  ['street-rocamar-detail','P.H. Roca Mar · Acceso',-1031.036,-438.327,13.0841,-9.9421,-6.5],
  ['C1-colores','PH Colores de Bella Vista · Vista aérea',-1050.065,-510.744,235,148,38,83.02],
  ['street-colores','PH Colores de Bella Vista · Desde la calle',-1047.83,-519.558,33.4621,120.1985,-17],
  ['street-colores-detail','PH Colores de Bella Vista · Acceso',-1047.83,-519.558,13.0841,171.1985,-6.5],
  ['C1-green43','PH 43 Green View · Vista aérea',-1101.462,-470.248,194,-104,49,69.67],
  ['street-green43','PH 43 Green View · Desde la calle',-1105.152,-460.855,33.4621,25.7247,-17],
  ['street-green43-detail','PH 43 Green View · Acceso',-1105.152,-460.855,13.0841,-8.2753,-6.5],
  ['C1-belle43','PH Belle View · Vista aérea',-1122.646,-511.463,176,195,47,65.19],
  ['street-belle43','PH Belle View · Desde la calle',-1117.317,-534.079,33.4621,-167.6585,-17],
  ['street-belle43-detail','PH Belle View · Acceso',-1117.317,-534.079,13.0841,171.3415,-6.5],
  ['C1-vista42','P.H. Bella Vista · Calle 42 · Vista aérea',-1049.752,-317.585,93,81,41,24.64],
  ['street-vista42','P.H. Bella Vista · Calle 42 · Desde la calle',-1042.463,-313.731,32.8155,87.7959,-12.8],
  ['street-vista42-detail','P.H. Bella Vista · Calle 42 · Acceso',-1042.463,-313.731,13.0841,66.7959,-6.5],
  ['C1-meridien','Le Méridien Panama · Vista aérea',-588.159,-652.984,278,24,28,93.08],
  ['street-meridien','Le Méridien Panama · Desde la calle',-584.868,-640.495,33.4621,38.3333,-17],
  ['street-meridien-detail','Le Méridien Panama · Acceso',-570.77,-656.85,13.0841,69.5,-6.5],
  ['C1-vistamarina','Edificio Vista Marina · Vista aérea',-629.336,-644.416,278,-30,28,93.07],
  ['street-vistamarina','Edificio Vista Marina · Desde la calle',-626.212,-631.991,33.4621,37.4329,-17],
  ['street-vistamarina-detail','Edificio Vista Marina · Acceso',-626.212,-631.991,13.0841,16.4329,-6.5],
  ['C1-bicsa68','BICSA · Vista aérea',-315,-688,396,-12,17,133],
  ['street-bicsa68','BICSA · Desde la calle',-283.45,-653.5,55.5,35,-16.5],
  ['street-bicsa68-detail','BICSA · Acceso',-272.671,-649.237,17.6,19,-8],
  ['C1-princesa','Princesa y Condesa del Mar · Vista aérea',-452.31,-687.86,191,-12,28,65.09],
  ['street-princesa','Princesa y Condesa del Mar · Desde la calle',-450.826,-667.448,33.4621,38.6261,-17],
  ['street-princesa-detail','Princesa y Condesa del Mar · Acceso',-450.826,-667.448,13.0841,17.6261,-6.5],
  ['C1-villamar','PH Villa del Mar · Vista aérea',-535.126,-676.75,174,-24,38,60.04],
  ['street-villamar','PH Villa del Mar · Desde la calle',-530.554,-657.851,33.4621,39.5609,-17],
  ['street-villamar-detail','PH Villa del Mar · Acceso',-525.54,-659.06,16.2,27,-5.8],
  ['C1-contraloria','Contraloría General de la República · Vista aérea',-672.53,-635.75,107,44,38,39.47],
  ['street-contraloria','Contraloría General de la República · Desde la calle',-681.233,-624.562,33.4621,38.5404,-17],
  ['street-contraloria-detail','Contraloría General de la República · Acceso',-681.233,-624.562,13.0841,17.5404,-6.5],
  ['C1-davivienda','Torre Davivienda · Vista aérea',-496.534,-679.201,151,22,38,52.38],
  ['street-davivienda','Torre Davivienda · Desde la calle',-493.853,-667.061,33.4621,38.2822,-17],
  ['street-davivienda-detail','Torre Davivienda · Acceso',-493.853,-667.061,13.0841,17.2822,-6.5],
  ['C1-delfinesmar','PH Los Delfines · Mar · Vista aérea',-14.955,-650.781,329,22,28,106.74],
  ['street-delfinesmar','PH Los Delfines · Mar · Desde la calle',-21.824,-642.125,33.4621,-12.0834,-17],
  ['street-delfinesmar-detail','PH Los Delfines · Mar · Acceso',-21.824,-642.125,13.0841,-33.0834,-6.5],
  ['C1-gusromares','Edificio Gusromares · Vista aérea',-707.787,-641.703,66,124,49,23.53],
  ['street-gusromares','Edificio Gusromares · Desde la calle',-714.961,-630.666,32.8155,-9.4131,-12.8],
  ['street-gusromares-detail','Edificio Gusromares · Acceso',-714.961,-630.666,13.0841,-30.4131,-6.5],
  ['C1-waters','PH Waters on the Bay · Vista aérea',-338.459,-700.895,354,18,28,132.58],
  ['street-waters','PH Waters on the Bay · Desde la calle',-332.484,-675.731,33.4621,39.1794,-17],
  ['street-waters-detail','PH Waters on the Bay · Acceso',-332.484,-675.731,13.0841,18.1794,-6.5],
  ['C1-delfinesnorte','PH Los Delfines · Norte · Vista aérea',-15.562,-689.802,330,100,28,106.44],
  ['street-delfinesnorte','PH Los Delfines · Norte · Desde la calle',-6.074,-682.95,33.4621,79.8023,-17],
  ['street-delfinesnorte-detail','PH Los Delfines · Norte · Acceso',-6.074,-682.95,13.0841,58.8023,-6.5],
  ['C1-parqueurraca','P.H. Parque Urracá · Vista aérea',-793.632,-652.255,98,-81,54,23.07],
  ['street-parqueurraca','P.H. Parque Urracá · Desde la calle',-792.56,-641.314,32.8155,-2.7707,-12.8],
  ['street-parqueurraca-detail','P.H. Parque Urracá · Acceso',-792.56,-641.314,13.0841,-23.7707,-6.5],
  ['C1-parqueobalboa','Estacionamiento · Avenida Balboa',-1636,676,179.412,-48.0484,48.163,2.33],
  ['street-parqueobalboa','Estacionamiento · Pasillo',-1636,676,31.4436,-30.6507,3.5081],
  ['C1-crucebalboa','Cruce de Calidonia · Dos calzadas',-1759.77,831,96.0334,48.6972,39.3719,5.081],
  ['street-crucebalboa','Cruce de Calidonia · Pulsadores',-1759.77,831,14.799,-116.8957,5.826],
  ['C1-balboa32','Edificio Balboa 32 · Calidonia',-1554.6,351,42.0923,143.0081,26.8328,14],
  ['street-balboa32','Balboa 32 · Entrada',-1554.301,341.392,14.3421,137.2657,-9.4306],
  ['C1-casas32','Calle 32 Este · Dos edificios bajos',-1573,344.5,39.6314,154.9271,38.7384,10.2],
  ['street-casas32','Calle 32 Este · Dos portales',-1566.3,334.49,15.4315,152.354,-3.0798],
  ['C1-paseo32','Calle 32 Este · Paseo suroeste',-1560.83,334.81,32.1565,139.8124,37.42,6.46],
  ['street-paseo32','Calle 32 Este · Acera',-1557.6,336.96,19.8485,-119.2994,4.7465],
  ['C1-h2o','H2O on The Ocean · Avenida Balboa',-1583,444,219.4767,40.9825,15.0528,48],
  ['street-h2o','H2O · Acceso',-1569.23,452.74,26.3905,23.1293,-4.0587],
  ['C1-daniela','Edificio Daniela · Calle 31 Este',-1602.8,410,77.719,171.407,54.1558,10],
  ['street-daniela','Daniela · Entrada',-1596.6164,400.5968,12.4539,116.3481,-1.1709],
  ['C1-paseotreinta','Paseo Treinta · Esquina de Calle 31',-1554.35,433.86,47.886,54.6098,43.4299,6.08],
  ['street-paseotreinta','Paseo Treinta · Acera',-1563.8282,449.4144,20.0458,148.8207,3.8716],
  ['C1-bayview','P.H. Bay View · Avenida Haití',-2020,1050,214,21,19,48],
  ['street-bayview','Bay View · Acceso',-2035.9457,1033.3624,13.1713,-152.4276,-4.4851],
  ['C1-plazapacifico','P.H. Plaza del Pacífico',-1965.136,1014.057,105,-119,39,11.5],
  ['street-plazapacifico','Plaza del Pacífico · Acceso',-1986.779,993.844,24.1674,-119.2716,-15.75],
  ['C1-zonapaga','Zona Paga del Marañón',-2147.87,963.257,85,137,55,8.52],
  ['street-zonapaga','Marañón · Andén',-2149.372,959.417,24.1879,28.2762,0.4382],
  ['C1-calidonia-oeste','Calidonia · Calle 27 Este a Avenida Haití',-1784,820,425,62,36,53],
  ['C1-officecenter','Balboa Office Center · Calle 27 Este',-1732,691,248,29,22,69],
  ['street-officecenter','Balboa Office Center · Acceso',-1716.7491,699.3835,16.8078,106.0254,-6.1],
  ['C1-sands','The Sands · Avenida Haití',-1859,920,260,47,22,61],
  ['street-sands','The Sands · Galería',-1846.809,930.2324,20.1583,114.1014,-5.2],
  ['C1-balboaoeste','Avenida Balboa · Calidonia oeste',-1750.5229,783.7658,118,72,54,4.94],
  ['street-balboaoeste','Balboa · Calles 25 y 26 Este',-1746.2282,775.856,22.0537,-29.1361,4],
  ['C1-calidonia-sur','Calidonia · Avenida Ecuador',-1487,312,395,66,44,53],
  ['C1-destiny','Destiny Tower · Calidonia',-1432.632,250.499,313,77,18,94],
  ['street-destiny','Destiny · Entrada',-1423.02,260.254,17,77,-6.4],
  ['C1-boulevard','Café Boulevard Balboa',-1451.114,276.302,58,43,38,7.9],
  ['street-boulevard','Boulevard · Terraza',-1442.166,279.742,13.2,68,1.2],
  ['C1-element','P.H. Element · Calidonia',-1552.898,396.232,222,52,19,61],
  ['street-element','Element · Entrada',-1541.724,394.998,17.1,39,-5.2],
  ['C1-atalaya','Edificio Atalaya · Calidonia',-1524.216,368.165,87,78,22,25],
  ['street-atalaya','Atalaya · Entrada',-1524.465,377.592,13.6,81,-7.1],
  ['C1-balboasur','Balboa · Ecuador a Calle 31 Este',-1427.7749,280.273,88,48,48,6.61],
  ['street-balboasur','Balboa · Cerca de Calle 33',-1427.7749,280.273,16.08,-40.728,5.34],
  ['C1-ecuador','Avenida Ecuador · Calidonia',-1452.952,210.198,112,164,60,6.72],
  ['street-ecuador','Ecuador · Palmeras',-1452.835,209.939,26.602,35.442,-4.575],
  ['C1-yacht','P.H. Yacht Club',-1139,-194,359,93,14,92],
  ['C1-yacht-street','Yacht Club · Balboa',-1117,-183,82,69,12,17],
  ['C1-avenida','Avenida Balboa · Calidonia',-1126,-183,385,42,39,60],
  ['C1-skyres','Sky Residences · Calle 41',-1087,-252,279,81,13,86],
  ['street-skyres','Sky Residences · Entrada',-1084.663,-246.499,17.183,91.251,-11.25],
  ['C1-balboapoint','Balboa Point · Avenida Balboa',-1098,-224,89,41,18,20],
  ['street-balboapoint','Balboa Point · Galería',-1096.962,-224.734,16,61.354,-9],
  ['street-yacht','Yacht Club · Entrada',-1116.298,-182.596,15.2,60.963,-7.5],
  ['C1-torremar','Edificio Torre Miramar · Calidonia',-1134,-158,103,51,16,31],
  ['street-torremar','Torre Miramar · Entrada',-1130.888,-152.792,16.856,87.483,-10.5],
  ['C1-ensenada','La Ensenada · Calle 38',-1164,-88,192,79,18,53],
  ['street-ensenada','La Ensenada · Entrada',-1162.656,-82.417,15.965,93.878,-9.5],
  ['C1-acera','Avenida Balboa · Cruce',-1074.6,-202.5,95,111,54,6.58],
  ['street-acera','Acera · Parada Calle 39 Este',-1136.862,-117.458,13.2,63,-2.9],
  ['C1-cinta','Cinta Costera · Paitilla',241,-585,376,149,33,14],
  ['C1-italia','Cinta Costera · Turn',127,-562,134,35,20,7],
  ['C1-sur','Balboa · Sur link',411,-777,231,145,46,15],
  ['C3-rivera','Juan Rivera Reyes',-2484,-4450,198,143,39,36],
  ['C3-rivera-ramp','Camino de Cruces · Loop',-2553,-4463,224,32,49,35],
  ['C3-rivera-toll','Rivera · Toll gate',-2540,-4510,54,170,13,36],
  ['C3-pablo','Avenida Juan Pablo II',-2271,-2611,238,116,33,32],
  ['C3-pablo-ramp','Juan Pablo II · North ramps',-2340,-2917,264,98,45,31],
  ['C3-pablo-toll','Juan Pablo II · Toll gates',-2316,-2451,88,-159,19,34],
  ['S3-azucar','Pan de Azúcar · Line 1',1276,-7850,183,118,22,59],
  ['S3-steps','Pan de Azúcar · Crossing',1256.7,-7854,21,2,1,50.9],
  ['S3-below','Pan de Azúcar · Northbound',1282,-7861,54,-2,1,51],
  ['street-yoo','YOO Panamá · Desde la calle',-376.98,-672.65,35.16,27,-15],
  ['street-yoo-detail','YOO Panamá · Pórtico',-379.14,-676.84,13.76,2,-17.25],
  ['street-centro-infante-detail','Hospital del Niño · Vallado de obra',-1186.25,-27.38,26.9,72,-10.9],
  ['street-centro-outlets-detail','Megapolis Outlets · Aletas y celosía',275,-641,23,26,-21.3],
  ['C1-hilton','Hilton Panama · Fachada estimada',-303,-674,96,-4,26,24],
  ['street-centro-hilton','Hilton Panama · Avenida Balboa',-303.1,-661.55,42,-3,-19.8],
  ['street-centro-hilton-detail','Hilton Panama · Marquesina',-303.1,-661.55,15.6,-22,-7.2]
]
const pacoraViews=[
  ['E4-pacora','Panamericana · Río Pacora',26678.3,-14565.6,176,17,29,12],
  ['E4-path','Río Pacora · Footway',26680,-14560,75,113,5,13.2],
  ['E4-west','Río Pacora · West bank',26620,-14547,85,-65,14,12],
  ['E4-east','Río Pacora · East bank',26729,-14595,97,114,14,13],
  ['E4-senora','Panamericana · Río Señora',32262.25,-16965.88,103,146,29,24],
  ['E4-asphalt','Río Señora · Approach',32262.25,-16965.88,78,-65,6.5,25.5],
  ['E4-garzas','Las Garzas',29401,-16370,406,127,42],
  ['E4-cabobre','Calle San Martín · Río Cabobre',24980,-20150,139,60,29,42],
  ['E4-foot','Cerro Azul · Foothills',13771,-18722,575,132,41],
  ['E4-azul','Cerro Azul · Highlands',12322,-23644,810,171,34],
  ['E4-altos','Altos de Cerro Azul',13036,-27683,715,91,41]
]
const northViews=[
  ['N3-older','Transístmica · Chagres',-11696.58,-25921.8,284,109,28,32],
  ['N3-south','Transístmica · South bank',-11704,-25827,126,-176,9,34],
  ['N3-north','Transístmica · North bank',-11689,-26017,114,4.5,8,34],
  ['N3-road','Transístmica · Deck',-11697,-25922,95,175.5,1.4,34.3],
  ['N3-pair','Autopista · Twin decks',-14575,-24663,457,14,30,34],
  ['N3-panama','Autopista · Panamá bank',-14441,-24573,155,130,22,33],
  ['N3-colon','Autopista · Colón bank',-14716,-24743,153,-19,24,35],
  ['N3-viaduct','Autopista · Northbound',-14576,-24664,106,58.2,2,36],
  ['N2-river','Gonzalillo · Cinta Norteña',-334,-13327,87,-93,24,68],
  ['N4-calzada','Caimitillo · Calzada Larga',-3071,-21302,80,48,6,111],
  ['N4-shore','Alajuela · Southern shore',-5250,-25190,1240,54,42,73]
]
const transitViews=[
  ['S3-andes','Los Andes · Station',1253,-8779,215,-62,32,70],
  ['S3-bus','Los Andes · Zona Paga',1230,-8808,115,-109,18,64],
  ['S3-avenue','Los Andes · Transístmica',1270,-8741,96,31,2,61],
  ['S4-lucre','Villa Lucre · Station',4251,-7431,210,29,33,25],
  ['S4-entry','Villa Lucre · Access',4281,-7410,76,41,12,18],
  ['S4-avenue','Villa Lucre · Domingo Díaz',4250,-7416,114,-58.5,2,17],
  ['S2-ridge','Samaria · Stair network',2800,-8840,740,16,57],
  ['S2-climb','Samaria · Hillside steps',3345,-8895,42,53,17,43],
  ['S2-path','Samaria · Footpaths',2712,-8701,123,-37,34,45]
]
const westViews=[
  ['C2-megapolis','Megapolis · Tower',247,-824,492,20,13,109],
  ['C2-grid','Megapolis · Crown',247,-824,236,-154,21,207],
  ['C2-link','Megapolis · Walkway',234,-797,80,91,3.5,11.5],
  ['C3-dorado','El Dorado · Mall',-1701,-4296,478,110,49,50],
  ['C3-entry','El Dorado · Entrance',-1589,-4318,91,104,7,51],
  ['C3-west','El Dorado · West arcade',-1793,-4317,86,-75,36,54],
  ['C2-cut','Corredor Sur · Paitilla',489,-1123,543,32,52,12],
  ['C2-west','Sur · West mouth',433,-1176,94,-69,6,6.8],
  ['C2-east','Sur · East mouth',614,-1110,95,61.4,3,8.25],
  ['C2-tube','Sur · Tunnel',568,-1124,85,-118.6,0,8.8],
  ['C2-israel','Avenida Israel',451,-1170,177,162,32,13.5],
  ['C2-balboa','Balboa · Sur viaduct',376,-925,265,137,33,11],
  ['C3-amistad','Norte · La Amistad',-2340,-3960,370,47,36,36],
  ['C3-under','La Amistad · Underpass',-2337,-3965,83,-76,1.2,33.6],
  ['C3-toll','El Dorado · Ramps',-2390,-3851,227,13,36,40],
]
const eastViews=[
  ['E2-close','Don Bosco · Station',10955,-10298,179,12,21],
  ['E2-steps','Don Bosco · Access',10914,-10265,113,-95,18],
  ['E2-line','Don Bosco · Line 2',10954,-10292,421,40,21],
  ['E2-below','Don Bosco · Roundabout',11240,-10410,167,-157,25],
  ['E2-turn','Domingo Díaz · Crossing',12770,-11003,427,32,40],
  ['E3-ramal','Airport branch · ITSE',13314,-10989,313,-38,28],
  ['E3-rail','Airport · Metro',14292,-10614,395,-54,25],
  ['E3-sur','Corredor Sur · Airport exit',12965,-9380,564,133,42],
  ['E3-circle','Calle Aeropuerto',13407,-9860,296,-53,31],
  ['E3-t1','Tocumen · Terminal 1',14610,-10849,928,65,44],
  ['E3-doors','T1 · Departures',14562,-10708,155,-118,12],
  ['E3-link','T1 · T2 link',14391,-10551,264,92,36],
  ['E3-campus','Tocumen · Both terminals',14490,-10582,1570,-91,50],
  ['E3-dec','24 de Diciembre · Station',16389,-14752,203,34,24],
  ['E3-stairs','24 de Diciembre · Access',16439,-14730,118,68,12],
  ['E3-pan','Panamericana · Line 2',16518,-14744,552,-31,32],
  ['E3-town','24 de Diciembre · District',17288,-14236,1250,-15,44]
]
const fieldViews = [
  ...tour,...skylineViews,...avenueViews,...pacoraViews,...northViews,...transitViews,...westViews,...eastViews,...crossingViews,
  ['C1-alturas','Calidonia · Manzanas',-2100,440,798,139,44,15],
  ['C1-medallon','Calidonia · Medallón',-1955,-518,112,31,31,12],
  ['street-centro-medallon','Medallón · Galería',-1956,-519,43.76,27.49,-8],
  ['street-centro-medallon-detail','Medallón · Esquina',-1959,-523,47.11,-48.47,-7],
  ['street-centro-calidonia-color','Calidonia · Esquina verde',-2168,731,37.35,-57.17,-9],
  ['street-centro-calidonia-aleros','Calidonia · Aleros',-1920,-430,27.33,55.71,-13],
  ['C2-trama','Bella Vista · Trama urbana',-600,-2020,744,-48,38,34],
  ['street-centro-mariadelcarmen','El Cangrejo · Balcones',-467,-2641,28.54,-55.18,-11],
  ['street-centro-comercios','El Cangrejo · Locales',-497,-2067,49.96,14.04,-8],
  ['street-centro-calidonia-aleros-oeste','Calidonia · Aleros al oeste',-1915,-424,33.43,54.87,-9],
  ['C2-mariadelcarmen','El Cangrejo · P.H. María del Carmen',-467,-2641,113,-34,31,30],
  ['street-centro-mariadelcarmen-detail','El Cangrejo · Retorno de los balcones',-466,-2641,17.78,-20.56,-16],
  ['C2-francisco-oeste','San Francisco · Desde Paitilla',738,-656,1050,-148,42,45],
  ['C2-alamar','Paitilla · Torre Alamar',771,-649,135,79,36,22],
  ['street-centro-alamar','Torre Alamar · Desde el parque',771,-649,46.15,39.57,-16],
  ['street-centro-alamar-detail','Torre Alamar · Galerías',779,-649,28.19,97.39,-15],
  ['C2-saboga','Paitilla · Saboga y El Emperador',596,-283,141,-127,63,38],
  ['street-centro-saboga','Saboga · Entrada',590,-270,40.97,-127.17,-16],
  ['street-centro-saboga-detail','El Emperador · Pilotes',607,-294,44.01,-118.31,-14],
  ['C2-pacific-center','Punta Pacífica · Pacific Center',913,-906,197,-144,42,23],
  ['street-centro-pacific-center','Pacific Center · Fachada sur',884,-874,44.66,55.95,-12],
  ['street-centro-pacific-center-detail','Pacific Center · Aletas',884,-874,31.39,32.62,-19],
  ['C2-multiplaza','San Francisco · Multiplaza',991,-1701,540,-116,43,18],
  ['street-centro-multiplaza','Multiplaza · Fachada oeste',900,-1771,52.33,-72.78,-5],
  ['street-centro-multiplaza-detail','Multiplaza · Celosía',922,-1720,62.71,-63.96,-4],
  ['C2-boca','Boca la Caja · Cubiertas',1550,-1541,230,25,44,12],
  ['street-centro-boca','Boca la Caja · Calle',1499,-1467,22.78,78.57,-6],
  ['street-centro-boca-detail','Boca la Caja · Accesos',1633,-1683,14.38,-130.97,-6],
  ['C2-vistamar','Paitilla · Bal Harbour',596,-792,188,3,42,10],
  ['street-centro-bal-harbour','Bal Harbour · Acceso',602,-788,34.1,1.68,-4],
  ['street-centro-cityplaza','San Francisco · City Plaza',389,-2650,30.53,46.33,-5],
  ['C2-dupont','Punta Pacífica · Dupont',1409,-1162,281,-144,29,66],
  ['street-centro-dupont','Punta Pacífica · Dúo',1409,-1166,63.61,-172.15,-23],
  ['C2-corredor','Vía Israel · Paso elevado',196,-653,212,-105,42,12],
  ['street-centro-viaducto','Vía Israel · Bajo el viaducto',136,-607,26.42,80.18,-3],
  ['C2-torres-sur','Paitilla · Litoral',553,-392,430,-8,21,49],
  ['S1-transfer','San Miguelito · Transfer',1520,-6670,375,152,28],
  ['S1-viaduct','San Miguelito · Viaduct',1479,-6648,205,-33,12],
  ['N1-station','Villa Zaita · Metro',-792,-12148,223,103,22],
  ['S3-line','Los Andes · Line 1',1232,-8760,470,-27,22],
  ['E2-pedregal','Pedregal · Line 2',9977,-9939,231,57,19],
  ['C3-line','12 de Octubre · Line 1',288,-5176,415,44,24],
  ['Z2-east','Américas · East',-4838,2918,1120,112.7,13],
  ['Z2-west','Américas · West',-4838,2918,1140,-67.3,13],
  ['Z2-deck','Américas · Deck',-4914,2949,96,-67.4,1.1],
  ['Z2-channel','Américas · Channel',-4933,2930,570,22.6,7],
  ['Z4-east','Centenario · East',-12669,-6739,1150,139,15],
  ['Z4-west','Centenario · West',-12669,-6739,1150,-41,15],
  ['Z4-deck','Centenario · Deck',-12591,-6821,110,-41.7,1.3],
  ['Z4-channel','Centenario · Channel',-12669,-6790,730,48.5,10],
  ['C4-torre','Panamá Viejo · Mirador',3820.74,-4059.18,85,-105,10,22],
  ['C4-arcos','Panamá Viejo · Campanario',3820.74,-4059.18,107,39,26,21],
  ['H2-francisco','San Francisco de Asís · Plaza',-1448,1853,92,-96,12,18],
  ['H2-wing','San Francisco de Asís · Coast',-1402,1860,188,138,35,10],
  ['H3-plazafrancia','Plaza de Francia · Obelisco',-1322.4,2276,85,150,27,6],
  ['street-plazafrancia','Plaza de Francia · Paseo',-1320.4,2276,21,172,-14],
  ['street-plazafrancia-detail','Plaza de Francia · Pedestales',-1320.9,2274.4,13.2,178,-5],
  ['H3-bovedas','Las Bóvedas · Baluarte de Chiriquí',-1312.4,2257.9,120.7,-38.7,17.3,4],
  ['street-bovedas','Las Bóvedas · Frente',-1303.6,2242.5,26,-44.3,-1.2],
  ['street-bovedas-detail','Las Bóvedas · Puertas',-1302.4,2253.1,13.5,-89.9,-2],
  ['street-escalinata','Plaza de Francia · Escalinata',-1335.9,2271.9,26.5,-164.6,-3.4],
  ['H3-baluarte','Las Bóvedas · Mirador del baluarte',-1323.4,2274.9,23.6,38.1,4.9,6.6],
  ['H3-paseohuertas','Paseo Esteban Huertas · Pérgola',-1276.9,2158.9,23.3,33.1,0.6,7.3],
  ['H3-jardinfrancia','Plaza de Francia · Jardín',-1332.4,2230.9,43.2,94.3,21.7,1],
  ['street-jardinfrancia','Plaza de Francia · Plaza',-1326.4,2227.9,35.8,-153.4,-1.5],
  ['street-palaciojusticia','Antiguo Palacio de Justicia · Frente',-1305.4,2192.9,33.8,-63.4,-6.7],
  ['street-casasfrancia','Plaza de Francia · Casas del norte',-1325.4,2168.9,22.9,-27.7,-9.9],
  ['street-embajadafrancia','Embajada de Francia · Pórtico',-1353.4,2186.9,24.2,16.9,-7],
  ['Z3-pedro','Pedro Miguel · Twin locks',-10173,-5178,568,137,41,24],
  ['Z3-gates','Pedro Miguel · Pacific end',-10028,-5049,135,70,30,20],
  ['Z3-upper','Pedro Miguel · Upper approach',-10314,-5304,179,-113,24,28],
  ['Z3-lake','Lago Miraflores · Both banks',-9040,-4080,3310,134,52,16.82],
  ['Z3-inlet','Lago Miraflores · Pedro Miguel',-9935,-4970,412,132,23,17],
  ['Z3-outlet','Lago Miraflores · Miraflores',-8121,-3198,442,-42,23,17],
  ['Z3-gallery','Miraflores · Viewing decks',-7815,-3001,138,-50,11,26],
  ['Z3-lock','Miraflores · Control',-7866,-2933,189,100,26],
  ['Z3-visitor','Miraflores · Visitor center',-7815,-3001,135,111,22,24],
  ['H1-control','Casco · Museo',-1536,2054,80,-95.9,1.6],
  ['Z2-town','Arraiján Centro',-14774,1830,210,-34,30],
  ['Z2-air','Howard',-8340,6100,1400,-70,34],
  ['Z2-edge','Western approach',-11850,1470,1320,48,43],
  ['Z4-gamboa','Gamboa',-19828,-16380,2020,25,42],
  ['N3-trans','Transístmica · Colón',...project(-79.62634976,9.20455868),690,16,37],
  ['N3-auto','Autopista · Colón',...project(-79.65254474,9.19298878),840,14,42]
]
const pending = new Map(), tiles = new Map(), failed = new Set()
const target = controls.target
const {bounds,size} = manifest
let deckY
let dirty = true, flight, active = 0, lastUpdate = -Infinity, inspectionName
const rad = T.MathUtils.degToRad

// Read the true desktop camera after the same terrain and control limits
// used by the public hash links. Only the local Godot exporter calls this.
export function inspectionPose(id) {
  const row=[...inspectionViews,...fieldViews].find(r=>r[0]===id)
  if(!row) throw Error('Unknown inspection camera '+id)
  inspect(id,true)
  return [row[1],camera.position.toArray(),target.toArray(),camera.fov]
}

// Dev-time engine export reads just a loaded map tile, never the
// foreground models. The production entry point drops this unused export.
export function activeBlock(x,z) {
  const owner=manifest.tiles.find(t=>t.x===x&&t.z===z)
  const meshes=tiles.get(owner)
  if(!meshes)throw Error('Load the requested block before exporting')
  // These two batches contain the special roads in the sample area.
  // The exporter cuts their centre lines to each block before meshing.
  return {meshes,roads:[...avenidas.ways,...west.ways],size}
}

function updateTiles() {
  const range = Math.min(6400,2800+controls.getDistance())
  const distance = t=>Math.hypot((t.x+.5)*size-target.x,(t.z+.5)*size-target.z)
  // Keep the existing request grid and cached tiles. On narrow screens
  // cull distant detail by its full bounds, including long owner ways.
  const streetView=innerWidth<720?1-T.MathUtils.smoothstep(controls.getDistance(),600,1400):0
  const background=updateSkyline(camera.position,scene.fog.density)
  const native=updateSites(camera.position,innerWidth<720,inView(camera))
  canvas.dataset.levels=native.levels.join(',')
  canvas.dataset.swap=String(+native.changed)
  const desired = manifest.tiles.filter(t=>distance(t)<range+size*.71).sort((a,b)=>distance(a)-distance(b))
  for (const [t,meshes] of tiles) {
    if(meshes.canopy) meshes.canopy.visible=distance(t)<3300
    for(const m of meshes) if(m.userData.detailBounds) {
      m.visible=!streetView || m.userData.detailBounds.distanceToPoint(target)<1600/streetView
    }
    if(distance(t)>range+size*1.25) {
      for (const m of meshes) {
        scene.remove(m)
        m.geometry.dispose()
        if (m.userData.surface) {
          m.material.map.dispose()
          m.material.dispose()
        }
      }
      tiles.delete(t)
    }
  }
  for (const t of desired) {
    if(pending.size>=3) break
    if(tiles.has(t)||pending.has(t)||failed.has(t)) continue
    pending.set(t,true)
    const key=t.x+'_'+t.z
    const folder=avenidas.wood.tiles[key]?'avenidas':pacora.wood.tiles[key]?'pacora':north.wood.tiles[key]?'north':route.forest.tiles[key]?'woodland':null
    const wood=folder ? fetch('./'+folder+'/'+t.file).then(r=>r.json()) : null
    const hotel=key==='-1_-1'?resource('frontages/hilton.json'):null
    Promise.all([load(t.file),wood,districtTile(key,resource),hotel]).then(([data,trees,centro,facade])=>{
      if(facade)data.hotelFrontage=facade
      if(centro)data.centro=centro
      if(scrubbing || distance(t)>range+size*1.25) return
      data.lakeOutlet=key==='-5_-2'
      data.channel=streams[key]
      if(data.lakeOutlet)data.lockBase=raw
      if(key==='-6_-3'||key==='-5_-3') {
        data.lockSite=key==='-6_-3'?'west':'east'
        data.lockBase=raw
      }
      data.churchShore=key==='-1_0'
      data.paths=paths
      data.hillside=hillside
      data.roofs=avenidas.roofs
      data.tails=north.tails[key] || pacora.tails[key]
      data.verges=route.forest.verges[t.x+'_'+t.z]
      const extra=crossings.wood.tiles[t.x+'_'+t.z] || west.wood.tiles[t.x+'_'+t.z]
      if(extra) trees=trees?trees.concat(extra):extra
      data.trees=trees
      data.stairs=stairsByTile.get(t.x+'_'+t.z)
      data.offTrack=offTrack
      data.bridgeRoads=bridgeRoads
      data.corridors=(corridors[t.x+"_"+t.z] || []).filter(([,id])=>!flatIds.has(id))
      data.river=crossings.outlet.tiles[t.x+'_'+t.z]
      const meshes = tileMeshes(data,replaced,elevation,bridgeRoads)
      for(const m of meshes) {
        m.geometry.computeBoundingBox()
        if(m.userData.records?.length)m.userData.surveyTile='tile/'+key
        m.userData.detailBounds=m.geometry.boundingBox
        m.visible=!streetView || m.userData.detailBounds.distanceToPoint(target)<1600/streetView
      }
      meshes.push(terrainMesh(data,t,size,elevation))
      if(trees) {
        meshes.canopy=buildWoodland(T,trees.map(([x,z,r,h])=>[x,z,r/10,h/10]),elevation)
        meshes.push(meshes.canopy)
      }
      tiles.set(t,meshes)
      scene.add(...meshes)
    }).catch(e=>{failed.add(t); console.error(e)}).finally(()=>{
      pending.delete(t)
      lastUpdate = -Infinity
      dirty = true
    })
  }
  const ready = !background.waiting && !native.waiting && !pending.size && !flight && !failed.size
  canvas.dataset.ready = String(ready)
  $('#status').textContent = failed.size ? 'Some tiles unavailable' :
    (ready ? (active<0 ? (inspectionName || 'Explore') : views[active][0])+'  ·  '+models.length+' Blender scenes'+(background.degraded||native.degraded?' · Simplified':'') : 'Loading city…')
}

function move(x,z,d,bearing,pitch,immediate=false,fov=43) {
  if(camera.fov!==fov) {
    camera.fov=fov
    camera.updateProjectionMatrix()
  }
  const to = new T.Vector3(x,deckY ?? elevation(x,z),z)
  const offset = new T.Vector3().setFromSphericalCoords(d,Math.PI/2-pitch,bearing)
  if(immediate || matchMedia('(prefers-reduced-motion: reduce)').matches) {
    flight = null
    target.copy(to)
    camera.position.copy(to).add(offset)
    controls.update()
  } else {
    flight = {start:performance.now(),from:target.clone(),to,offset,eye:camera.position.clone()}
  }
  dirty = true
  canvas.dataset.ready = 'false'
}
function select(i,immediate=false) {
  controls.minDistance=80
  closeDrive()
  deckY=undefined
  controls.maxPolarAngle=Math.PI*.465
  $('#coverage').hidden=i!==8 && i!==9
  if(!$('#coverage').hidden)$('#coverage').textContent='Mapped deck · estimated road grade'
  inspectionName=null
  active = i
  const [,x,z,d,b,e] = views[i]
  const portrait = innerWidth/innerHeight < .75
  if (portrait && i===8) move(x,z,1190,rad(67),rad(14),immediate)
  else if (portrait && i===9) move(x,z,1420,rad(97),rad(16),immediate)
  else if (portrait && i===6) move(-1800,1911,224,rad(-99),rad(38),immediate)
  else if (portrait && i===7) move(-1451,1923,245,rad(143),rad(34),immediate)
  else move(x,z,d*(portrait?1.24:1),rad(b),rad(e),immediate)
  for(const [j,el] of [...$('nav').children].entries()) el.setAttribute('aria-pressed',i===j)
  $('#places').selectedIndex = i
  $('article').hidden = true
}
$('#places').onchange = e=>select(e.target.selectedIndex)
$('#next').onclick = ()=> select((active+1)%views.length)
$('#prev').onclick = ()=> select((active<0?0:active+views.length-1)%views.length)
views.forEach(([name],i)=>{
  const button = document.createElement('button')
  button.textContent = name
  button.onclick = ()=>select(i)
  $('nav').append(button)
  $('#places').add(new Option(name,i))
})
const freeView = new Option('Explore', 'free')
freeView.disabled = true
$('#places').add(freeView)
function adjust(multiplier,north=false) {
  move(target.x,target.z,T.MathUtils.clamp(controls.getDistance()*multiplier,controls.minDistance,5800),
    north ? 0 : controls.getAzimuthalAngle(),Math.PI/2-controls.getPolarAngle(),false,camera.fov)
}
$('#north').onclick = ()=>adjust(1,true)
$('#plus').onclick = ()=>adjust(.68)
$('#minus').onclick = ()=>adjust(1.47)
function resize() {
  renderer.setPixelRatio(Math.min(devicePixelRatio,1.75))
  renderer.setSize(innerWidth,innerHeight)
  camera.aspect = innerWidth/innerHeight
  camera.updateProjectionMatrix()
  dirty = true
}
window.addEventListener('resize',resize)
resize()
controls.addEventListener('start',()=>{flight=null})
// A tap must pick the view the user saw. Changing target elevation on
// pointerdown can move the city between a touch and its synthesized click.
let start
canvas.addEventListener('pointerdown',event=>{start=[event.clientX,event.clientY]})
canvas.addEventListener('pointermove',event=>{
  if(!start || !event.buttons || Math.hypot(event.clientX-start[0],event.clientY-start[1])<=6) return
  start=null
  if(!document.body.classList.contains('travelling')) deckY=undefined
  controls.maxPolarAngle=Math.PI*.465
  $('#coverage').hidden=true
  inspectionName=null
  active = -1
  $('#places').selectedIndex = views.length
  for(const button of $('nav').children) button.setAttribute('aria-pressed','false')
  dirty = true
})
controls.addEventListener('change',()=>{dirty = true})
const balboaStreet=id=>/^street-(acera|skyres|balboapoint|yacht|torremar|ensenada|destiny|boulevard|element|atalaya|ecuador|balboasur|officecenter|sands|balboaoeste|bayview|plazapacifico|zonapaga|h2o|daniela|paseotreinta|balboa32|casas32|paseo32|parqueobalboa|crucebalboa|espana|gobernacion|artes|porras|glorieta|marina|nuovo|aquazul|vista|southbeach|balboabay|alexa|bonanza|habana|tarraco|americana|hatillo|gorgas|latino|cristorey|escuela|referencia|esquina|mundial|supreme|anayansi|bellavista|carmana|connie|clinicabv|integral|nacional|maternidad|nino|escuelapanama|innfiniti|dunas|cancun|mexico|ecuadoroeste|basilica|central34|granja|saloon|bac|rocamar|colores|green43|belle43|vista42|meridien|vistamarina|bicsa68|princesa|villamar|contraloria|davivienda|delfinesmar|gusromares|waters|delfinesnorte|parqueurraca|yoo|plazafrancia|bovedas|escalinata|jardinfrancia|palaciojusticia|embajadafrancia|casasfrancia)$/.test(id.replace(/-detail$/,''))
const atPavement=id=>id.startsWith('street-centro-')||balboaStreet(id)||id==='street-loteria'||id==='street-archivo'||id.startsWith('street-cinta-')
const pavementViews=new Set(fieldViews.filter(([id])=>atPavement(id)).map(([,label])=>label))
const pavementEye=2.04
function inspect(id,immediate=true) {
  closeDrive()
  controls.minDistance=['S3-steps','C1-ramp','C1-miramar-entry','C1-archivo','C1-cinta-monumento','C1-cintamirador','C1-cinta-gazebo','C1-cinta-puente-sur','C1-boulevard','C1-daniela','C1-paseotreinta','C1-balboa32','C1-casas32','C1-paseo32','C1-parqueobalboa','C1-crucebalboa','C1-espana','C1-gobernacion','C1-artes','C1-porras','C1-glorieta','H3-baluarte','H3-paseohuertas','H3-jardinfrancia'].includes(id)||id.startsWith('street-')?12:80
  const row = [...inspectionViews,...fieldViews].find(r=>r[0]===id) ?? creditCamera(id,models,project,elevation)
  if(!row) return select(0,true)
  const [,label,x,z,d,b,pitch]=row
  // Some apartment fronts face a passage only five metres wide.
  // Keep the eye in the passage, even after OrbitControls updates.
  const closeFront=id.startsWith('street-centro-')&&d<12
  if(closeFront) controls.minDistance=5
  deckY=row[7] ?? ({'E2-steps':39,'E2-below':23,'E3-doors':22,'E3-t1':23,'E3-dec':36,'E2-close':43,'E3-stairs':33,'E1-gate':elevation(x,z)+10,'E1-bowl':elevation(x,z)+7,'C4-road':12.3,'C4-bay':11.5,'C3-deck':59.5,'E1-access':15.8,'Z2-deck':66.4,'Z4-deck':110.3,'H1-control':elevation(x,z)+1.1})[id]
  if(id.startsWith('street-')) {
    const radius=d*Math.cos(rad(pitch))
    // Approx. 1.69 m above the pavement at the Calidonia stops.
    const offset=atPavement(id)?pavementEye:4
    // At the western crossing the ground is a second walk beneath the
    // span. Anchor this pose 1.69 m above the verified deck surface.
    // Harbor eye heights use the floating dock or water datum. The
    // processed land grid continues beneath the clipped sea surface.
    const afloat=id.startsWith('street-cinta-yates')||id==='street-cinta-puerto'
    const eye=(afloat||id==='street-cinta-marbella-detail') ? row[7] : id==='street-cinta-puente-sur' ? 10.589+1.69 :
      elevation(x+radius*Math.sin(rad(b)),z+radius*Math.cos(rad(b)))+offset
    deckY=eye-d*Math.sin(rad(pitch))
  }
  // The elevated Balboa approach uses a sampled road point 16.9 m
  // above datum. Looking up from it needs the street polar range.
  const looksUp=id.startsWith('street-')||id==='C1-bahia-elevado'
  controls.maxPolarAngle=Math.PI*(looksUp ? .64 : deckY==null ? .465 : .499)
  const area=inspections[id.split('-')[0]]
  inspectionName=label
  const sample=area && /^[A-Z]\d(-[12])?$/.test(id)
  $('#coverage').hidden=!sample && id!=='E3-town' && !id.startsWith('N3-')
  $('#coverage').textContent=sample ?
    'OSM building coverage varies · '+area.buildings+' footprints within '+area.radius+' m of anchor' :
    'OSM building coverage varies'
  if(id.startsWith('Z3-')) {
    $('#coverage').hidden=false
    $('#coverage').textContent='Static water · illustrative stages'
  }
  if(pacoraViews.includes(row) || northViews.includes(row) || /^C3-rivera|^S3-/.test(id) || /^N[234](?:-|$)/.test(id)) {
    $('#coverage').hidden=false
    $('#coverage').textContent='Tree cover estimated · ESA WorldCover 2021 and OSM'
  }
  if(id.startsWith('S2-') && transitViews.includes(row)) {
    $('#coverage').hidden=false
    $('#coverage').textContent='Sparse mapped housing · Stair spacing and rise estimated from terrain'
  }
  if(/^Z[24]-(west|east|deck|channel)$/.test(id)||tour.includes(row)) {
    $('#coverage').hidden=false
    const span=id.startsWith('Z')||bridgeRoads.has(Number(id.slice(1)))
    $('#coverage').textContent=span?'Mapped deck · estimated road grade':'Mapped outline · OpenStreetMap'
    if(id==='w140348509')deckY=elevation(x,z)+3.2
  }
  active=-1
  $('article').hidden=true
  for(const button of $('nav').children) button.setAttribute('aria-pressed','false')
  $('#places').selectedIndex=views.length
  const portrait=innerWidth/innerHeight<.75
  // Look along the approaches to keep the mapped span in frame.
  if(portrait && id==='w147612785') move(x,z,1290,rad(-9),rad(19),immediate)
  else if(portrait && id==='w147612377') move(x,z,1540,rad(-58),rad(16),immediate)
  else if(portrait && tour.includes(row)) move(x,z,d*(id==='w140348509'?1.5:1.14),rad(b),rad(pitch),immediate)
  else if(portrait && id==='E3-doors') move(x+11,z-21,168,rad(b),rad(8),immediate)
  else if(portrait && id==='E3-t1') move(x,z,1570,rad(148),rad(48),immediate)
  else if(portrait && id==='E3-campus') move(14427,-10563,2400,rad(150),rad(55),immediate)
  else if(portrait && id==='Z3-lake') move(x,z,4540,rad(46),rad(57),immediate)
  else if(portrait && (id==='Z3-visitor'||id==='Z3-gallery')) move(x,z,186,rad(b),rad(pitch),immediate)
  else if(portrait && id==='Z3-inlet') move(x,z,490,rad(57),rad(32),immediate)
  else if(portrait && id==='Z3-outlet') move(x,z,498,rad(-128),rad(31),immediate)
  else if(portrait && id==='Z3-pedro') move(x,z,660,rad(56),rad(54),immediate)
  else if(portrait && (id==='C4-torre'||id==='C4-arcos')) move(x,z,d,rad(b),rad(pitch),immediate)
  else if(portrait && id==='H2-wing') move(x,z,405,rad(127),rad(40),immediate)
  else if(portrait && id==='H2-francisco') move(x,z,114,rad(b),rad(pitch),immediate)
  else if(portrait && (id==='Z3-upper'||id==='Z3-gates')) move(x,z,d*1.38,rad(b),rad(pitch),immediate)
  else if(portrait && (id==='sky-point'||id==='sky-ocean')) {
    // Leave the stepped crown below the status line and the podium above navigation.
    deckY=139
    move(x,z,514,rad(b),rad(9),immediate)
  }
  else if(closeFront) move(x,z,d,rad(b),rad(pitch),immediate,portrait?93:78)
  else if(id.startsWith('street-centro-')) move(x,z,d,rad(b),rad(pitch),immediate,portrait?78:62)
  else if(portrait && skylineViews.includes(row)) move(x,z,d*(id.startsWith('sky-')?1.32:1),rad(b),rad(pitch),immediate)
  else if(balboaStreet(id)) move(x,z,d,rad(b),rad(pitch),immediate,portrait?78:62)
  else if(id.startsWith('street-cinta-')) move(x,z,d,rad(b),rad(pitch),immediate,portrait?78:59)
  else if(portrait && avenueViews.includes(row)) {
    // Place the sloped crown below the menu on a narrow screen.
    if(id==='C1-yacht') deckY=122
    if(id==='C1-skyres') deckY=112
    if(id==='C1-avenida') deckY=129
    if(id==='C1-h2o') deckY=65
    if(id==='C1-miramar') deckY=106
    if(id==='C1-calidonia') return move(x-12,z-6,409,rad(65),rad(71),immediate)
    // The usual portrait pullback moves inside La Ensenada. Keep
    // Anayansi's aerial position and fit the roof by widening the lens.
    if(id==='C1-anayansi') return move(x,z,d,rad(b),rad(pitch),immediate,57)
    // Pulling these tall waterfront towers back by 43% would switch
    // phones to a coarser mesh. Fit the roof with a wider lens.
    if(/^C1-(waters|bicsa68|delfinesmar|delfinesnorte|meridien|vistamarina)$/.test(id))
      return move(x,z,d,rad(b),rad(pitch),immediate,54)
    if(id==='C1-archivo') return move(x,z,200,rad(32),rad(38),immediate)
    if(id==='C1-loteria') {
      deckY=67
      return move(x,z,239,rad(89),rad(32),immediate)
    }
    // Keep the eye on the same sidewalk while fitting the four columns
    // and entrance below the narrow screen's controls.
    if(id==='street-archivo') return move(x,z,d,rad(b),rad(pitch),immediate,80)
    if(id==='street-loteria') return move(x,z,d,rad(b),rad(pitch),immediate,59)
    // At a shallow angle the portrait camera lands behind a tower.
    // Look along the carriageway from above the west side instead.
    if(id==='C1-balboa') return move(x,z,336,rad(-47),rad(49),immediate)
    if(id==='C1-ramp') return move(-894,-521,105,rad(37),rad(26),immediate)
    if(id==='C1-miramar-entry') return move(-765,-550,65,rad(-123),rad(6),immediate)
    const factor=({'C1-urraca':2.14,'C1-miramar':1.36,'C1-destiny':1.29,'C1-yacht':1.19,'C1-yacht-street':1.26,'S3-azucar':2,'S3-steps':1,'S3-below':1})[id]??1.43
    move(x,z,d*factor,rad(b),rad(pitch),immediate)
  }
  else if(id==='street-loteria') move(x,z,d,rad(b),rad(pitch),immediate,55)
  else if(portrait && id==='E4-pacora') move(x,z,323,rad(139),rad(35),immediate)
  else if(portrait && pacoraViews.includes(row)) {
    const factor=({'E4-asphalt':1,'E4-path':1,'E4-cabobre':1.65,'E4-senora':1.8})[id]??1.23
    move(x,z,d*factor,rad(b),rad(pitch),immediate)
  }
  else if(portrait && northViews.includes(row)) {
    if(id==='N3-pair') return move(x,z,699,rad(39),rad(34),immediate)
    if(id==='N3-older') return move(x,z,452,rad(140),rad(28),immediate)
    const factor=({'N3-road':1,'N3-viaduct':1,'N4-shore':1.19,'N2-river':1.28,'N4-calzada':1.1,'N3-colon':1.1,'N3-panama':1.1})[id]??1.51
    move(x,z,d*factor,rad(b),rad(pitch),immediate)
  } else if(portrait && transitViews.includes(row)) {
    if(id==='S3-andes') return move(1255,-8779,425,rad(51),rad(32),immediate)
    if(id==='S4-lucre') return move(4253,-7433,380,rad(-2),rad(35),immediate)
    if(id==='S4-entry') return move(4291,-7423,137,rad(26),rad(20),immediate)
    const factor=({'S3-avenue':1,'S4-avenue':1})[id]??1.55
    move(x,z,d*factor,rad(b),rad(pitch),immediate)
  } else if(portrait && westViews.includes(row)) {
    const factor=({'C2-tube':1,'C2-west':1,'C2-east':1,'C3-under':1,'C2-megapolis':1.13,'C3-dorado':2.16,'C3-entry':1.08,'C2-link':1.38,'C3-west':1.2})[id]??1.65
    move(x,z,d*factor,rad(b),rad(pitch),immediate)
  } else if(portrait && eastViews.includes(row)) {
    const factor=({'E2-close':2.34,'E2-steps':2.55,'E3-dec':1.78,'E3-stairs':1.59})[id]??1.72
    move(x,z,d*factor,rad(b),rad(pitch),immediate)
  } else if(portrait && crossingViews.includes(row)) {
    const factor=({'E1-bowl':1,'E1-gate':2.88,'C4-road':1,'C4-bay':.8,'C4-estuary':1.28,'C3-norte':1.73,'C3-deck':1.33,
      'E1-stadium':1.87,'Carew-park':1.96,'Carew-stands':2.36})[id]??1.82
    if(id==='C3-norte') move(x+34,z+21,d*factor,rad(b),rad(pitch),immediate)
    else move(x,z,d*factor,rad(b),rad(pitch),immediate)
  } else if(portrait && id==='N1-station') move(x,z,345,rad(101),rad(24),immediate)
  else if(portrait && id==='S1-transfer') move(1557,-6673,490,rad(125),rad(34),immediate)
  else move(x,z,d,rad(b),rad(pitch),immediate)
}
// Pairs of distances along the independent, directed centre lines. Returns
// use a different interchange and cannot just reverse the outbound samples.
const stops={start:[160,26560],tunnel:[1730,22921],west:[5677,19031],
             bridge:[10806,13890],east:[15100,9620],city:[24636,54]}
let stop,wide,chainage,driveHash,scrubbing=false,scrubTimer
function writeHash(hash) {
  if(location.hash===hash) return
  try {history.replaceState(null,'',hash||location.pathname+location.search)}
  catch(error) {if(error.name!=='SecurityError') throw error}
}
function settle() {
  clearTimeout(scrubTimer)
  scrubbing=false
  renderer.shadowMap.autoUpdate=true
  dirty=true
  lastUpdate=-Infinity
}
function closeDrive() {
  if(!document.body.classList.contains('travelling')) return
  document.body.classList.remove('travelling')
  settle()
  controls.minDistance=80
  if(location.hash.startsWith('#drive-')) writeHash('')
}
function drive(id,metres,preview=false) {
  if(!preview) settle()
  const key=$('#direction').value, path=route.paths[key],length=path.at(-1)[2]
  const back=key==='west'||key==='fromAlfaro', alfaro=key==='toAlfaro'||key==='fromAlfaro'
  stop=id
  if(metres==null) {
    metres=stops[id][back?1:0]+(key==='fromAlfaro'?357:0)
    if(alfaro && id==='city') metres=back?178:24639
  }
  const d=chainage=Math.round(Math.min(length,Math.max(0,metres)))
  document.body.classList.add('travelling')
  $('#stops').style.flexDirection=back?'row-reverse':'row'
  for(const btn of $('#stops').children) btn.setAttribute('aria-pressed',id===btn.value)
  $('#distance').max=Math.round(length)
  $('#distance').value=d
  $('#km').value=((d===Math.round(length)?length:d)/1000).toFixed(2)+' / '+(length/1000).toFixed(2)+' km'
  $('#zoom-road').textContent=wide?'Road':'Overview'
  $('#zoom-road').setAttribute('aria-label',wide?'Switch to road view':'Switch to overview')
  driveHash='#drive-'+(id||d)+(wide?'-wide':'')+(back?'-back':'')+(alfaro?'-alfaro':'')
  if(!preview) writeHash(driveHash)
  const [x,z]=locate(path,d)

  deckY=roadwayY(key,d,x,z)
  const portrait=innerWidth/innerHeight<.75
  const bridge=id==='bridge',portal=id==='tunnel',town=id==='start'
  const ramp=alfaro && id==='city'
  let pitch=wide?(bridge?16:39):portal?5:bridge?5:town?24:ramp?19:10
  let dist=wide?(bridge?1050:1030)*(portrait?1.22:1):116
  let bearing
  if(wide) {
    const [a,b]=locate(path,d-52),[u,v]=locate(path,d+16)
    bearing=bridge?rad(portrait?106:63):Math.atan2(a-u,b-v)+rad(portrait?15:38)
  } else {
    // Keep the eye over the directed alignment at curves and split ramps.
    const reach=portal?54:bridge?(portrait?260:185):town?123:ramp?51:112
    const [a,b]=locate(path,Math.max(0,d-reach))
    const [u,v]=locate(path,Math.max(32,d))
    const chord=Math.hypot(a-u,b-v)
    if(chord<.9*Math.min(d,reach)) pitch=Math.max(pitch,24)
    bearing=Math.atan2(a-u,b-v)
    dist=Math.max(28,chord)/Math.cos(rad(pitch))
  }
  controls.minDistance=24
  active=-1
  inspectionName='Vía Centenario'
  $('#coverage').hidden=$('article').hidden=true
  controls.maxPolarAngle=Math.PI*.495
  move(x,z,dist,bearing,rad(pitch),true)
}
$('#journey').onclick=()=>{$('#direction').value='east';wide=true;drive('bridge')}
$('#exit-drive').onclick=()=>{
  closeDrive()
  $('#places').selectedIndex=views.length
  for(const button of $('nav').children) button.setAttribute('aria-pressed','false')
}
$('#stops').onclick=e=>{if(e.target.value) drive(e.target.value)}
$('#direction').onchange=()=>drive(stop||'bridge')
$('#zoom-road').onclick=()=>{wide=!wide;drive(stop,chainage)}
$('#distance').oninput=e=>{
  clearTimeout(scrubTimer)
  scrubbing=true
  renderer.shadowMap.autoUpdate=false
  drive(null,+e.target.value,true)
  scrubTimer=setTimeout(settle,130)
}
$('#distance').onchange=()=>{settle();writeHash(driveHash)}
$('#distance').onkeydown=e=>e.stopPropagation()
function visit() {
  const id=location.hash.slice(1)
  const trip=/^drive-(start|tunnel|west|bridge|east|city|[0-9]+)(-wide)?(-back)?(-alfaro)?$/.exec(id)
  if(trip) {
    const [,point,overview,back,alfaro]=trip
    $('#direction').value=alfaro?(back?'fromAlfaro':'toAlfaro'):(back?'west':'east')
    wide=!!overview
    return point in stops?drive(point):drive(null,+point)
  }
  if(/^view-\d+$/.test(id) && views[+id.slice(5)]) select(+id.slice(5),true)
  else inspect(id)
}
visit()
window.addEventListener('hashchange',visit)
for(const [label,rows] of [['Panama City tour',tour],['High-rise districts',skylineViews],['Avenues and transfers',avenueViews],['Pacora and Cerro Azul',pacoraViews],['Chagres and the north',northViews],['San Miguelito and hillsides',transitViews],['Paitilla and El Dorado',westViews],['Eastern Metro and airport',eastViews],['Stadiums and crossings',crossingViews]]) {
  const group=document.createElement('optgroup')
  group.label=label
  for(const [code,name] of rows) group.append(new Option(name,code))
  $('#areas').append(group)
}
for (const [code,name] of [...inspectionViews,...fieldViews.slice(tour.length+skylineViews.length+avenueViews.length+pacoraViews.length+northViews.length+transitViews.length+westViews.length+eastViews.length+crossingViews.length)]) {
  $('#areas').add(new Option(code+' · '+name,code))
}
$('#areas').onchange=e=>{
  inspect(e.target.value)
  e.target.value=''
}

function draw(now) {
  requestAnimationFrame(draw)
  if (!dirty && !flight) return
  if(flight) {
    const t = Math.min(1,(now-flight.start)/780)
    const k = t*t*(3-2*t)
    target.lerpVectors(flight.from,flight.to,k)
    camera.position.lerpVectors(flight.eye,flight.to.clone().add(flight.offset),k)
    if(t===1) {flight=null; lastUpdate=-Infinity}
  }
  const previous = target.clone()
  target.set(T.MathUtils.clamp(target.x,bounds[0]+200,bounds[2]-200),0,
             T.MathUtils.clamp(target.z,bounds[1]+200,bounds[3]-200))
  target.y=deckY ?? elevation(target.x,target.z)
  camera.position.add(target).sub(previous)
  const floor=elevation(camera.position.x,camera.position.z)
  const minHeight=pavementViews.has(inspectionName)?pavementEye:3
  camera.position.y=Math.max(camera.position.y,floor+minHeight)
  controls.update()
  canvas.dataset.eyeAboveGround=(camera.position.y-floor).toFixed(3)
  const d = controls.getDistance()
  scene.fog.density = .000245 - .000042*Math.min(1,d/2000)
  const lake=inspectionName==='Lago Miraflores · Both banks'
  if(lake)scene.fog.density*=.65
  const horizon=lake?24000:15500
  if(camera.far!==horizon) {
    camera.far=horizon
    camera.updateProjectionMatrix()
  }
  if(innerWidth<720) scene.fog.density+=.00038*(1-T.MathUtils.smoothstep(d,600,1400))
  const span = Math.min(2500,Math.max(400,d*.86))
  sun.position.set(-2750,3600,1650).add(target)
  sun.target.position.copy(target)
  const shadow = sun.shadow.camera
  Object.assign(shadow,{left:-span,right:span,top:span,bottom:-span,near:1,far:9000})
  shadow.updateProjectionMatrix()
  $('#north svg').style.transform = 'rotate('+controls.getAzimuthalAngle()+'rad)'
  const meters = 2*d*Math.tan(rad(camera.fov/2))/innerHeight
  const scale = [.5,1,2,5,10,20,50,100,200,500,1000].find(n=>n/meters>=50) || 1000
  $('#scale').style.width = scale/meters+'px'
  $('#scale').textContent = scale+' m'
  const started=performance.now()
  canvas.dataset.swap='0'
  if (!scrubbing && (now-lastUpdate>150 || !flight)) {
    updateTiles()
    lastUpdate=now
  }
  const updateMs=performance.now()-started
  renderer.render(scene,camera)
  canvas.dataset.stats = JSON.stringify({updateMs:+updateMs.toFixed(2),submitMs:+(performance.now()-started).toFixed(2),calls:renderer.info.render.calls,triangles:renderer.info.render.triangles,tiles:tiles.size})
  dirty = false
}
requestAnimationFrame(draw)

function details(title,body,links=[],record,refs=[]) {
  const el = $('#details')
  el.replaceChildren()
  const heading = document.createElement('h2')
  heading.textContent = title
  el.append(heading)
  for(const line of body) {
    const p = document.createElement('p')
    p.textContent = line
    el.append(p)
  }
  const index=document.querySelector('meta[name="open-pty-contributors"]')
  if(record&&index){
    const a=document.createElement('a')
    a.href=index.content+'#'+record
    a.textContent=record.startsWith('tile/')?'Base survey credits':'Contributor and references'
    el.append(a,document.createElement('br'))
  }
  // This small, generated index avoids downloading the entire ledger
  // in the progressive 3D viewer. Other builds omit these web links.
  if(index&&refs.length){
    const known=new Set(document.querySelector('meta[name="open-pty-study"]')?.content.split(' ')||[])
    for(const ref of new Set(refs)){
      if(!known.has(ref))continue
      const a=document.createElement('a')
      a.href=index.content+'survey.html#'+ref
      a.textContent='Street survey · '+ref
      el.append(a,document.createElement('br'))
    }
  }
  links.forEach((url,i)=>{
    const a = document.createElement('a')
    a.href = url
    a.target = '_blank'
    a.rel = 'noopener'
    const source=new URL(url,location.href)
    const osm=source.hostname==='www.openstreetmap.org' && source.pathname.match(/^\/(way|node|relation)\/(\d+)/)
    const label=osm ? 'OSM '+osm[1][0]+osm[2] : source.pathname.endsWith('/scenes/credits.json') ? 'Scene credits' : source.hostname.replace('www.','')
    a.textContent = (i?' · ':'')+label+' ↗'
    el.append(a)
  })
  $('article').hidden = false
}
$('article button').onclick = ()=>{$('article').hidden=true}
window.addEventListener('keydown',e=>{if(e.key==='Escape') $('article').hidden=true})
$('#info').onclick = ()=>details('Map guide',[
  'Drag to pan. Right-drag or use two fingers to orbit. Scroll or pinch to zoom. Tap a building for its height source.',
  'This view includes '+models.length+' Blender scenes with checked sources. Other buildings use ordinary map outlines. Bridge decks follow the mapped roads at estimated elevations.',
  'OpenStreetMap via Geofabrik · '+manifest.timestamp.slice(0,10)+' · ODbL 1.0',
  'Vía Centenario uses OSM road and woodland outlines. Profiles, structures, lighting and tree positions are estimates.',
  'Corredor Norte and Sur sections use estimated grades and supports. Río Abajo width, tidal level and stadium heights are estimates.',
  'Eastern roads follow OSM. Airport service decks are for context only. Tap landmarks and building parts to distinguish height tags, published figures and estimates.',
  'Metro tracks follow mapped alignments. Deck heights, grades and pier locations are estimates.',
  'Terrain estimated from Copernicus GLO-30 surface data on a 50 m grid. Elevations use EGM2008. Decks and water levels are model estimates. Approach transitions vary by crossing. Airport aprons and selected sites are leveled. Heights use tags, levels × 3.2 m or type estimates. Landmark sources vary. Coverage ends at the extract frame.',
  'Canopy estimates in the north, east, Rivera and Pan de Azúcar supplement OSM using ESA WorldCover 10 m 2021 v200, Zanaga et al. · CC BY 4.0.',
  north.cover.credit,
  grid.credit,
  grid.disclaimer
],['https://www.openstreetmap.org/copyright','https://download.geofabrik.de/central-america/panama.html',grid.license,north.cover.doi,north.cover.license,'./scenes/credits.json'])
canvas.addEventListener('click',e=>{
  if(!start || Math.hypot(e.clientX-start[0],e.clientY-start[1])>(e.pointerType==="touch"?10:5)) return
  const ray = new T.Raycaster()
  ray.setFromCamera(new T.Vector2(2*e.clientX/innerWidth-1,1-2*e.clientY/innerHeight),camera)
  const hit = ray.intersectObjects(scene.children,true).find(h=>h.object.visible)
  const item = hit?.object.userData
  const m = item?.landmark
  if(m) {
    if(m.id==='clubdeyates'||m.id==='puertofiscal')return details(m.name,[
      'Blender waterfront · '+m.featureRef,
      m.modelNote,
      'Static water at −1.4 m · illustrative positions'
    ],m.sources,'scene/'+m.id)
    if(m.terrainFollowing && (m.id.startsWith('cinta')||m.id==='acera'||m.id==='ecuador'||m.id==='ecuadoroeste'||m.id==='balboasur'||m.id==='balboaoeste'||m.id==='paseotreinta'||m.id==='paseo32'||m.id==='parqueobalboa'||m.id==='crucebalboa'||m.id==='porras')) return details(m.name,[
      'Selected surface · '+hit.point.y.toFixed(1)+' m ASL',
      'Estimated grades and details · '+m.modelNote,
      'Blender landscape · '+m.featureRef
    ],m.sources,'scene/'+m.id)
    if(m.id==='urraca') return details(m.name,[
      'Selected surface · '+hit.point.y.toFixed(1)+' m ASL',
      'Estimated terrain and canopy · footbridge deck at 13.05 m ASL (estimate)',
      'Blender landscape · '+m.featureRef
    ],m.sources,'scene/'+m.id)
    const height=m.heightBasis==='Model estimate'?Math.round(m.heightM):m.heightM
    const dimension=m.roofM!=null ? m.roofM+' m roof · OSM height tag' : height+' m · '+m.heightBasis
    return details(m.name,[dimension,'Blender landmark · '+(m.modelNote??'Estimated details'),
      m.replaces[0] || m.featureRef || m.name],m.sources,'scene/'+m.id,m.replaces)
  }
  const deck=item?.decks?.find(r=>r.first<=hit.faceIndex && r.end>hit.faceIndex)
  if(deck)return details(deck.name || 'Mapped footway',[
    'Estimated '+(deck.footway?'footway':'road')+' surface · '+hit.point.y.toFixed(1)+' m ASL',
    'OSM alignment · w'+deck.id+' · estimated width and grade',
    'Deck only. Piers, towers and cables are omitted.'
  ],['https://www.openstreetmap.org/way/'+deck.id+'/history/'+deck.version])
  const owner = item?.records?.find(r=>r.end>hit.faceIndex)
  const b = owner?.children?.find(r=>r.end>hit.faceIndex) ?? owner
  if(!b) { $('article').hidden = true; return }
  const basis = {canopy:'Estimated open roof above local grade',station:'Estimated station roof above local grade',height:'OSM height tag',levels:'Estimated from OSM levels × 3.2 m',type:'Estimated from building type','visual estimate':'Visual estimate from open photos · floor count unknown'}
  const refs=[...new Set([b.ref,b.parent].filter(Boolean))]
  const lines=['Mapped outline',basis[b.source],refs.join(' · ')]
  if(b.hotelPoint) lines.splice(1,1,'Hilton Panama · n8243944690 · estimated frontage and height',
    'Partial model · entrance and podium only · floor count unknown')
  if(b.levels) lines.push(b.levels+' OSM levels · illustrative spacing')
  if(b.centro){
    lines.push('Generated Blender mesh · estimated finishes')
    if(b.parent==='w1340639853')lines.push('Outline reports 18 levels. Highest mapped section reports 15.')
    if(b.parent==='r18586318')lines.push('Outline reports 11 levels. Highest mapped section reports 9.')
    if(b.ref==='w1317288342')lines.push('Tower count inferred from the ten-level parent.')
    if(b.parent==='w1307997344')lines.push('Marked as construction in OpenStreetMap.')
    if(['w1431075076','w1353225819'].includes(b.ref))lines.push('Partial overlap · parent assignment estimated')
  }
  if(b.minimum) lines.push('Starts '+b.minimum+' m above model grade')
  const name=b.name||tour.find(([id])=>refs.includes(id))?.[1]
  const height=b.hotelPoint?'≈'+Math.round(b.h):b.h
  details((name?name+' · ':'')+height+' m',lines,refs.map(ref=>'https://www.openstreetmap.org/'+(ref[0]==='w'?'way/':'relation/')+ref.slice(1)),
    b.centro||b.hotelPoint?'district/'+(b.parent||b.ref):item.surveyTile,refs)
})
