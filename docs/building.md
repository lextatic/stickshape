# Building and testing

You need Linux on x86-64, a C compiler, and [Blood](https://github.com/anomalyco/blood) 0.0.28. Blood changes
a lot between versions, so `workspace.blood` pins that one.

```sh
./build.sh          # runs the unit tests, then builds ./stickshape and ./stickshape-app
./build.sh test     # only the unit tests
```

SDL's development files aren't needed: `build.sh` makes empty stand-ins to link against, and the app finds
the real SDL when it starts.

To try it without installing:

```sh
./stickshape run        # stop it with Ctrl+C
./stickshape-app
./stickshape list       # the controllers it can use
./stickshape hidden     # can Steam and games still see the real one?
```

## Tests that use the real programs

```sh
python3 tests/end_to_end.py    # the service, with a simulated controller; about a minute
python3 tests/app.py [FOLDER]  # clicks through the app on an invisible screen; keeps pictures in FOLDER
```

They create controllers through `/dev/uinput`, so they don't run on GitHub. Run one at a time. They keep
their simulated controllers to themselves, use their own settings file, and don't touch an installed
Stickshape.

## Files

| File | Does |
|---|---|
| `engine.blood` | The stick maths, with no device code |
| `cleanup.blood` | Measures a stick |
| `settings.blood` | Profiles, and reading and saving the settings |
| `device.blood` | Linux input: reads the controller, creates the virtual one, passes rumble on |
| `pump.blood` | The controller loop |
| `game.blood` | Notices when games start and stop |
| `link.blood` | The socket between the service and the app |
| `hidden.blood`, `hide/` | Hiding the real controller, and installing |
| `app/app.blood` | What the window shows and does |
| `app/ui.blood`, `app/paint.blood`, `app/picture.blood` | Controls, smooth drawing, and the picture of the deadzones |
| `app/main.blood`, `app/sdl.blood` | The window itself, on SDL 3 |

## Releasing

1. Run both tests above.
2. Put the version in `package.blood`, `app/package.blood` and `app/main.blood`, and describe it in
   `CHANGELOG.md`.
3. Push a tag: `git tag v0.1.0 && git push origin v0.1.0`.

GitHub then builds, tests and packs the programs with `package.sh` and publishes them as a release, with that
part of the changelog as its text. Every push to `main` is built too, and its package is kept with the run
under **Artifacts** for a while.
