<!-- SPDX-License-Identifier: MPL-2.0 -->
# Mixing in key

[Français](../fr/harmonic-mixing.md) | [All guides](../README.md)

**For you if** you mix with the Camelot wheel, or want your next track to sit in key with the one playing without guessing. You should know what 8A means on the wheel. The deck writes it as a note, Am. No music theory beyond that.

Four modules work together. Turn on the ones you want in [RX3 Toolkit](https://github.com/stegilamusic/xdj-rx3-toolkit), under **Mod > Modules > Harmonic mixing**:

| Module | What it adds | On by default |
| --- | --- | --- |
| **Key Shift** | -1 / +1 semitone buttons on each deck | Yes |
| **Key Sync** | One button that puts the deck in key with the MASTER deck | Yes |
| **Enhanced Key Match** | Energy Boost colours in BROWSE, on top of the RX3's green matches | Added with Key Sync |
| **Heard key** | The key you really hear when MASTER TEMPO is off | No |

## Key Shift: move a track by semitones

<p align="center"><img src="../../images/deck-key.png" width="720" alt="The KEY panel on both decks: -1, the current key, lit, with its shift under it, and +1. On the deck that is not MASTER, KEY SYNC. Under each button, the key it leads to."></p>

1. Tap **KEY** on the touchscreen (where ZOOM used to be).
2. On each deck, tap **-1** or **+1** to move the track one semitone, up to 12 either way. Under each button you read the key it leads to. The key in the middle follows, with your shift under it, for example **Am** over **-2**.
3. Tap the key in the middle to go back to the original key.

The pads do the same. Hold **SHIFT** and press **BEAT JUMP**: KEY opens, and on that deck pad **1** is -1, **2** the original key, **3** is +1 and **4** KEY SYNC. The brightest of the first three tells where you are: **2** on the original key, **1** below it, **3** above. Press any pad mode button, or close KEY, to get your pads back.

Loading another track brings that deck back to its original key. The panel and the BROWSE list name keys as notes: **Am** is A minor, **A** is A major.

## Key Sync: one tap to get in key

On the deck that is **not** MASTER, a **KEY SYNC** button appears next to the key with the key it leads to and the shift, for example **Em (-2)**, under it. Tap it to apply that shift. When the decks already match, or no shift within your limit works, the deck tells you instead of proposing one.

<p align="center"><img src="../../images/guides/app-key-sync.png" width="640" alt="The Key Sync settings in the app: KEY SYNC mode set to Nearest compatible key and Maximum key shift set to plus or minus 1 semitone."></p>

Two settings, in the app or on the deck:

- **KEY SYNC mode**: **Nearest compatible key** (default) aims for any key the RX3 and Enhanced Key Match accept as compatible. **Match the MASTER key** aims for the exact same key.
- **Maximum key shift**: from 1 to 12 semitones, 1 by default. Key Sync never proposes a bigger shift.

## Enhanced Key Match: more colours in BROWSE

<p align="center"><img src="../../images/deck-browse.png" width="720" alt="The BROWSE track list with the BPM and Key columns. The tracks loaded on the decks are in green."></p>

The RX3 already marks compatible tracks in green in BROWSE. Enhanced Key Match adds the Energy Boost moves you tick in the app:

<p align="center"><img src="../../images/guides/app-key-match.png" width="640" alt="The Enhanced Key Match settings: native green matches, then check boxes for Energy Boost +2 (yellow), Energy Boost +7 (orange) and Experimental +4 (red)."></p>

| Colour | Move on the Camelot wheel | Example from Am (8A) |
| --- | --- | --- |
| Green | The RX3's own matches | As set on your RX3 |
| Yellow | Energy Boost +2 | Bm (10A) |
| Orange | Energy Boost +7 | Bbm (3A) |
| Red | +4, experimental | Dbm (12A) |

These are suggestions for short transitions, not a promise that two melodies will layer well. The red +4 jump can clash: listen before you commit.

## Heard key: when MASTER TEMPO is off

With MASTER TEMPO off, the TEMPO fader changes the pitch as well as the speed. Push an Abm track up 6% and you hear Am. With **Heard key** on, the deck shows the key you actually hear, and Key Sync and the BROWSE colours follow it.

<p align="center"><img src="../../images/guides/deck-heard-key.png" width="720" alt="Deck 1 twice: on the left F#m at 0.00% tempo, on the right Gm~ at +3.00% tempo."></p>

A **~** after the key, as in `Gm~`, means the tempo puts you between two keys: the deck shows the nearest one. With MASTER TEMPO on, nothing changes.

## On the deck: the RX3 TOOLKIT menu

<p align="center"><img src="../../images/deck-menu.png" width="640" alt="UTILITY scrolled to the mods: ENERGY BOOST OFF, KEY SYNC ON, SYNC RANGE 1 SEMITONE, SYNC MODE NEAREST MATCH."></p>

Hold **MENU (UTILITY)** and scroll to the end. **ENERGY BOOST**, **SYNC RANGE** and **SYNC MODE** change at once, mid-set if you need, and are saved on the drive.
