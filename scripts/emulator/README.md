<!-- SPDX-License-Identifier: MPL-2.0 -->
# Trying the mod in the emulator

These scripts run the mod on a test copy of the [XDJ-RX3 emulator](https://github.com/stegilamusic/xdj-rx3-emu). The mod is built and laid out without encryption, so no key is needed. The drive in the slot is invented: made-up tracks, generated audio, and stems for five of them.

They need Linux or WSL (Ubuntu), root, `clang`, `lld`, `make`, `curl`, `python3` with `numpy` and `Pillow`, and an emulator that already starts on this computer. The console's software comes from there. Never add it to this repository.

## Once: make the test copy

In PowerShell, with the emulator closed. It copies the engine and the console from the emulator's own WSL distribution to Ubuntu:

```powershell
wsl -d Ubuntu -u root mkdir -p /root/rx3dev
cmd /c "wsl -d xdj-rx3-emulator -u root tar -C / -cf - opt/rx3 data/console | wsl -d Ubuntu -u root tar -C /root/rx3dev -xf -"
```

## Every time

From the repository, in Ubuntu as root:

```sh
scripts/emulator/run.sh start                      # every mod, or a list: start stems,theme-white
python3 scripts/emulator/control.py usb wait:4 shot:/tmp/home.png
scripts/emulator/run.sh stop
```

`control.py` presses keys, turns the selector, touches the screen and saves pictures. Run it without arguments for the list. The two decks loaded, playing, with STEMS open and the vocal of deck 1 cut:

```sh
python3 scripts/emulator/control.py usb wait:4 tap:0x201 wait:1 tap:16908 wait:1 touch:50,234 wait:1 tap:16908 wait:1 \
    tap:17169@1 wait:3 tap:0x202 wait:1 turn:16908:2 wait:1 tap:17169@2 wait:3 \
    tap:0x4101@1 tap:0x4101@2 wait:5 touch:1224,408 wait:1 touch:85,528 wait:1 shot:/tmp/stems.png
```

The console reads stems faster from its own disk than through the invented drive: a folder `root/rx3dev-stems` in `data/console` of the test copy, with the `.rx3stem` files in it, takes the place of `RX3_STEMS`.

The screen is also at `http://127.0.0.1:4481` in a browser. Do not run it together with other heavy work: the console needs about three processor cores.

A crash leaves a `*.core` file in `data/console/root/pdj` of the test copy, and what the mod wrote is in `data/console/tmp`.

## What it does not tell you

The emulator runs the real player, so the screen, the loading of stems and the logic of the mods are the real ones. Processor load, memory limits, the jog wheels and the pads' lights still have to be checked on an XDJ-RX3.
