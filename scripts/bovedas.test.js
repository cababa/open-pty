// Original checks, CC0 1.0.
// Geographic inputs © OpenStreetMap contributors, ODbL 1.0,
// Geofabrik Panama 2026-12-26, pinned in SOURCES.md.
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {test} from 'node:test'
import * as T from 'three'
import {loadSite,nativeSites,silhouette} from '../src/native.js'
import {makeTerrain} from '../src/relief.js'

const file=name=>readFileSync(new URL('../'+name,import.meta.url))
const read=name=>JSON.parse(file(name))
const bytes=name=>new Uint8Array(file(name)).buffer
const plan=read('models/casco/bovedas.plan.json')
const {levels,arcade,vaultFront,stair,map,built,seams,seawall,pergola,brickNorth}=plan
const ids=['bovedas','murallafrancia','bovedasfrente','arbolesfrancia','paseohuertas','jardinfrancia','palaciojusticia','embajadafrancia','casasfrancia']
const sites=Object.fromEntries(nativeSites().filter(s=>ids.includes(s.id)||s.id==='plazafrancia').map(s=>[s.id,s]))
const farFile=read('models/far.json')

// Every scene, placed in plaza metres: X east, Y up, Z south of the mapped obelisk node.
const tiers={near:{},mid:{},far:{}}
for(const id of [...ids,'plazafrancia']) {
  const site=sites[id]
  const three={near:await loadSite(site,bytes(site.export)),mid:silhouette(read(`public/${id}-mid.json`)),far:silhouette(farFile[id])}
  for(const [tier,object] of Object.entries(three)) {
    object.position.set(site.x-plan.origin.x,0,site.z-plan.origin.z)
    object.traverse(o=>{if(o.isMesh)o.material.side=T.DoubleSide})
    object.updateMatrixWorld(true)
    tiers[tier][id]=object
  }
}
const all=tier=>Object.values(tiers[tier])
const cast=(objects,[e,n,h],[de,dn,dh])=>
  new T.Raycaster(new T.Vector3(e,h,-n),new T.Vector3(de,dh,-dn).normalize()).intersectObjects([objects].flat())[0]
const top=(objects,[e,n],from=40)=>cast(objects,[e,n,from],[0,0,-1])?.point.y
const close=(a,b,gap,label)=>assert.ok(Math.abs(a-b)<=gap,`${label}: ${a} is not within ${gap} of ${b}`)
const wall=(s,d)=>{
  const [a,b]=[vaultFront.south,vaultFront.north],length=Math.hypot(b[0]-a[0],b[1]-a[1])
  const u=[(b[0]-a[0])/length,(b[1]-a[1])/length]
  return {at:[a[0]+u[0]*s-u[1]*d,a[1]+u[1]*s+u[0]*d],length,inward:[u[1],-u[0]]}
}

test('nine scenes share one origin and replace the mapped blocks they cover',()=>{
  for(const id of ids)assert.ok(sites[id],id)
  const replaced=Object.values(sites).flatMap(s=>s.replaces)
  for(const f of [map.vaults,map.culture,map.embassy])assert.ok(replaced.includes(f.way??f.relation),f.way??f.relation)
  const hidden=Object.values(sites).flatMap(s=>s.suppressedRoads)
  for(const f of [map.steps,map.paseo])if(read('public/city/-1_1.json').roads.some(([id])=>'w'+id===f.way))
    assert.ok(hidden.includes(Number(f.way.slice(1))),f.way)
  const sources=['bovedas','murallafrancia','bovedasfrente'].flatMap(id=>read(`models/casco/${id}.sources.json`))
  for(const f of [map.wall,map.vaults,map.eastWall,map.rock,map.steps])
    assert.ok(sources.some(r=>r.url.endsWith(`/way/${f.way.slice(1)}/history/${f.version}`)),f.way)
})

test('detail grows at every level and no level loses the outline',()=>{
  const count=o=>{let n=0;o.traverse(m=>{if(m.isMesh)n+=(m.geometry.index?.count??m.geometry.attributes.position.count)/3});return n}
  for(const id of ids) {
    const [far,mid,near]=['far','mid','near'].map(t=>tiers[t][id])
    assert.ok(count(far)<count(mid)&&count(mid)<count(near),id)
    assert.ok(count(near)>12000,id+' is too plain: '+count(near))
    const box=o=>new T.Box3().setFromObject(o)
    const full=box(near)
    close(full.min.y,0,.006,id+' foot')
    close(full.max.y,sites[id].heightM,.015,id+' registered height')
    for(const o of [far,mid])for(const k of ['x','z']) {
      close(box(o).min[k],full.min[k],1.2,id+' '+k)
      close(box(o).max[k],full.max[k],1.2,id+' '+k)
    }
  }
})

