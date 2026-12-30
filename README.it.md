<!-- SPDX-License-Identifier: MPL-2.0 -->
<div align="center">

<img src="packaging/icon.svg" width="112" alt="">

# XDJ-RX3 Mods

**Stems, browser a colonne e tema chiaro per l'XDJ-RX3, nello stile della mod per l'XDJ-AZ**

![Firmware XDJ-RX3 1.19 e 1.20](https://img.shields.io/badge/XDJ--RX3%20firmware-1.19%20%7C%201.20-blue)
[![Basata su XDJ-RX3 Toolkit 1.1.1](https://img.shields.io/badge/basata%20su-XDJ--RX3%20Toolkit%201.1.1-ff5c00)](https://github.com/Tratosca/rx3-toolkit)
[![Licenza MPL-2.0](https://img.shields.io/badge/licenza-MPL--2.0-green)](LICENSE)

[Novità](#cosa-cambia) · [Funzioni](#funzioni) · [Installazione](#installazione) · [Sull'RX3](#sullrx3) · [Tornare all'originale](#tornare-alloriginale) · [Come funziona](#come-funziona) · [Sicurezza](#sicurezza) · [Domande](#domande) · [Codice](#codice) · [Sviluppo](#sviluppo)

[English](README.md) · **Italiano** · [Français](README.fr.md)

<img src="docs/images/deck-overview.png" width="860" alt="Quattro schermate dell'RX3: il pannello STEMS e la lista di BROWSE, ognuno con il tema scuro e con quello chiaro.">

</div>

> [!CAUTION]
> È una mod non ufficiale e può mandare in crash il lettore. Questa versione ha girato solo nell'emulatore, con il firmware 1.20. Le precedenti sono state provate su un XDJ-RX3 vero, e una volta l'audio è sparito mentre i deck continuavano a suonare: la causa non è ancora nota. Provala prima a casa. **La usi a tuo rischio.**

La mod parte dalla tua chiavetta rekordbox e gira nella memoria del lettore. Non modifica il firmware e non scrive nulla sull'RX3. Se lo riaccendi senza la chiavetta, torna originale.

Il modo più semplice per metterla su una chiavetta è [RX3 Toolkit](https://github.com/stegilamusic/xdj-rx3-toolkit), l'app per computer che prepara anche gli stems.

È costruita su [XDJ-RX3 Toolkit](https://github.com/Tratosca/rx3-toolkit) di Tratosca. L'aspetto segue [AZ-MODS](https://github.com/Kyle-Hosman/xdj-az-mods) di Kyle Hosman, ridisegnato per l'RX3 con codice proprio.

## Cosa cambia

Rispetto a XDJ-RX3 Toolkit 1.1.1:

| | Prima | Qui |
|:--|:--|:--|
| **Pannello STEMS** | Tre grandi pulsanti colorati | Pulsanti sottili nel colore di ogni parte. Sotto, tutto il brano come lo suona quella parte, con la posizione del deck |
| **Ordine delle parti** | INST, VOCAL, DRUMS | VOCAL, INST, DRUMS, sullo schermo e sui pad |
| **Forma d'onda del deck** | Segue le parti con i colori soliti, solo se il file degli stems contiene le onde | Una parte da sola dà alla forma d'onda la sua forma e un colore a tinta unita, con qualsiasi file di stems. Se tagli tutto diventa grigia |
| **BROWSE** | Una terza colonna accanto alle due originali | Lista a colonne con intestazioni, numero di brani, tonalità sempre in fondo e un segno sui brani con gli stems |
| **Tema chiaro** | Pannelli chiari, forma d'onda scura | Tutte le schermate diventano chiare, forma d'onda compresa |
| **Sfondo delle onde** | Sfumato | Tinta unita, sia nel tema chiaro sia in quello scuro |
| **Carico sul lettore** | Tagliare una parte su due deck poteva far gracchiare l'audio | Tagliare una parte richiede circa un decimo del tempo |

Sono corretti anche diversi errori, tra cui un crash caricando da BROWSE e un avvio con tutte le icone mancanti. L'elenco completo è nel [changelog](CHANGELOG.md), in inglese.

## Funzioni

| Mod | Cosa fa |
|:--|:--|
| [**Stems**](#stems) | VOCAL, INST e DRUMS sullo schermo e sui pad, con una forma d'onda per ogni parte |
| [**BROWSE a colonne**](#browse) | Titolo, artista, una colonna a scelta e la tonalità, ordinabili con un tocco |
| [**Tema chiaro**](#tema-chiaro) | Schermo chiaro per ambienti luminosi, forma d'onda compresa |
| [**Mix in tonalità**](#mix-in-tonalità) | Key Shift, Key Sync, Enhanced Key Match e Heard key |
| [**Samples**](#samples) | Otto suoni tuoi sui pad |
| [**Beat Jump**](#beat-jump) | Salti di 32 beat, senza attese tra uno e l'altro |
| [**Schermo ed extra**](#schermo-ed-extra) | Logo, titoli nascosti, FX FREQUENCY, Now playing e TOUCH CUE |
| [**Menu RX3 TOOLKIT**](#menu-rx3-toolkit) | Ogni mod ON o OFF con le sue impostazioni, direttamente sul lettore |

### Stems

Ogni brano preparato ha **VOCAL**, **INST** (tutto il resto, basso compreso) e **DRUMS**. La separazione la fa il computer prima del set.

<p align="center"><img src="docs/images/deck-stems.png" width="800" alt="Lo schermo dell'RX3 con il pannello STEMS aperto e le onde 3Band: sul deck 1 VOCAL è tagliato e grigio mentre INST e DRUMS suonano. Sul deck 2 suonano tutte e tre le parti."></p>

- Tocca **STEMS** sullo schermo. Tocca una parte per tagliarla, toccala di nuovo per riportarla. Tienila premuta e trascina per regolarne il livello.
- Una parte tagliata diventa grigia ma conserva la sua onda, così vedi cosa torna.
- Se suoni una parte sola, la forma d'onda del deck prende la sua forma e un colore a tinta unita: verde per la voce, rosso per la strumentale, blu per la batteria.
- **SHIFT + SLIP LOOP** apre STEMS e le dà i pad di quel deck: **1** VOCAL (verde), **2** INST (rosso), **3** DRUMS (blu). Un qualsiasi tasto PAD MODE li restituisce, e SLIP LOOP da solo tiene i suoi otto loop.
- **Echo out**: il pad sotto ogni parte, da **5** a **7**, la toglie con un eco di un beat che sfuma a tempo. Per riportarla premi di nuovo lo stesso pad, o quello sopra. Se vuoi solo i pad da 1 a 3, imposta **STEM PADS** su **CUT 1-3** in **MENU (UTILITY)**.
- **EQ o volumi degli stems**: **HI**, **MID** e **LOW** possono regolare VOCAL, INST e DRUMS invece dell'EQ. Al centro suona il brano originale, tutto a sinistra la parte tace, tutto a destra suona al doppio. Tocca **EQ** nella sezione STEMS, o premi il pad **4**, per cambiare quel deck. **EQ KNOBS** in **MENU (UTILITY)** li cambia tutti e due. Una manopola che non ha una parte da muovere resta un EQ: **LOW** se il brano non ha DRUMS, tutte e tre se non ha stems.

<p align="center"><img src="docs/images/deck-stems-eq.png" width="640" alt="Sul deck 1 le manopole dell'EQ regolano gli stems: la cella EQ dice STEMS ed è accesa, VOCAL suona al 52 per cento e DRUMS al 148. Sul deck 2 la cella dice CLASSIC."></p>

- Un brano senza stems mostra **NO STEMS** e tiene i suoi pad normali. Se gli stems non si possono caricare compare **STEMS ERR** e il brano suona normalmente.

<p align="center"><img src="docs/images/deck-stems-alone.png" width="640" alt="Il deck 1 suona solo la voce e la sua onda è verde. Il deck 2 suona solo la batteria e la sua onda è blu. Le parti tagliate sono grigie."></p>

[Guida agli stems](docs/guides/en/stems.md) (in inglese)

### BROWSE

La lista dei brani è a colonne, con la tonalità sempre in vista.

<p align="center"><img src="docs/images/deck-browse.png" width="640" alt="La lista dei brani a colonne: Preview, Track con il numero di brani, Artist, BPM e Key. Tre barrette segnano i brani con gli stems."></p>

- **Terza colonna a scelta**: BPM, artista, durata o valutazione. La tonalità ha una colonna sua in fondo, con il nome della nota: Am, F#m, Bb.
- **Tocca un'intestazione per ordinare**, toccala ancora per invertire. Quella attiva diventa blu. `#` riporta l'ordine della playlist.
- Il numero dopo **Track** dice quanti brani ci sono nella lista.
- Tre barrette, verde, rossa e blu, segnano i brani che hanno gli stems sulla chiavetta.
- Con **Enhanced Key Match** i colori confrontano ogni brano con il deck MASTER.
- **Ricerca senza accenti** *(facoltativa)*: "NINO" trova "NIÑO".

[Guida a BROWSE](docs/guides/en/browse.md) (in inglese)

### Tema chiaro

Uno schermo chiaro che si legge bene negli ambienti luminosi e all'aperto. Diventano chiare anche le forme d'onda, le liste e UTILITY, in Blue, RGB e 3Band.

<p align="center"><img src="docs/images/deck-stems-light.png" width="640" alt="La schermata principale con il tema chiaro, due brani in play, le onde 3Band e il pannello STEMS aperto su entrambi i deck."></p>

<p align="center"><img src="docs/images/deck-browse-light.png" width="640" alt="La lista dei brani con il tema chiaro e le anteprime 3Band."></p>

L'RX3 parte sempre con il tema scuro. **SHIFT + SHORTCUT** passa da scuro a chiaro in qualsiasi momento, e così **DISPLAY MODE** in UTILITY. I colori di brani, stems e cue mantengono il loro significato.

### Mix in tonalità

<p align="center"><img src="docs/images/deck-key.png" width="640" alt="Il pannello KEY sui due deck: -1, la tonalità attuale, accesa, con lo spostamento sotto, e +1. Sul deck che non è MASTER, KEY SYNC. Sotto ogni pulsante, la tonalità di arrivo."></p>

- **Key Shift**: tocca **KEY**, poi **-1** o **+1** per spostare il deck di un semitono, fino a 12 per parte. Sotto ogni pulsante leggi la tonalità di arrivo, con il nome della nota: Am, F#m, Bb. Toccando la tonalità al centro torni all'originale.
- **Con i pad**: **SHIFT + BEAT JUMP** apre KEY e le dà i pad di quel deck: **1** è -1, **2** la tonalità originale, **3** è +1 e **4** KEY SYNC. Un qualsiasi tasto PAD MODE li restituisce, e BEAT JUMP da solo tiene i suoi salti.
- **Key Sync**: sul deck che non è MASTER, il pulsante **KEY SYNC** propone lo spostamento più piccolo che lo mette in tonalità con il MASTER.
- **Enhanced Key Match** *(sperimentale)*: BROWSE segna altri spostamenti possibili, per esempio gli Energy Boost sulla ruota Camelot.
- **Heard key** *(facoltativa)*: con MASTER TEMPO spento, il deck mostra la tonalità che senti davvero mentre muovi il fader del TEMPO.

[Guida al mix in tonalità](docs/guides/en/harmonic-mixing.md) (in inglese)

### Samples

<p align="center"><img src="docs/images/deck-samples.png" width="640" alt="Il pannello SAMPLES aperto: una barra regola il volume del banco, indicato come VOL 50."></p>

- Fino a otto suoni tuoi sui pad, di otto secondi ciascuno.
- Ogni pad ha modo (una volta, finché premi, loop o play/stop), livello e colore propri.
- Tocca **SAMPLES** per mettere i pad sui samples. Trascina la barra per il volume del banco, tocca **VOL** per tornare al livello iniziale.
- Suonano fino a quattro suoni insieme sui due deck. Il banco si prepara nell'app per computer.

[Guida ai samples](docs/guides/en/samples.md) (in inglese)

### Beat Jump

- **Salti di 32 beat**: in BEAT JUMP il pad **7** salta indietro di 32 beat e il pad **8** avanti di 32, al posto di 8.
- **Beat Jump immediato**: premendo più volte i salti partono subito, senza aspettare il passo quantizzato successivo.

### Schermo ed extra

Tutti facoltativi, tutti spenti finché non li scegli:

| | |
|:--|:--|
| **Logo** | La tua immagine sulla schermata principale ([guida](docs/guides/en/logo.md)) |
| **Asshole mode** | Tocca l'occhio accanto al titolo di un deck per nasconderlo o mostrarlo |
| **FX FREQUENCY** | Sceglie su quali bande lavora il BEAT FX. I tasti SPACE, DUB ECHO e SWEEP diventano LOW, MID e HIGH ([guida](docs/guides/en/fx-frequency.md)) |
| **Now playing** | Manda titolo, BPM, tempo e stato on-air di ogni deck a un computer sulla porta USB-B posteriore ([guida](docs/guides/en/now-playing.md)) |
| **TOUCH CUE** | Con NEEDLE LOCK attivo, tocca la forma d'onda di un deck in play per ascoltare quel punto in cuffia ([guida](docs/guides/en/touch-cue.md)) |

### Quando qualcosa non va

**Troubleshooting report** *(facoltativo)* salva cosa ha fatto ogni mod in `RX3_RUNTIME/session.txt` sulla chiavetta. Tienilo spento nei set e accendilo per capire un problema.

### Menu RX3 TOOLKIT

<p align="center"><img src="docs/images/deck-menu.png" width="640" alt="UTILITY sulle mod: ognuna è ON, con le regole Energy Boost, l'intervallo e il modo di Key Sync e la terza colonna su BPM."></p>

Tieni premuto **MENU (UTILITY)** e scorri fino in fondo. **RX3 TOOLKIT** mostra la versione e poi ogni mod della chiavetta, **ON** o **OFF**, con le sue impostazioni.

- Premi il selettore rotativo su una riga per cambiarla. Le impostazioni di Key Sync ed Energy Boost valgono subito.
- Accendere o spegnere una mod, cambiare la terza colonna o i pad degli stems mostra **AFTER REPLUG**: vale quando riattacchi la chiavetta, e questo [ferma la musica](#sullrx3).
- Le scelte restano salvate sulla chiavetta.

## Installazione

Servono un XDJ-RX3 con firmware **1.19 o 1.20**, una chiavetta rekordbox (FAT32 o exFAT) e un computer. Comincia con una chiavetta di riserva e una playlist corta.

### 1. Controlla il firmware

Accendi l'RX3 senza chiavetta, tieni premuto **MENU (UTILITY)** e scorri fino alla versione. Se non è **1.19** o **1.20** fermati e aggiorna ([pagina del firmware AlphaTheta](https://support.alphatheta.com/en-US/articles/5097637194137?product=4416587179673)).

### 2. Prepara gli stems *(facoltativo)*

Usa [RX3 Toolkit](https://github.com/stegilamusic/xdj-rx3-toolkit), l'app per computer fatta per questa mod, per Windows, macOS e Linux. Funzionano anche gli stems fatti con XDJ-RX3 Toolkit.

<p align="center"><img src="docs/images/app-stems.png" width="800" alt="La pagina Stems di RX3 Toolkit: la scelta tra questo computer e LALAL.AI, i brani ancora senza stems, la chiavetta con il pulsante Copy e i brani con una targhetta per ogni stem."></p>

1. Esporta una playlist da rekordbox alla chiavetta e chiudi rekordbox.
2. Apri l'app, scegli la cartella della tua musica e apri **Stems**. Separa i brani su questo computer, gratis, oppure con il tuo account LALAL.AI.
3. Scegli la chiavetta e premi **Copia**. Ogni brano ha un file in `RX3_STEMS`.

Anche i banchi di samples e il logo si preparano con quell'app, in **Mod**.

### 3. Metti la mod sulla chiavetta

In RX3 Toolkit apri **Mod**, scegli la chiavetta e i moduli, poi apri **Install the mod**. La prima volta leggi e accetta i termini, così l'app può ottenere la chiave di cifratura che le serve. Espelli la chiavetta in modo corretto.

Puoi anche costruire la mod da questo repository, su Linux, macOS o WSL, e copiare `build/autoexec.bin` nella cartella principale della chiavetta:

```sh
make autoexec KEY=/percorso/di/aes256.key FIRMWARE=1.20 \
    MODULES="stems browse-columns theme-white keyshift beatjump-32bars beatjump-no-quantize decoder-sleep"
```

Cosa serve è in [Sviluppo](#sviluppo). Senza `MODULES` ottieni le mod attive di base. La chiave la fornisci tu e non va mai messa in questo repository.

```text
Chiavetta/
├── autoexec.bin    la mod; se rinomini o cancelli questo file la mod non parte
├── Contents/       la tua musica
├── PIONEER/        la tua libreria rekordbox
├── RX3_RUNTIME/    samples e impostazioni
└── RX3_STEMS/      un file per ogni brano preparato
```

## Sull'RX3

> [!CAUTION]
> **Quando attacchi la chiavetta con la mod il lettore si riavvia. La musica si ferma e i due deck si svuotano.**
> Non farlo mai durante un set. Attaccala prima di suonare.

1. Accendi l'RX3 **senza** la chiavetta e aspetta che sia pronto.
2. Attacca la chiavetta e lasciala inserita mentre il lettore si riavvia. In alto compare una riga breve che conferma la mod.
3. Carica un brano, controlla che suoni normalmente, poi prova una funzione alla volta sui due deck.

## Tornare all'originale

1. Ferma la musica.
2. Spegni l'RX3.
3. Togli la chiavetta.
4. Riaccendi.

Togliere la chiavetta a lettore acceso non ferma la mod: va spento.

## Come funziona

- **È la chiavetta ad avviare la mod.** A ogni inserimento il lettore cerca un file di manutenzione. Quel file è `autoexec.bin` e contiene le mod.
- **Il lettore si riavvia una volta.** Torna dopo pochi secondi con le mod caricate in memoria. Il suo software resta com'era.
- **Ogni mod è separata.** Le scegli quando costruisci il file e le accendi o spegni sul lettore.
- **Gli stems si fanno sul computer.** L'RX3 li carica e li miscela nel suo percorso audio: tempo, tonalità e scratch funzionano come sul brano intero.
- **Qui non c'è nulla del lettore.** Niente firmware, niente chiave, niente file del produttore. Vedi la [posizione legale](LEGAL.md) (in inglese).

## Sicurezza

- **Attaccare la chiavetta ferma la musica.** Fallo prima di suonare.
- **SHIFT tiene il lettore originale.** Tienilo premuto su un deck mentre attacchi la chiavetta.
- **I crash sono contenuti.** Il lettore si riavvia da solo. Al secondo crash in dieci minuti riparte senza le mod, al terzo resta fermo: spegni, togli la chiavetta e riaccendi.
- **Porta sempre una chiavetta rekordbox senza mod.**
- Una mod non ufficiale può incidere sulla garanzia. Dei diritti sulla musica che prepari e suoni rispondi tu.

## Domande

<details>
<summary><b>È un firmware modificato?</b></summary>

No. La chiavetta avvia una mod che gira in memoria. Sull'RX3 non viene scritto nulla.

</details>

<details>
<summary><b>Devo rifare gli stems che ho già?</b></summary>

No. I file `.rx3stem` fatti con XDJ-RX3 Toolkit funzionano anche qui, compresi quelli preparati senza forme d'onda.

</details>

<details>
<summary><b>Perché compare STEMS ERR?</b></summary>

Gli stems di quel brano non si possono caricare. I due deck si dividono la memoria, quindi con un brano lungo già caricato sull'altro deck può mancare lo spazio. Viene rifiutato anche un file rovinato o che non corrisponde più al brano: preparalo di nuovo.

</details>

<details>
<summary><b>Ho reinstallato e una mod è ancora OFF. Perché?</b></summary>

Una mod spenta nel menu RX3 TOOLKIT resta spenta su quella chiavetta finché non la riaccendi lì.

</details>

<details>
<summary><b>Come torno a usare la chiavetta senza mod?</b></summary>

Cancella `autoexec.bin`. Musica, stems e samples restano.

</details>

<details>
<summary><b>E se aggiorno il firmware dell'RX3?</b></summary>

Controlla prima che la versione sia tra quelle supportate. Avvia una volta senza chiavetta, poi installa di nuovo la mod per quella versione.

</details>

Altre risposte nel [README in inglese](README.md#faq).

## Codice

| Percorso | Cosa contiene |
|:--|:--|
| [`mod/modules/stems/`](mod/modules/stems) | Stems: caricamento, mix, pannello, pad e forma d'onda |
| [`mod/modules/browse-columns/`](mod/modules/browse-columns) | La lista di BROWSE a colonne |
| [`mod/modules/theme-white/`](mod/modules/theme-white) | Il tema chiaro |
| [`mod/modules/core/`](mod/modules/core) | La parte comune: schermo, testi, immagini, pad, audio |
| [`mod/modules/`](mod/modules) | Le altre mod, una cartella ciascuna con il suo README |
| [`app/`](app) | Il codice che costruisce `autoexec.bin` e prepara gli stems, con le pagine che RX3 Toolkit mostra in **Mod** |
| [`scripts/emulator/`](scripts/emulator) | Per provare la mod nell'emulatore, con una chiavetta inventata |
| [`tests/`](tests) | I test: non servono né il lettore né la chiave |

Il punto del lavoro e come riprenderlo sono in [`CLAUDE.md`](CLAUDE.md). Le regole per scrivere un modulo sono in [`CONTRIBUTING.md`](CONTRIBUTING.md), in inglese.

## Sviluppo

Su Ubuntu, anche dentro WSL:

```sh
sudo apt install clang lld make python3 python3-venv
python3 -m venv .venv && . .venv/bin/activate
python -m pip install -r requirements.txt
make hook
```

`make hook` compila le mod per il lettore. `make test` esegue i test, e alcuni richiedono anche Node, FFmpeg e `file`. `make app` apre quelle pagine da sole, senza RX3 Toolkit.

**Senza un RX3**: l'[emulatore dell'XDJ-RX3](https://github.com/stegilamusic/xdj-rx3-emu) fa girare il software vero del lettore. [`scripts/emulator`](scripts/emulator) mette la mod su una copia di prova e comanda lo schermo da uno script. Le schermate del lettore in questa pagina sono fatte così, con brani inventati.

**Aggiornamenti dell'originale**: la storia di XDJ-RX3 Toolkit è tutta qui, quindi si uniscono normalmente.

```sh
git remote add upstream https://github.com/Tratosca/rx3-toolkit
git fetch upstream --tags
git merge upstream/main
```

## Gli altri progetti

| | |
|:--|:--|
| **[RX3 Toolkit](https://github.com/stegilamusic/xdj-rx3-toolkit)** | L'app per computer: la tua libreria musicale, gli stems e questa mod su una chiavetta |
| **[XDJ-RX3 Emulator](https://github.com/stegilamusic/xdj-rx3-emu)** | Fa girare il firmware originale sul computer, con tutta la console disegnata attorno |

## Crediti e licenza

- **[XDJ-RX3 Toolkit](https://github.com/Tratosca/rx3-toolkit)** di Tratosca: la mod su cui è costruita questa.
- **[AZ-MODS](https://github.com/Kyle-Hosman/xdj-az-mods)** di Kyle Hosman: l'aspetto degli stems, del browser e del tema Day. Non ne sono stati presi né codice né immagini.

[Mozilla Public License 2.0](LICENSE), come l'originale. I programmi di terzi sono elencati in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md). Chiavi, software del produttore e musica non sono inclusi.

Pioneer DJ, AlphaTheta, rekordbox e XDJ-RX3 sono marchi dei rispettivi proprietari, citati solo per indicare i prodotti compatibili. Questo progetto non è legato a loro.
