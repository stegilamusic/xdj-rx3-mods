<!-- SPDX-License-Identifier: MPL-2.0 -->
# Mixage harmonique

[English](../en/harmonic-mixing.md) | [Tous les guides](../README.md)

**Ce guide est pour vous si** vous mixez avec la roue Camelot, ou si vous voulez que le morceau suivant tombe juste avec celui qui joue, sans deviner. Savoir ce que veut dire 8A sur la roue suffit. Le RX3 l'écrit par sa note, Am. Pas besoin de solfège.

Quatre modules travaillent ensemble. Activez ceux qui vous intéressent dans [RX3 Toolkit](https://github.com/stegilamusic/xdj-rx3-toolkit), sous **Mod > Modules > Harmonic mixing** :

| Module | Ce qu'il ajoute | Activé par défaut |
| --- | --- | --- |
| **Key Shift** | Des boutons -1 / +1 demi-ton sur chaque deck | Oui |
| **Key Sync** | Un bouton qui accorde le deck avec le deck MASTER | Oui |
| **Key Match amélioré** (**Enhanced Key Match**) | Les couleurs Energy Boost dans BROWSE, en plus des correspondances vertes du RX3 | Ajouté avec Key Sync |
| **Tonalité réelle** (**Heard key**) | La tonalité réellement entendue quand MASTER TEMPO est désactivé | Non |

## Key Shift : transposer par demi-tons

<p align="center"><img src="../../images/deck-key.png" width="720" alt="Le panneau KEY sur les deux decks : -1, la tonalité actuelle, allumée, avec sa transposition en dessous, et +1. Sur le deck qui n'est pas MASTER, KEY SYNC. Sous chaque bouton, la tonalité où il mène."></p>

1. Touchez **KEY** sur l'écran (à la place de ZOOM).
2. Sur chaque deck, touchez **-1** ou **+1** pour transposer d'un demi-ton, jusqu'à 12 dans chaque sens. Sous chaque bouton, vous lisez la tonalité où il mène. La tonalité au centre suit, avec votre transposition en dessous, par exemple **Am** et **-2**.
3. Touchez la tonalité au centre pour revenir à la tonalité d'origine.

Les pads font la même chose. Maintenez **SHIFT** et appuyez sur **BEAT JUMP** : KEY s'ouvre et, sur cette platine, le pad **1** fait -1, le **2** ramène la tonalité d'origine, le **3** fait +1 et le **4** est KEY SYNC. Le plus lumineux des trois premiers dit où vous êtes : le **2** sur la tonalité d'origine, le **1** en dessous, le **3** au-dessus. Pour retrouver vos pads, appuyez sur un bouton de mode de pad, ou fermez KEY.

Charger un autre morceau ramène ce deck à sa tonalité d'origine. Le panneau et la liste BROWSE nomment les tonalités par leur note : **Am** est la mineur, **A** est la majeur.

## Key Sync : s'accorder en une touche

Sur le deck qui n'est **pas** MASTER, un bouton **KEY SYNC** apparaît à côté de la tonalité, avec en dessous la tonalité où il mène et la transposition, par exemple **Em (-2)**. Touchez-le pour l'appliquer. Si les decks sont déjà accordés, ou si aucune transposition dans votre limite ne convient, le deck vous l'indique au lieu de proposer une transposition.

<p align="center"><img src="../../images/guides/app-key-sync.png" width="640" alt="Les réglages Key Sync dans l'application : KEY SYNC mode sur Nearest compatible key et Maximum key shift sur plus ou moins 1 demi-ton."></p>

Deux réglages, dans l'application ou sur la platine :

- **KEY SYNC mode** : **Nearest compatible key**, la tonalité compatible la plus proche (par défaut), vise n'importe quelle tonalité que le RX3 et Key Match amélioré jugent compatible. **Match the MASTER key** vise exactement la même tonalité.
- **Maximum key shift**, la transposition maximale : de 1 à 12 demi-tons, 1 par défaut. Key Sync ne propose jamais plus.

## Key Match amélioré : plus de couleurs dans BROWSE

<p align="center"><img src="../../images/deck-browse.png" width="720" alt="La liste des morceaux de BROWSE avec les colonnes BPM et Key. Les morceaux chargés sur les decks sont en vert."></p>

Le RX3 marque déjà en vert les morceaux compatibles dans BROWSE. Key Match amélioré ajoute les Energy Boost que vous cochez dans l'application :

<p align="center"><img src="../../images/guides/app-key-match.png" width="640" alt="Les réglages Key Match amélioré : correspondances vertes natives, puis cases à cocher Energy Boost +2 (jaune), Energy Boost +7 (orange) et +4 expérimental (rouge)."></p>

| Couleur | Déplacement sur la roue Camelot | Exemple depuis Am (8A) |
| --- | --- | --- |
| Vert | Les correspondances du RX3 | Selon les réglages de votre RX3 |
| Jaune | Energy Boost +2 | Bm (10A) |
| Orange | Energy Boost +7 | Bbm (3A) |
| Rouge | +4, expérimental | Dbm (12A) |

Ce sont des pistes pour des transitions courtes, pas une garantie que deux mélodies se superposent bien. Le saut rouge +4 peut sonner faux : écoutez avant de vous lancer.

## Tonalité réelle : quand MASTER TEMPO est désactivé

MASTER TEMPO désactivé, le fader TEMPO change la hauteur en même temps que la vitesse. Poussez un morceau en Abm de 6 % et vous entendez du Am. Avec **Tonalité réelle**, la platine affiche la tonalité réellement entendue, et Key Sync comme les couleurs de BROWSE la suivent.

<p align="center"><img src="../../images/guides/deck-heard-key.png" width="720" alt="Le deck 1 deux fois : à gauche F#m à 0,00 % de tempo, à droite Gm~ à +3,00 % de tempo."></p>

Un **~** après la tonalité, comme dans `Gm~`, signifie que le tempo vous place entre deux tonalités : la platine affiche la plus proche. Avec MASTER TEMPO activé, rien ne change.

## Sur la platine : le menu RX3 TOOLKIT

<p align="center"><img src="../../images/deck-menu.png" width="640" alt="UTILITY sur les mods : ENERGY BOOST OFF, KEY SYNC ON, SYNC RANGE 1 SEMITONE, SYNC MODE NEAREST MATCH."></p>

Maintenez **MENU (UTILITY)** et descendez jusqu'en bas. **ENERGY BOOST**, **SYNC RANGE** et **SYNC MODE** changent immédiatement, en plein set si besoin, et sont enregistrés sur la clé.
