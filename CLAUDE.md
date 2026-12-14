# Xhiro Mali · istruzioni per Claude Code

Gioco 2D di guida in salita (stile Hill Climb) con gli stessi piloti e le stesse città di **Xhiro Kart** (repository `endribasha/xhiro-kart`). Si gioca nel browser, su telefono in orizzontale e su PC. Lavoriamo in **italiano**; i testi del gioco sono in italiano, i nomi dei piloti in albanese.

Proprietario: Endri Basha. Repository **pubblico** su GitHub: https://github.com/endribasha/xhiro-mali (ramo `main`; dal 13/12/2026, come Xhiro Kart). `promo/` (materiale Instagram) resta fuori da git. Il gioco si pubblica sul sito `endribasha/sito-endribasha` in `public/giochi/xhiromali/` (tutto `dist/`), cioè https://endribasha.com/giochi/xhiromali/ (ultima pubblicazione: 13/12/2026: modalità TV, italiano e albanese, solo online, pubblicità spente; `PROVA=true`).

## Come è fatto il repository

Il gioco è **un solo file HTML** (~7,6 MiB, canvas 2D, tutto dentro). Per modificarlo è diviso in sorgente e immagini:

```
src/lingua.js           dizionario italiano → albanese e traduttore (L10N)
src/index.html          il gioco (HTML + CSS + JS) con i segnaposto @FONT:nome@, /*@SPR@*/, /*@BGPAINT@*/, /*@ASSETS@*/
assets/fonts/           Luckiest Guy e Fredoka (.woff2)
assets/piloti/          <id>.webp kart di lato, <id>-por.webp ritratto, <id>-hat.webp copricapo
assets/piloti.json      misure degli sprite (vedi tools/sprites.py); piloti-orig.json = sprite del gioco originale
assets/sfondi/          i dipinti delle città (<id mondo>.webp)
assets/oggetti/         oggetti disegnati (98 .webp)
tools/build.py          ricompone dist/index.html
tools/split.py          il contrario: da un HTML intero ricrea src/ e assets/
tools/side.py           fotografa di lato i kart 3D di Xhiro Kart (serve ../xhiro-kart con dist/ costruito)
tools/hats.py           ritaglia i copricapi dai rendering laterali (regole di colore per pilota)
tools/sprites.py        dai rendering laterali scrive assets/piloti/ e assets/piloti.json
tools/notte.py          sfondi delle due piste sfida: oggi sono dipinti con Higgsfield (prompt in cima al file);
                        lo script è il vecchio metodo a filtri e parte solo con --sovrascrivi
tools/web.py            icone, manifest e anteprima dei link (og.jpg) in web/; build.py li copia in dist/
tools/promo.py          materiale per Instagram dal gioco vero (promo/, ignorata da git): foto profilo, 6 post, storia, 2 reel
                        (i reel sono ripresi fotogramma per fotogramma con un orologio virtuale; `promo.py post` o `promo.py reel` rifà una parte sola)
tools/clickbait.py      5 video brevi per i social dal gioco vero (promo/clickbait/): città, «3 su 4 si ribaltano», duello Skënderbeu-Teuta,
                        «non premere il gas», «ho fatto un gioco con i nostri eroi». Le salite e i semi scelti sono in fondo al file:
                        se cambiano fisica o piste, rifai le prove (lo script stampa chi si ribalta e chi vince) e correggi i testi
tests/shot.py           screenshot di una schermata, con errori JS
tests/coppa.py          una coppa intera (tre gare vinte) dall'inizio alla schermata delle coppe
tests/bal.py            equilibrio dei piloti: il pilota automatico corre la gara 3 e si misurano tempi e ribaltamenti
                        (python3 tests/bal.py $PWD/dist/index.html genti,teuta 0,1,2,3 4: tutti e 18 ci mettono ~17 minuti)
tests/sandbox.py        il gioco dentro un iframe con sandbox, come nelle pagine di claude.ai
tests/tv.py             modalità TV: TV + 2 telefoni (app Xhiro Pad di ../xhiro-kart/dist/pad) con un server PeerJS locale
```

**Flusso di lavoro**
1. Modifica `src/index.html` (o gli asset).
2. `python3 tools/build.py` → `dist/index.html`.
3. Prova: `python3 tests/shot.py nome "go=race&w=1&r=0&pilot=genti" 5` (screenshot in `tests/out/`, ignorata da git) e `python3 tests/coppa.py`.
4. Guarda gli screenshot prima di dire che una modifica grafica è fatta.

Se l'utente porta un HTML intero modificato altrove: `python3 tools/split.py file.html`, poi `git diff`.

Per rifare gli sprite di un pilota dai kart di Xhiro Kart: `python3 tools/side.py genti` → `python3 tools/hats.py side` → `python3 tools/sprites.py side` → `python3 tools/build.py`.

Playwright: usa il Chromium già installato con `executable_path='/opt/pw-browsers/chromium'` (non fare `playwright install`).

## Regole

