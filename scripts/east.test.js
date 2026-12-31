import {test} from 'node:test'
import {roofMask} from './roof_mask.mjs'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import * as T from 'three'
import {nativeSites,loadSite} from '../src/native.js'
import {landmarks} from '../src/models.js'
import {makeTerrain} from '../src/relief.js'
import {nativePads,prepareMetro,stationPads} from '../src/metro.js'
import {cutTerrain} from '../src/centenario.js'
import {buildRoad} from '../src/roadway.js'

const read=f=>JSON.parse(readFileSync(f))
const grid=read('public/relief/grid.json'),buffer=readFileSync('public/relief/heights.bin').buffer
const raw=makeTerrain(grid,buffer)
const meta=read('public/city/manifest.json')
const data=read('public/east.json'),{ways,curbs}=data
const ground=cutTerrain(makeTerrain(grid,buffer,[...nativePads(),...stationPads(raw)]),ways)
const layers=read('public/corridors.json')
prepareMetro(layers,ground)
const tracks=Object.values(layers).flat().filter(([kind])=>kind==='metro2'||kind==='metro1')
const sites=nativeSites()
const park=read('models/skyline/cinta.plan.json')
const strip=new Set(park.areas.map(m=>m.id))
// Check every new park vertex against the parcel and local DEM.
// Only shoreline stonework and supports for the three waterfront paths
// may extend to the bottom of the tide skirt.
const eastPlan=read('models/skyline/cinta_east.plan.json')
const parkLimits={
  cintacanchas:[-929.5,-608,-559.5,-254,17.3],
  cintamiramar:[-655,-282,-635,-272,17.1],
  cintamarbella:[-317,146,-628,-477,15.7],
  cintaplaza:[79.8,300.2,-572,-335.8,17.1]
}
function eastParkVertex(id,{x,y,z}){
  const [lo,hi,n,s,max]=parkLimits[id]
  const offset=y-ground(x,z)
  if(x<lo||x>hi||z<n||z>s||y< -1.581||y>max||offset>13.55)return false
  if(offset>=-.65)return true
  if(id==='cintacanchas' && x>=-760.4 && x<=-707.5 && z>=-533.2 && z<=-501 &&
    offset>=-1.45)return true // recessed tennis and pool rims
  if(id==='cintaplaza' && x>=218 && x<=280 && z>=-485 && z<=-393 &&
    offset>=-1.56)return true // stepped water basins
  const closeTo=(k,r)=>{
    const pts=eastPlan.features['w'+k].points
    for(let i=1;i<pts.length;i++){
      const [u,v]=pts[i-1],a=pts[i][0]-u,b=pts[i][1]-v
      if(Math.abs(x-u)>Math.abs(a)+r || Math.abs(z-v)>Math.abs(b)+r)continue
      const d=Math.min(1,Math.max(0,((x-u)*a+(z-v)*b)/(a*a+b*b)))
      if(Math.hypot(x-u-a*d,z-v-b*d)<r)return true
    }
    return false
  }
  return eastPlan.regions[id].shores.some(([k])=>closeTo(k,3.22))||
    (id==='cintaplaza'&&[300885914,697805210,1377884486].some(k=>closeTo(k,.47)))
}
// The two harbors have their own static water datum. Keep their depth
// exceptions local to the dock, the stone arms and the working quay.
function harborVertex(id,{x,y,z}) {
  if(id==='clubdeyates')
    return x>=-929.56 && x<=-508.84 && z>=-309.16 && z<=4.56 &&
      y>=-1.891 && y<=6.82 && y>=ground(x,z)-2.46
  if(id!=='puertofiscal') return false
  if(x<-1850) {
    const h=y-ground(x,z)
    return x>=-1964.76 && x<=-1906.59 && z>=1160.48 && z<=1244.52 &&
      h>=-.60 && h<=14.13
  }
  return x>=-1817.12 && x<=-1407.77 && z>=1164.43 && z<=1402.10 &&
    y>=-1.936 && y<=9.63 && y>=ground(x,z)-2.72
}
// Outside the clipped land mesh the raw DEM still returns a land height.
// Allow only the protective apron on w834011716 to run down to the sea.
// Its lower edge must stop within 18 cm below the water plane at -1.4 m.
function coastalApron(m,{x,y,z}) {
  if(y< -1.581 || !park.areas.find(a=>a.id===m.id)?.shore) return false
  const p=park.features.w834011716.p
  for(let i=1;i<p.length;i++) {
    const [u,v]=p[i-1],dx=p[i][0]-u,dz=p[i][1]-v
    if(Math.abs(x-u)>Math.abs(dx)+3.2 || Math.abs(z-v)>Math.abs(dz)+3.2) continue
    const t=Math.min(1,Math.max(0,((x-u)*dx+(z-v)*dz)/(dx*dx+dz*dz)))
    if(Math.hypot(x-u-t*dx,z-v-t*dz)<=3.2) return true
  }
  return false
}
for(const m of sites) {
  const bytes=readFileSync(m.url)
  m.object=await loadSite(m,bytes.buffer.slice(bytes.byteOffset,bytes.byteOffset+bytes.byteLength))
  m.object.position.set(m.x,m.groundM,m.z)
  m.object.updateMatrixWorld(true)
}
const roads=new Set(),buildings=new Set()
for(const tile of meta.tiles) {
  const d=read('public/city/'+tile.file)
  for(const [id] of d.roads) roads.add(id)
  for(const [id] of d.buildings) buildings.add(id)
}
const ray=(x,y,z,dy=1)=>new T.Raycaster(new T.Vector3(x,y,z),new T.Vector3(0,dy,0))
const all=[...ways,...curbs]
for(const w of all) {
  w.elevation=ground
  w.groundY=w.points.map(([x,,z])=>ground(x,z))
}

