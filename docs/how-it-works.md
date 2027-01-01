# How it works

```
real controller → stickshape (service) → virtual Xbox 360 controller → Steam and games
                          ↑
                  control.sock ← stickshape-app
```

- **The service** (`stickshape`) reads the controller through evdev, holds it exclusively, shapes the sticks
  and sends the result to a virtual controller made with uinput. Buttons, triggers and the d-pad pass
  through, and rumble goes back to the real controller.
- **The app** (`stickshape-app`) is only a window. The service doesn't need it to be open, and a problem with
  graphics can't stop your controller. It uses the same stick maths as the service, so the picture shows
  what really happens.

## Hiding the real controller

Holding the controller exclusively isn't enough, because Steam also reads PlayStation controllers through
hidraw. `hide/on.sh` therefore installs a udev rule that closes both ways to your user, and runs the service
in the `input` group so that it can still read the controller. Other controllers aren't affected.

## What it is allowed to do

- **The service runs as your user**, with the `input` group and real-time priority for its controller loop, so
  a game that uses the whole processor can't hold it up. It runs a copy owned by root, so other programs
  of yours can't swap it.
- **The `input` group can read every input device,** keyboards included. To find controllers, the service
  opens each device for a moment, asks for its name and ID, and closes it again. It only reads input from
  the controller it uses. The code is `find_pads` in `device.blood`.
- **Nothing uses the network.** The app talks to the service through `~/.config/stickshape/control.sock`,
  which only your user can open.
- **It looks at the names of running programs** to notice games. It doesn't read or change the games.

What gets installed:

| Where | What |
|---|---|
| `/var/lib/stickshape/stickshape` | The service |
| `/etc/systemd/system/stickshape.service` | Starts it with the computer |
| `/etc/udev/rules.d/72-stickshape-hide.rules` | Hides the controller |
| `~/.local/share/stickshape/stickshape-app` | The app, with a menu entry and icon under `~/.local/share` |
| `~/.config/stickshape/settings.json` | Your settings, which `hide/off.sh` leaves alone |

## The socket

One line each way:

| Send | Get |
|---|---|
| `live` | A JSON list: left x, y in and x, y out, the same for the right stick, connected, frames, nanoseconds of work for the last frame, timed edges on (1 left, 2 right), buttons held, profile in use counted from 1, and a number that changes with the settings |
| `get` | The settings as JSON |
| `set {…}` | `ok` or `no`. Takes all the settings at once |

## Delay

Measured with a simulated controller on a 16-thread desktop: the middle of 5,000 moves took about 14 µs from
one controller to the other, and 99% took about 30 µs or less. With every core busy, the longest of 5,000 took 24 µs
with real-time priority. `tests/end_to_end.py` measures the first two on your machine.

A DualShock 4 on USB asks to be read every 5 ms, so nearly all of the delay you could notice is there.

## Where the maths comes from

The idea of shaping sticks this way, and names such as Hybrid, outer edges and diagonal stability, come from
[HybriDynamiX](https://hybridynamix.com), a Windows program. Stickshape shares no code with it.

- **Square, hybrid, edge widths and smoothing** were checked against numbers shown on screen in their video
  "The Truth about Deadzone Shapes". The readings are in `engine_tests.blood`.
- **The center smoothing curve** is a fit to four slider positions.
- **The diagonal turn** was measured off the picture in one of their Shorts, to about a degree. How it fades
  toward the straight directions is a choice made here.
- **The X deadzone, square center, max output, response curve and clean-up** are Stickshape's own.

So settings from one won't feel exactly the same in the other.
