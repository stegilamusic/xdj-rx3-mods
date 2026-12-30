#!/usr/bin/env python3
# SPDX-License-Identifier: MPL-2.0
"""Play the test console from a script. Actions run in order:

  usb | eject             insert or take out the invented drive
  tap:KEY[@DECK]          press and release a key       turn:KEY[@DECK]:N   turn a knob N clicks
  down:KEY  up:KEY        hold a key                    touch:X,Y           tap the screen (1280x800)
  drag:X0,Y0,X1,Y1        hold, then slide              wait:SECONDS
  shot:FILE.png           save the screen               status              frames, audio and drive

Keys: 0x201 SOURCE, 0x202 BROWSE, 0x206 MENU (hold: UTILITY), 0x210 SHORTCUT, 16908 rotary selector,
17169@1/@2 LOAD, 0x4101@1/@2 PLAY, 0x4103@1 SHIFT, 0x4113@1 HOT CUE, 0x4114@1 BEAT LOOP, 0x4116@1 BEAT JUMP.
Touch: STEMS 1224,408, KEY 1136,408, SAMPLES 1136,456, VOCAL/INST/DRUMS/EQ of deck 1 at
85/241/398/557,528 (deck 2: +640).
"""
import json
import os
import sys
import time
import urllib.error
import urllib.request

HOME = os.environ.get("RX3DEV", "/root/rx3dev")
URL = "http://127.0.0.1:" + os.environ.get("RX3DEV_PORT", "4481")
SCREEN = HOME + "/data/console/dev/fb0"


def post(path, **body):
    request = urllib.request.Request(URL + path, json.dumps(body).encode(), {"Content-Type": "application/json"})
    try:
        return urllib.request.urlopen(request, timeout=30).read().decode()
    except urllib.error.HTTPError as error:
        sys.exit(f"{path} {body}: {error.read().decode()[:300]}")


def key(text):
    code, _, deck = text.partition("@")
    return {"key": int(code, 0), **({"ch": int(deck)} if deck else {})}


def touch(x, y, down=True):
    post("/api/touch", down=down, x=x, y=y)


def drag(x0, y0, x1, y1):
    touch(x0, y0)
    time.sleep(0.5)
    for step in range(1, 11):
        touch(x0 + (x1 - x0) * step // 10, y0 + (y1 - y0) * step // 10)
        time.sleep(0.03)
    touch(x1, y1, False)


def shot(name):
    from PIL import Image
    data = open(SCREEN, "rb").read()
    if len(data) == 1280 * 800 * 2:     # emulator 1.0.4 and later: RGB565
        image = Image.frombuffer("RGB", (1280, 800), data, "raw", "BGR;16", 0, 1)
    else:
        image = Image.frombuffer("RGB", (1280, 800), data[:1280 * 800 * 4], "raw", "BGRX", 0, 1)
    image.save(name)


def turn(text):
    code, _, clicks = text.rpartition(":")
    post("/api/turn", ticks=int(clicks), **key(code))


def tap_screen(text):
    x, y = map(int, text.split(","))
    touch(x, y)
    time.sleep(0.09)
    touch(x, y, False)


def status(_):
    state = json.load(urllib.request.urlopen(URL + "/api/status", timeout=5))
    print({k: state.get(k) for k in ("alive", "boot", "fps", "audio_realtime")}, state["usb"][0]["state"])


ACTIONS = {
    "wait": lambda v: time.sleep(float(v)),
    "shot": shot,
    "tap": lambda v: post("/api/tap", **key(v)),
    "turn": turn,
    "down": lambda v: post("/api/key", op=0, **key(v)),
    "up": lambda v: post("/api/key", op=2, **key(v)),
    "touch": tap_screen,
    "drag": lambda v: drag(*map(int, v.split(","))),
    "usb": lambda v: post("/api/usb", slot=1, action="insert", source="folder"),
    "eject": lambda v: post("/api/usb", slot=1, action="eject"),
    "status": status,
}

if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    for action in sys.argv[1:]:
        name, _, value = action.partition(":")
        if name not in ACTIONS:
            sys.exit(f"unknown action: {name}\n{__doc__}")
        ACTIONS[name](value)
        time.sleep(0.15)
