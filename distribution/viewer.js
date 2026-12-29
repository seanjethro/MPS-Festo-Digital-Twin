import * as T from 'three'
import { OrbitControls } from 'three/addons/controls/OrbitControls.js'
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js'
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js'
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js'
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js'
import { GTAOPass } from 'three/addons/postprocessing/GTAOPass.js'
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js'
import { CYCLE, HEIGHT, RELEASE, poseAt, stepAt } from './cycle.js'
import { CHUTE, LINKS, chainAt, isGood, lengthFor, rejectAt, testAt } from './testing.js'

const $ = id => document.getElementById(id)
const VIEWS = { // camera position, target, in metres
  Line: [[1.00, .56, .93], [.20, .12, .01]],
  Overview: [[1.25, .85, 1.95], [.17, -.20, .02]],
  'Swivel arm': [[.17, .40, .70], [.065, .075, -.05]],
  Lift: [[.62, .36, .50], [.27, .14, .01]],
  Slides: [[.70, .42, .56], [.40, .09, .01]],
  Magazine: [[.21, .235, .33], [-.055, .075, -.05]],
  Wiring: [[.24, .36, .60], [.20, .0, .235]],
  Panel: [[.02, .03, .86], [0, -.12, .36]],
}
const BG = 0xd5dadd

function studio(renderer) { // softboxes, so metal has something to reflect
  const s = new T.Scene()
  s.background = new T.Color(0x8e9294)
  const panel = (w, h, power, p) => {
    const m = new T.Mesh(new T.PlaneGeometry(w, h), new T.MeshBasicMaterial({ color: new T.Color().setScalar(power), side: T.DoubleSide }))
    m.position.set(...p); m.lookAt(0, 0, 0); s.add(m)
  }
  panel(5, 3, 5.5, [0, 5, .5])
  panel(1.6, 4, 5, [-5, 1.6, 1.5])
  panel(1.2, 4, 3, [5, 1.4, -1])
  panel(3, 1, 2.2, [1, 1.5, 6])
  const floor = new T.Mesh(new T.PlaneGeometry(20, 20), new T.MeshBasicMaterial({ color: 0x85888a }))
  floor.rotation.x = -Math.PI / 2; floor.position.y = -2.5; s.add(floor)
  return new T.PMREMGenerator(renderer).fromScene(s, .035).texture
}

