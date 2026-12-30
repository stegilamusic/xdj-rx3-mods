<!-- SPDX-License-Identifier: MPL-2.0 -->
# Samples

[English](../en/samples.md) | [Tous les guides](../README.md)

**Ce guide est pour vous si** vous voulez votre corne de brume, votre rewind, vos vocal chops, vos jingles ou vos identifiants de station sur les pads. Pas besoin de sampler ni d'ordinateur à côté du RX3.

Une banque contient jusqu'à huit sons de huit secondes maximum, un par pad. Vous la construisez dans l'application, vous l'essayez, puis vous l'enregistrez sur la clé USB.

## Construire la banque dans l'application

<p align="center"><img src="../../images/guides/app-samples-bank.png" width="720" alt="Le haut de la page Samples : la banque Friday-set, active et enregistrée sur la clé USB, son nom, Create a bank et Delete bank, et le bouton Save to USB drive en haut à droite."></p>

1. Dans [RX3 Toolkit](https://github.com/stegilamusic/xdj-rx3-toolkit), en anglais et en italien, ouvrez **Mod**, puis **Samples**. Nommez la banque, ou cliquez sur **Create a bank** pour en garder une par date ou par style.
2. Restez sur **Edit pads**, cliquez sur un pad et ajoutez un fichier son.

<p align="center"><img src="../../images/guides/app-samples-pads.png" width="720" alt="Edit pads : huit pads colorés (Air horn, Rewind, Vocal chop...), chacun avec sa forme d'onde, et les réglages du Pad 1 : début et durée, écoute, les quatre modes de lecture, nom, couleur et niveau."></p>

3. Pour chaque pad, réglez **Start** et **Duration** (le début et la durée, huit secondes au plus), le niveau, la couleur du pad sur la platine, un nom et le mode de lecture (**Playback mode**) :

| Mode | Le pad |
| --- | --- |
| **Once** | lit le sample jusqu'au bout, même si vous le relâchez. |
| **While held** | ne joue que tant que vous le maintenez. |
| **Loop** | se répète jusqu'à ce que vous appuyiez de nouveau. |
| **Play/stop** | lit jusqu'au bout. Appuyez de nouveau pour l'arrêter avant. |

4. Passez à **Play pads** et jouez-les à la souris ou avec les touches 1 à 8 (Échap arrête tout). C'est ce qui se rapproche le plus de la platine avant de brancher la clé.
5. En option, sous les pads : **Volume when the bank loads**, le volume de la banque quand elle se charge, et **SHIFT stops every pad** pour avoir un bouton panique sur la platine.

Vos banques sont sauvegardées dans l'application au fil de l'eau. Rien n'arrive sur la clé tant que vous n'avez pas choisi la banque active avec **Set as active** et cliqué sur **Save to USB drive**. Une seule banque est active à la fois sur la platine.

Activez ensuite le module **Samples** dans **Modules** et installez le mod.

## Sur le RX3

<p align="center"><img src="../../images/deck-samples.png" width="720" alt="L'onglet SAMPLES ouvert sur le RX3 : une barre règle le volume de la banque, affiché VOL 50."></p>

| Pour | Faites |
| --- | --- |
| Passer les pads en samples | Touchez **SAMPLES** sur l'écran (à la place de STATUS). |
| Jouer un son | Appuyez sur son pad, sur l'un ou l'autre deck. |
| Régler le volume de la banque | Faites glisser la barre. Touchez **VOL** pour revenir au niveau de la banque. |
| Tout arrêter | Appuyez sur **SHIFT** seul, si **SHIFT stops every pad** est activé dans la banque. |
| Retrouver vos pads | Touchez de nouveau **SAMPLES**, ou appuyez sur HOT CUE, BEAT LOOP, SLIP LOOP ou BEAT JUMP. |

- Les sons continuent de jouer quand vous quittez le panneau. Pour arrêter une boucle, revenez sur SAMPLES et appuyez sur son pad.
- Jusqu'à quatre sons jouent en même temps sur les deux decks. Un cinquième appui est ignoré plutôt que de couper un son en cours.
- Vos hot cues ne sont pas touchés.
- Les samples passent par le master : le niveau master et le talkover du micro agissent sur eux comme sur la musique.
