# XDJ-RX3 Mods: punto del lavoro

Leggi questo file prima di riprendere. Rispondi in italiano, in breve.

## Cos'è

Una versione di [Tratosca/rx3-toolkit](https://github.com/Tratosca/rx3-toolkit) (base: `7d4d889`, dopo la 1.1.1) con stems, browser e tema chiaro nello stile di [Kyle-Hosman/xdj-az-mods](https://github.com/Kyle-Hosman/xdj-az-mods). Repository privato. Tutto il lavoro nuovo sta nei commit dopo `7d4d889`:

```sh
git diff 7d4d889 --stat
```

Il firmware di riferimento è l'**1.20**.

## Fatto

- **Stems**: pannello con pulsanti sottili e onda di ogni parte, ordine VOCAL, INST, DRUMS. L'onda del deck prende forma e colore della parte che suona da sola. Taglio delle parti circa dieci volte più leggero.
- **BROWSE**: lista a colonne, numero di brani, tonalità sempre in fondo, tre barrette sui brani con gli stems, centrate in verticale.
- **Tema chiaro**: rifatto su tutte le schermate, onde comprese. Sfondo delle onde a tinta unita in entrambi i temi.
- **Errori corretti**: elencati in `CHANGELOG.md` sotto `## Unreleased`.
- **Documentazione**: `README.md`, `README.it.md`, `README.fr.md`, guide, schermate del lettore con brani veri e onde 3Band, in entrambi i temi.

## Scelte da rispettare

- Sfondo delle onde a tinta unita, mai sfumato.
- Barrette degli stems nel browser centrate in verticale.
- Se suona una parte sola, l'onda ha il colore di quella parte, a tinta unita e uniforme (nessuna sfumatura per bassi, medi e alti): verde voce, rosso strumentale, blu batteria.
- Sulla schermata iniziale resta il logo rekordbox, nessun logo della mod.
- I pulsanti KEY sono come quelli di STEMS, con la tonalità di arrivo scritta sotto e le note classiche (Am, F#m, Bb), mai 8A o 12A. Le note anche nella colonna KEY dell'elenco brani.
- Una sola sezione STEMS, quella con le onde: la apre SHIFT + SLIP LOOP, che le dà i pad di quella piastra. SLIP LOOP da solo tiene i suoi loop e RELEASE FX i suoi effetti.
- BEAT FX e SAMPLES come STEMS e KEY: fondo in tinta unita, niente puntini, pulsanti in colori neutri e mai blu.
- Tutte le pagine dei pad hanno lo stesso titolo grigio con le righe sottili, anche BEAT LOOP 2 e BEAT JUMP 2. STEMS, KEY, SAMPLES e BEAT FX usano lo stesso grigio e lo stesso spessore.
- I riquadri DECK 1 e DECK 2 hanno sempre un bordo grigio chiuso su quattro lati, più chiaro sul deck in uso, e la linea sotto il nome è grigia, non blu. Lì resta solo un colore scelto apposta in rekordbox per la chiavetta. Sopra i titoli dei brani non c'è nessuna riga, né in HOME né nelle strisce sotto l'elenco: tolta su richiesta, non rimetterla. In HOME il blocco col titolo arriva fino al bordo, senza spazio vuoto.

## Da fare o da verificare

- Mai provata su un XDJ-RX3 vero: solo nell'emulatore. L'elenco dei controlli è in `CONTRIBUTING.md`, "Hardware acceptance".
- Nei test, `test_key_source`, `test_sample_banks`, `test_sample_drafts` e parte di `test_stems_unified` falliscono se mancano FFmpeg e `inflate64`: succede anche con l'originale.
- `make lint` (ruff, shellcheck, Vale) non è stato eseguito: i programmi non sono installati sul PC. I README e le guide potrebbero avere avvisi di Vale.
- L'app per computer (`make app`) di questa versione non è stata aperta a mano.
- Nel browser, sulla riga selezionata di un brano già caricato, il testo verde su blu si legge poco.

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

- I test più lenti richiedono minuti: lanciali a gruppi in parallelo, un processo per file.
- Un nome di libc non esportato dal lettore non dà errore in compilazione, ma la mod non si carica: lo controlla `tests/test_hook_symbols.py`.
- Le lettere piccole vengono da `build_label_font.py` e `build_heading_font.py`, le schede KEY, STEMS, STATUS, SAMPLES e BEAT FX, scure e chiare, da `scripts/generate_tabs.py` (vuole Pillow, quindi in Ubuntu): rilanciali se cambi le sorgenti.
- La versione nel menu viene da `git describe`: senza i tag dell'originale (`git fetch upstream --tags`) non è quella giusta. Non caricare i tag `v*` su questo repository, fanno partire la compilazione di tutte le app.
- Le Actions sono spente su questo repository. Per usarle: Actions, Enable Actions, poi CI, Run workflow. Non partono comunque a ogni push.

## Mai nel repository

Chiave `aes256.key`, firmware, `autoexec.bin`, musica o stems veri.

Le schermate in `docs/images/deck-*.png` mostrano titoli e copertine veri, su richiesta del proprietario, perché il repository è privato. Prima di renderlo pubblico chiedigli se rifarle con la chiavetta inventata di `scripts/emulator/make_drive.py`. La parte DRUMS delle schermate è stata ricavata dal brano solo per le foto: i suoi file `.rx3stem` hanno la sola voce.

Prima di ogni push: `make preflight`.