test('six directed traces stop at public junctions, terminal decks stay separate',()=>{
  const {routes,source}=read('east.json')
  assert.deepEqual(source,data.source)
  assert.equal(source.sha256,meta.sha256)
  assert.deepEqual(Object.values(routes).map(r=>r.lengthM),[4977.75,5022,4698.27,5280.5,10359.39,9893.51])
  const ids=new Set(ways.map(w=>w.id))
  assert.equal(ids.size,131)
  for(const r of Object.values(routes)) {
    assert.ok(r.ways.every(i=>ids.has(i)))
    assert.ok(!r.underground.length)
  }
  assert.ok(routes.donToDiciembre.ways.includes(557065761))
  assert.ok(routes.diciembreToDon.ways.includes(387252345))
  assert.ok(curbs.every(w=>!ids.has(w.id)))
  assert.ok(all.every(w=>roads.has(w.id)))
  const unique=new Set([...all,...read('public/crossings.json').ways,...read('public/centenario.json').ways].map(w=>w.id))
  assert.equal(unique.size,all.length+34+read('public/centenario.json').ways.length)
})

test('Three.js loads actual GLBs at metre pads with unique replacements',()=>{
  const suppressed=new Set(landmarks(T).flatMap(m=>m.replaces))
  for(const m of sites) {
    let draws=0
    assert.equal(m.url.pathname.endsWith('/'+m.export),true)
    assert.ok(Math.abs((m.lon+79.52)*109967-m.x)<.01)
    assert.ok(Math.abs((8.97-m.lat)*110601-m.z)<.01)
    for(const id of m.replaces) {
      assert.ok(buildings.has(id)&&!suppressed.has(id),id)
      suppressed.add(id)
    }
    const bounds=new T.Box3().setFromObject(m.object)
    assert.ok(Math.abs(bounds.min.y-m.groundM)<.002)
    assert.ok(Math.abs(bounds.max.y-m.groundM-m.heightM)<.015)
    m.object.traverse(obj=>{
      if(!obj.isMesh) return
      draws++
      const p=obj.geometry.attributes.position
      assert.ok(obj.geometry.index && obj.geometry.attributes.color)
      for(let j=0;j<p.count;j++) {
        const v=new T.Vector3().fromBufferAttribute(p,j).applyMatrix4(obj.matrixWorld)
        if(Object.hasOwn(parkLimits,m.id)) {
          assert.ok(m.terrainFollowing && eastParkVertex(m.id,v),m.id+' '+v.toArray())
          continue
        }
        if(m.id==='clubdeyates'||m.id==='puertofiscal') {
          assert.ok(m.terrainFollowing && harborVertex(m.id,v),m.id+' '+v.toArray())
          continue
        }
        if(m.terrainFollowing) {
          // This asset has a local origin below a sloped park. Footings may
          // enter soil. Individual contact and headroom checks use the GLB.
          if(m.id==='acera') {
            // The new sidewalk has two edge returns on the inland side and
            // a single footway to the park. It gets no coastal exception.
            assert.ok(v.x>=-1162 && v.x<=-1058 && v.z>=-260 && v.z<=-61)
            assert.ok(v.y>=ground(v.x,v.z)-.63 && v.y<=ground(v.x,v.z)+6.85)
          } else if(m.id==='paseotreinta') {
            assert.ok(v.x>=-1615 && v.x<=-1549 && v.z>=389.3 && v.z<=480.9)
            assert.ok(v.y>=ground(v.x,v.z)-.16 && v.y<=ground(v.x,v.z)+3.63)
          } else if(m.id==='paseo32') {
            assert.ok(v.x>=-1577.92 && v.x<=-1541.81 && v.z>=323.84 && v.z<=346.35)
            assert.ok(v.y>=ground(v.x,v.z)-.16 && v.y<=ground(v.x,v.z)+3.49)
          } else if(m.id==='porras') {
            assert.ok(v.x>=-1864.61 && v.x<=-1739.20 && v.z>=-41.08 && v.z<=65.40)
            assert.ok(v.y>=ground(v.x,v.z)-.55 && v.y<=ground(v.x,v.z)+16.8)
          } else if(m.id==='parqueobalboa') {
            assert.ok(v.x>=-1667.87 && v.x<=-1603.99 && v.z>=627.53 && v.z<=722.29)
            assert.ok(v.y>=ground(v.x,v.z)-.14 && v.y<=ground(v.x,v.z)+3.82)
          } else if(m.id==='crucebalboa') {
            assert.ok(v.x>=-1772.77 && v.x<=-1736.38 && v.z>=824.09 && v.z<=870.12)
            assert.ok(v.y>=ground(v.x,v.z)-.05 && v.y<=ground(v.x,v.z)+3.41)
          } else if(m.id==='zonapaga') {
            assert.ok(v.x>=-2162.13 && v.x<=-2131.41 && v.z>=944.26 && v.z<=981.49)
            assert.ok(v.y>=ground(v.x,v.z)-.16 && v.y<=ground(v.x,v.z)+3.08)
          } else if(m.id==='balboaoeste') {
            assert.ok(v.x>=-1865 && v.x<=-1693 && v.z>=684 && v.z<=985)
            assert.ok(v.y>=ground(v.x,v.z)-.6 && v.y<=ground(v.x,v.z)+6.15)
          } else if(m.id==='balboasur') {
            assert.ok(v.x>=-1546 && v.x<=-1398 && v.z>=248 && v.z<=433)
            assert.ok(v.y>=ground(v.x,v.z)-.48 && v.y<=ground(v.x,v.z)+9.0)
          } else if(m.id==='ecuadoroeste') {
            assert.ok(v.x>=-1579.3 && v.x<=-1541.5 && v.z>=139.1 && v.z<=162.6)
            assert.ok(v.y>=ground(v.x,v.z)-.55 && v.y<=ground(v.x,v.z)+17)
          } else if(m.id==='ecuador') {
            assert.ok(v.x>=-1528 && v.x<=-1390 && v.z>=166 && v.z<=254)
            assert.ok(v.y>=ground(v.x,v.z)-.42 && v.y<=ground(v.x,v.z)+14.7)
          } else assert.ok(m.id==='urraca'||strip.has(m.id))
          assert.ok(v.y>=ground(v.x,v.z)-.65 || coastalApron(m,v),m.name+' buried '+v.toArray())
        } else if(m.foundationDepthM!=null) {
          // Bound the soil contact at every vertex. The area tests
          // check extrema along the perimeter and across terrain facets.
          assert.equal(m.foundationDepthM,({officecenter:.78,sands:.38,bayview:1.35,plazapacifico:.60,h2o:1.30,daniela:.88,balboa32:.02,casas32:.08,espana:1.57,gobernacion:.83,artes:.64,glorieta:.24,marina:.05,nuovo:1.70,aquazul:.96,vista:.55,southbeach:.45,balboabay:.19,alexa:.14,bonanza:2.38,habana:2.54,tarraco:2.32,americana:1.43,hatillo:3.81,gorgas:1.52,latino:1.27,cristorey:1.28,escuela:.72,referencia:.75,esquina:.81,mundial:.57,supreme:.49,anayansi:.40,bellavista:1.51,carmana:2.81,connie:1.50,clinicabv:2.37,integral:1.23,nacional:3.26,maternidad:.75,nino:.53,escuelapanama:.09,innfiniti:1.38,dunas:.78,cancun:.36,mexico:.53,basilica:3.66,central34:.34,granja:3.79,saloon:.61,bac:1.79,rocamar:0.86,colores:2.04,green43:1.68,belle43:2.52,vista42:0.25,meridien:0.59,vistamarina:0.72,bicsa68:3.68,princesa:0.4,villamar:1.03,contraloria:0.72,davivienda:0.57,delfinesmar:1.83,gusromares:0.77,waters:0.24,delfinesnorte:2.41,parqueurraca:1.59,infante:2.81,outlets:11.42,bayfront:2.55,grandbay:3.6,bahiabalboa:2.63,decapolis:0.64,goldentower:0.32,plazapaitilla:2.62,paitillanorte:1.18,ffbella:1.96,murallafrancia:.68,paseohuertas:.44,embajadafrancia:.12,casasfrancia:.04})[m.id])
          const depth=ground(v.x,v.z)-m.groundM
          assert.ok(depth>=-.001 && depth<=m.foundationDepthM,m.name+' foundation '+v.toArray())
        } else if(!m.bridge) assert.ok(Math.abs(ground(v.x,v.z)-m.groundM)<.01,m.name+' pad '+v.toArray())
      }
    })
    assert.ok(draws>0 && draws<=4)
  }
})

