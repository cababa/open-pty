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
const plan=read('models/casco/plazafrancia.plan.json')
const {levels,floor,busts}=plan
// The arcade owns the south edge of this floor and its two end arches. Its plan
// also says where the whole group stands. This plan is drawn before the turn.
const {arcade,monument}=read('models/casco/bovedas.plan.json')
const placed=([e,n])=>[e-monument.at[0],n-monument.at[1]]
const spin=([e,n],a=monument.turn*Math.PI/180)=>[e*Math.cos(a)-n*Math.sin(a),e*Math.sin(a)+n*Math.cos(a)]
const site=nativeSites().find(s=>s.id==='plazafrancia')
const near=await loadSite(site,bytes(site.export))
const mid=silhouette(read('public/plazafrancia-mid.json'))
const far=silhouette(read('models/far.json').plazafrancia)
for(const object of [near,mid,far]) {
  object.traverse(o=>{if(o.isMesh)o.material.side=T.DoubleSide})
  object.updateMatrixWorld(true)
}
const cast=(object,from,to)=>new T.Raycaster(new T.Vector3(...from),new T.Vector3(...to).normalize()).intersectObject(object)[0]
// Plan pairs are east, north. The viewer uses X east and Z south.
const top=(object,[e,n])=>cast(object,[e,30,-n],[0,-1,0])?.point.y
const close=(a,b,gap,label)=>assert.ok(Math.abs(a-b)<=gap,`${label}: ${a} is not within ${gap} of ${b}`)
const upright=(bearing,r)=>[r*Math.sin(bearing*Math.PI/180),r*Math.cos(bearing*Math.PI/180)]
// The same point as built.
const turn=(bearing,r)=>spin(upright(bearing,r))

test('the obelisk stands at the documented offset from its node and the pedestals on an even ring',()=>{
  close(site.x,plan.origin.x+monument.at[0],.001,'x')
  close(site.z,plan.origin.z-monument.at[1],.001,'z')
  // The offset stays small, and it brings the court to the mapped wall round it.
  assert.ok(Math.hypot(...monument.at)<4.5,'offset')
  const ring=read('models/casco/bovedas.plan.json').map.court.en
  for(const p of ring)close(Math.hypot(p[0]-arcade.centre[0],p[1]-arcade.centre[1]),arcade.radius,1.1,'mapped court edge '+p)
  assert.equal(site.featureRef,plan.origin.node)
  assert.deepEqual([site.replaces,site.suppressedRoads],[[],[]])
  // The shaft itself stands on the origin, not only its registry entry.
  for(const object of [near,mid,far])for(const p of [[.45,0],[-.45,0],[0,.45],[0,-.45]])
    assert.ok(top(object,p)>12,'shaft at '+p)
  const bearings=Object.values(busts).map(b=>b.bearing)
  for(let i=1;i<bearings.length;i++)close(bearings[i-1]-bearings[i],22.5,.01,'step between pedestals')
  for(const [name,b] of Object.entries(busts)) {
    const node=read('models/casco/plazafrancia.sources.json').find(r=>r.url.includes('/node/'+b.node.slice(1)+'/'))
    assert.ok(node?.url.endsWith('/history/'+b.version),name)
    const spot=upright(b.bearing,9.35)
    b.at.forEach((v,i)=>close(v,spot[i],.002,name+' on the ring'))
    // Before the turn each pedestal lies close to its node.
    assert.ok(Math.hypot(b.at[0]-b.en[0],b.at[1]-b.en[1])<1.75,name+' near its node')
    const height=(b.tall?plan.tallPedestal:plan.pedestal).height+b.marker[1]
    for(const object of [near,mid,far]) {
      const y=top(object,spin(b.at))
      assert.ok(y>levels.band+height-.2&&y<levels.band+height+.15,name+' '+y)
      // Nothing else rises beside the pedestal.
      const [e,n]=turn(b.bearing+90,.75)
      const [x,y0]=spin(b.at)
      assert.ok(top(object,[x+e,y0+n])<levels.band+.05,name+' clear side')
    }
  }
})

test('every detail level keeps the full height and grows in detail',()=>{
  let count=0
  near.traverse(o=>{if(o.isMesh)count+=o.geometry.index.count/3})
  const totals=[far,mid].map(m=>m.geometry.attributes.position.count/3)
  assert.ok(totals[0]<totals[1]&&totals[1]<count,[...totals,count].join(' < '))
  for(const object of [near,mid,far]) {
    const box=new T.Box3().setFromObject(object)
    close(box.min.y,0,.006,'foot')
    close(box.max.y,levels.top,.006,'top')
  }
  close(site.heightM,levels.top,.001,'registered height')
})

