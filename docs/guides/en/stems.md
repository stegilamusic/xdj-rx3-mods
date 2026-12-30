<!-- SPDX-License-Identifier: MPL-2.0 -->
# Stems

[Français](../fr/stems.md) | [All guides](../README.md)

**For you if** you want to drop the vocal for an acapella moment, kill the drums for a breakdown or ride the instrumental under a vocal. It all happens on the RX3, with no laptop in the booth.

Every prepared track has three parts: **VOCAL**, **DRUMS** and **INST** (everything else, bass included). Your computer separates them before the set. The RX3 only plays them.

## Before the set: prepare the tracks

You need [RX3 Toolkit](https://github.com/stegilamusic/xdj-rx3-toolkit), with your music folder already chosen.

<p align="center"><img src="../../images/guides/app-stems-prepare.png" width="720" alt="The Stems page of RX3 Toolkit: This computer or LALAL.AI, the engine ready to separate, the tracks without vocals or drums, and the USB drive with 3 of 12 tracks done and a Copy button for 6 more."></p>

1. Open **Stems** and choose what separates your tracks:
   - **This computer** is free and your tracks stay with you. The first time only, click **Download and set up**: about 3.5 GB with an NVIDIA card, less without one.
   - **LALAL.AI** uses the minutes of your own account.
2. Find a track and click its grey tags: **VOCAL** or **INST** makes both the vocal and the instrumental, **DRUMS** the drums. A tag takes its colour when that part is ready. The file for the RX3 is prepared by itself.
3. Export your playlist from rekordbox to the USB drive and close rekordbox.
4. Next to **USB drive**, choose the drive. The page tells how many of its tracks have their stems there. Click **Copy** to add the ones that are ready.

If you use the LALAL.AI app, drag **without vocals** or **without drums** from the page into its window: it takes every track that still misses that part. **Import stems from LALAL.AI** then brings back what it made.

Each track gets one stem file in `RX3_STEMS` on the drive, with its waveforms in Blue, RGB and 3Band. Tracks already there are kept, so you can add tracks to the playlist and copy again.

> [!TIP]
> Start with a short playlist on a spare drive, and try it at home before your first gig with stems.

## Check the result

<p align="center"><img src="../../images/guides/app-stems-preview.png" width="720" alt="The preview of a track: a play button, Original or Stems, the Vocals, Instrumental and Drums buttons, and the waveform."></p>

Click the waveform button on a track's cover to hear it with its stems. Press play, and switch **Vocals**, **Instrumental** and **Drums** on and off. **Original** goes back to the track as it was. Click the waveform to jump to the chorus or the drop. Listen for vocal left in the instrumental or a late kick: separation is good, not perfect, and some tracks split better than others.

Then open **Mod**, make sure the **Stems** module is on (it is by default) and install the mod from **Install the mod**.

## On the RX3

<p align="center"><img src="../../images/deck-stems.png" width="720" alt="The RX3 screen with STEMS open: on deck 1 VOCAL is cut and grey while INST and DRUMS play, each with its own waveform. On deck 2 all three parts play."></p>

| To | Do |
| --- | --- |
| Open the stems | Tap **STEMS** on the touchscreen (where GRID used to be). |
| Cut or bring back a part | Tap **VOCAL**, **INST** or **DRUMS**. A grey button is cut. |
| See where a part plays | Look under its button: the whole track as that part plays it, with the deck's position. |
| Ride a part's level | Hold the button for a moment, then slide left or right. The button fills to the level and shows it in percent. |
| Use the pads | Hold **SHIFT** and press **SLIP LOOP**: STEMS opens, and on that deck pad **1** is VOCAL (green), **2** INST (red), **3** DRUMS (blue). |
| Get your pads back | Press any pad mode button, or close STEMS. **SLIP LOOP** alone brings its eight loops. |
| Echo a part out | Press the pad under it, **5** to **7**. The part is cut and its last beat repeats four times, quieter each time. The same pad, or the one above it, brings it back. If you want pads 1 to 3 alone, set **STEM PADS** to **CUT 1-3** in the app (Mod, Modules, Stems) or in **MENU (UTILITY)**, then replug the drive. |
| Ride the parts with the EQ knobs | Tap **EQ** in the STEMS tab, or press pad **4**: it turns to STEMS, and on that deck **HI** is VOCAL, **MID** is INST and **LOW** is DRUMS. In the middle the part plays as it is, full left it is silent, full right it is twice as loud. Tap again for the EQ. **EQ KNOBS** in **MENU (UTILITY)** switches both decks, and is kept for the next set. |
| Close the panel | Tap **STEMS** again, or press a pad mode button. Your cuts stay as they are. While the other deck still has its pads on STEMS, the panel stays for it. |

- A knob always does what it shows. When you switch, the parts or the EQ go where the knobs stand: put them in the middle first if you want nothing to change.
- A knob with no part to move stays an EQ: **LOW** on a track without DRUMS, all three on a track without stems, or on a channel set to another input.
- The waveform follows the parts you have on: cut the drums and their peaks leave the waveform.
- Loading a new track brings all three parts back at full level.
- A track without stems shows **NO STEMS** and plays normally. Prepared and ordinary tracks can live on the same drive.

## When something is off

| You see | What it means |
| --- | --- |
| **NO STEMS** | The track was not prepared, or it is not the file that was prepared. Prepare it in the app. |
| **STEMS ERR** | The stems could not be loaded. The track itself plays normally. Both decks share the memory for stems, so a long track on the other deck can push the second one out. A damaged stem file is refused too: prepare the track again. |
| The app refuses a track | It is too long for the RX3: about 25 minutes with drums, about 31 minutes with the vocal only. Use a shorter edit. |

Stem files made with XDJ-RX3 Toolkit work here too: there is no need to make them again.
