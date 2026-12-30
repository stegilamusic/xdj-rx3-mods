# XDJ-RX3 Mods: punto del lavoro

Leggi questo file prima di riprendere. Rispondi in italiano, in breve.

## Cos'è

Una versione di [Tratosca/rx3-toolkit](https://github.com/Tratosca/rx3-toolkit) (base: `7d4d889`, dopo la 1.1.1) con stems, browser e tema chiaro nello stile di [Kyle-Hosman/xdj-az-mods](https://github.com/Kyle-Hosman/xdj-az-mods). Repository pubblico. L'app per computer è a parte: [RX3 Toolkit](https://github.com/stegilamusic/xdj-rx3-toolkit), che tiene una copia identica di questa cartella in `packages/app/resources/rx3-mods` e in `SOURCE.json` il commit da cui viene. Dopo ogni modifica qui, va riallineata. Tutto il lavoro nuovo sta nei commit dopo `7d4d889`:

```sh
git diff 7d4d889 --stat
```

Il firmware di riferimento è l'**1.20**.

## Fatto

- **Stems**: pannello con pulsanti sottili e onda di ogni parte, ordine VOCAL, INST, DRUMS. L'onda del deck prende forma e colore della parte che suona da sola. Taglio delle parti circa dieci volte più leggero.
- **BROWSE**: lista a colonne, numero di brani, tonalità sempre in fondo, tre barrette sui brani con gli stems, centrate in verticale.
- **Tema chiaro**: rifatto su tutte le schermate, onde comprese. Il lettore parte sempre in scuro (scelta del 28 dicembre 2026) e SHIFT + SHORTCUT lo cambia al volo. Sfondo delle onde a tinta unita in entrambi i temi.
- **Errori corretti**: elencati in `CHANGELOG.md` sotto `## Unreleased`.
- **Documentazione**: `README.md`, `README.it.md`, `README.fr.md`, guide, schermate del lettore con brani inventati e onde 3Band, in entrambi i temi, e schermate di RX3 Toolkit.

## Scelte da rispettare

- Sfondo delle onde a tinta unita, mai sfumato.
- Barrette degli stems nel browser centrate in verticale.
- Se suona una parte sola, l'onda ha il colore di quella parte, a tinta unita e uniforme (nessuna sfumatura per bassi, medi e alti): verde voce, rosso strumentale, blu batteria.
- Sulla schermata iniziale resta il logo rekordbox, nessun logo della mod.
- I pulsanti KEY sono come quelli di BEAT FX: alti, grandi uguali, in grigi neutri, senza colori Camelot e senza scala. Al centro la tonalità attuale sempre accesa con lo spostamento sotto, sui lati la tonalità di arrivo. Note classiche (Am, F#m, Bb), mai 8A o 12A, anche nella colonna KEY dell'elenco brani.
- SHIFT + BEAT JUMP apre KEY e le dà i pad: 1 = -1, 2 = originale, 3 = +1, 4 = KEY SYNC. BEAT JUMP da solo tiene i suoi salti.
- Nell'elenco i brani già suonati hanno lo stesso verde del brano sul deck, scritta e nota, mai il verde scuro del lettore: sul blu non si leggeva.
- Con tutti gli stems accesi suona la traccia originale, bit per bit: lo fissa `test_every_part_back_on_is_the_original_track_bit_for_bit`.
- Sotto i pad degli stems (1-3) ci sono quelli dell'echo out (5-7), attivi di serie.
- HI, MID e LOW sono l'EQ classico oppure i volumi di VOCAL, INST e DRUMS, a scelta (`rx3_stems_eq.h`): il pad 4 o la cella EQ di STEMS per un deck, EQ KNOBS in UTILITY per tutti e due. Al centro suona l'originale, bit per bit. Una manopola senza una parte da muovere resta un EQ. Si parte dall'EQ classico.
- Nel tema chiaro le scritte rosse non hanno nessun bordo attorno alle lettere, e gli avvisi del lettore si leggono: mai bianco su bianco.
- Una sola sezione STEMS, quella con le onde: la apre SHIFT + SLIP LOOP, che le dà i pad di quella piastra. SLIP LOOP da solo tiene i suoi loop e RELEASE FX i suoi effetti.
- BEAT FX e SAMPLES come STEMS e KEY: fondo in tinta unita, niente puntini, pulsanti in colori neutri e mai blu.
- Tutte le pagine dei pad hanno lo stesso titolo grigio con le righe sottili, anche BEAT LOOP 2 e BEAT JUMP 2. STEMS, KEY, SAMPLES e BEAT FX usano lo stesso grigio e lo stesso spessore.
- I riquadri DECK 1 e DECK 2 hanno sempre un bordo grigio chiuso su quattro lati, più chiaro sul deck in uso, e la linea sotto il nome è grigia, non blu. Lì resta solo un colore scelto apposta in rekordbox per la chiavetta. Sopra i titoli dei brani non c'è nessuna riga, né in HOME né nelle strisce sotto l'elenco, e nessuna sopra USB1 nell'angolo del browser: tolte su richiesta, non rimetterle. In HOME il blocco col titolo arriva fino al bordo, senza spazio vuoto.

## Da fare o da verificare

- Provata su un XDJ-RX3 vero, firmware 1.20, il 28 dicembre 2026 con la versione di quel giorno (commit "Continue the title block up to the frame of the strip"): oltre 25 minuti senza errori nei log, KEY mai fuori tempo, un file di stems caricato. Con quella successiva ("KEY in tall tiles and by pads, echo out under every stem"), lo stesso giorno, a un certo punto l'audio è sparito mentre i due deck suonavano ancora. La causa non è certa: nell'emulatore non si ripete. Da allora la mod ferma i valori impossibili prima del mixer (`rx3_dsp_repair`) e `mod.txt` dice dove si ferma il suono (`services/rx3_output.c`, tabella in `mod/modules/logging/README.md`): se ricapita, leggere quello. L'elenco dei controlli è in `CONTRIBUTING.md`, "Hardware acceptance".
- Nei test, `test_key_source`, `test_sample_banks`, `test_sample_drafts` e parte di `test_stems_unified` falliscono se mancano FFmpeg e `inflate64`: succede anche con l'originale.
- `make lint` (ruff, shellcheck, Vale) non è stato eseguito: i programmi non sono installati sul PC. I README e le guide potrebbero avere avvisi di Vale.
- Le pagine di `make app` si usano dentro RX3 Toolkit: aperte da sole non sono state riprovate.
- Le manopole sugli stems (EQ KNOBS) sono provate solo nell'emulatore: sul lettore vero va controllato che l'EQ torni dov'è la manopola quando si torna a CLASSIC.

## Compilare e provare

Ubuntu in WSL, come root, dalla cartella del repository. Lavora su una copia dentro WSL (`git clone`), non su `/mnt/c`: è molto più veloce.

```sh
make hook CC=clang                                   # compila la parte ARM
python3 -m unittest discover -s tests -p 'test_*.py' # tutti i test
scripts/emulator/run.sh start                        # la mod su una copia di prova dell'emulatore, porta 4481
python3 scripts/emulator/control.py                  # elenco dei comandi: tasti, tocchi, schermate
scripts/emulator/run.sh stop
```

La copia di prova sta in `/root/rx3dev` (dettagli in `scripts/emulator/README.md`). Non richiede la chiave.

Il file per la chiavetta, con le stesse mod usate finora:

```sh
make autoexec CC=clang KEY=/percorso/aes256.key FIRMWARE=1.20 \
  MODULES="decoder-sleep beatjump-32bars beatjump-no-quantize keyshift browse-columns stems theme-white logging"
```

## Da sapere

- Ogni registrazione di un modulo (agganci, immagini, pad, schermo) occupa una voce di `RX3_OWNED_LIMIT` in `rx3_modules.c`. Con tutte le mod accese erano 104 su 96: Asshole mode veniva rifiutato e la mod restava spenta. Ora sono 160.
- I test più lenti richiedono minuti: lanciali a gruppi in parallelo, un processo per file.
- Un nome di libc non esportato dal lettore non dà errore in compilazione, ma la mod non si carica: lo controlla `tests/test_hook_symbols.py`.
- Le lettere piccole vengono da `build_label_font.py` e `build_heading_font.py`, le schede KEY, STEMS, STATUS, SAMPLES e BEAT FX, scure e chiare, da `scripts/generate_tabs.py` (vuole Pillow, quindi in Ubuntu): rilanciali se cambi le sorgenti.
- La versione nel menu viene da `git describe`: senza i tag dell'originale (`git fetch upstream --tags`) non è quella giusta. Non caricare i tag `v*` su questo repository, fanno partire la compilazione di tutte le app.
- I controlli di GitHub non partono a ogni push: Actions, CI, Run workflow.

## Mai nel repository

Chiave `aes256.key`, firmware, `autoexec.bin`, musica o stems veri.

Né dati personali: i commit si fanno con l'identità noreply di GitHub, e le schermate solo con brani, artisti e copertine inventati.

Prima di ogni push: `make preflight`.
