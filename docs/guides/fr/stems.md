<!-- SPDX-License-Identifier: MPL-2.0 -->
# Stems

[English](../en/stems.md) | [Tous les guides](../README.md)

**Ce guide est pour vous si** vous voulez couper la voix pour un passage acapella, retirer la batterie pour un break ou faire monter l'instru sous une voix. Tout se fait sur le RX3, sans ordinateur dans la cabine.

Chaque morceau préparé a trois parties : **VOCAL**, **DRUMS** et **INST** (tout le reste, basse comprise). Votre ordinateur les sépare avant le set. Le RX3 se contente de les jouer.

## Avant le set : préparer la playlist

<p align="center"><img src="../../images/guides/fr/app-stems-prepare.png" width="720" alt="L'écran Stems de l'application : Ouvrir depuis la clé USB, la playlist Friday Night Fever sélectionnée et le bouton Préparer les stems en haut à droite."></p>

1. Exportez votre playlist depuis rekordbox sur la clé USB, fermez rekordbox, puis sélectionnez la clé en bas de la barre latérale de l'application.
2. Ouvrez **Stems**, cliquez sur **Ouvrir depuis la clé USB** (ou **Ouvrir le XML** pour un export rekordbox Library XML) et choisissez la **Playlist**.
3. La première fois seulement, cliquez sur **Installer les outils de préparation**. C'est un téléchargement unique d'environ 1,5 Go, qui demande une connexion internet une seule fois.
4. Cliquez sur **Préparer les stems**. L'application affiche une estimation de la durée. Gardez l'ordinateur branché et empêchez sa mise en veille jusqu'à la fin de la playlist.

Chaque morceau reçoit un fichier de stems dans `RX3_STEMS` sur la clé, avec ses formes d'onde Blue, RGB et 3Band. Les morceaux déjà préparés sont conservés : relancer **Préparer les stems** n'ajoute que ce qui manque. Vous pouvez donc compléter la playlist et relancer.

> [!TIP]
> Commencez par une courte playlist sur une clé de test, et essayez-la chez vous avant votre première date avec les stems.

## Vérifier le résultat

<p align="center"><img src="../../images/guides/fr/app-stems-preview.png" width="640" alt="La carte Prévisualisation : la forme d'onde d'un morceau avec les boutons Original, INST, VOCAL et DRUMS et un bouton de lecture."></p>

Dans **Prévisualisation**, choisissez un morceau, lancez la lecture et activez ou coupez **INST**, **VOCAL** et **DRUMS**. Cliquez sur la forme d'onde pour aller au refrain ou au drop. Écoutez s'il reste de la voix dans l'instru ou si un kick arrive en retard. La séparation est bonne, pas parfaite, et certains morceaux se séparent mieux que d'autres.

Vérifiez ensuite que le module **Stems** est activé dans **Modules** (il l'est par défaut) et installez le mod depuis **Installer le mod**.

## Sur le RX3

<p align="center"><img src="../../images/deck-stems.png" width="720" alt="L'écran du RX3 avec STEMS ouvert : sur le deck 1, VOCAL est coupé et gris, INST et DRUMS jouent, chacun avec sa forme d'onde. Sur le deck 2, les trois parties jouent."></p>

| Pour | Faites |
| --- | --- |
| Ouvrir les stems | Touchez **STEMS** sur l'écran (à la place de GRID). |
| Couper ou rétablir une partie | Touchez **VOCAL**, **INST** ou **DRUMS**. Un bouton gris est coupé. |
| Voir où joue une partie | Regardez sous son bouton : le morceau entier tel que cette partie le joue, avec la position du deck. |
| Doser une partie | Maintenez le bouton un instant, puis glissez vers la gauche ou la droite. Le bouton se remplit et affiche le niveau en pour cent. |
| Utiliser les pads | Maintenez **SHIFT** et appuyez sur **SLIP LOOP** : STEMS s'ouvre et, sur cette platine, le pad **1** est VOCAL (vert), le **2** INST (rouge), le **3** DRUMS (bleu). |
| Retrouver vos pads | Appuyez sur un bouton de mode de pad, ou fermez STEMS. **SLIP LOOP** seul ramène ses huit boucles. |
| Sortir une partie en écho | Appuyez sur le pad du dessous, de **5** à **7**. La partie est coupée et son dernier temps se répète quatre fois, de plus en plus bas. Le même pad, ou celui du dessus, la rétablit. Pour garder seulement les pads 1 à 3, réglez **Pads des stems** dans l'app (Modules, Stems), ou **STEM PADS** sur **CUT 1-3** dans **MENU (UTILITY)**, puis rebranchez la clé. |
| Doser les parties avec les boutons d'EQ | Touchez **EQ** dans l'onglet STEMS, ou appuyez sur le pad **4** : il passe sur STEMS et, sur cette platine, **HI** devient VOCAL, **MID** INST et **LOW** DRUMS. Au centre, la partie joue telle quelle ; à fond à gauche, elle se tait ; à fond à droite, elle est deux fois plus forte. Touchez de nouveau pour retrouver l'EQ. **EQ KNOBS** dans **MENU (UTILITY)** change les deux platines et reste réglé pour le prochain set. |
| Fermer le panneau | Touchez de nouveau **STEMS**, ou appuyez sur un bouton de mode de pad. Vos coupures restent en place. Tant que les pads de l'autre platine sont sur STEMS, le panneau reste pour elle. |

- Un bouton fait toujours ce qu'il montre. Au changement, les parties ou l'EQ vont là où sont les boutons : mettez-les d'abord au centre si rien ne doit changer.
- Un bouton sans partie à doser reste un EQ : **LOW** sur un morceau sans DRUMS, les trois sur un morceau sans stems ou sur une voie réglée sur une autre entrée.
- La forme d'onde suit les parties actives : coupez la batterie et ses crêtes disparaissent de la forme d'onde.
- Charger un nouveau morceau rétablit les trois parties à plein niveau.
- Un morceau sans stems affiche **NO STEMS** et se joue normalement. Morceaux préparés et morceaux ordinaires peuvent cohabiter sur la même clé.

## En cas de souci

| Vous voyez | Ce que ça veut dire |
| --- | --- |
| **NO STEMS** | Le morceau n'a pas été préparé, ou ce n'est pas le fichier qui a été préparé. Préparez-le dans l'application. |
| **STEMS ERR** | Les stems n'ont pas pu être chargés. Le morceau lui-même se joue normalement. Les deux decks partagent la mémoire des stems : un long morceau sur l'autre deck peut empêcher le chargement du second. Un fichier de stems abîmé est aussi refusé : préparez de nouveau le morceau. |
| L'application refuse un morceau | Il est trop long pour le RX3 : environ 25 minutes avec la batterie, environ 31 minutes avec la voix seule. Utilisez un edit plus court. |

Les stems préparés avec une ancienne version de l'application ne sont pas à refaire. Le prochain lancement de **Préparer les stems** les met à niveau en VOCAL, DRUMS et INST.

La case **Générer aussi des stems compatibles OverCue** concerne les DJ qui jouent aussi sur des CDJ-3000 modifiés avec OverCue. Elle est expérimentale et demande plus de place sur la clé. Sinon, laissez-la décochée.