test('station train envelopes and level platforms fit both mapped tracks',()=>{
  for(const m of sites.filter(s=>s.station)) {
    const seen=new Set()
    m.object.traverse(obj=>{if(obj.isMesh)obj.material.side=T.DoubleSide})
    for(const [line,id,,,samples] of tracks) {
      if(line!==(m.line??'metro2')) continue
      for(let i=1;i<samples.length;i++) {
        const a=samples[i-1],b=samples[i],dx=b.x-a.x,dz=b.z-a.z,len=Math.hypot(dx,dz)
        if(Math.hypot(a.x-m.x,a.z-m.z)>72) continue
        for(let j=0;j<8;j++) for(const offset of [-1.65,0,1.65]) {
          const x=a.x+dx*j/8-offset*dz/len,z=a.z+dz*j/8+offset*dx/len,y=a.y+(b.y-a.y)*j/8
          if(Math.hypot(x-m.x,z-m.z)>59) continue
          seen.add(id)
          assert.ok(Math.abs(y-m.groundM-12)<.015,m.name+' level '+y)
          const hit=ray(x,y,z).intersectObject(m.object)[0]
          assert.ok(!hit||hit.distance>=5.3,m.name+' '+id+' '+[x,z,offset,hit?.distance])
        }
      }
    }
    // The two Los Andes platform ways terminate within the probe
    // window. Include the adjoining approach and switch in the rays.
    if(m.id==='andes') {
      assert.ok(seen.has('w1434636880')&&seen.has('w1434636883'))
    } else if(m.id==='azucar') {
      assert.ok(seen.has('w1434636876')&&seen.has('w1434636878'))
    } else assert.equal(seen.size,2)
  }
})