async function start() {
  const renderer = new T.WebGLRenderer({ antialias: false, powerPreference: 'high-performance' })
  const phone = matchMedia('(max-width: 700px)').matches
  renderer.setPixelRatio(Math.min(devicePixelRatio, phone ? 1.5 : 2))
  renderer.toneMapping = T.NeutralToneMapping
  renderer.toneMappingExposure = 1.08
  renderer.shadowMap.enabled = true
  renderer.shadowMap.type = T.PCFSoftShadowMap
  document.body.prepend(renderer.domElement)

  const scene = new T.Scene()
  scene.background = new T.Color(BG)
  scene.environment = studio(renderer)
  scene.environmentIntensity = .95
  const key = new T.DirectionalLight(0xfff6ea, 2.1)
  key.position.set(-.75, 1.5, .95); key.castShadow = true
  key.shadow.mapSize.setScalar(phone ? 2048 : 4096)
  Object.assign(key.shadow.camera, { left: -1.3, right: 1.5, top: 1, bottom: -1.8, near: .1, far: 5 })
  key.shadow.bias = -.0002; key.shadow.normalBias = .0012; key.shadow.radius = 5
  scene.add(key)
  const ground = new T.Mesh(new T.CircleGeometry(4, 48), new T.ShadowMaterial({ opacity: .28 }))
  ground.rotation.x = -Math.PI / 2; ground.position.y = -.75; ground.receiveShadow = true
  scene.add(ground)

  const loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder), files = window.STATION_FILES || {}
  const load = async n => (await loader.loadAsync(files[n] || `./${n}.glb`)).scene
  const [model, second] = await Promise.all([load('station1'), load('testing')])
  scene.add(model)
  const node = n => model.getObjectByName(n)
  const station = node('station')

  // Station 2: its own parts, in station 1's surfaces, plus copies of what both stations have.
  const surfaces = {}
  model.traverse(o => { if (o.isMesh) surfaces[o.material.name] = o.material })
  second.traverse(o => { if (o.isMesh) o.material = surfaces[o.material.name] || o.material })
  station.add(...second.getObjectByName('station').children)
  for (const [name, x, y = 0, z = 0] of [['frame', 350], ['console', 350], ['plc', 350], ['regulator', 362, -12, -17], ['xma2', 311], ['valves', 417]]) {
    const copy = node(name).clone()
    copy.position.x += x; copy.position.y += y; copy.position.z += z
    copy.traverse(o => { if (o.name.includes('photo_logo')) { o.position.x += 42; o.position.y += 51 } }) // the label sits further right here
    station.add(copy)
  }
  const link = node('chain_link'), chain = [link]
  for (let i = 1; i < LINKS; i++) { chain.push(link.clone()); station.add(chain[i]) }
  const setLift = v => {
    node('lift').position.z = v
    const p = chainAt(v)
    chain.forEach((o, i) => {
      const [y, z] = p[i], [y2, z2] = p[i + 1]
      o.position.set(252, y, z); o.rotation.x = Math.atan2(y - y2, z2 - z)
    })
  }
  const aniso = renderer.capabilities.getMaxAnisotropy()
  model.traverse(o => {
    if (!o.isMesh) return
    const m = o.material
    for (const k of ['map', 'roughnessMap', 'metalnessMap']) if (m[k]) m[k].anisotropy = Math.min(8, aniso)
    o.castShadow = !m.transparent; o.receiveShadow = !m.transparent
    if (m.name === 'glass') { m.depthWrite = false; m.side = T.DoubleSide; m.envMapIntensity = 1.6; o.renderOrder = 2 }
  })
  // a stack of workpieces in the tube
  const FILL = ['red', 'silver', 'black', 'red', 'silver', 'red', 'black']
  for (const c of ['red', 'silver', 'black']) node('piece_' + c).visible = false
  let stack = [], rejects = []
  const fill = () => {
    let z = 36
    stack = FILL.map(c => {
      const o = node('piece_' + c).clone()
      o.visible = true; o.position.z = z; z += HEIGHT[c]; station.add(o)
      return { o, h: HEIGHT[c] }
    })
  }
  fill()

  const camera = new T.PerspectiveCamera(32, 1, .02, 12)
  const controls = new OrbitControls(camera, renderer.domElement)
  Object.assign(controls, { enableDamping: true, dampingFactor: .09, minDistance: .12, maxDistance: 3.4, maxPolarAngle: 1.75 })
  const composer = new EffectComposer(renderer, new T.WebGLRenderTarget(1, 1, { type: T.HalfFloatType, samples: 4 }))
  composer.addPass(new RenderPass(scene, camera))
  const ao = new GTAOPass(scene, camera, 1, 1)
  ao.updateGtaoMaterial({ radius: .028, distanceExponent: 1.4, thickness: .02, scale: 1.15, samples: 16 })
  ao.blendIntensity = .8
  // the tube is clear: it must not darken what is behind it
  const hide = ao._overrideVisibility.bind(ao)
  ao._overrideVisibility = () => {
    hide()
    scene.traverse(o => { if (o.isMesh && o.visible && o.material.transparent) { o.visible = false; ao._visibilityCache.push(o) } })
  }
  ao.enabled = !phone
  composer.addPass(ao); composer.addPass(new OutputPass())

  let dirty = 3
  const wake = () => { dirty = 3 }
  controls.addEventListener('change', wake)
  const size = () => {
    const w = innerWidth, h = innerHeight
    renderer.setSize(w, h); composer.setPixelRatio(renderer.getPixelRatio()); composer.setSize(w, h)
    camera.aspect = w / h; camera.updateProjectionMatrix(); wake()
  }
  addEventListener('resize', size)
  const pusherRest = node('pusher').position.y
  const pose = () => {
    const a = T.MathUtils.degToRad(+$('arm').value)
    node('arm').rotation.set(0, a, 0); node('cup').rotation.set(0, -a, 0)
    node('pusher').position.y = pusherRest - +$('push').value; setLift(+$('lift').value); wake()
  }

  // the working cycle: stack[0] is the workpiece being handled
  let running = false, t = 0
  const fade = (o, v) => o.traverse(m => {
    if (!m.isMesh || (v === 1 && !m.userData.own)) return
    if (!m.userData.own) { m.material = m.material.clone(); m.userData.own = true }
    m.material.transparent = v < 1; m.material.opacity = v; m.castShadow = v > .5
  })
  const show = () => {
    const now = stack[0], p = poseAt(Math.min(t, CYCLE), now.h), u = t - RELEASE
    const q = testAt(Math.max(0, u), now.h, rejects.length % CHUTE), at = u > 0 ? q.piece : p.piece
    $('arm').value = p.arm; $('push').value = p.push; $('lift').value = q.lift; pose()
    node('ejector').position.x = q.eject; node('gauge').position.z = q.gauge
    now.o.position.set(at.x, at.y, at.z); now.o.rotation.y = T.MathUtils.degToRad(at.pitch || 0); fade(now.o, at.opacity ?? 1)
    let z = 36 + now.h - p.drop
    for (const s of stack.slice(1)) { s.o.position.z = z; z += s.h }
    if (rejects.length >= CHUTE) { // someone empties the full reject slide
      for (const o of rejects) fade(o, Math.max(0, 1 - t))
      if (t >= 1) rejects.splice(0).forEach(drop)
    }
    $('step').textContent = t < CYCLE ? stepAt(t).text : q.text
  }
  const drop = o => { station.remove(o); o.traverse(m => m.userData.own && m.material.dispose()) }
  const next = () => {
    const [{ o, h }] = stack.splice(0, 1)
    if (isGood(h)) drop(o)
    else {
      const p = rejectAt(rejects.length); rejects.push(o)
      o.position.set(p.x, p.y, p.z)
    }
    if (!stack.length) fill() // someone refills the empty magazine
  }
  const run = on => { running = on; $('run').textContent = on ? 'Pause' : 'Run'; wake() }
  const advance = s => { t += s; for (let l; t >= (l = RELEASE + lengthFor(stack[0].h)); next()) t -= l; show() }
  $('run').onclick = () => run(!running)
  // a slider takes over by hand; Run carries on from where the cycle was
  $('arm').oninput = $('push').oninput = $('lift').oninput = () => { run(false); $('step').textContent = 'Moved by hand'; pose() }
  const go = name => {
    const [p, t] = VIEWS[name], narrow = innerWidth < innerHeight ? 1.55 : 1
    controls.target.set(...t)
    camera.position.set(...p).sub(controls.target).multiplyScalar(narrow).add(controls.target)
    controls.update()
    for (const b of document.querySelectorAll('.views button')) b.setAttribute('aria-pressed', b.textContent === name)
    wake()
  }
  for (const n of Object.keys(VIEWS)) {
    const b = document.createElement('button')
    b.type = 'button'; b.textContent = n; b.onclick = () => go(n)
    document.querySelector('.views').append(b)
  }
  size(); show(); go('Line')
  run(!matchMedia('(prefers-reduced-motion: reduce)').matches)
  $('msg').hidden = true
  const clock = new T.Clock()
  renderer.setAnimationLoop(() => {
    const dt = Math.min(.1, clock.getDelta()) // no jump after the tab was in the background
    if (running) advance(dt)
    controls.update()
    if (dirty > 0) { dirty--; composer.render() } // draws only when something moved
  })
  window.station = { camera, controls, go, wake, run, advance, seek: v => { t = v; show() }, stack: () => stack.length, rejects: () => rejects.length, now: () => t, length: () => RELEASE + lengthFor(stack[0].h), info: renderer.info, ready: true }
}

start().catch(e => { console.error(e); $('msg').hidden = false; $('msg').textContent = 'The 3D view could not start in this browser.' })
