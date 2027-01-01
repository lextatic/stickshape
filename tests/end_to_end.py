#!/usr/bin/env python3
"""Runs the real program against a fake controller and checks what comes out of the virtual one.

Both ends are grabbed before anything is sent, so nothing here reaches Steam or the desktop.
"""
import fcntl, glob, json, math, os, select, socket, stat, statistics, struct, subprocess, sys, tempfile, threading, time

HERE = os.path.dirname(os.path.abspath(__file__))
EXE = os.path.join(HERE, "..", "stickshape")
GAME, OTHER = "stickshape-game", "stickshape-gam2"
KEYS = [304, 305, 307, 308, 310, 311, 312, 313, 314, 315, 316, 317, 318]
EFFECT = "<HhHHHHH2xHH28x"
EV = struct.Struct("<qqHHi")
failures = 0


def check(name, ok, detail=""):
    global failures
    failures += not ok
    print(("ok    " if ok else "FAIL  ") + name + (f"  ({detail})" if detail else ""))


def ev(kind, code, value):
    return EV.pack(0, 0, kind, code, value)


class FakePad:
    def __init__(self):
        fd = self.fd = os.open("/dev/uinput", os.O_RDWR | os.O_NONBLOCK)
        for kind in (1, 3, 0x15):
            fcntl.ioctl(fd, 0x40045564, kind)
        for k in KEYS:
            fcntl.ioctl(fd, 0x40045565, k)
        for a in (0, 1, 2, 3, 4, 5, 16, 17):
            lo, hi = (-1, 1) if a >= 16 else (0, 255)
            rest = 128 if a in (0, 1, 3, 4) else 0
            fcntl.ioctl(fd, 0x40045567, a)
            fcntl.ioctl(fd, 0x401C5504, struct.pack("<HH6i", a, 0, rest, lo, hi, 0, 0, 0))
        fcntl.ioctl(fd, 0x4004556B, 0x50)
        fcntl.ioctl(fd, 0x405C5503, struct.pack("<4H80sI", 3, 0x1209, 3, 1, b"stickshape fake pad", 16))
        fcntl.ioctl(fd, 0x5501)
        self.uploads, self.plays = [], []
        self.alive = True
        threading.Thread(target=self.serve, daemon=True).start()

    def serve(self):
        while self.alive:
            if not select.select([self.fd], [], [], 0.05)[0]:
                continue
            try:
                data = os.read(self.fd, 24 * 16)
            except OSError:
                return
            for i in range(0, len(data), 24):
                _, _, kind, code, value = EV.unpack_from(data, i)
                if kind == 0x101 and code == 1:
                    b = bytearray(struct.pack("<Ii96x", value, 0))
                    fcntl.ioctl(self.fd, 0xC06855C8, b)
                    e = struct.unpack_from(EFFECT, b, 8)
                    self.uploads.append((e[7], e[8]))
                    fcntl.ioctl(self.fd, 0x406855C9, b)
                elif kind == 0x101 and code == 2:
                    b = bytearray(struct.pack("<IiI", value, 0, 0))
                    fcntl.ioctl(self.fd, 0xC00C55CA, b)
                    fcntl.ioctl(self.fd, 0x400C55CB, b)
                elif kind == 0x15:
                    self.plays.append(value)

    def send(self, *events):
        os.write(self.fd, b"".join(ev(*e) for e in events) + ev(0, 0, 0))

    def close(self):
        self.alive = False
        time.sleep(0.1)
        os.close(self.fd)


def node(name, wait=6):
    end = time.time() + wait
    while time.time() < end:
        for p in glob.glob("/sys/class/input/event*/device/name"):
            try:
                if open(p).read().strip() == name:
                    path = "/dev/input/" + p.split("/")[4]
                    os.close(os.open(path, os.O_RDWR))
                    return path
            except OSError:
                pass
        time.sleep(0.02)
    sys.exit(f"no usable device called {name!r}")


class Reader:
    def __init__(self, path):
        self.fd = os.open(path, os.O_RDWR | os.O_NONBLOCK)
        fcntl.ioctl(self.fd, 0x40044590, 1)
        self.abs, self.keys = {}, {}

    def pump(self, seconds):
        """Reads until things go quiet, keeping the latest value of everything."""
        while select.select([self.fd], [], [], seconds)[0]:
            for i in range(0, len(d := os.read(self.fd, 24 * 64)), 24):
                _, _, kind, code, value = EV.unpack_from(d, i)
                if kind == 3: self.abs[code] = value
                if kind == 1: self.keys[code] = value


