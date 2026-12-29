// The processing station as plain numbers, like cycle.js: seconds, mm, degrees.
// Clock 0 is the moment a workpiece comes to rest on the rotary table. Times read off the line video:
// a 60 degree turn takes 1.2 s (193.6 to 194.9 s, 200.1 to 201.3 s, 215.0 to 216.1 s), the drill goes down
// 1.9 s after a turn and takes .4 s each way (196.8 to 197.6 s), the ejector fires .2 s after a turn (201.5 s).
export const TABLE = { x: 708, y: 20, r: 154, floor: 119 }
export const EJECTOR = { x: 854, y: -78, rest: 131 }
export const CLAMP = [.611, .7915]        // direction the clamp points away from the workpiece
export const DRILL = 49, PROBE = 10, GRIP = 6

const TURN = 1.2, FIRST = .4, CHECK = 1.9, SECOND = 8.2
const DOWN = SECOND + TURN + 1.9, KICK = FIRST + TURN + .2 - .16
export const LENGTH = DOWN + 1.2          // everything is finished by then
const PULL = 1379, HIT = 51, FREE = Math.sqrt(2 * HIT / PULL) // the lever speeds up over 51 degrees
const FLY = 650, G = 9810, EDGE = 1118, BOTTOM = -743

const clamp = v => Math.min(1, Math.max(0, v))
const ease = v => { v = clamp(v); return v * v * (3 - 2 * v) }
const bump = (s, a, up, hold, down) => ease((s - a) / up) * (1 - ease((s - a - up - hold) / down))
const rad = Math.PI / 180

const at = deg => ({ x: TABLE.x + TABLE.r * Math.cos(deg * rad), y: TABLE.y + TABLE.r * Math.sin(deg * rad), z: TABLE.floor, pitch: 0 })

/** How far the lever has pushed the workpiece outwards when it stands at this angle. */
function pushed(angle) {
  const p = at(0), a = angle * rad, side = p.x - EJECTOR.x, ahead = p.y - EJECTOR.y
  return Math.max(0, (25 + ahead * Math.cos(a)) / Math.sin(a) - side)
}

/** s seconds after a workpiece arrived. `now` is that workpiece, `last` the one before it. */
export function tableAt(s) {
  const turn = 60 * (ease((s - FIRST) / TURN) + ease((s - SECOND) / TURN))
  const drill = DRILL * bump(s, DOWN, .4, .08, .4)
  const now = at(180 - turn), k = s - KICK
  let lever = EJECTOR.rest, last = at(60 - Math.min(60, turn))
  if (k > 0) {
    lever = EJECTOR.rest - (k < FREE ? PULL * k * k / 2 : HIT * (1 - ease((k - FREE - .1) / .35)))
    const f = Math.max(0, k - FREE), fall = Math.min(1, f / Math.sqrt(2 * (TABLE.floor - BOTTOM) / G))
    last = at(0)
    last.x = f ? Math.min(EDGE, last.x + pushed(EJECTOR.rest - HIT) + FLY * f) : last.x + pushed(lever)
    last.z += (BOTTOM - TABLE.floor) * fall * fall
    last.pitch = 360 * fall
  }
  const moving = v => s >= v && s < v + TURN
  const text = moving(FIRST) || moving(SECOND) ? 'table turns'
    : s >= KICK && s < KICK + .7 ? 'finished workpiece leaves'
    : s >= CHECK && s < CHECK + 1.6 ? 'checks the hole'
    : s >= DOWN - .5 && s < DOWN + 1.2 ? 'drills' : 'waits'
  return {
    text, turn, drill, lever, now, last,
    probe: PROBE * bump(s, CHECK + .5, .25, .5, .25),
    grip: GRIP * bump(s, DOWN - .4, .15, 1.1, .15),
    spin: s > DOWN - .3 && s < DOWN + 1 ? (s - DOWN) * 2400 : 0,
  }
}
