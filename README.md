# Stickshape

Shape your PlayStation controller's sticks on Linux: outer shapes, deadzones, response curves and drift
correction, with a profile for each game. Made on SteamOS, for a PS4 controller and Rocket League.

![The Stickshape window: profiles on the left, a live picture of the stick in the middle, settings on the right](docs/app.png)

- **Outer shapes:** circle, square, and a hybrid of the two.
- **Deadzones:** circle or square in the center, a cross or an X, and separate widths for left/right, up
  and down near full tilt.
- **Timed edges:** other widths for a moment after you press a button, such as jump.
- **Diagonal stability:** choose the angle your diagonals come out at.
- **Response curve:** draw it with the mouse.
- **Clean up:** measures where your stick rests and how far it reaches, and corrects both.
- **Profiles:** switch by themselves when a game starts and closes, or by hand.
- **Live view:** your thumb next to what the game gets.

It adds about 15 µs to each move. A PS4 controller on USB only reports every 4 to 5 ms.

## What you need

- **SteamOS on an x86-64 machine.** Other distributions aren't tested. They need systemd, glibc 2.34 or
  newer, SDL 3 with SDL3_ttf, and a user that may open `/dev/uinput`, which the udev rules that come with
  Steam usually take care of.
- **A DualShock 4, DualSense or DualSense Edge.** Only a DualShock 4 on USB has been tried. Bluetooth and
  the DualSense should work, but nobody has checked.

> [!WARNING]
> Games see a virtual controller, and some anti-cheat systems and competitions object to that. Check the
> rules of a game before you play it online with Stickshape.

## Install

1. In desktop mode, download `stickshape-…-linux-x86_64.tar.gz` from the
   [latest release](https://github.com/lextatic/stickshape/releases/latest) and unpack it.
2. In a terminal, in the unpacked folder:

   ```sh
   ./hide/on.sh
   ```

   It asks for your password. If you never set one on SteamOS, run `passwd` first.
3. Unplug the controller and plug it back in.
4. Open **Stickshape** from the application menu.

`hide/on.sh` does three things: it installs a background service that starts with the computer, it closes
the real controller to Steam and games so that they don't see two, and it puts the app in your menu.

> [!IMPORTANT]
> While it's installed, games only see your PlayStation controller through Stickshape. They see an Xbox
> 360 controller, so button pictures are Xbox ones, and Steam can't use the gyro, touchpad or lightbar.

**To update,** close your game and the app, then run `./hide/on.sh` from the new version.

**To remove it,** run `./hide/off.sh` and plug the controller in again. Your settings stay in
`~/.config/stickshape`. A SteamOS update may remove the service too; if it does, run `./hide/on.sh` again.

## First steps

1. In **Clean up**, press **Start measuring**, flick the stick five times, then roll it around the rim for
   three slow turns. Do the same for the right stick.
2. Set the game's own controller deadzone to 0, so that only Stickshape's counts.
3. Change one thing at a time in a practice mode, and watch the live view. **Undo** takes back a whole drag.

For Rocket League, these are starting points for the left stick, not magic numbers:

| For | Try |
|---|---|
| Straight backflips and musty flicks | **Edges → Lower Y width** 30, **Upper Y width** 0 to 5 |
| Stalls | **Use timed edges** with your jump button, 150 ms, **X width** 50 |
| Speedflips | **Diagonal stability → Reach** 100 and **Angle** 40, then a degree or two at a time |

[Every setting explained](docs/settings.md)

## More

- [Settings](docs/settings.md): what each one does, and how profiles are picked
- [Troubleshooting](docs/troubleshooting.md): double input, no controller, drift
- [How it works](docs/how-it-works.md): the parts, what it is allowed to do, and where the maths comes from
- [Building and testing](docs/building.md)
- [Changes](CHANGELOG.md)

Stickshape is written in [Blood](https://github.com/anomalyco/blood).

## License

[MIT](LICENSE). The built programs contain parts of Blood's standard library; see [licenses](licenses).

Stickshape isn't connected to Sony, Microsoft, Valve, Psyonix or HybriDynamiX.