test('nine arches open onto the gallery and hold up the paseo',()=>{
  const [cx,cy]=arcade.centre
  for(const tier of ['near','mid','far'])for(let i=0;i<arcade.bays;i++) {
    const a=(arcade.from+(arcade.to-arcade.from)*(i+.5)/arcade.bays)*Math.PI/180,d=[Math.cos(a),Math.sin(a)]
    const from=[cx+d[0]*5.6,cy+d[1]*5.6,2.6]
    const hit=cast(tiers[tier].bovedas,from,[...d,0])
    assert.ok(hit,'arch '+i)
    const depth=hit.distance+5.6-arcade.radius
    assert.ok(depth>1.8&&depth<arcade.backRadius-arcade.radius+.6,`${tier} arch ${i} is ${depth.toFixed(2)} m deep`)
    // The wall is solid between the crown and the coping.
    const lintel=cast(tiers[tier].bovedas,[...from.slice(0,2),arcade.crown+.45],[...d,0])
    close(lintel.distance+5.6,arcade.radius,.3,'wall over arch '+i)
  }
})

test('the vault front has seven recessed doors, solid wall between them and a projecting cornice',()=>{
  const {length,inward}=wall(0,0),{firstDoor,doorPitch,doors,cornice}=vaultFront
  for(const tier of ['near','mid','far']) {
    const depth=s=>cast(tiers[tier].bovedasfrente,[...wall(s,.75).at,3],[...inward,0])?.distance-.75
    for(let i=0;i<doors;i++)assert.ok(depth(firstDoor+doorPitch*i)>.12,`${tier} door ${i+1}`)
    for(let i=0;i<doors-1;i++)close(depth(firstDoor+doorPitch*(i+.5)),0,.15,`${tier} wall after door ${i+1}`)
  }
  assert.ok(firstDoor+doorPitch*(doors-1)<length-3,'the last door stands clear of the corner')
  const lip=s=>cast(tiers.near.bovedasfrente,[...wall(s,2).at,(cornice[0]+cornice[1])/2],[...inward,0]).distance
  for(const s of [8,20,32,44])assert.ok(lip(s)<2-.08,'cornice at '+s)
})

test('the stair has 37 steps in three flights and no gap from the promenade to the brick',()=>{
  assert.equal(stair.flights.reduce((n,f)=>n+f.risers,0),stair.risers)
  const [a,b]=stair.top,t=(stair.sideWall+stair.width.top/2)/Math.hypot(b[0]-a[0],b[1]-a[1])
  const m=[a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t]
  for(const tier of ['near','mid','far']) {
    let last=levels.deck,run=0,steps=0
    for(let d=.05;d<19;d+=.04) {
      const y=top(all(tier),[m[0]+stair.down[0]*d,m[1]+stair.down[1]*d],levels.deck+.6)
      assert.ok(y!==undefined,`${tier} hole at ${d.toFixed(2)}`)
      assert.ok(y<=last+.06,`${tier} rises going down at ${d.toFixed(2)}`)
      assert.ok(last-y<.75,`${tier} drop of ${(last-y).toFixed(2)} at ${d.toFixed(2)}`)
      if(last-y>.09)steps++
      last=y
      if(y<=levels.brick+.06){run=d;break}
    }
    close(run,stair.run,1.2,tier+' stair run')
    if(tier==='near')assert.equal(steps,stair.risers)
  }
})

test('a visitor can walk on the promenade and the plaza',()=>{
  const walk=(points,y,gap,label)=>points.forEach(p=>{
    for(const tier of ['near','mid','far'])close(top(all(tier),p,y+.45)??-9,y,gap,`${label} ${tier} at ${p}`)
  })
  walk([[1,-13],[9,-11.5],[-6,-11]],levels.deck,.06,'bastion deck')
  walk([[1.2,-6.5],[12,3]],levels.deck+.17,.06,'terrace')
  walk([wall(12,-7).at,wall(25,-7).at,wall(40,-7).at],levels.deck,.08,'deck over the vaults')
  walk([[2,18.5],[-14.5,25.5],[-24,40],wall(15,4.6).at,wall(40,4.6).at,[-28,86]],levels.brick,.05,'brick')
})

