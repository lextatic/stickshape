# Troubleshooting

Start with these two. The second needs the folder you installed from.

```sh
systemctl status stickshape
./stickshape hidden
```

**Every press registers twice, or the game sees two controllers.** `./stickshape hidden` should end with "The
real controller is hidden." If it doesn't, plug the controller in again; if that doesn't help, run
`./hide/on.sh` again. If it is hidden, turn off Steam Input for that game.

**The game sees no controller.** The service has to be running, because the real controller is hidden. Check
`systemctl status stickshape`, and run `./hide/on.sh` again if it's gone, for example after a SteamOS update.
Some games only look for controllers when they start.

**The app says the background service isn't running.** Same as above.

**The app doesn't open.** Run `~/.local/share/stickshape/stickshape-app` in a terminal to see why. It needs
SDL 3 and SDL3_ttf, and Noto Sans, Adwaita Sans or Cantarell where Arch-based systems keep them, in
`/usr/share/fonts`.

**The service can't create the virtual controller.** Your user needs permission to open `/dev/uinput`. On
SteamOS you have it. Elsewhere, look for your distribution's `steam-devices` package.

**The profile doesn't switch on with the game.** With the game running, open **Game** in the profile and pick
it from the list again: the name has to match its process. Check that **Use it** says **With its game**, and
that no other profile is **On**.

**The stick drifts.** Measure it in **Clean up** and use the deadzone it suggests. If it only drifts in some
games, those have no profile: choose one under **When no profile's game is running**.

**Small movements do nothing.** The game probably has a deadzone of its own on top of yours. Turn that off, or
raise **Response → Start at** until the smallest push does something.

**Gyro, touchpad or lightbar don't work.** Steam can't reach the controller while it's hidden. Run
`./hide/off.sh` and plug the controller in again to get them back.

If you open an issue, include your distribution, your controller, whether it's on USB or Bluetooth, and the
output of `journalctl -u stickshape -b`.
