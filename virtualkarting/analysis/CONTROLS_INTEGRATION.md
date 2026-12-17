# Standard joystick input

The preserved music milestone remains unchanged. This successor adds a digital
joystick on Amiga port 2, while keeping keyboard input independent. Native
WinUAE/FS-UAE controller mappings should use standard Joystick mode; CD32 serial
button scanning and physical host-controller configuration are outside this
build's scope. Manual gears remain Z/X.

`joystick_input.s` opens gameport.device unit 1 and reserves an unowned controller
using GPD_ASKCTYPE/GPD_SETCTYPE in a Forbid/Permit transaction. It never takes a
port with a nonzero controller type. The reserved standard port is read directly:
JOY1DAT directions, CIAA bit 7 primary fire, and optional POTINP bit 14 second fire.
No port-0 directions/buttons are read and no CIA registers are written.

The optional second button allocates only POTGO bits 14/15 through potgo.resource.
A masked WritePotgo sets the pin high for button sensing, as in the native Amiga
mouse-button driver. A partial allocation is freed and the second button is
ignored. Cleanup restores the saved masked POT state, frees the allocation,
releases the controller type and closes/deletes the device request/message port.
Every partial startup failure follows the same idempotent cleanup path.

There is no asynchronous request, allocation or OS call in the polling loop.
One poll per presented frame supplies held flags to the existing fixed-50-Hz
simulation. Those four flags are ORed with the keyboard's separate four bytes;
a key release cannot clear a held joystick control. The release build's display,
C2P/upload path, physics and music routines are unchanged.

Menus use edges, not held repeat: directions select, primary fire confirms,
second fire returns to main. Fire skips the flyover but does not end a live
qualifying session. Held-at-open buttons require release before a menu action.
Queued actionable keyboard events take priority. Unrelated raw keys no longer
occupy the session's action slot. Esc and Tab remain in the existing handler.

An initial lowlevel.library approach was rejected after the bundled AROS ROM
reported both buttons held regardless of release. The final code does not open
or use that library. The standard port path also avoids that dependency on
OS 2/3 systems. Temporary lowlevel experiments are not part of the package.

## Verification scope

`verify_controls.py` executes the assembled input code with audited Exec,
gameport and potgo stubs. It checks all 64 combinations of four direction bits
and two buttons, allocation failures, an occupied port, partial pot allocations,
repeated cleanup, menu edges, raw-key filtering, Esc/Tab and held-state mixing.
A hardware access audit permits only JOY1DAT/CIAA/POTINP reads, with no direct
hardware writes. POTGO writes must go through the resource with the exact mask.

`test_native_controls.py` maps F5-F10 to FS-UAE Amiga-port actions. It enters and
skips the flyover using fire, accelerates, steers both directions, brakes with
Down and second fire, mixes keyboard and joystick controls, changes kart class
through the menus and exits. `verify_controls_native_trace.py` requires the
expected throttle/brake/steering/released flags in the game's actual frame trace,
positive and negative steering, completed music/SFX ownership transitions and
resource pointers cleared on exit. AGA also exercises Tab PAL/NTSC.

The full-frame five-lap input replays, menu/qualifying paths, all six track/class
startup/flyover paths, records and actual ptplayer execution are checked on the
new binaries. Those input replays use the keyboard flag interface and establish
render/physics regression coverage; they are distinct from native joystick tests.

Native AROS emulated-port testing does not establish physical controller support
on the user's host without correct WinUAE mapping. Real-hardware and OS-version
coverage remains open. The port-ownership failure paths are CPU stub tests, not
claims to have forced every allocation failure under AROS.

`joystick-status.bin` is eight big-endian longs: status (1 startup succeeded, -1 startup
failure, -2 unavailable controller), poll count, menu-event count, seen-control
bitmask, final backend, remaining potgo base, I/O request, message port.
The last four fields must be zero following normal exit.
