<!-- SPDX-License-Identifier: MPL-2.0 -->
<div align="center">

<img src="packaging/icon.svg" width="112" alt="">

# XDJ-RX3 Mods

**Stems, a column browser and a light theme for the XDJ-RX3, in the style of the XDJ-AZ mods**

![XDJ-RX3 firmware 1.19 and 1.20](https://img.shields.io/badge/XDJ--RX3%20firmware-1.19%20%7C%201.20-blue)
[![Based on XDJ-RX3 Toolkit 1.1.1](https://img.shields.io/badge/based%20on-XDJ--RX3%20Toolkit%201.1.1-ff5c00)](https://github.com/Tratosca/rx3-toolkit)
[![License MPL-2.0](https://img.shields.io/badge/license-MPL--2.0-green)](LICENSE)

[What is new](#what-is-new-here) · [Features](#features) · [Install](#install) · [On the RX3](#on-the-rx3) · [Back to stock](#back-to-stock) · [How it works](#how-it-works) · [Safety](#safety) · [FAQ](#faq) · [Source code](#source-code) · [Developers](#developers)

**English** · [Italiano](README.it.md) · [Français](README.fr.md)

<img src="docs/images/deck-overview.png" width="860" alt="Four screens of the RX3: the STEMS tab and the BROWSE list, each in the dark and in the light theme.">

</div>

> [!CAUTION]
> This is an unofficial mod and it can crash the player. This version has run only in the emulator, with firmware 1.20. Earlier ones were tried on a real XDJ-RX3, and once the sound stopped while the decks kept playing: the cause is not known yet. Try it at home first. **Use it at your own risk.**

The mod starts from your rekordbox USB drive and runs in the player's memory. It does not flash the firmware, and nothing is written to the RX3. Restart without the drive and the player is stock again.

The easiest way to put it on a drive is [RX3 Toolkit](https://github.com/stegilamusic/xdj-rx3-toolkit), the desktop app that also prepares the stems.

It is built on [XDJ-RX3 Toolkit](https://github.com/Tratosca/rx3-toolkit) by Tratosca. The look follows [AZ-MODS](https://github.com/Kyle-Hosman/xdj-az-mods) by Kyle Hosman, redrawn for the RX3 with code of its own.

## What is new here

Compared with XDJ-RX3 Toolkit 1.1.1:

| | Before | Here |
|:--|:--|:--|
| **STEMS tab** | Three large coloured buttons | Thin buttons in the colour of each part. Under them, the whole track as that part plays it, with the deck's position |
| **Order of the parts** | INST, VOCAL, DRUMS | VOCAL, INST, DRUMS, on the screen and on the pads |
| **Deck waveform** | Follows the parts in the usual colours, when the stem file holds waveforms | One part alone gives the waveform its shape and one solid colour, with any stem file. Everything cut turns it grey |
| **BROWSE** | A third column beside the stock two | A list in columns with headings, the number of tracks, the key always last and a mark on tracks with stems |
| **Light theme** | White panels, dark waveform | Every screen turns light, the waveform too |
| **Waveform background** | A gradient | One plain colour, in LIGHT and in DARK |
| **Load on the player** | Cutting a part could make two decks crackle | Cutting a part takes about a tenth of the time |

Several bugs are fixed too, among them a crash when loading from BROWSE and a start with every icon missing. The [changelog](CHANGELOG.md) has them all.

## Features

| Mod | What it does |
|:--|:--|
| [**Stems**](#stems) | VOCAL, INST and DRUMS on the screen and on the pads, with a waveform for each part |
| [**BROWSE in columns**](#browse) | Title, artist, a column you choose and the key, sorted with a tap |
| [**Light theme**](#light-theme) | A light screen for bright rooms, waveform included |
| [**Mixing in key**](#mixing-in-key) | Key Shift, Key Sync, Enhanced Key Match and Heard key |
| [**Samples**](#samples) | Eight of your own sounds on the pads |
| [**Beat Jump**](#beat-jump) | Jumps of 32 beats, with no wait between them |
| [**Screen and extras**](#screen-and-extras) | Logo, hidden titles, FX FREQUENCY, Now playing and TOUCH CUE |
| [**RX3 TOOLKIT menu**](#the-rx3-toolkit-menu) | Every mod ON or OFF, with its settings, on the player |

### Stems

The RX3 finally gets stems. Every prepared track has **VOCAL**, **DRUMS** and **INST** (everything else, bass included). Your computer does the separation before the set.

<p align="center"><img src="docs/images/deck-stems.png" width="800" alt="The RX3 screen with the STEMS panel open and 3Band waveforms: on deck 1 VOCAL is cut and grey while INST and DRUMS keep playing. On deck 2 all three parts play."></p>

- Tap **STEMS** on the touchscreen. Tap a part to cut it, tap again to bring it back. Hold and drag a part to ride its level.
- **SHIFT + SLIP LOOP** opens STEMS and gives it that deck's pads: **1** VOCAL (green), **2** INST (red), **3** DRUMS (blue). Any pad mode button gives them back, and SLIP LOOP alone keeps its eight loops.
- **Echo out**: the pad under each part, **5** to **7**, cuts it with a one-beat echo that fades out in time. Press either pad to bring it back. **STEM PADS**, in the app or in **MENU (UTILITY)**, can leave pads 1 to 3 alone.
- **EQ or stem volumes**: **HI**, **MID** and **LOW** can ride VOCAL, INST and DRUMS instead of the EQ. The middle is the original track, full left is silence, full right is twice as loud. Tap **EQ** in the STEMS tab, or press pad **4**, to switch that deck. **EQ KNOBS** in **MENU (UTILITY)** switches both.

<p align="center"><img src="docs/images/deck-stems-eq.png" width="640" alt="Deck 1 has its EQ knobs on the stems: the EQ cell reads STEMS and is lit, VOCAL plays at 52 percent and DRUMS at 148. On deck 2 the cell reads CLASSIC."></p>

- The Blue, RGB or 3Band waveform follows the parts you have on. Play one part alone and it turns to one solid colour: green for the vocal, red for the instrumental, blue for the drums.
- A track without stems shows **NO STEMS** and keeps its normal pads. Prepared and ordinary tracks can share the drive.
- If a track's stems cannot be loaded, the panel shows **STEMS ERR** and the track plays normally ([why](#faq)).

<p align="center"><img src="docs/images/deck-stems-alone.png" width="640" alt="Deck 1 plays the vocal alone and its waveform is green. Deck 2 plays the drums alone and its waveform is blue. The parts that are cut are grey."></p>

[Stems guide](docs/guides/en/stems.md)

### BROWSE

The track list is set out in columns, with the key always in sight, colours for Energy Boost moves and a search that ignores accents.

<p align="center"><img src="docs/images/deck-browse.png" width="640" alt="The BROWSE track list in columns: Preview, Track with the number of tracks, Artist, BPM and Key. Three small bars mark the tracks that have stems."></p>

- **Third BROWSE column** *(optional)*: BPM, artist, duration or rating. The key has a column of its own at the end, written as a note: Am, F#m, Bb.
- **Tap a column heading to sort**, tap again to reverse. The active heading turns blue.
- Three small bars mark the tracks that have stems on the drive.
- With **Enhanced Key Match**, the colours compare each track with the MASTER deck (see [Mixing in key](#mixing-in-key)).
- **Accent-insensitive search** *(optional)*: "NINO" finds "NIÑO".

[BROWSE guide](docs/guides/en/browse.md)

### Light theme

A light screen that stays easy to read in bright rooms and outdoors. The waveforms, the lists and UTILITY turn light too, in Blue, RGB and 3Band.

<p align="center"><img src="docs/images/deck-stems-light.png" width="640" alt="The main screen in the light theme, with two tracks playing, 3Band waveforms and the STEMS tab open on both decks."></p>

<p align="center"><img src="docs/images/deck-browse-light.png" width="640" alt="The BROWSE track list in the light theme, with 3Band previews."></p>

The RX3 always starts in DARK. **SHIFT + SHORTCUT** switches between DARK and LIGHT at any time, and so does **DISPLAY MODE** in UTILITY. Track colours, stems and cue points keep their meaning in both.

### Mixing in key

The RX3 shows each track's key. Now it can change it, and find the shift that fits.

<p align="center"><img src="docs/images/deck-key.png" width="640" alt="The KEY panel on both decks: -1, the current key, lit, with its shift under it, and +1. On the deck that is not MASTER, KEY SYNC. Under each button, the key it leads to."></p>

- **Key Shift**: tap **KEY**, then **-1** / **+1** to move a deck by semitones, up to 12 either way. Under each button you read the key it leads to, as a note: Am, F#m, Bb. Tap the key in the middle to go back to the original key.
- **On the pads**: **SHIFT + BEAT JUMP** opens KEY and gives it that deck's pads: **1** is -1, **2** the original key, **3** is +1 and **4** KEY SYNC. Any pad mode button gives them back, and BEAT JUMP alone keeps its jumps.
- **Key Sync**: on the deck that is not MASTER, a **KEY SYNC** button offers the smallest shift that puts it in key with the MASTER deck. 
- **Enhanced Key Match**: on top of the RX3's green matches (Traffic Light), BROWSE can mark other shifts that might work (experimental). For example, Energy Boost moves on the Camelot wheel: +2 yellow, +7 orange, +4 red.
- **Heard key** *(optional)*: with MASTER TEMPO off, the deck shows the key you actually hear as you move the TEMPO fader. A "~" means you sit between two keys.

You set the Key Sync range (1 to 12 semitones) and mode, and the Energy Boost rules, in the app or on the RX3 in UTILITY.

[Mixing in key guide](docs/guides/en/harmonic-mixing.md)

### Samples

The pads play your own sounds, loaded from the drive.

<p align="center"><img src="docs/images/deck-samples.png" width="640" alt="The SAMPLES tab open: a bar sets the bank volume, shown as VOL 50."></p>

- Up to eight of your own sounds on the performance pads, eight seconds each.
- Each pad has its own mode (once, while held, loop or **Play/stop**, where a second press stops it early), level and colour.
- Tap **SAMPLES** (where STATUS usually sits) to put the pads on samples. Drag the bar for the bank volume, tap **VOL** to go back to the bank's default level. Tap SAMPLES again, or press a pad mode button, to get your pads back.
- If **SHIFT stops every pad** is ticked in the bank, SHIFT alone stops every pad. Up to four sounds play at once across both decks.
- You build the bank in the app, try it in **Play pads**, then save it to the drive.

<p align="center"><img src="docs/images/app-samples.png" width="800" alt="The Samples page of RX3 Toolkit: eight coloured pads, each with the waveform of its sound, and the settings of the first one."></p>

[Samples guide](docs/guides/en/samples.md)

### Beat Jump

Beat Jump reaches 32 beats instead of 8, and answers every press without waiting.

- **32-beat Beat Jump**: in BEAT JUMP pad mode, pad **7** jumps 32 beats back and pad **8** 32 beats forward, instead of 8, to mix by 8-bar phrases.
- **Immediate Beat Jump**: repeated presses jump at once instead of waiting for the next quantized step.
- **Other "under the hood shenanigans" for better Beat Jumps** with much more reactivity than stock, as in Serato.

### Screen and extras

Smaller additions to the RX3. All optional, all off until you pick them:

| | |
| --- | --- |
| **Logo** | Your image on the RX3 main screen ([guide](docs/guides/en/logo.md)). |
| **Asshole mode** | Tap the eye before a deck's title to hide or show it. Don't be that DJ, please. |
| **FX FREQUENCY** | Chooses which bands the BEAT FX processes ([guide](docs/guides/en/fx-frequency.md)). The SPACE, DUB ECHO and SWEEP COLOR FX buttons become LOW, MID and HIGH. |
| **Now playing** | Sends each deck's title, BPM, tempo and on-air state to a computer on the rear USB-B port ([guide](docs/guides/en/now-playing.md)). |
| **TOUCH CUE** | With NEEDLE LOCK on, touch the waveform of a playing deck to hear that point in your headphones, while the deck keeps playing for the room ([guide](docs/guides/en/touch-cue.md)). |

### When something goes wrong

**Troubleshooting report** *(optional)* saves what each mod did to `RX3_RUNTIME/session.txt` on the drive. Leave it off for sets, and turn it on when you look into a problem.

### The RX3 TOOLKIT menu

<p align="center"><img src="docs/images/deck-menu.png" width="640" alt="UTILITY scrolled to the mods: each one ON, with the Energy Boost rules, the Key Sync range and mode, and the third column set to BPM."></p>

Hold **MENU (UTILITY)** and scroll to the end. **RX3 TOOLKIT** shows the version, then every mod on the drive, **ON** or **OFF**, with its settings.

- Press the rotary selector on a line to change it. Key Sync range and mode, and the Energy Boost rules, apply at once.
- Turning a mod ON or OFF, or changing the third BROWSE column or the stem pads, reads **AFTER REPLUG** until you plug the drive in again, which [stops the music](#on-the-rx3).
- Your choices are saved on the drive.

## Install

You need an XDJ-RX3 on firmware **1.19 or 1.20**, a rekordbox USB drive (FAT32 or exFAT) and a computer. Start with a spare drive and a short playlist.

### 1. Check the firmware

Without the drive, switch the RX3 on, hold **MENU (UTILITY)** and scroll to the version. Anything other than **1.19** or **1.20**: stop here and update ([AlphaTheta's firmware page](https://support.alphatheta.com/en-US/articles/5097637194137?product=4416587179673)).

### 2. Prepare the stems *(optional)*

Use [RX3 Toolkit](https://github.com/stegilamusic/xdj-rx3-toolkit), the desktop app made for this mod, for Windows, macOS and Linux. Stem files made with XDJ-RX3 Toolkit work here too.

<p align="center"><img src="docs/images/app-stems.png" width="800" alt="The Stems page of RX3 Toolkit: the choice between this computer and LALAL.AI, the tracks still without stems, the USB drive with its Copy button, and the tracks with a tag for each stem."></p>

1. Export a playlist from rekordbox to the drive and close rekordbox.
2. Open the app, choose your music folder and open **Stems**. Separate your tracks on this computer, for free, or with your LALAL.AI account.
3. Choose your USB drive and click **Copy**. Each track gets one file in `RX3_STEMS`.

Sample banks and your logo are prepared in the same app, under **Mod**.

### 3. Put the mod on the drive

In RX3 Toolkit, open **Mod**, choose the drive and the modules, then open **Install the mod**. The first time, read and accept the terms, so that the app can get the encryption key it needs ([what it downloads](#faq)). Eject the drive properly.

You can also build the mod from this repository, on Linux, macOS or WSL, and copy `build/autoexec.bin` to the top folder of the drive:

```sh
make autoexec KEY=/path/to/aes256.key FIRMWARE=1.20 \
    MODULES="stems browse-columns theme-white keyshift beatjump-32bars beatjump-no-quantize decoder-sleep"
```

[Building](#building) lists what it needs. Without `MODULES`, you get the mods that are on by default. The key is yours to provide. It never goes into this repository.

```text
USB drive/
├── autoexec.bin    the mod; renaming or deleting this file will disable the mod
├── Contents/       your music
├── PIONEER/        your rekordbox library
├── RX3_RUNTIME/    samples and settings
└── RX3_STEMS/      one file per prepared track
```

## On the RX3

> [!CAUTION]
> **Plugging in the mod drive does a quick restart of the player. The music stops and both decks are emptied.**
> Never plug it in during a set, or while anything is playing through the RX3. Plug it in before you play.

1. Switch the RX3 on **without** the drive and wait until it is ready.
2. Plug the drive in and keep it in while the player restarts to load the mod. A short line at the top then confirms it, for example `RX3 TOOLKIT ON 1.1.1 - MODS: 8`.
3. Load a track and check normal playback, then try one feature at a time, on both decks.

## Back to stock

1. Stop playback.
2. Power off the RX3.
3. Remove the mod drive.
4. Power on.

Unplugging the drive while the RX3 is on does not stop the mod: power it off.

## How it works

- **The drive starts the mod.** The player looks for a maintenance file on every drive you plug in. That file is `autoexec.bin`, and it holds the mods.
- **The player restarts once.** It comes back within seconds with the mods loaded in its memory. Its own software stays as it was.
- **Each mod is separate.** You choose them when you prepare the drive, and you switch them ON or OFF on the player.
- **Stems are made on the computer.** The RX3 only loads and mixes them, through its own audio path. Tempo, key and scratching work on them as on the full track.
- **Nothing from the player is in here.** No firmware, no key, no manufacturer files. See the [legal position](LEGAL.md).

## Safety

- **Plugging in the mod drive stops the music.** Do it before you play, never mid-set.
- **SHIFT keeps the player stock.** Hold it on either deck while you plug the drive in.
- **Crashes are contained.** The player restarts by itself. A second crash within ten minutes starts it without the mods.
- **Keep a stock rekordbox drive in your bag**, and try your own drive at home first.
- An unofficial mod may affect your warranty ([FAQ](#faq)). You are responsible for the rights to the music you prepare and play.

## FAQ

<details>
<summary><b>Does this void my warranty?</b></summary>

It can. The mod writes nothing to the RX3, and a restart without the drive gives you the stock player. But it is unofficial: Pioneer DJ and AlphaTheta do not have to support a player that has run it. You use it on your own equipment, at your own risk. [Legal position](LEGAL.md#warranty-and-risk).

</details>

<details>
<summary><b>Is this custom firmware?</b></summary>

No. The drive starts a mod that runs in memory. Nothing is written to the RX3. A restart without the drive gives you the stock player.

</details>

<details>
<summary><b>How do I plug the drive in without loading the mod?</b></summary>

Hold **SHIFT** on either deck while you plug the drive in, and keep it held until the RX3 sees the drive. The player stays stock for this insertion. This does not stop a mod that is already running: for that, see [Back to stock](#back-to-stock).

</details>

<details>
<summary><b>What happens if the player crashes?</b></summary>

With the mod drive in, the player restarts by itself within a few seconds, with empty decks. Load your tracks again, then switch the suspect mod OFF in the [RX3 TOOLKIT menu](#the-rx3-toolkit-menu). A second crash within ten minutes restarts it without the mods. A third leaves it stopped: power off, remove the drive and power on.

</details>

<details>
<summary><b>Why does STEMS show STEMS ERR?</b></summary>

The stems of that track could not be loaded. The track itself plays normally. Both decks share the memory for stems, so with a long track already loaded on the other deck, the second track's stems can be refused. A damaged stem file, or one that no longer matches its track, is refused too: prepare the track again in the app. [Stem limits](mod/modules/stems/README.md).

</details>

<details>
<summary><b>I prepared stems with an older version. Do I start again?</b></summary>

No. Stem files made with XDJ-RX3 Toolkit work here too, the ones prepared without waveforms included.

</details>

<details>
<summary><b>Why does the app download Pioneer's source package?</b></summary>

The mod needs an encryption key that is in that published package. The first time, after you accept the terms, the app downloads it (about 250 MB) and checks it against known fingerprints. It keeps only the encryption key on your computer and deletes the rest. It sends nothing anywhere else. You can delete this encryption key under **Installation options**.

</details>

<details>
<summary><b>I installed again and a mod is still OFF. Why?</b></summary>

A mod you switch OFF in the RX3 TOOLKIT menu stays off on that drive, even after a new install, until you switch it back ON there.

</details>

<details>
<summary><b>How do I use the drive for ordinary rekordbox sets again?</b></summary>

Delete `autoexec.bin` from the drive, or use **Remove modules from this USB drive** in the app. Your music, stems and samples stay on it.

</details>

<details>
<summary><b>Why are stems prepared on the computer?</b></summary>

Separation models are far too heavy for the RX3. Your computer prepares the files once. The player only loads and mixes them.

</details>

<details>
<summary><b>What if I update the RX3 firmware?</b></summary>

Check the supported versions in [Install](#install) first. Start once without the mod drive, then install the mod again for that version.

</details>

<details>
<summary><b>Does anything leave the RX3 or my computer?</b></summary>

No, except the optional Now playing mod, which sends track and deck status to a computer on the rear USB-B port. Stem preparation runs on your computer, unless you choose LALAL.AI: the tracks you separate with it go to that service.

</details>

## Source code

| Path | What |
|:--|:--|
| [`mod/modules/stems/`](mod/modules/stems) | Stems: loading, mixing, the STEMS tab, the pads and the waveform |
| [`mod/modules/browse-columns/`](mod/modules/browse-columns) | The BROWSE list in columns |
| [`mod/modules/theme-white/`](mod/modules/theme-white) | The light theme |
| [`mod/modules/core/`](mod/modules/core) | What every mod shares: screen, text, pictures, pads, audio |
| [`mod/modules/`](mod/modules) | All the other mods, one folder each with its own README |
| [`app/`](app) | The code that builds `autoexec.bin` and prepares stems, with the pages RX3 Toolkit shows under **Mod** |
| [`scripts/emulator/`](scripts/emulator) | Running the mod in the emulator, with an invented drive |
| [`tests/`](tests) | The tests, which need neither a player nor a key |

| Read | For |
|:--|:--|
| [User guides](docs/guides/README.md) | Each feature step by step, in English and French |
| [`CONTRIBUTING.md`](CONTRIBUTING.md) | How a module is made, and the checks before a change |
| [`CHANGELOG.md`](CHANGELOG.md) | What changed, release by release |
| [`CLAUDE.md`](CLAUDE.md) | Where the work stands and how to pick it up (in Italian) |

## Developers

### Building

On Ubuntu, or Ubuntu in WSL:

```sh
sudo apt install clang lld make python3 python3-venv
python3 -m venv .venv && . .venv/bin/activate
python -m pip install -r requirements.txt
make hook
```

`make hook` compiles the mods for the player. `make test` runs the tests, and some of them also need Node, FFmpeg and `file`. `make app` opens those pages on their own, without RX3 Toolkit.

### Trying it without an RX3

The [XDJ-RX3 Emulator](https://github.com/stegilamusic/xdj-rx3-emu) runs the real player on a computer. [`scripts/emulator`](scripts/emulator) puts the mod on a test copy of it and drives the screen from a script. The pictures of the player on this page were made that way, with invented tracks.

### Following the original

```sh
git remote add upstream https://github.com/Tratosca/rx3-toolkit
git fetch upstream --tags
git merge upstream/main
```

The whole history of XDJ-RX3 Toolkit is here, so its updates merge as usual.

## The other projects

| | |
|:--|:--|
| **[RX3 Toolkit](https://github.com/stegilamusic/xdj-rx3-toolkit)** | The desktop app: your music library, the stems and this mod on a USB drive |
| **[XDJ-RX3 Emulator](https://github.com/stegilamusic/xdj-rx3-emu)** | Runs the original firmware on your computer, with the whole console drawn around it |

## Credits

- **[XDJ-RX3 Toolkit](https://github.com/Tratosca/rx3-toolkit)** by Tratosca: the mod this one is built on.
- **[AZ-MODS](https://github.com/Kyle-Hosman/xdj-az-mods)** by Kyle Hosman: the look of the stems, the browser and the Day theme. No code or picture was taken from it.

## License

[Mozilla Public License 2.0](LICENSE), as the original. Third-party software is listed in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md). Encryption keys, manufacturer software and music are not included.

Pioneer DJ, AlphaTheta, rekordbox and XDJ-RX3 are trademarks of their respective owners, used here to identify compatible products. This project is not affiliated with them.
