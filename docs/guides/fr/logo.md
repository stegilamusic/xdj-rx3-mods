<!-- SPDX-License-Identifier: MPL-2.0 -->
# Logo

[English](../en/logo.md) | [Tous les guides](../README.md)

**Ce guide est pour vous si** vous êtes résident, collectif ou lieu et voulez votre nom au centre de l'écran du RX3. Il remplace le logo d'origine, pour le public, les photos et le stream.

<p align="center"><img src="../../images/guides/deck-logo.png" width="720" alt="L'écran principal du RX3, decks vides, avec un logo SNOOZE orange au centre."></p>

## Le préparer dans l'application

<p align="center"><img src="../../images/guides/app-logo.png" width="720" alt="La page Logo de RX3 Toolkit : un aperçu de l'écran du RX3 avec le logo SNOOZE, et le panneau Framing avec Area, Zoom, Show the whole image, Fill the area and crop, Recentre et Dark screen ou Light screen."></p>

1. Dans [RX3 Toolkit](https://github.com/stegilamusic/xdj-rx3-toolkit), en anglais et en italien, ouvrez **Mod**, puis **Logo**, et cliquez sur **Choose an image** (PNG, JPEG ou WebP). Le module **Logo** s'active tout seul.
2. Cadrez-le dans l'aperçu : faites glisser le logo pour le déplacer et réglez sa taille avec **Zoom**. Choisissez **Show the whole image** (l'image entière) ou **Fill the area and crop** (remplir la zone en recadrant), et cliquez sur **Recentre** pour repartir de zéro. **Area** choisit entre le centre de l'écran et toute sa largeur.
3. Cliquez sur **Light screen** pour le voir avec le thème clair. **Invert greys on a light screen** assombrit les parties blanches et grises pour que le logo reste lisible.
4. Ouvrez **Install the mod** et installez : le logo part sur la clé avec le mod.

## Obtenir un rendu propre

- Partez de la plus grande version nette de votre visuel : il se réduit bien, il s'agrandit mal.
- Un fond transparent donne le meilleur résultat : l'écran apparaît autour du logo, sans cadre.
- Un visuel très sombre disparaît sur l'écran sombre. L'application vous prévient avant l'installation.

## Si le logo d'origine reste affiché

Le RX3 lit le logo une seule fois, au démarrage du mod. Si vous avez remplacé l'image sur une clé déjà branchée, le mod redémarre la platine de lui-même pour la prendre en compte. Si le logo d'origine reste affiché, l'image a été refusée : activez **Troubleshooting report** dans **Modules**, réinstallez, et lisez la raison dans `RX3_RUNTIME/session.txt` sur la clé.