test('neighbouring parts meet at the shared points',()=>{
  // The low wall starts where the stair wall ends and carries on along the plaza.
  const [p,q]=seams.lowWall,length=Math.hypot(q[0]-p[0],q[1]-p[1]),u=[(q[0]-p[0])/length,(q[1]-p[1])/length]
  const crest=(from,dir,run,inside)=>{
    // Highest point across the wall, sampled from its foot inwards.
    let best=-9
    for(let k=0;k<=inside;k+=.1)best=Math.max(best,top([tiers.near.bovedas,tiers.near.murallafrancia],[from[0]+dir[0]*run+dir[1]*k,from[1]+dir[1]*run-dir[0]*k])??-9)
    return best
  }
  assert.deepEqual(p,built.wall.outer[0]);assert.deepEqual(built.rock.west.at(-1),p);assert.deepEqual(built.plaza.west[0],p)
  for(const run of [1.2,2.5])close(crest(p,u,run,1.6),seawall.lowWall.byStair,.25,'low wall by the stair at '+run)
  const far=built.rock.west.slice(0,2).map((v,i,a)=>a[0].map((x,k)=>x+(a[1][k]-x)*.5))[0]
  let north=-9
  for(let k=-1.8;k<=1.8;k+=.1)north=Math.max(north,top([tiers.near.bovedas,tiers.near.murallafrancia],[far[0]+k,far[1]])??-9)
  close(north,seawall.lowWall.north,.3,'low wall to the north')
  // The sea parapet keeps one height round the bastion.
  const outer=built.wall.outer
  for(let i=3;i<outer.length;i++) {
    const [a,b]=[outer[i-1],outer[i]],l=Math.hypot(b[0]-a[0],b[1]-a[1]),d=[(b[0]-a[0])/l,(b[1]-a[1])/l]
    let best=-9
    for(let k=.2;k<=1.6;k+=.1)best=Math.max(best,top([tiers.near.bovedas,tiers.near.murallafrancia],[(a[0]+b[0])/2-d[1]*k,(a[1]+b[1])/2+d[0]*k])??-9)
    close(best,seawall.copingSouth,.12,'sea parapet '+i)
  }
  // An open gap parts the vaults from the white wall of the theatre.
  const [x,y]=seams.vaultReturn,[c,e]=seams.theatre,run=Math.hypot(e[0]-c[0],e[1]-c[1]),n=[-(e[1]-c[1])/run,(e[0]-c[0])/run]
  assert.deepEqual(seams.vaultReturn,vaultFront.north)
  const hit=cast(all('near'),[x+n[0]*.4-.9,y+n[1]*.4,3.4],[...n,0])
  close(hit.distance+.4,3.15,.5,'gap to the theatre')
  // No hole where the promenade passes from one scene to the next, or at the pergola.
  const [w1,w2]=seams.deckNorth
  for(const tier of ['near','mid','far'])for(const t of [.35,.5,.65])for(const k of [-.6,-.1,.1,.6]) {
    const at=[w1[0]+(w2[0]-w1[0])*t+.3*k,w1[1]+(w2[1]-w1[1])*t+k]
    close(top(all(tier),at,levels.deck+.4)??-9,levels.deck,.08,`${tier} deck seam at ${at}`)
  }
  for(const tier of ['near','mid','far'])for(let t=-.12;t<=1;t+=.04) {
    const at=pergola.start.map((v,i)=>v+(pergola.end[i]-v)*t)
    const floor=top(all(tier),at,levels.deck+.3)
    assert.ok(floor>1.5&&floor<=levels.deck+.05,`${tier} walk under the pergola at ${t.toFixed(2)}: ${floor}`)
  }
  // Brick runs from the plaza to the kerb of the embassy.
  for(const tier of ['near','mid','far'])for(const at of [[-30,82],[-29,86],[-28.5,87.5]])
    close(top(all(tier),at,levels.brick+.4)??-9,levels.brick,.06,`${tier} brick apron at ${at}`)
  assert.equal(brickNorth.en.length,5)
})

test('no terrain shows through a floor',()=>{
  // The land climbs a little beyond the plaza. Streets, promenade and rock must stay above it.
  const ground=makeTerrain(read('public/relief/grid.json'),bytes('public/relief/heights.bin'))
  const land=([e,n])=>ground(plan.origin.x+e,plan.origin.z-n)
  const steps=(a,b,n)=>Array.from({length:n+1},(_,i)=>a.map((v,k)=>v+(b[k]-v)*i/n))
  const walks={
    'brick plaza':steps([-20,84],[14,60],20),'street by the embassy':steps([-20.5,98],[-26.2,128],20),
    'street by the houses':steps([-16,105.6],[13,111.7],20),'promenade':steps(pergola.start,pergola.end,30)
  }
  for(const tier of ['near','mid','far'])for(const [name,points] of Object.entries(walks))for(const at of points) {
    const floor=top(all(tier),at,2.2)??top(all(tier),at,levels.deck+.3)
    assert.ok(floor-land(at)>.02,`${tier} ${name} at ${at.map(v=>v.toFixed(1))}: floor ${floor}, land ${land(at)}`)
  }
})

test('each scene has a camera and the street list knows it',()=>{
  const main=file('src/main.js').toString()
  for(const id of ['H3-bovedas','street-bovedas','street-bovedas-detail','street-escalinata','H3-baluarte','H3-paseohuertas',
    'H3-jardinfrancia','street-jardinfrancia','street-palaciojusticia','street-embajadafrancia'])
    assert.match(main,new RegExp(`\\['${id}','[^']+',-1[23]\\d\\d`),id)
  for(const id of ['bovedas','escalinata','jardinfrancia','palaciojusticia','embajadafrancia'])
    assert.match(main,new RegExp(`const balboaStreet=[^\\n]*\\|${id}[|)]`),id)
})
