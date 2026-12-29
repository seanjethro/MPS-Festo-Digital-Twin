// The testing station's part of the cycle as plain numbers, like cycle.js: seconds, mm, degrees.
// Times are read off the line video: 25 mm workpiece at 96.6 to 99.3 s, black one at 116.7 to 118.7 s.
// It starts at the moment station 1 lets go of the workpiece.
import { TRAY, HAND_X, PICK_Y } from './cycle.js'
import { TABLE } from './processing.js'

export const LIFT = 91                    // travel of the lift
export const LIMIT = 24                   // lower than this is rejected; between 22.5 and 25 mm
const good = h => h > LIMIT
const wait = { id: 'T1', text: 'Sensors check the workpiece', s: 3.2 }
const GOOD = [wait,
  { id: 'T2', text: 'Lift goes up', s: .75 },
  { id: 'T3', text: 'Height 25 mm: good', s: .65 },
  { id: 'T4', text: 'Pushed onto the air slide', s: .4 },
  { id: 'T5', text: 'Slides to the processing station', s: 1.1 },
]
const BAD = [wait,
  { id: 'T2', text: 'Lift goes up', s: .75 },
  { id: 'T3', text: 'Height 22.5 mm: too low', s: .4 },
  { id: 'B4', text: 'Lift goes down', s: .45 },
  { id: 'B5', text: 'Pushed onto the reject slide', s: .4 },
  { id: 'B6', text: 'Ejector returns', s: .7 },
]
export const stepsFor = h => good(h) ? GOOD : BAD
export const lengthFor = h => stepsFor(h).reduce((t, s) => t + s.s, 0)
export const isGood = good
export const CHUTE = 5                    // the reject slide holds this many

const PUSH = 82, SPEED = 1.5 * PUSH / .4  // the workpiece keeps the speed it is pushed with
const GAUGE = 162.5, EDGE = 312           // measuring plate at rest; where both slides start
const UP = { z: TRAY + LIFT, tilt: 5.5, end: TABLE.x - TABLE.r }
const LOW = { z: 46, tilt: 4.5, end: 506 }

const clamp = v => Math.min(1, Math.max(0, v))
const ease = v => { v = clamp(v); return v * v * (3 - 2 * v) }

/** Rests on a level tray at `tray` until it has crossed onto the sloping slide. */
function onSlide(x, tray, s) {
  const f = clamp((x - EDGE + 20) / 40), k = Math.tan(s.tilt * Math.PI / 180)
  const below = tray + (s.z - tray) * f - k * Math.max(0, x - EDGE)
  return { x, z: below, pitch: s.tilt * f }
}
export const rejectAt = n => ({ y: PICK_Y, opacity: 1, ...onSlide(LOW.end - 40.5 * n, TRAY, LOW) })

/** t seconds after the hand-over, for a workpiece of height h; n are already on the reject slide. */
export function testAt(t, h, n = 0) {
  const list = stepsFor(h)
  let i = 0, u = t
  while (i < list.length - 1 && u >= list[i].s) u -= list[i++].s
  const { id, text, s } = list[i], after = k => i > list.findIndex(v => v.id === k)
  const f = clamp(u / s)
  let lift = 0, eject = 0
  if (id === 'T2') lift = LIFT * ease(f)
  if (id === 'T3' || id === 'T4') lift = LIFT
  if (id === 'T5') lift = LIFT * (1 - ease((u - .45) / .6))
  if (id === 'B4') lift = LIFT * (1 - ease(f))
  if (id === 'T4' || id === 'B5') eject = PUSH * f ** 1.5
  if (id === 'T5' || id === 'B6') eject = PUSH * (1 - ease(u / .4))

  const piece = { x: HAND_X, y: PICK_Y, z: TRAY + lift, pitch: 0, opacity: 1 }
  if (id === 'T4' || id === 'B5') Object.assign(piece, onSlide(HAND_X + eject, TRAY + lift, good(h) ? UP : LOW))
  if (id === 'T5') {
    Object.assign(piece, onSlide(Math.min(UP.end, HAND_X + PUSH + SPEED * u), TRAY + LIFT, UP))
    const f = ease((piece.x - UP.end + 30) / 30) // settles flat in the pocket of the rotary table
    piece.z += (TABLE.floor - piece.z) * f; piece.pitch *= 1 - f; piece.y += (TABLE.y - piece.y) * f
  }
  if (id === 'B6') Object.assign(piece, onSlide(Math.min(rejectAt(n).x, HAND_X + PUSH + SPEED * u), TRAY, LOW))
  const under = after('T3') && good(h) ? clamp((328 - piece.x) / 10) : 1 // the plate sinks as the workpiece leaves
  const gauge = Math.max(0, TRAY + lift + h - GAUGE) * under
  return { id, text, lift, eject, gauge, piece }
}

// Cable chain: a fixed number of rigid links from a foot on the table, over a bend, down to the lift.
export const LINKS = 15
const PITCH = 35, R = 31, FRONT = -106, FOOT = 48, HOLD = 120
/** Joint positions [y, z] of the chain at this lift height. */
export function chainAt(lift) {
  const top = (LINKS * PITCH - Math.PI * R + FOOT + HOLD + lift) / 2, up = top - FOOT, arc = Math.PI * R
  return Array.from({ length: LINKS + 1 }, (_, i) => {
    const s = i * PITCH
    if (s < up) return [FRONT, FOOT + s]
    if (s > up + arc) return [FRONT + 2 * R, top - (s - up - arc)]
    const a = (s - up) / R
    return [FRONT + R - R * Math.cos(a), top + R * Math.sin(a)]
  })
}
