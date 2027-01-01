#!/usr/bin/env python3
"""Clicks through the real app on an invisible screen, with the real service and a fake controller.

Give a folder to keep the pictures it takes.
"""
import json, os, shutil, subprocess, sys, tempfile, threading, time
from end_to_end import EXE, App, FakePad, Reader, check, leftovers, node
import end_to_end

HERE = os.path.dirname(os.path.abspath(__file__))
HOST = ["distrobox-host-exec"] if os.path.exists("/run/.containerenv") else []


def main():
    if leftovers():
        sys.exit("another stickshape test is still running; stop it first")
    pad = FakePad()
    source = node("stickshape fake pad")
    # /tmp, which containers share with SteamOS, and short enough for a socket's path.
    folder = tempfile.mkdtemp(prefix="stickshape-", dir="/tmp")
    settings = os.path.join(folder, "settings.json")
    pictures = sys.argv[1] if len(sys.argv) > 1 else folder

    def service():
        p = subprocess.Popen([EXE, "run", "--test-pad", "--device", source, "--settings", settings], stderr=subprocess.DEVNULL)
        return p, Reader(node("stickshape test pad"))

    def app(*steps):
        path = os.path.join(folder, "steps")
        with open(path, "w") as f: f.write("\n".join(steps))
        return subprocess.Popen(HOST + ["env", "SDL_VIDEODRIVER=offscreen", os.path.join(HERE, "..", "stickshape-app"), "--settings", settings, "--script", path], stderr=subprocess.PIPE, text=True)

    def saved(): return json.load(open(settings))

    prog = None
    try:
        start = {"left_fix": {"rest_x": .02}, "profiles": [{"name": "Rocket League", "game": "RocketLeague.ex", "left": {"outer": "Hybrid", "edge_x": .2}, "right": {"center_size": .08}}]}
        with open(settings, "w") as f: json.dump(start, f)

        a = app("wait 300", "click 1062 280", "click 1100 27", "wait 1800", f"shot {pictures}/alone.png")
        time.sleep(1.2)
        prog, out = service()
        code = a.wait(20)
        check("opening the app before the service keeps the saved settings", code == 0 and saved() == start, a.stderr.read().strip())

        a = app("wait 400", "click 50 161", "wait 50", "click 1050 85", "key backspace", "type Two", "key enter",
                "click 936 206", "click 1177 277", "key backspace", "type 30", "key enter", "wait 100", f"shot {pictures}/edges.png",
                "click 1102 206", "click 1000 418", "wait 100", "wait 2600", "click 1013 555", "wait 200",
                "size 1040 640", "wait 100", f"shot {pictures}/small.png")
        time.sleep(1.8)
        s = saved()
        check("the first profile is left as it was", s["profiles"][0]["left"]["outer"] == "Hybrid" and s["left_fix"]["rest_x"] == .02 and s["profiles"][0]["right"]["center_size"] == .08)
        check("a new profile was made and named", len(s["profiles"]) == 2 and s["profiles"][1]["name"].endswith("Two"), s["profiles"][-1]["name"])
        check("a typed number was kept", s["profiles"][1]["left"]["edge_x"] == .3, s["profiles"][1]["left"]["edge_x"])
        check("a curve point was added", len(s["profiles"][1]["left"]["curve"]["x"]) == 1, s["profiles"][1]["left"]["curve"])
        prog.terminate(); prog.wait(5); os.close(out.fd)
        prog, out = service()
        code = a.wait(20)
        s = saved()
        check("the app carries on after the service restarts", code == 0 and s["profiles"][1]["left"]["curve"]["x"] == [.35, .7] and s["profiles"][1]["left"]["edge_x"] == .3,
              f"{s['profiles'][1]['left']['curve']}{a.stderr.read().strip()}")

        a = app("wait 400", "click 100 168", "click 1050 161", "wait 100", "move 100 168", "down", "move 100 140", "move 100 112", "up",
                "wait 200", f"shot {pictures}/order.png", "wait 2000", "click 1168 161", "wait 200")
        time.sleep(1.9)
        s, now = saved(), App(os.path.join(folder, "control.sock")).live()
        check("a profile is dragged to the top", [p["name"].endswith("Two") for p in s["profiles"]] == [True, False], [p["name"] for p in s["profiles"]])
        check("switching it on uses it without its game", s["profiles"][0]["mode"] == "On" and now[13] == 1, f"{s['profiles'][0]['mode']}, in use: {now[13]}")
        code = a.wait(20)
        check("switching it off stops that", code == 0 and saved()["profiles"][0]["mode"] == "Off" and App(os.path.join(folder, "control.sock")).live()[13] != 1)
    finally:
        if prog: prog.terminate(); prog.wait(5)
        pad.close()
        shutil.rmtree(folder)
    print("\nall passed" if not end_to_end.failures else f"\n{end_to_end.failures} failed")
    return end_to_end.failures > 0


if __name__ == "__main__":
    sys.exit(main())