- **Limite di peso: 25 MiB** per file (Cloudflare). Oggi `dist/index.html` pesa 7,6 MiB.
- **Pubblicare sul sito solo con l'ok esplicito dell'utente.**
- Modelli e immagini: solo dell'utente (i kart di Xhiro Kart, i dipinti già nel gioco) o disegnati nel codice. Niente personaggi o marchi protetti.
- Niente chiavi API in chat o nel repository. Generazioni a pagamento (Higgsfield): stimare i crediti e chiedere conferma prima.

## Cose da sapere sul codice (src/index.html)

- Mondo con y verso il basso, 40 px = 1 m (`PXM`). Fisica a passo fisso (`STEP=1/120`, `SUB=4`). Auto = telaio rigido + 2 ruote a molla; se il cerchio della testa tocca terra il pilota si ribalta ("RRËZOHESH!").
- `PILOTS` (18, nello stesso ordine di Xhiro Kart): `id, name, prof, st[velocità, spinta, aderenza, peso], cost, hat, col` (Baba Tomor anche `special:'sled'`). `PIL[id]` per id.
- **Fisica dei kart nuovi** (costanti in cima al codice, provate con `tests/bal.py`): i kart di Kart hanno passi molto diversi, quindi
  `WBMIN=66` ingrandisce i kart con il passo più corto (Genti, Skënderbeu, Ali Pashë, Teto Ollga, Teuta, Drangue),
  `TIP=1.2` abbassa il baricentro dei kart alti (distanza dalla ruota dietro / altezza da terra ≥ 1,2) e
  `SPMIN=.87` dà ai piloti più pesanti la spinta per salire da fermi i pendii più ripidi delle gare (31,8° a Theth, gara 3).
  Un kart impennato sulla coda e fermo per 2,2 s conta come ribaltamento (`upsideCheck`); in gara, se resti fermo in salita, compare un consiglio.
  La slitta di Baba Tomor appoggia al 12% e all'88% dei pattini e ha presa 0,8 fuori da neve e ghiaccio (1,25 sulla neve).
- **Controllo in aria** (`AIRW, AIRK, AIRC, AIRF`): gas e freno portano la rotazione a una velocità costante `airW` (rad/s, dal pilota) con prontezza `airK`;
  il pedale opposto frena la rotazione 1,8 volte più in fretta; a pedali lasciati la rotazione si spegne (3,5/s). Giro completo ~1,2-1,8 s secondo il pilota.
  Con questo controllo il pilota automatico si ribalta 9 volte invece di 31 nella prova `tests/bal.py` (tutti e 18, gara 3, 4 città).
- **Sgommata** (`spinFx`, tabella `SPIN` per superficie): le gomme tengono quasi sempre, quindi l'effetto si basa su `wl.fu` (quanto la gomma è vicina al limite di
  aderenza, da `stepCar`) e sullo slittamento vero `wl.sl` (ghiaccio, slitta). Zolle che ricadono sul terreno, sbuffi di polvere (`puffImg`), segni sul bordo
  del terreno (`T.MK`), ruota disegnata che gira a vuoto o si blocca (`wl.vr`), rumore filtrato (`AU.skid`). Al via di una gara, gas premuto = sgommata da fermo (`car.rev`).