test('the raised floor covers the mapped footway where it crosses',()=>{
  const road=read('public/city/-1_1.json').roads.find(([id])=>id===696174774)
  const [,width,,points]=road
  // Same lift the viewer applies to an ordinary mapped way.
  const lift=.32+width*.015
  const hub=spin(floor.inner.centre)
  const inside=(e,n)=>Math.hypot(e-hub[0],n-hub[1])<floor.inner.radius
  let samples=0
  for(let i=1;i<points.length;i++) {
    const [x,z]=points[i-1],[u,v]=points[i],length=Math.hypot(u-x,v-z)
    for(let d=0;d<length;d+=.25) for(const side of [-1,-.5,0,.5,1]) {
      const s=side*width/2
      const e=x+(u-x)*d/length-s*(v-z)/length-site.x
      const n=site.z-(z+(v-z)*d/length+s*(u-x)/length)
      if(!inside(e,n))continue
      samples++
      for(const object of [near,mid,far])assert.ok(top(object,[e,n])>lift+.02,`path shows at ${e.toFixed(2)}, ${n.toFixed(2)}`)
    }
  }
  assert.ok(samples>200,'path samples '+samples)
})

test('the pedestal strip is a disc that ends at the brick plaza',()=>{
  const {radius,kerb}=floor.outer
  for(const object of [near,mid,far])for(const bearing of [-50,-30,-10,0,10,30,50]) {
    close(top(object,turn(bearing,radius-.4)),levels.band,.02,'strip '+bearing)
    assert.equal(top(object,turn(bearing,radius+.02)),undefined,'beyond the strip '+bearing)
  }
  for(const bearing of [-50,-10,30])close(top(near,turn(bearing,radius-kerb/2)),levels.band+.01,.01,'kerb '+bearing)
  assert.ok(levels.band-levels.sunken>.15,'the court lies below the strip')
})

test('the strip stops at the end arches and the court at the gallery floor',()=>{
  for(const name of ['east','west']) {
    const [[a,b],[c,d]]=arcade.ends[name].map(placed),length=Math.hypot(c-a,d-b),out=[(b-d)/length,(c-a)/length]
    // Points along the arch, from its outer to its inner pier.
    for(const t of [.35,.5,.65]) {
      const p=[a+(c-a)*t,b+(d-b)*t],step=v=>[p[0]+v*out[0],p[1]+v*out[1]]
      const heights=[-.12,.12].map(v=>top(near,step(v)))
      assert.equal(heights.filter(v=>v===undefined).length,1,name+' arch, floor on one side only')
      close(heights.find(v=>v!==undefined),levels.band,.03,name+' arch')
    }
  }
  const [x,y]=placed(arcade.centre),from=(angle,r)=>[x+r*Math.cos(angle*Math.PI/180),y+r*Math.sin(angle*Math.PI/180)]
  for(const angle of [-150,-120,-90,-60,-30])for(const object of [near,mid,far]) {
    close(top(object,from(angle,arcade.radius-.15)),levels.sunken,.03,'court at the gallery '+angle)
    assert.equal(top(object,from(angle,arcade.radius+.15)),undefined,'gallery floor belongs to the arcade '+angle)
  }
  for(const bearing of [-120,-60,0,60,120])close(top(near,turn(bearing,4.6)),levels.sunken,.03,'court '+bearing)
  const {platform,platformTop}=levels
  close(top(near,turn(45,2.75)),(platform+platformTop)/2,.03,'platform')
})

test('the project ground stays level under the whole scene',()=>{
  const ground=makeTerrain(read('public/relief/grid.json'),bytes('public/relief/heights.bin'))
  const box=new T.Box3().setFromObject(near)
  for(let x=box.min.x;x<=box.max.x;x+=.5)for(let z=box.min.z;z<=box.max.z;z+=.5)
    close(ground(site.x+x,site.z+z),site.groundM,.001,'ground')
})

test('the three cameras point at the monument',()=>{
  const main=file('src/main.js').toString()
  for(const id of ['H3-plazafrancia','street-plazafrancia','street-plazafrancia-detail']) {
    const row=main.match(new RegExp(`\\['${id}','[^']+',(-?[\\d.]+),(-?[\\d.]+),`))
    assert.ok(row&&Math.hypot(row[1]-site.x,row[2]-site.z)<12,id)
  }
  // Street views open at eye level only when both lists know them.
  assert.match(main,/const balboaStreet=[^\n]*\|plazafrancia\|/)
  assert.match(main,/const pavementViews=new Set\(fieldViews\./)
})
