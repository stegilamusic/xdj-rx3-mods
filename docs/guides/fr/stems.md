<!-- SPDX-License-Identifier: MPL-2.0 -->
# Stems

[English](../en/stems.md) | [Tous les guides](../README.md)

**Ce guide est pour vous si** vous voulez couper la voix pour un passage acapella, retirer la batterie pour un break ou faire monter l'instru sous une voix. Tout se fait sur le RX3, sans ordinateur dans la cabine.

Chaque morceau préparé a trois parties : **VOCAL**, **DRUMS** et **INST** (tout le reste, basse comprise). Votre ordinateur les sépare avant le set. Le RX3 se contente de les jouer.

## Avant le set : préparer les morceaux

Il vous faut [RX3 Toolkit](https://github.com/stegilamusic/xdj-rx3-toolkit), en anglais et en italien, avec le dossier de votre musique déjà choisi.

<p align="center"><img src="../../images/guides/app-stems-prepare.png" width="720" alt="La page Stems de RX3 Toolkit : This computer ou LALAL.AI, l'outil prêt à séparer, les morceaux sans voix ou sans batterie, et la clé USB avec 3 morceaux sur 12 déjà faits et un bouton Copy pour 6 autres."></p>

1. Ouvrez **Stems** et choisissez ce qui sépare vos morceaux :
   - **This computer** est gratuit et vos morceaux restent chez vous. La première fois seulement, cliquez sur **Download and set up** : environ 3,5 Go avec une carte NVIDIA, moins sans.
   - **LALAL.AI** utilise les minutes de votre propre compte.
2. Trouvez un morceau et cliquez sur ses étiquettes grises : **VOCAL** ou **INST** crée la voix et l'instru, **DRUMS** la batterie. Une étiquette prend sa couleur quand cette partie est prête. Le fichier pour le RX3 se prépare tout seul.
3. Exportez votre playlist depuis rekordbox sur la clé USB et fermez rekordbox.
4. À côté de **USB drive**, choisissez la clé. La page indique combien de ses morceaux y ont déjà leurs stems. Cliquez sur **Copy** pour ajouter ceux qui sont prêts.

Si vous utilisez l'application LALAL.AI, faites glisser **without vocals** ou **without drums** de la page vers sa fenêtre : elle prend tous les morceaux à qui il manque cette partie. **Import stems from LALAL.AI** récupère ensuite le résultat.

Chaque morceau reçoit un fichier de stems dans `RX3_STEMS` sur la clé, avec ses formes d'onde Blue, RGB et 3Band. Les morceaux déjà présents sont conservés : vous pouvez compléter la playlist et copier de nouveau.

> [!TIP]
> Commencez par une courte playlist sur une clé de test, et essayez-la chez vous avant votre première date avec les stems.

## Vérifier le résultat

<p align="center"><img src="../../images/guides/app-stems-preview.png" width="720" alt="L'aperçu d'un morceau : un bouton de lecture, Original ou Stems, les boutons Vocals, Instrumental et Drums, et la forme d'onde."></p>

Cliquez sur le bouton en forme d'onde, sur la pochette d'un morceau, pour l'écouter avec ses stems. Lancez la lecture et activez ou coupez **Vocals**, **Instrumental** et **Drums**. **Original** revient au morceau de départ. Cliquez sur la forme d'onde pour aller au refrain ou au drop. Écoutez s'il reste de la voix dans l'instru ou si un kick arrive en retard. La séparation est bonne, pas parfaite, et certains morceaux se séparent mieux que d'autres.

Ouvrez ensuite **Mod**, vérifiez que le module **Stems** est activé (il l'est par défaut) et installez le mod depuis **Install the mod**.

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
| Sortir une partie en écho | Appuyez sur le pad du dessous, de **5** à **7**. La partie est coupée et son dernier temps se répète quatre fois, de plus en plus bas. Le même pad, ou celui du dessus, la rétablit. Pour garder seulement les pads 1 à 3, réglez-le dans l'app (Mod, Modules, Stems), ou **STEM PADS** sur **CUT 1-3** dans **MENU (UTILITY)**, puis rebranchez la clé. |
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

Les fichiers de stems faits avec XDJ-RX3 Toolkit fonctionnent aussi : inutile de les refaire.