class App:
    """Talks to the service the way the app does."""

    def __init__(self, path):
        self.s = socket.socket(socket.AF_UNIX)
        self.s.settimeout(5)
        self.s.connect(path)
        self.f = self.s.makefile("r")

    def ask(self, line):
        self.s.sendall(line.encode() + b"\n")
        return self.f.readline().rstrip("\n")

    def get(self): return json.loads(self.ask("get"))
    def set(self, settings): return self.ask("set " + json.dumps(settings))
    def live(self): return json.loads(self.ask("live"))


def leftovers():
    return [n for n in glob.glob("/sys/class/input/event*/device/name") if "stickshape" in open(n).read()]


def main():
    if leftovers():
        sys.exit("another stickshape test is still running; stop it first")
    pad = FakePad()
    source = node("stickshape fake pad")
    folder = tempfile.mkdtemp()
    settings = os.path.join(folder, "s", "settings.json")
    log = open(os.path.join(folder, "log"), "w+")
    prog = subprocess.Popen([EXE, "run", "--test-pad", "--device", source, "--settings", settings], stderr=log)
    try:
        out = Reader(node("stickshape test pad"))
        time.sleep(0.5)
        out.pump(0.1)

        try:
            second = os.open(source, os.O_RDONLY)
            fcntl.ioctl(second, 0x40044590, 1)
            check("the source pad is held exclusively", False)
        except OSError as e:
            check("the source pad is held exclusively", e.errno == 16)

        sock = os.path.join(folder, "s", "control.sock")
        app = App(sock)
        base = app.get()
        check("only this user can open the socket", stat.S_IMODE(os.stat(sock).st_mode) == 0o600)
        plain = dict(base["profiles"][0]["left"], outer="Raw", center="None", axial="None")

        def use(left, right=plain, **more):
            """One profile that is always on."""
            assert app.set(dict(base, other=1, profiles=[dict(name="Test", game="", left=left, right=right)], **more)) == "ok"
        use(plain)
        time.sleep(0.15)
        worst = 0
        for x, y in [(0, 0), (255, 255), (255, 0), (0, 255), (10, 200), (128, 60)]:
            for ax, ay in ((0, 1), (3, 4)):
                pad.send((3, ax, x), (3, ay, y))
                out.pump(0.03)
                for code, v in ((ax, x), (ay, y)):
                    worst = max(worst, abs(out.abs.get(code, 0) - (v / 127.5 - 1) * 32767))
        check("raw positions come through on both sticks", worst <= 1, f"worst error {worst:.1f} of 32767")

        square = dict(plain, outer="Square")
        pad.send((3, 0, 218), (3, 1, 218))  # the 45 degree point of a round rim
        out.pump(0.05)
        use(square)
        out.pump(0.1)
        check("a settings change applies while the stick is held still", out.abs[0] > 32600 and out.abs[1] > 32600, f"{out.abs[0]}, {out.abs[1]}")
        check("settings are saved", json.load(open(settings))["profiles"][0]["left"]["outer"] == "Square")

        push = 32000
        use(dict(plain, outer="Circle", edge_down=.35)); time.sleep(0.1)
        pad.send((3, 0, 160), (3, 1, 255)); out.pump(0.05)
        check("musty: a crooked pull down comes out straight", out.abs[0] == 0 and out.abs[1] > push, f"{out.abs[0]}, {out.abs[1]}")
        pad.send((3, 0, 160), (3, 1, 0)); out.pump(0.05)
        check("musty: pushing up keeps its angle", out.abs[0] > 6000 and out.abs[1] < -31000, f"{out.abs[0]}, {out.abs[1]}")
        use(dict(plain, outer="Circle", diag=1, diag_angle=38)); time.sleep(0.1)
        pad.send((3, 0, 222), (3, 1, 33)); out.pump(0.05)
        angle = math.degrees(math.atan2(out.abs[0], -out.abs[1]))
        check("speedflip: a 45 degree push comes out at the chosen 38", abs(angle - 38) < 0.1 and math.hypot(out.abs[0], out.abs[1]) > push, f"{angle:.2f} degrees")
        timed = dict(plain, outer="Circle", timed=True, timed_button=304, timed_ms=150, timed_x=.5)
        use(timed); time.sleep(0.1)
        pad.send((3, 0, 255), (3, 1, 170)); out.pump(0.05)
        crooked = out.abs[1]
        spans = []
        for _ in range(5):
            began = time.perf_counter()
            pad.send((1, 304, 1))
            select.select([out.fd], [], [], 0.2); out.pump(0.01)
            held = (out.keys.get(304), out.abs[0], out.abs[1])
            while out.abs[1] == 0 and time.perf_counter() - began < 1:
                select.select([out.fd], [], [], 0.3)
                out.pump(0)
            spans.append((time.perf_counter() - began) * 1000)
            pad.send((1, 304, 0)); out.pump(0.03)
        check("stall: crooked until jump is pressed", crooked > 8000, f"{crooked}")
        check("stall: jump makes it exactly horizontal", held[0] == 1 and held[1] > push and held[2] == 0, f"{held}")
        check("stall: it ends on time with the stick held still", out.abs[1] == crooked and all(149 <= t < 160 for t in spans),
              " ".join(f"{t:.1f}" for t in spans) + " ms")
        pad.send((1, 305, 1), (1, 305, 0)); out.pump(0.03)
        check("other buttons don't start it", out.abs[1] == crooked)

        pad.send((1, 308, 1)); out.pump(0.03)
        check("square arrives as Xbox X", out.keys.get(307) == 1 and not out.keys.get(308))
        pad.send((1, 308, 0), (1, 307, 1)); out.pump(0.03)
        check("triangle arrives as Xbox Y", out.keys.get(308) == 1 and out.keys.get(307) == 0)
        pad.send((1, 307, 0), (3, 2, 200), (3, 5, 90), (3, 16, -1), (3, 17, 1)); out.pump(0.03)
        check("triggers and d-pad come through", [out.abs.get(c) for c in (2, 5, 16, 17)] == [200, 90, -1, 1])

        def wait_for(y):
            began = time.perf_counter()
            while out.abs[1] != y and time.perf_counter() - began < 5:
                out.pump(0.05)
            return time.perf_counter() - began
        def start(name):
            return subprocess.Popen([sys.executable, "-c", f"open('/proc/self/comm','w').write('{name}'); import time; time.sleep(30)"])
        full, half = dict(plain, outer="Circle", edge_x=.5, timed=True), dict(plain, outer="Circle", max_output=.5)
        app.set(dict(base, other=0, left_fix=dict(rest_x=.05), profiles=[
            dict(name="One", game=GAME, left=full, right=plain), dict(name="Two", game=OTHER, left=half, right=plain)]))
        pad.send((3, 0, 250), (3, 1, 170)); out.pump(0.1)
        pad.send((1, 304, 1), (1, 304, 0)); out.pump(0.03)
        untouched = out.abs[1]
        check("without a game the sticks are untouched", abs(untouched - 10922) <= 1 and app.live()[13] == 0, f"{untouched}")
        one = start(GAME)
        took = wait_for(0)
        check("starting a game turns its profile on", out.abs[1] == 0 and app.live()[13] == 1, f"after {took:.1f} s, stick held still")
        def by_hand(first, second):
            app.set(dict(base, other=0, left_fix=dict(rest_x=.05), profiles=[
                dict(name="One", game=GAME, mode=first, left=full, right=plain), dict(name="Two", game=OTHER, mode=second, left=half, right=plain)]))
            out.pump(0.1)
            return out.abs[1], app.live()[13]
        got = by_hand("Game", "On")
        check("switching a profile on beats the running game", abs(got[0] - 5380) <= 1 and got[1] == 2, f"{got}")
        got = by_hand("Off", "Game")
        check("switching a profile off works while its game runs", got == (untouched, 0), f"{got}")
        by_hand("Game", "Game")
        took = wait_for(0)
        check("and it comes back by itself afterwards", app.live()[13] == 1, f"after {took:.1f} s")
        two = start(OTHER)
        time.sleep(2.5); out.pump(0)
        check("a second game waits for the first to close", app.live()[13] == 1)
        one.kill(); one.wait()
        took = wait_for(5380)  # a third of the way down, trimmed to the round rim, then halved
        check("then it gets its own profile", abs(out.abs[1] - 5380) <= 1 and app.live()[13] == 2, f"after {took:.1f} s: {out.abs[1]}")
        two.kill(); two.wait()
        took = wait_for(untouched)
        check("closing it leaves the sticks alone again", out.abs[1] == untouched, f"after {took:.1f} s")

        use(dict(plain, outer="Circle", curve=dict(x=[.5], y=[.25], start=0)))
        pad.send((3, 0, 191), (3, 1, 128)); out.pump(0.05)
        soft = out.abs[0]
        pad.send((3, 0, 255), (3, 1, 128)); out.pump(0.05)
        check("a curve softens half tilt and leaves full tilt full", abs(soft / 32767 - .25) < .01 and out.abs[0] > push, f"{soft}, {out.abs[0]}")
        rim = [1.0] * 32; rim[0] = .8
        use(dict(plain, outer="Circle"), left_fix=dict(rest_x=.0039, rest_y=.0039, rim=rim))
        pad.send((3, 0, 230), (3, 1, 128)); out.pump(0.05)
        short = out.abs[0]
        pad.send((3, 0, 128), (3, 1, 128)); out.pump(0.05)
        check("a measured stick reaches full and rests at zero", short > push and abs(out.abs[0]) < 5 and abs(out.abs[1]) < 5, f"{short}, {out.abs[0]}, {out.abs[1]}")

        b = bytearray(struct.pack(EFFECT, 0x50, -1, 0, 0, 0, 500, 0, 40000, 20000))
        fcntl.ioctl(out.fd, 0x40304580, b)
        slot = struct.unpack_from("<Hh", b)[1]
        os.write(out.fd, ev(0x15, slot, 1))
        time.sleep(0.15)
        check("rumble reaches the real pad", pad.uploads == [(40000, 20000)] and pad.plays[:1] == [1], f"{pad.uploads} {pad.plays}")

        check("nonsense is refused", app.set({"left": 1}) == "no" and app.ask("set {") == "no" and app.ask("hello") == "no")
        again = subprocess.run([EXE, "run", "--test-pad", "--settings", settings], capture_output=True, text=True, timeout=10)
        check("a second copy steps aside", again.returncode == 1 and "already running" in again.stderr, again.stderr.strip())

        def watch():
            other = App(sock)
            while prog.poll() is None:
                try: other.live()
                except (OSError, ValueError): return
                time.sleep(1 / 60)
        threading.Thread(target=watch, daemon=True).start()
        full = dict(plain, outer="Hybrid", center="Circle", axial="Cross", edge_x=.2, edge_smooth=.3, center_smooth=.3, timed=True, diag=1, curve=dict(x=[.3, .6, .8], y=[.2, .5, .9], start=.05))
        use(full, full, left_fix=dict(rest_x=.01, rim=[.99] * 32), right_fix=dict(rim=[.99] * 32))
        out.pump(0.1)
        times, lost = [], 0
        poll = select.poll(); poll.register(out.fd, select.POLLIN)
        for i in range(5000):
            v = 200 + (i % 2) * 50
            began = time.perf_counter_ns()
            pad.send((3, 0, v), (3, 1, 60))
            if poll.poll(200):
                times.append(time.perf_counter_ns() - began)
                os.read(out.fd, 24 * 64)
            else:
                lost += 1
            time.sleep(0.001)
        times.sort()
        us = [t / 1000 for t in times]
        p99 = us[int(len(us) * .99)]
        check("every move arrives", lost == 0, f"{lost} of 5000 lost")
        check("added latency is under a millisecond", p99 < 1000,
              f"middle {statistics.median(us):.0f} us, 99% under {p99:.0f} us, worst {us[-1]:.0f} us")

        pad.send((1, 304, 1), (3, 0, 255)); out.pump(0.05)
        held = out.keys.get(304) == 1 and out.abs[0] > 20000
        pad.close(); out.pump(0.8)
        check("unplugging lets go of everything", held and out.keys[304] == 0 and out.abs[0] == 0 and out.abs[2] == 0)
        check("the program keeps running for the next plug-in", prog.poll() is None)
    finally:
        prog.terminate(); prog.wait(5)
        log.seek(0); print("--- program log\n" + log.read().strip())
    left = subprocess.Popen([EXE, "run", "--test-pad", "--device", "/dev/null", "--settings", settings], stderr=subprocess.DEVNULL)
    time.sleep(1)
    check("starting again after a stop works", App(sock).get()["profiles"][0]["name"] == "Test")
    left.terminate(); left.wait(5)
    time.sleep(0.3)
    check("nothing is left behind", not leftovers())
    print("\nall passed" if not failures else f"\n{failures} failed")
    return failures > 0


if __name__ == "__main__":
    sys.exit(main())