test('eastern road grades and adaptive terrain clear all detailed lanes',()=>{
  const ends=new Map()
  for(const w of all) {
    const {id,nodes,points,width}=w
    for(const k of [0,-1]) {
      if(ends.has(nodes.at(k))) assert.deepEqual(points.at(k),ends.get(nodes.at(k)))
      ends.set(nodes.at(k),points.at(k))
    }
    for(let i=1;i<points.length;i++) {
      const [x,y,z]=points[i-1],[a,h,b]=points[i],dx=a-x,dz=b-z,len=Math.hypot(dx,dz)
      assert.ok(Math.abs(h-y)<.065*len+.002,'grade '+id)
      for(let j=0;j<=6;j++) for(const lateral of [-.5,0,.5]) {
        const t=j/6,side=width*lateral/len
        assert.ok(ground(x+dx*t-dz*side,z+dz*t+dx*side)<y+(h-y)*t,'terrain '+id+' '+i)
      }
    }
  }
})

test('all six upper decks clear their lower crossings and T1 curb meets both ramps',()=>{
  const spanIds=[387201931,387201932,29408991,29408994,485792834,493362384]
  const decks=buildRoad(T,ways.filter(w=>spanIds.includes(w.id)))
  for(const id of [387201934,29408929,560058458,1257967807,1257967809]) {
    const p=ways.find(w=>w.id===id).points
    let hits=0
    for(let i=1;i<p.length;i++) {
      const [x,y,z]=p[i-1],[u,h,v]=p[i]
      for(let j=0;j<12;j++) {
        const f=j/12
        const hit=ray(x+f*(u-x),y+f*(h-y)+.05,z+f*(v-z)).intersectObject(decks)[0]
        if(hit) {
          hits++
          assert.ok(hit.distance>4.5,id+' '+hit.distance)
        }
      }
    }
    assert.ok(hits>14,id)
  }
  const t1=sites.find(m=>m.id==='t1')
  for(const [id,k] of [[391300887,-1],[885494030,0]]) {
    const [x,y,z]=curbs.find(w=>w.id===id).points.at(k)
    // Probe 2 cm into the terminal surface to avoid a Float32 border miss.
    const step=k===0 ? -.02:.02
    const p=ray(x+step*.484,y+.2,z-step*.875,-1).intersectObject(t1.object)[0]
    assert.ok(p && Math.abs(p.point.y-y)<.02,'T1 curb '+id+' '+p?.point.y)
  }
})