- `SPR[id]` = sprite: `{img, por, w, h, k, wh, hd, hull, bot, hat, hatimg}`. Le ruote vengono ritagliate dallo sprite e disegnate mentre girano; Baba Tomor ha la slitta (ruote nascoste).
- `WORLDS` (14): le 12 città di Xhiro Kart più le due piste sfida. Le città extra riusano il terreno di una base (`base:'berat'` ecc., `BI(wi)` dà l'indice della base) e hanno un proprio dipinto e un proprio meteo (`fx`: night, midnight, rain, storm, fog, wind, sunset, autumn, sirocco), disegnato da `drawFX`. I rivali delle gare sono tre piloti a caso, nuovi a ogni gara (`rivalsOf`, `rivalsNext`): la schermata della coppa li mostra in anteprima e la gara usa quelli; con `?seed=` sono sempre gli stessi.
- Modalità: **AVVENTURA** (strada senza fine, il caffè è il carburante) e **COPPE** (per città, 3 gare da `RACE_LEN=[420,480,520]` m).
- **Gara a 4 piloti**: `startRace(wi,ri)` crea `car` (tu) e `cpus` (3 rivali da `rivalsOf`, guidati da `aiInput(c, skill)`). Non si urtano: sono disegnati semitrasparenti con il ritratto sopra la testa. `standings()` = classifica (prima chi è arrivato, poi per distanza). `finishRace()` dà il premio per posizione; per passare alla gara dopo bisogna arrivare primi.
- Salvataggio in localStorage `xhiro-mali-v1`: `SV={by, own, lv, sel, wo, best, cup, gh, mus, snd, runs}`.
- `PROVA=true` apre tutti i piloti e le città e rende gratis i potenziamenti, finché l'utente non fissa le regole.
- **Pubblicità Google AdSense** (13/12/2026; ID editore inserito, spenta finché `ADS.accese` è `false`): modulo `XAD` nel primo `<script>`, stesso testo di `xhiro-kart/src/scripts/06-ads.js` (se lo cambi, cambialo in tutti e due; guida in `xhiro-kart/docs/pubblicita.md`).
  Annuncio a schermo intero quando si lascia la fine di una gara (`rrNext`, `rrAgain`, `rrMenu`) o di una corsa in avventura (`oAgain`, `oGar`, `oMenu`): `XAD.brk`. Durante l'annuncio `frame` tiene `dt=0`, `XAD.onHold` sospende `AU.c` e lascia i comandi.
  Banner 320×50 nel titolo (`show('sTitle')` → `XAD.menu`), in basso a destra; con il banner (`.xad-m`) sul telefono spariscono suggerimento e motto e il logo si rimpicciolisce, sul PC il suggerimento si accorcia.
  Prove: `?adsim` (annunci finti), `?adtest`, `?noads`.
- **Modalità TV** (13/12/2026; pulsante «📺 IN TV» nel titolo, nascosto sui telefoni; `?tv` apre la lobby): modulo `TV` (con `TVR` = gara in corso) prima di `window.__game`.
  La TV usa lo stesso servizio, lo stesso codice salvato (`xhiro-tvcode`) e lo stesso protocollo di Xhiro Kart (`xhiro-kart/docs/modalita-tv.md`): i telefoni usano l'app **Xhiro Pad** di Kart
  (il QR punta a `../xhirokart/pad/`; `?padbase=` per le prove). La lobby manda `g:'mali'` e il Pad mostra solo FRENO (bit 1) e GAS (bit 2). Librerie PeerJS e qrcode in `assets/vendor/`
  (segnaposto `/*@VENDOR:nome@*/`). Fino a 4 telefoni: G1 = `car`, gli altri sono `cpus` con `c.hum=k`; i posti liberi vanno al computer; tutti allo stesso livello `[3,3,3,0]`.
  Schermo diviso (2: sopra e sotto; 3-4: quattro riquadri, con 3 il quarto è la classifica): `TV.renderSplit` ridisegna la scena per ogni giocatore scambiando `car`, `cpus`, `cam`, `W`, `V`
  (con `VR` = riquadro per la vignetta) e con lo schermo diviso `resize` tiene il dpr a 1,25. Telefono muto da 1,5 s: guida il computer (avviso in alto). Fine quando arrivano tutti i giocatori
  o 30 s dopo il primo; classifica `#tvRes` (Invio = rivincita, Esc = lobby), niente premi e niente pubblicità. Prova: `python3 tests/tv.py --peerjs <peerjs>` (server PeerJS locale, 11 controlli).
- **Fluidità sulle TV** (13/12/2026): quasi tutto il tempo va nel disegnare i pixel, non nel codice (<1 ms a fotogramma). `RS` = scala della risoluzione: 0,6 sulle TV (`ISTV`, dallo user agent), poi `adaptRes` la abbassa ×0,8 ogni 2 s sotto i 45 fps (fino a 0,5; 0,4 sulle TV); canvas al massimo ~2,2 milioni di pixel; con `RS<1` niente vignetta; canvas `alpha:false`. **Telefoni e tablet (`TOUCH`) esclusi**: risoluzione sempre piena come prima (richiesta dell'utente). `?q=1` blocca la piena risoluzione (`?q=.5` ecc. per provare). Il codice TV e il QR compaiono solo quando la TV è registrata sul servizio (`ready`), come in Kart.
- **Lingue: italiano e albanese** (13/12/2026): `src/lingua.js` (inserito da `build.py` al posto di `/*@SRC:lingua@*/`). Il gioco resta scritto in italiano; `L10N` traduce con un osservatore ogni testo che compare (testi, aria-label, title, alt) usando il dizionario `LD` (testi interi) e le regole `LR` (testi con numeri e nomi), come `00-shell-i18n.js` di Kart. Testi del canvas e testi mandati al telefono: `LT('...')`. Pulsante IT/SQ nel titolo (`#bLang`); lingua salvata in `xhiro-lang` (stessa chiave di Kart), poi `?lang=sq|it`, poi la lingua del browser. **Un testo nuovo va aggiunto anche in `LD` o `LR`.**
- **Solo online** (13/12/2026): il primo `<script>` blocca il gioco se non è aperto da endribasha.com (o localhost, 127.0.0.1, test con `navigator.webdriver`): una copia salvata o su un altro sito mostra solo «Apri il gioco» con il link al sito. Il doppio clic su `dist/index.html` quindi non basta più per provarlo: usa un server locale (`python3 -m http.server` in `dist/`) o i test. Stesso testo in `xhiro-kart/src/scripts/05-sw.js`.
- Per le prove: `window.__game` (stato, modalità, distanza, `race`, `tp(frazione, i)` teletrasporta te (i=0) o un rivale (i=1..3)) e i parametri dell'URL `?go=adv|race|garage|worlds|cup&w=&r=&m=`, `?pilot=id`, `?bot` (pilota automatico), `?seed=`, `?warp=N` (simulazione N volte più veloce).
