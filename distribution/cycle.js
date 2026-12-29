// The station's working cycle as plain numbers: no three.js in here, so it can be tested on its own.
// S1 to S7 last as long as measured in the thesis (300 cycles, dimensions.json).
// What happens inside each step, and the first swing, are timed from the line video, 24 to 35 s.
export const STEPS = [
  { id: 'clear', text: 'Arm swings clear', s: 1.25 },
  { id: 'S1', text: 'Pusher feeds a workpiece', s: 1.0162 },
  { id: 'S2', text: 'Arm comes to the workpiece', s: 1.5169 },
  { id: 'S3', text: 'Vacuum on', s: .0957 },
  { id: 'S4', text: 'Pusher returns', s: .5357 },
  { id: 'S5', text: 'Arm carries the workpiece over', s: 4.0198 },
  { id: 'S6', text: 'Vacuum off', s: .0473 },
  { id: 'S7', text: 'Arm returns', s: 1.3816 },
]
export const CYCLE = STEPS.reduce((t, s) => t + s.s, 0)
export const HEIGHT = { red: 25, silver: 25, black: 22.5 }
export const PICK_Y = 19, TRAY = 50     // TRAY: workpiece on the testing station's lowered lift
const FLOOR = 36, STACK_Y = 85, MAG_X = -93, PIVOT = [77, 78], RADIUS = 170
const CUP = 23, BOSS = 6                  // cup tip below the arm axis; workpiece centre below its rim
const TOUCH = 14, STROKE = 80, BAR = 53   // pusher travel before it touches; height of its top

// the arm stops short of level, where a 25 mm workpiece just touches the lift
const HAND = Math.acos((TRAY + 25 - BOSS + CUP - PIVOT[1]) / RADIUS) * 180 / Math.PI
export const HAND_X = PIVOT[0] + RADIUS * Math.sin(HAND * Math.PI / 180)
export const RELEASE = STEPS.slice(0, -1).reduce((t, s) => t + s.s, 0) // the lift takes over here

const clamp = v => Math.min(1, Math.max(0, v))
const ease = v => { v = clamp(v); return v * v * (3 - 2 * v) }
const mix = (a, b, v) => a + (b - a) * v

export function stepAt(t) {
  let i = 0
  while (i < STEPS.length - 1 && t >= STEPS[i].s) t -= STEPS[i++].s
  return { i, t, id: STEPS[i].id, text: STEPS[i].text }
}

/** Everything that moves, at t seconds into a cycle, for a workpiece of height h (mm, degrees). */
export function poseAt(t, h) {
  const { i, t: u, id } = stepAt(t), after = k => i > STEPS.findIndex(s => s.id === k)
  let arm = HAND, push = 0
  if (id === 'clear') arm = mix(-90, HAND, ease(u / 1.25))
  if (id === 'S2') arm = mix(HAND, -90, ease((u - 1) / .5))
  if (id === 'S3' || id === 'S4') arm = -90
  if (id === 'S5') arm = mix(-90, HAND, ease((u - 2.55) / 1.45))
  if (id === 'S7') arm = mix(HAND, -90, ease((u - .88) / .5))
  if (id === 'S1') push = STROKE * ease(u / .95)
  if (id === 'S2' || id === 'S3') push = STROKE
  if (id === 'S4') push = STROKE * (1 - ease(u / .5))

  // the workpiece: pushed, then hanging on the cup, then left behind
  const piece = { x: MAG_X, y: STACK_Y, z: FLOOR }
  if (id === 'S1') piece.y = Math.min(STACK_Y, PICK_Y + STROKE - push)
  if (after('S1')) piece.y = PICK_Y
  const hang = a => ({
    x: PIVOT[0] + RADIUS * Math.sin(a * Math.PI / 180),
    z: PIVOT[1] + RADIUS * Math.cos(a * Math.PI / 180) - CUP - (h - BOSS),
  })
  if (id === 'S3') piece.z = mix(FLOOR, hang(-90).z, clamp(u / .0957)) // a low one is sucked up to the cup
  if (id === 'S4' || id === 'S5') Object.assign(piece, hang(arm))
  if (after('S5')) Object.assign(piece, hang(HAND))
  if (id === 'S6') piece.z = mix(piece.z, TRAY, clamp(u / .0473)) // a low one drops onto the lift
  if (id === 'S7') piece.z = TRAY

  // the stack rests on the leaving piece, then on the pusher, then on the floor
  let drop = 0
  if (id === 'S1') drop = (FLOOR + h - BAR) * clamp((push - TOUCH - 40) / 6)
  if (id === 'S2' || id === 'S3') drop = FLOOR + h - BAR
  if (id === 'S4') drop = mix(h, FLOOR + h - BAR, clamp(push / TOUCH))
  if (after('S4')) drop = h
  return { arm, push, piece, drop }
}
