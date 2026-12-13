/* ---------------- LINGUE: italiano e albanese (13/12/2026) ----------------
   Il gioco è scritto in italiano; qui c'è il dizionario italiano → shqip. Come in Xhiro Kart (00-shell-i18n.js):
   un osservatore traduce ogni testo che compare nella pagina (testi, aria-label, title, alt) e ricorda l'originale,
   così si può cambiare lingua in qualsiasi momento. I testi disegnati sul canvas e quelli mandati al telefono passano da LT().
   Lingua: localStorage 'xhiro-lang' (la stessa chiave di Xhiro Kart), poi ?lang=sq|it, poi la lingua del browser (sq → shqip, altrimenti italiano).
   Pulsante IT/SQ nel titolo (#bLang). Per aggiungere un testo: una riga in LD (testo intero) o in LR (testo con numeri o nomi). */
const L10N=(()=>{
 const ORDS=['','PARË','DYTË','TRETË','KATËRT'],ords=['','e parë','e dytë','e tretë','e katërt'],ordm=['','i pari','i dyti','i treti','i katërti'];
 const LD={
  // titolo e pulsanti
  "Eroi d'Albania, a tutto gas su per i monti":"Heronjtë e Shqipërisë, me gaz të plotë nëpër male",
  'GARAGE':'GARAZHI','AVVENTURA':'AVENTURË','COPPE':'KUPAT','4 PILOTI':'4 PILOTË','📺 IN TV':'📺 NË TV',
  'Telefono in orizzontale · su PC':'Telefoni horizontal · në PC','frecce, A/D o W/S · P pausa · M musica':'shigjetat, A/D ose W/S · P pauzë · M muzikë',
  '‹ INDIETRO':'‹ PRAPA','SCEGLI':'ZGJIDH','GIOCA':'LUAJ','CAMBIA PILOTA':'NDRYSHO PILOTIN','COPPA':'KUPA','PAUSA':'PAUZË','RIPRENDI':'VAZHDO',
  'RICOMINCIA':'NGA FILLIMI','MENU':'MENU','NUOVO RECORD!':'REKORD I RI!','RIPROVA':'PROVO SËRISH','COPPA VINTA!':'FITOVE KUPËN!','AVANTI':'VAZHDO',
  'PROSSIMA':'TJETRA','VINTA':'FITUAR','FRENO':'FRENA','GAS':'GAZ','Gira il telefono':'Ktheje telefonin','in orizzontale':'horizontalisht',
  'Xhiro Mali, campo di gioco':'Xhiro Mali, fusha e lojës','Posizione':'Pozicioni','Pausa':'Pauzë','Musica':'Muzika','Effetti sonori':'Efektet zanore',
  'Schermo intero':'Ekran i plotë','Pilota precedente':'Piloti i mëparshëm','Cambia pilota nel garage':'Ndrysho pilotin në garazh','Pilota successivo':'Piloti tjetër',
  'La gara sulla TV, i telefoni fanno da pedali (fino a 4 giocatori)':'Gara në TV, telefonat bëhen pedale (deri në 4 lojtarë)',
  'Lingua: italiano':'Gjuha: shqip',
  // piloti e garage
  'Equilibrato':'I balancuar','Velocità':'Shpejtësi','Accelerazione':'Përshpejtim','Pesante':'I rëndë','Sterzata':'Manovrim','slitta':'slitë',
  'Spinta':'Shtytje','Aderenza':'Kapje','Peso':'Peshë','Motore':'Motori','Gomme':'Gomat','Sospensioni':'Amortizatorët','Serbatoio':'Rezervuari',
  // città
  'Berat a mezzanotte':'Berati në mesnatë','Pogradec nella burrasca':'Pogradeci në stuhi',
  "Le Alpi in una mattina d'estate: ponti di legno e capre curiose":'Alpet në një mëngjes vere: ura druri dhe dhi kureshtare',
  'La città delle mille finestre: il pubblico applaude i salti':'Qyteti i një mbi një dritareve: publiku duartroket kërcimet',
  "Mezzogiorno d'agosto: sabbia, pontili e mare turchese":'Mesditë gushti: rërë, mola dhe det i bruztë',
  'Neve sul castello di Rozafa: ghiaccio e ponte di Mesi':'Borë mbi kalanë e Rozafës: akull dhe Ura e Mesit',
  "Tramonto sull'Adriatico: torre veneziana, anfiteatro e porto":'Perëndim mbi Adriatik: kulla veneciane, amfiteatri dhe porti',
  'La capitale di notte: piazza Skanderbeg, Piramide e luci colorate':'Kryeqyteti natën: sheshi Skënderbej, Piramida dhe drita shumëngjyrëshe',
  'Pioggia sulla città di pietra: castello, tetti di lastre e pozzanghere':'Shi mbi qytetin e gurtë: kalaja, çatitë me rrasa dhe pellgjet',
  'Nebbia di montagna: il castello di Skënderbeu e il bazar in salita':'Mjegull mali: kalaja e Skënderbeut dhe pazari i përpjetë',
  'Notte del 28 Nëntori: bandiere, fuochi e la baia di Sazan':'Nata e 28 Nëntorit: flamuj, fishekzjarre dhe gjiri i Sazanit',
  'Vento sul lago di Ohrid: pioppi, cigni e barche da pesca':'Erë mbi liqenin e Ohrit: plepa, mjellma dhe barka peshkimi',
  "Sera d'autunno sul Bistrica: ponte di pietra, moschea e fortezza":'Mbrëmje vjeshte mbi Lumbardh: ura e gurit, xhamia dhe kalaja',
  'Scirocco in Çamëria: villaggio in festa, ulivi e il faro di Drepano':'Shiroku në Çamëri: fshat në festë, ullinj dhe fari i Drepanit',
  'Luna piena, nebbia sul fiume e le mille finestre accese':'Hënë e plotë, mjegull mbi lumë dhe dritaret e ndezura',
  'Il lago in tempesta: onde, lampi e la Kuçedra':'Liqeni në stuhi: dallgë, vetëtima dhe Kuçedra',
  'vinta ✓':'fituar ✓','da correre':'për t\'u garuar','bloccata':'e kyçur','o vinci la coppa prima':'ose fito kupën më parë','Nessun record':'Asnjë rekord',
  'Quattro piloti in pista, vince chi arriva primo. Vinci le tre gare in fila: i rivali cambiano a ogni gara.':'Katër pilotë në pistë, fiton kush mbërrin i pari. Fito tri garat me radhë: rivalët ndryshojnë në çdo garë.',
  // in gara e a fine corsa
  'Primo viaggio!':'Udhëtimi i parë!','si riparte…':'po rinisim…','il caffè è finito':'mbaroi kafeja','ultimo…':'i fundit…',
  'Troppo ripida: torna un po\' indietro e prendi la rincorsa, o potenzia motore e gomme in garage':'Shumë e pjerrët: kthehu pak prapa dhe merr vrull, ose përmirëso motorin dhe gomat në garazh',
  'Distanza':'Distanca','Byrek raccolti':'Byrekë të mbledhur','Feste (ogni 500 m)':'Festa (çdo 500 m)','Rrotullim e salti':'Rrotullime dhe kërcime','Totale':'Gjithsej',
  'tu':'ti','Per passare alla gara dopo devi arrivare primo':'Për të kaluar te gara tjetër duhet të dalësh i pari','Per vincere la coppa devi arrivare primo':'Për të fituar kupën duhet të dalësh i pari',
  'Prima vinci la gara precedente':'Fito më parë garën e mëparshme','Schermo intero non disponibile qui':'Ekrani i plotë nuk funksionon këtu',
  'ARRIVO':'MBËRRITJA','RECORD':'REKORD',
  // modalità TV
  'GIOCA IN TV':'LUAJ NË TV','Gioca in TV':'Luaj në TV',"1. Inquadra il QR con il telefono, o apri l'app":'1. Skano QR-në me telefon, ose hap aplikacionin','e scrivi il codice.':'dhe shkruaj kodin.',
  '2. Scegli il pilota sul telefono.':'2. Zgjidh pilotin në telefon.','3. Il primo giocatore sceglie la città e preme VIA.':'3. Lojtari i parë zgjedh qytetin dhe shtyp NISU.',
  'Sul telefono: FRENO a sinistra, GAS a destra. Fino a 4 giocatori; i posti liberi li prende il computer.':'Në telefon: FRENA majtas, GAZI djathtas. Deri në 4 lojtarë; vendet e lira i merr kompjuteri.',
  'Libero: inquadra il QR':'I lirë: skano QR-në',"Scollegato: riapri l'app per rientrare":"I shkëputur: rihap aplikacionin për t'u kthyer",'Sceglie il pilota…':'Po zgjedh pilotin…',
  'VIA!':'NISU!','Gioca da solo':'Luaj vetëm','Città precedente':'Qyteti i mëparshëm','Città successiva':'Qyteti tjetër','Difficoltà':'Vështirësia',
  'Collegamento al servizio…':'Po lidhem me shërbimin…','Collegamento…':'Po lidhet…','Pronto: inquadra il QR con il telefono':'Gati: skano QR-në me telefon',
  'Servizio di collegamento non raggiungibile: riprovo…':'Shërbimi i lidhjes nuk arrihet: po provoj sërish…','Collegamento al servizio perso: riprovo…':'Lidhja me shërbimin humbi: po provoj sërish…',
  'Il browser di questa TV non permette il collegamento con i telefoni. Apri il gioco con Chrome (Android TV, Fire TV) o da un PC collegato alla TV.':'Shfletuesi i këtij televizori nuk lejon lidhjen me telefonat. Hape lojën me Chrome (Android TV, Fire TV) ose nga një kompjuter i lidhur me televizorin.',
  'CLASSIFICA':'RENDITJA',': telefono scollegato, guida il computer':': telefoni u shkëput, drejton kompjuteri',': segnale debole':': sinjal i dobët',
  'ARRIVO!':'MBËRRITJA!','computer':'kompjuteri','RIVINCITA':'REVANSH','CAMBIA CITTÀ O PILOTI':'NDRYSHO QYTETIN OSE PILOTËT',
  'Facile':'E lehtë','Media':'Mesatare','Difficile':'E vështirë',
  // copia fuori dal sito, pubblicità
  'Il gioco si gioca online, gratis, sul sito.':'Loja luhet online, falas, në faqe.','Apri il gioco':'Hap lojën','Annunci pubblicitari':'Reklama'};
 const UPC=Object.create(null);// nomi delle città in maiuscolo (COPPA DI …)
 for(const k of ['Berat a mezzanotte','Pogradec nella burrasca'])UPC[k.toUpperCase()]=LD[k].toUpperCase();
 const LR=[
  [/^Gara: (.+)$/,m=>'Gara: '+tr1(m[1])],
  [/^(\d+)\/(\d+) piloti$/,'$1/$2 pilotë'],
  [/^COMPRA (\d+)$/,'BLI $1'],
  [/^Servono altri (\d+) byrek$/,'Të duhen edhe $1 byrekë'],
  [/^Servono (\d+) byrek, oppure vinci la coppa del mondo prima$/,'Të duhen $1 byrekë, ose fito më parë kupën e këtij qyteti'],
  [/^(.+) è nel garage!$/,'$1 është në garazh!'],
  [/^(.+) sbloccata!$/,m=>tr1(m[1])+' u hap!'],
  [/^(.+) è arrivato (\d)°$/,m=>m[1]+' mbërriti '+ordm[+m[2]]],
  [/^Record (\d+) m$/,'Rekord $1 m'],
  [/^festa tra (\d+) m$/,'festë pas $1 m'],
  [/^festa! \+(\d+) byrek$/,'festë! +$1 byrekë'],
  [/^COPPA DI (.+)$/,m=>'KUPA · '+(UPC[m[1]]||m[1])],
  [/^(.+) e altri 2$/,'$1 dhe 2 të tjerë'],
  [/^miglior tempo (.+) s$/,'koha më e mirë $1 s'],
  [/^COPPA VINTA! SBLOCCATO: (.+)$/,m=>'FITOVE KUPËN! U HAP: '+(UPC[m[1]]||m[1])],
  [/^(\d)° POSTO$/,m=>'VENDI I '+ORDS[+m[1]]],
  [/^Premio vittoria( \+ byrek raccolti)?$/,m=>'Shpërblimi i fitores'+(m[1]?' + byrekët e mbledhur':'')],
  [/^Premio (\d)° posto( \+ byrek raccolti)?$/,m=>'Shpërblimi për vendin e '+ords[+m[1]].slice(2)+(m[2]?' + byrekët e mbledhur':'')],
  [/^Premio( \+ byrek raccolti)?$/,m=>'Shpërblimi'+(m[1]?' + byrekët e mbledhur':'')],
  [/^a (\d+) m$/,'$1 m larg'],
  [/^mancavano (\d+) m$/,'mungonin $1 m'],
  [/^(\d)° ARRIVATO$/,m=>'MBËRRITI '+ORDS[+m[1]]],
  [/^Giocatore (\d)( · capo)?$/,m=>'Lojtari '+m[1]+(m[2]?' · kapiten':'')],
  [/^(\d)° di 4 · mancano (\d+) m$/,'$1° nga 4 · mungojnë $2 m'],
  [/^Arrivato (\d)°$/,m=>'Mbërrite '+ordm[+m[1]]],
  [/^Sul telefono del Giocatore (\d), o con OK e Indietro del telecomando$/,'Në telefonin e Lojtarit $1, ose me OK dhe Prapa të telekomandës'],
  [/^In TV$/,'Në TV']];
 const LANGS=['it','sq'];
 let lang=(()=>{try{const s=JSON.parse(localStorage.getItem('xhiro-lang'));if(LANGS.includes(s))return s}catch(e){}
  const q=new URLSearchParams(location.search).get('lang');if(LANGS.includes(q))return q;
  return /^sq/i.test(navigator.language||'')?'sq':'it'})();
 function tr1(t,d){if(lang==='it'||!t)return t;d=d||0;if(d>3)return t;
  if(LD[t]!=null)return LD[t];
  for(const [re,out] of LR){const m=t.match(re);if(!m)continue;return typeof out==='function'?out(m):t.replace(re,out)}
  if(t.indexOf(' · ')>0){const p=t.split(' · '),r=p.map(x=>tr1(x,d+1));if(r.some((x,i)=>x!==p[i]))return r.join(' · ')}
  return t}
 function tr(s){if(lang==='it'||s==null)return s;const t=String(s).trim();if(!t||!/[A-Za-zÀ-ÿ]/.test(t))return s;const r=tr1(t);return r===t?s:String(s).replace(t,r)}
 // osservatore: traduce i testi che compaiono e ricorda l'originale italiano
 const orig=new WeakMap(),last=new WeakMap(),ATTRS=['aria-label','title','alt'];
 const skip=e=>e.nodeType===1&&(e.tagName==='SCRIPT'||e.tagName==='STYLE'||e.tagName==='CANVAS'||e.tagName==='INS'||e.tagName==='IFRAME'||e.tagName==='svg'||(e.matches&&e.matches('.fc-consent-root,.xad-over,#bLang,.code,.url')));
 const inSkip=n=>{const e=n.nodeType===1?n:n.parentElement;return!!(e&&e.closest&&e.closest('ins,iframe,.fc-consent-root,.xad-over,#bLang'))};
 function doText(n,force){const cur=n.data;if(!force&&last.get(n)===cur)return;const o=force&&last.get(n)===cur&&orig.has(n)?orig.get(n):cur;orig.set(n,o);const out=tr(o);last.set(n,out);if(out!==cur)n.data=out}
 function doAttr(e,a,force){const cur=e.getAttribute(a);if(cur==null)return;const k='__l_'+a;if(!force&&e[k+'L']===cur)return;const o=force&&e[k+'L']===cur&&e[k]!==undefined?e[k]:cur;e[k]=o;const out=tr(o);e[k+'L']=out;if(out!==cur)e.setAttribute(a,out)}
 function walk(n,force){if(n.nodeType===3){if(!inSkip(n))doText(n,force);return}if(n.nodeType!==1)return;if(n.tagName==='CANVAS'){if(n.hasAttribute('aria-label'))doAttr(n,'aria-label',force);return}if(skip(n))return;
  for(const a of ATTRS)if(n.hasAttribute(a))doAttr(n,a,force);for(let c=n.firstChild;c;c=c.nextSibling)walk(c,force)}
 const mo=new MutationObserver(list=>{for(const m of list){if(inSkip(m.target))continue;
  if(m.type==='characterData')doText(m.target);else if(m.type==='attributes')doAttr(m.target,m.attributeName);else for(const a of m.addedNodes)walk(a)}});
 function label(){const b=document.getElementById('bLang');if(b){b.textContent=lang==='sq'?'SQ':'IT';b.setAttribute('aria-label',lang==='sq'?'Gjuha: shqip · Lingua: albanese':'Lingua: italiano · Gjuha: italisht')}}
 function start(){document.documentElement.lang=lang;walk(document.body);mo.observe(document.body,{subtree:true,childList:true,characterData:true,attributes:true,attributeFilter:ATTRS});label()}
 if(document.body)start();else addEventListener('DOMContentLoaded',start);
 const subs=[];
 function set(l){if(!LANGS.includes(l)||l===lang)return;lang=l;try{localStorage.setItem('xhiro-lang',JSON.stringify(l))}catch(e){}
  document.documentElement.lang=l;walk(document.body,true);label();subs.forEach(f=>{try{f(l)}catch(e){}})}
 return{t:tr,get lang(){return lang},set,toggle(){set(lang==='it'?'sq':'it')},on(f){subs.push(f)}}
})();
const LT=s=>L10N.t(s);