import {controller,silhouette,levelFor} from '../src/native.js'
import {tour} from '../src/tour.js'

test('one owner per site, obsolete requests cannot replace a new view and failures degrade in order',async()=>{
  const at=x=>new T.Vector3(x,0,0)
  for(const phone of [true,false]) for(const m of sites) {
    assert.deepEqual([100,phone?1400:1900,4500].map(d=>levelFor(m,m.id!=='t1'?d:d===100?d:d===4500?d:2500,phone)),['near','mid','far'])
  }
  const waiting=[],shown=[]
  const rows=sites.map(s=>({...s,object:{position:at(0)}}))
  const tick=controller(rows,(m,obj)=>shown.push([m.id,obj.name]),()=>{},
    (m,level)=>new Promise((resolve,reject)=>waiting.push({level,resolve,reject})))
  tick(at(50),false)
  tick(at(50),false)
  assert.equal(waiting.length,1)
  waiting.shift().resolve({name:'near'})
  await new Promise(resolve=>setImmediate(resolve))
  tick(at(9000),false)
  assert.equal(shown.length,0)
  tick(at(40),false)
  assert.deepEqual(shown,[['diciembre','near']])
  for(const level of ['near','mid']) {
    assert.equal(waiting[0].level,level)
    waiting.shift().reject()
    await new Promise(resolve=>setImmediate(resolve))
    assert.equal(tick(at(40),false).degraded,true)
  }
  assert.ok(shown.every(([id])=>id!=='donbosco'))
  tick(at(9000),false)
  assert.equal(shown.length,2)
})

test('each lighter Blender bake preserves the roof silhouette and stays inside native bounds',()=>{
  const far=read('models/far.json')
  for(const m of sites) {
    const full=new T.Box3().setFromObject(m.object)
    const height=m.groundM+m.heightM
    const sample=mesh=>roofMask(mesh,full,height+2)
    const roof=sample(m.object)
    let previous=0
    for(const data of [far[m.id],read('public/'+m.id+'-mid.json')]) {
      const model=silhouette(data)
      model.position.copy(m.object.position)
      model.updateMatrixWorld()
      const box=new T.Box3().setFromObject(model)
      assert.ok(full.clone().expandByScalar(.02).containsBox(box))
      assert.ok(Math.abs(box.max.y-height)<1.1)
      const footprint=sample(model)
      const coverage=[...roof].filter(k=>footprint.has(k)).length/roof.size
      assert.ok(coverage>.65,m.id+' '+coverage)
      const triangles=model.geometry.attributes.position.count/3
      assert.ok(triangles>previous)
      previous=triangles
    }
    let fullCount=0
    m.object.traverse(o=>{if(o.isMesh) fullCount+=o.geometry.index.count/3})
    assert.ok(previous<fullCount)
  }
})

