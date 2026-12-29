import * as T from 'three'
import { OrbitControls } from 'three/addons/controls/OrbitControls.js'
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js'
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js'
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js'
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js'
import { GTAOPass } from 'three/addons/postprocessing/GTAOPass.js'
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js'

const $ = id => document.getElementById(id)
const VIEWS = { // camera position, target, in metres
  Station: [[.80, .78, 1.52], [.02, -.13, .02]],
  Magazine: [[.21, .235, .33], [-.055, .075, -.05]],
  'Swivel arm': [[.3, .27, .2], [.055, .085, -.09]],
  Wiring: [[.06, .32, .52], [.0, .0, .235]],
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
  Object.assign(key.shadow.camera, { left: -1, right: 1, top: .8, bottom: -1.3, near: .2, far: 4 })
  key.shadow.bias = -.0002; key.shadow.normalBias = .0012; key.shadow.radius = 5
  scene.add(key)
  const ground = new T.Mesh(new T.CircleGeometry(4, 48), new T.ShadowMaterial({ opacity: .28 }))
  ground.rotation.x = -Math.PI / 2; ground.position.y = -.75; ground.receiveShadow = true
  scene.add(ground)

  const url = window.STATION_GLB || './station1.glb'
  const model = (await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).loadAsync(url)).scene
  scene.add(model)
  const node = n => model.getObjectByName(n)
  const aniso = renderer.capabilities.getMaxAnisotropy()
  model.traverse(o => {
    if (!o.isMesh) return
    const m = o.material
    for (const k of ['map', 'roughnessMap', 'metalnessMap']) if (m[k]) m[k].anisotropy = Math.min(8, aniso)
    o.castShadow = !m.transparent; o.receiveShadow = !m.transparent
    if (m.name === 'glass') { m.depthWrite = false; m.side = T.DoubleSide; m.envMapIntensity = 1.6; o.renderOrder = 2 }
  })
  // one piece at the pick-up point, a stack in the tube
  const station = node('station'), H = { red: 25, silver: 25, black: 22.5 }
  let z = 36
  for (const c of ['silver', 'red', 'silver', 'black', 'silver', 'red', 'black']) {
    const p = node('piece_' + c).clone(); p.position.z = z; z += H[c]; station.add(p)
  }
  node('piece_red').position.y = 19
  node('piece_black').visible = node('piece_silver').visible = false

  const camera = new T.PerspectiveCamera(32, 1, .02, 12)
  const controls = new OrbitControls(camera, renderer.domElement)
  Object.assign(controls, { enableDamping: true, dampingFactor: .09, minDistance: .12, maxDistance: 2.6, maxPolarAngle: 1.75 })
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
    node('pusher').position.y = pusherRest - +$('push').value; wake()
  }
  $('arm').oninput = $('push').oninput = pose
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
  size(); pose(); go('Station')
  $('msg').hidden = true
  renderer.setAnimationLoop(() => {
    controls.update()
    if (dirty > 0) { dirty--; composer.render() } // draws only when something moved
  })
  window.station = { camera, controls, go, wake, info: renderer.info, ready: true }
}

start().catch(e => { console.error(e); $('msg').hidden = false; $('msg').textContent = 'The 3D view could not start in this browser.' })