test('tour selects five unique OSM sites and hits road decks below both crowns',()=>{
  const legacy=landmarks(T)
  assert.equal(new Set(tour.map(r=>r[0])).size,5)
  for(const [ref,name,x,z,,,,target] of tour) {
    const owners=[...legacy,...sites].filter(m=>m.replaces.includes(ref)||m.replacesRoads?.includes(Number(ref.slice(1))))
    assert.equal(owners.length,1,ref)
    const m=owners[0]
    assert.ok(m.name.startsWith(name))
    if(!m.deckEnds) continue
    m.object.position.set((m.lon+79.52)*109967,0,(8.97-m.lat)*110601)
    m.object.updateMatrixWorld(true)
    const y=ray(x,target+2,z,-1).intersectObject(m.object)[0]?.point.y
    assert.ok(Math.abs(target-y)<1.5 && m.heightM-y>45,ref+' deck '+y)
  }
})

test('both departure decks match the approach edges and ground transitions',()=>{
  const t1=sites.find(m=>m.id==='t1')
  const t2=landmarks(T).find(m=>m.replaces.includes('w553554329'))
  t2.object.position.set((t2.lon+79.52)*109967,t1.groundM,(8.97-t2.lat)*110601)
  t2.object.updateMatrixWorld(true)
  const ramps=buildRoad(T,curbs)
  for(const {id,points} of curbs) {
    const arrival=points[0][1]<points.at(-1)[1]
    const first=id===391300887 || id===885494030
    const deck=first?t1:t2
    const [x,y,z]=points.at(arrival?-1:0)
    const [u,h,v]=points.at(arrival?0:-1)
    assert.ok(Math.abs(h-ground(u,v)-.38)<.01,id+' ground end')
    const angle=(first?61.08:60.4)*Math.PI/180
    for(const side of [-3.8,-1.75,1.75,3.8]) {
      const a=x+side*Math.sin(angle),b=z+side*Math.cos(angle)
      for(const t of [-.12,0,.12]) {
        const r=ray(a+t*Math.cos(angle),y+.35,b-t*Math.sin(angle),-1)
        const top=r.intersectObjects([ramps,deck.object])[0]?.point.y
        assert.ok(Math.abs(top-y)<.07,id+' lane '+side+' step '+(top-y))
      }
    }
  }
})

test('24 de Diciembre stair feet reach grade and the crossing clears both through roads',()=>{
  const site=sites.find(s=>s.id==='diciembre')
  for(const [x,z] of [[16476.8,-14725.3],[16414.1,-14775.4]]) {
    const h=ground(x,z)
    const hit=ray(x,h+1,z,-1).intersectObject(site.object)[0]
    assert.ok(hit && Math.abs(hit.point.y-h)<.5,'stair toe '+x+' '+hit?.point.y)
  }
  for(const id of [387252345,557065761]) {
    let hitCount=0
    const pts=ways.find(w=>w.id===id).points
    for(let i=1;i<pts.length;i++) {
      const [x,y,z]=pts[i-1],[u,h,v]=pts[i],len=Math.hypot(u-x,v-z)
      if(Math.hypot(x-site.x,z-site.z)>105) continue
      for(let d=0;d<len;d+=2) for(const lateral of [-3.6,0,3.6]) {
        const r=ray(x+(u-x)*d/len-(v-z)*lateral/len,y+(h-y)*d/len,z+(v-z)*d/len+(u-x)*lateral/len)
        const hit=r.intersectObject(site.object)[0]
        if(!hit) continue
        hitCount++
        assert.ok(hit.distance>=4.5,id+' '+hit.distance)
      }
    }
    assert.ok(hitCount>45)
  }
})

import {carriagewayWidth} from '../src/west.js'
import {tileMeshes} from '../src/geometry.js'

test('Los Andes, Pan de Azúcar and Villa Lucre station structures clear through lanes and bus roads',()=>{
  const step=process.env.PTY_DENSE_CHECK? .6:3
  const selected=new Map()
  for(const {file} of meta.tiles) for(const road of read('public/city/'+file).roads) {
    if(road[1]>=4 && road[3].some(([x,z])=>sites.filter(s=>s.station && s.line).some(m=>Math.hypot(m.x-x,m.z-z)<380)))
      selected.set(road[0],road)
  }
  for(const m of sites.filter(s=>s.station && s.line)) {
    const covered=new Set()
    let checks=0,minimum=Infinity
    m.object.traverse(o=>{if(o.isMesh)o.material.side=T.DoubleSide})
    for(const [id,raw,,points] of selected.values()) {
      const width=carriagewayWidth(id,raw)
      for(let i=1;i<points.length;i++){
        const [x,z]=points[i-1],[u,v]=points[i]
        const length=Math.hypot(u-x,v-z)
        for(let d=0;d<length;d+=step) {
          const a=x+(u-x)*d/length,b=z+(v-z)*d/length
          if(Math.hypot(a-m.x,b-m.z)>150)continue
          for(const offset of [0,2,-2,3.5,-3.5,width/2-.05,-width/2+.05]) {
            if(Math.abs(offset)>=width/2)continue
            const px=a-(v-z)*offset/length,pz=b+(u-x)*offset/length
            const hit=ray(px,ground(px,pz)+.32+raw*.015,pz).intersectObject(m.object)[0]
            if(!hit)continue
            covered.add(id)
            minimum=Math.min(minimum,hit.distance)
            checks++
            assert.ok(hit.distance>=4.5,[id,px,pz,offset,hit.distance].join(' '))
          }
        }
      }
    }
    if(process.env.PTY_DENSE_CHECK) console.log(m.name,checks,'overhead samples, minimum',minimum)
    for(const id of m.id==='azucar'?[1327078385,1327078386]:m.id==='andes'?[1317721362,1317721365,1317721360,1427235710]:[1242057342,81947016])
      assert.ok(covered.has(id),id)
  }
})

test('Villa Lucre ground paths meet their stair thresholds and elevated ways have one owner',()=>{
  const m=sites.find(s=>s.id==='lucre')
  const d=read('public/city/2_-4.json')
  const paths=d.roads.filter(([id])=>[1324872926,1324872929].includes(id))
  assert.equal(paths.length,2)
  assert.deepEqual(m.suppressedRoads.filter(id=>d.roads.some(r=>r[0]===id)),[1324872927])
  const [mesh]=tileMeshes({roads:paths,buildings:[]},new Set(),ground)
  for(const [id,,,[a,b]] of paths) {
    const dx=a[0]-b[0],dz=a[1]-b[1],length=Math.hypot(dx,dz)
    const nw=id===1324872926
    const sample=t=>{
      const side=nw ? .55:0 // clear the split rail at the mapped centre
      return ray(b[0]+(t*dx+side*dz)/length,m.groundM+1,b[1]+(t*dz-side*dx)/length,-1)
    }
    const path=sample(nw ? .85:.06).intersectObject(mesh)[0]
    const landing=sample(nw ? .7:-.06).intersectObject(m.object)[0]
    assert.ok(path&&landing&&Math.abs(path.distance-landing.distance)<.025,id+' '+path?.distance+' '+landing?.distance)
  }
})

test('Villa Lucre has no columns inside the two Domingo Díaz carriageways',()=>{
  const m=sites.find(s=>s.id==='lucre')
  m.object.traverse(o=>{if(o.isMesh)o.material.side=T.DoubleSide})
  // The longer eastbound road belongs to the next tile to the north.
  for(const [tile,id] of [['2_-5',81947016],['2_-4',1242057342]]) {
    const [,,,points]=read('public/city/'+tile+'.json').roads.find(([n])=>n===id)
    let tested=0
    for(let i=1;i<points.length;i++) {
      const [x,z]=points[i-1],[a,b]=points[i],length=Math.hypot(a-x,b-z)
      const dx=(a-x)/length,dz=(b-z)/length
      const center=dx*(m.x-x)+dz*(m.z-z)
      const start=Math.max(0,center-100),end=Math.min(length,center+100)
      if(start>=end) continue
      tested+=end-start
      for(let j=-21;j<=21;j++) for(const height of [.3,2.3,4.5]) {
        const origin=new T.Vector3(x+start*dx-j*.25*dz,m.groundM+.485+height,z+start*dz+j*.25*dx)
        const r=new T.Raycaster(origin,new T.Vector3(dx,0,dz),0,end-start)
        assert.ok(!r.intersectObject(m.object).length,[id,j,height].join(' '))
      }
    }
    assert.ok(tested>180)
  }
})
