# Hivernacle v2: disseny de partida

Data: 22/12/2026. Estat: model 3D en versió 0.5. No hi ha res imprès, comprat ni provat.

![Secció frontal](estructura.svg)

## Requisits

- 50 × 40 cm de planta i 60 cm d'alçada.
- 2 ventiladors, 2 llums, 1 bomba i 1 calefactor opcional.
- Cables amagats, compartiment per a l'aigua i compartiment per a la PCB.
- Sostre extraïble amb pas de corrent per contacte.
- 5 unitats per a beta testers. Màxim 150 € per unitat, idealment 100 €.
- Fabricable amb una Ender-3 V3 KE (220 × 220 × 240 mm) i soldant només components grans.

## Estructura

| Zona | Alçada | Contingut |
|---|---|---|
| Sostre | 70 mm | 2 barres LED, 2 ventiladors d'extracció, contactes |
| Cambra | 390 mm | Plantes, sensors, mòdul de calor |
| Base | 140 mm | Dipòsit a l'esquerra, compartiment sec a la dreta |

- **Esquelet:** la base i el sostre són dues caixes, unides per 4 columnes de tub quadrat d'alumini de 20 × 20 mm. Al darrere, el tub de reg puja per la columna esquerra i els cables per la dreta: mai comparteixen columna.
- **Peces impreses:** cantonades, guies dels panells, suports i tapes, totes de menys de 220 mm. Les parets grans no s'imprimeixen: són rectangles de planxa sense forats, que es tallen amb cúter i regle metàl·lic. Tots els forats, reixes i encaixos són a les peces impreses.
- **Panells:** policarbonat cel·lular de 4 mm als laterals, al darrere i a la porta, amb els canals en vertical. La resta, PVC espumat de 3 mm. El terra i la base del calaix són dues capes encolades.
- **Aigua:** recipient alimentari comercial d'uns 4 L dins d'un calaix frontal. No s'imprimeix, perquè les peces FDM solen filtrar.
- **Compartiment sec:** envà complet entre aigua i electrònica, PCB sobre separadors i cap forat al sostre del compartiment. Els cables entren amb un bucle de degoteig.
- **Material imprès:** PETG. Res imprès en contacte amb el calefactor.

## Model 3D (versió 0.5)

![Model tancat](model_tancat.png)
![Model obert](model_obert.png)

El model és a `hardware/v2/estructura.py`. En taronja, els elements comprats o orientatius, que només reserven espai. Per generar els fitxers, des de `hardware/v2`:

```
uv run python estructura.py
```

Crea a `sortida/` el STEP del conjunt, un STL per peça, la llista de tall i la llista de peces impreses. `vistes.py` torna a dibuixar les imatges.

`uv run python tall.py` fa els plànols de tall en SVG, amb talls rectes de banda a banda:

| Material | 1 unitat | 5 unitats |
|---|---|---|
| PVC espumat de 3 mm, 2000 × 1000 mm | 1 planxa | 3 planxes |
| Policarbonat cel·lular de 4 mm, 2000 × 1050 mm | 1 planxa | 2 planxes |

Al policarbonat, els canals han d'anar al llarg dels 2000 mm. Si la planxa els té en l'altre sentit, s'ha de refer el plànol.

El programa comprova que cap peça se solapi amb una altra, que el calaix, la porta, el sostre i la safata es puguin moure sense topar, que l'aigua del desguàs caigui lliure fins al dipòsit, que els dos conductes de les columnes quedin oberts de cap a cap, que les aletes de la reixa puguin girar, i que cada peça hi càpiga a la impressora. No comprova la resistència, ni els suports d'impressió, ni les toleràncies reals.

Encara no hi és:

- Versió amb contactes magnètics de la tapa de connexions.
- Sensor de nivell i sortida del cable de la bomba, que s'han de moure amb el calaix.
- Forats dels connectors i de la PCB: són provisionals fins que hi hagi els components.
- Juntes d'escuma a la porta (hi ha uns 7 mm lliures a dalt) i malla contra insectes a la reixa.

### Desguàs

![Tall pel desguàs](model_desguas.png)

- **Recorregut:** forat de 16 mm a la safata, colador, embut al terra i dipòsit. No hi ha juntes ni tubs: l'aigua hi cau per gravetat.
- **Pendent:** 1,2 % cap a la cantonada esquerra del davant, amb 6 falques sota la safata. Entre cantonades oposades hi ha uns 9 mm.
- **Colador:** es treu per dalt per netejar-lo. Les ranures deixen entrar l'aigua gairebé arran del fons.
- **Amb el calaix obert 15 cm** l'aigua encara cau dins del dipòsit, que ha d'estar destapat en aquest punt.
- **Terra partit en tres:** dues planxes dobles i una peça impresa que porta l'embut. La part de sobre l'electrònica no té cap forat.
- **Envà tancat fins a dalt:** abans quedava un buit d'uns 11 mm entre l'aigua i l'electrònica. El remat que el tapa també aguanta el terra pel mig. La junta s'ha de segellar amb silicona.
- **5 peus** sota la planxa de baix porten a la taula el pes de l'envà i del dipòsit.
- **Mòdul de calor prou amunt,** perquè la safata surti per la porta sense desmuntar-lo.

La safata fa 416 × 316 mm per fora i 20 mm d'alt. Se n'ha de trobar una de comercial i ajustar-hi el model. El forat de 16 mm és l'únic que cal fer a mà.

### Connexió del sostre i cables

![Connexió del sostre, vista des de sota](model_connexio.png)

- **Conducte dels cables:** ranura de 10,5 × 27 mm a la columna dreta del darrere, des del compartiment sec. Hi han de passar uns 20 fils comptant el calefactor i els sensors, i al conducte rodó d'11 mm no hi cabien. L'aigua continua per la columna esquerra.
- **Sortida:** el cable del sostre surt per una finestra, baixa una mica i torna a pujar fins al connector. Les gotes cauen al punt baix i no entren al conducte. La finestra s'ha de segellar al voltant del cable.
- **Connector:** GX16 de 8 pols, amb rosca, forat de 16 mm i de 4 a 5 A per contacte segons el venedor. Mira cap avall, perquè no s'hi aturi l'aigua. El cable s'ha de passar pel conducte abans de soldar-lo.
- **Caixa de connexions:** forma part de la cantonada del sostre. La tapa va amb 4 cargols i es pot canviar per una altra amb els contactes magnètics, sense tocar la resta.
- **Canaletes:** dues peces en U enganxades a la planxa dreta del sostre porten els cables als ventiladors i als llums. Queden a la vista uns 3 cm de cable a l'extrem de cada llum.
- **Per treure el sostre:** desconnectar la font, desendollar el connector per la porta i aixecar-lo.

**Sensor de llum:** va al frontal de l'electrònica, mirant cap a fora. La v1 apaga els llums per sobre de 375 lux: dins la cambra el sensor veuria els LED nous, molt més potents, i els encendria i apagaria sense parar. Els llindars de 250 i 375 lux s'han de tornar a ajustar.

### Sensors, calefactor i reixa

![Calefactor, reixa i suport del BME280](model_calefactor.png)

- **BME280:** a la columna dreta del darrere, a uns 36 cm de la base. El suport corre per un carril i la placa s'hi lliga amb brides, de manera que hi va bé qualsevol de fins a 18 × 35 mm. Una caputxa amb ranures li fa ombra i para les gotes.
- **Sensor de terra:** el cable surt de la columna per una finestra pròpia, just sota el repartidor.
- **Calefactor:** quatre separadors de niló M3 de 25 mm (10 + 15) el mantenen lluny del plàstic. Entremig hi va una planxa d'alumini de 110 × 58 mm que fa d'escut. Bufa cap endavant i agafa l'aire de dins pels costats.
- **Visera** a dues aigües, d'una sola peça amb el panell: les gotes cauen als costats del mòdul. És de PETG i queda a 1 cm o més del mòdul. No s'ha de donar per bona fins a mesurar-ne la temperatura.
- **Reixa del mig:** a la versió base és una reixa; amb calefactor es canvia per un panell cec. Davant d'una reixa oberta, el calefactor escalfaria aire de fora.
- **Aletes:** cada fila de ranures té per dins una làmina fina de plàstic (acetat o polipropilè de 0,2 a 0,3 mm) enganxada només per dalt. Els extractors l'obren i, quan s'aturen, el pes la tanca. No porten motor. Cal provar que s'obrin també amb els ventiladors a poca velocitat.
- **Pas d'aire:** 238 cm² a la base i 156 cm² amb calefactor.

### Unió del marc

![Marc vist des de sota](model_marc_sota.png)

Una pletina impresa de 6 mm uneix per sota les dues meitats de cada costat: 4 peces iguals i 32 cargols M3 × 12 de cap avellanat, que rosquen al plàstic. No es veuen des de fora.

## Components triats

Cal comprar-ne un de cada i mesurar-lo abans de fer les 5 unitats.

| Funció | Model | Dades del venedor |
|---|---|---|
| Calefactor | PTC aïllat amb ventilador, 12 V 50 W, 87,5 × 60 × 42 mm (Yidu MZ60-FJ50-12V-JY o equivalent) | Aletes sense tensió, cables separats per al calefactor i el ventilador, forats a 75 × 40 mm |
| Fusible tèrmic | Cantherm SDF DF077S, 77 °C, 10 A | S'ha de crimpar, no soldar. Confirmar l'ús en contínua |
| Llums | Tira Ledbox SMD2835 de 12 V, 4000 K, IP65 (ref. LD1050332) sobre perfil d'alumini | 18 W/m, CRI 85, es talla cada 25 mm |
| Bomba | Elecrow de 5 V sense escombretes, submergible | Fins a 200 L/h, elevació de 0,4 a 1,5 m, de 3,5 a 9 V |
| Extracció | 2 × Arctic P12 Pro de 120 mm, 4 pins (paquet de 5) | 131 m³/h i 0,33 A cadascun |

- **Llums:** 4 trams de 40 cm, 2 per barra. Són 1,6 m i 29 W. Cada rotllo de 5 m dona per a 3 unitats. Estimació de 150 a 200 µmol/m²/s, suficient per a planters, enciam i aromàtiques, però no per a tomàquets.
- **Bomba:** l'aigua ha de pujar uns 35 cm. Cal mesurar els ml per segon i ajustar la durada del pols (vegeu «Reg»).
- **Calefactor:** el fabricant no diu la temperatura de la superfície i avisa que no hi pot degotar aigua. Va sota una visera i amb un escut d'alumini al darrere, i el seu ventilador ha de continuar girant una estona després d'apagar-lo.

## Reg

Degoteig amb una sortida per test i retorn del sobrant al dipòsit.

1. **Dipòsit:** bomba submergida al recipient de 4 L. El calaix s'estira uns 15 cm per omplir-lo sense desconnectar res. Per netejar-lo del tot, el tub i el cable es desendollen.
2. **Pujada:** tub de silicona per dins de la columna esquerra del darrere, sense unions amagades.
3. **Repartidor:** tub horitzontal al fons, d'uns 10 mm de diàmetre interior i amb 6 sortides, sobre suports (al model actual, a alçada fixa). Cap unió ni sortida per sobre del mòdul de calor. L'aigua no arriba al sostre.
4. **Sortides:** tubs prims de la mateixa longitud, cadascun amb una pinça per ajustar-lo o tancar-lo. Una piqueta deixa la punta a l'aire, per sobre de la terra.
5. **Safata:** recull el sobrant i el torna al dipòsit per gravetat a través d'una malla. El desguàs és a l'esquerra, sobre el dipòsit, i mai sobre el compartiment sec.

El repartidor ample i les sortides estretes i iguals fan que tots els tests rebin una quantitat semblant. Els degotadors de jardí normals no serveixen: necessiten més pressió de la que fa la bomba.

### Tests o jardinera

| | Tests separats (per defecte) | Jardinera única |
|---|---|---|
| Mida màxima | 14 cm de diàmetre i uns 16 cm d'alt | 44 × 22 cm, o 44 × 32 cm sense calefactor |
| Quantitat | 5 amb calefactor, 6 sense | 1 |
| Sortides | Una per test, la resta tancades | Totes obertes i repartides al llarg |

- La jardinera ha de tenir forats de drenatge i anar sobre la mateixa safata. No cal cap peça diferent.
- Amb tests, les plantes han de tenir necessitats d'aigua semblants: hi ha un sol sensor. Va al test que s'assequi més de pressa.
- La PCB reserva un connector per a un segon sensor de sòl.

### Quantitats i seguretat

Estimacions a mesurar: de 25 a 35 ml per sortida en cada pols de 5 s, i d'una a dues setmanes d'autonomia.

- **Bomba aturada:** les sortides són més altes que el dipòsit, així que l'aigua del tub hi torna i no fa sifó.
- **Dipòsit buit:** el sensor de nivell bloqueja la bomba i s'envia un avís.
- **Sensor de sòl avariat:** es pot llegir com a terra seca. Per fer al firmware: màxim de polsos seguits, i avís si la humitat no puja després de regar.

## Calefactor opcional

Decidit el 22/12/2026: el calefactor és un extra, no part de la versió base.

| | Base | Amb calefactor |
|---|---|---|
| Consum estimat | 45 W (3,8 A) | 95 W (7,9 A) |
| Font de 12 V | 5 A | 10 A |

- **Mateixa PCB i mateixa estructura.** La base deixa lliures els connectors i els forats del mòdul, per poder-lo afegir després.
- **Detecció:** la NTC va amb el mòdul de calor. Si la placa no la detecta, el firmware bloqueja la sortida del calefactor i la web no l'ha de mostrar.
- **Afegir-lo després obliga a canviar la font** per la de 10 A i el fusible d'entrada. S'ha d'indicar a la tapa del connector.
- **La primera unitat el porta**, per validar les dues versions.
- **Sense mòdul no hi ha ventilador interior:** els extractors giren al mínim de tant en tant per moure l'aire.

## Calor i aire

- **Escalfar:** el ventilador del mòdul fa circular l'aire interior. Els extractors estan aturats.
- **Refrigerar:** els dos ventiladors de 120 mm extreuen pel sostre. L'aire entra per una reixa baixa amb aletes, de 156 cm² amb calefactor i 238 cm² sense. Els P12 Pro tenen pressió de sobres per a aquest pas.

Pèrdues estimades de la cambra: 4,8 W/°C (U de 3,9 al policarbonat i 5,5 a la porta, comptada encara de metacrilat, +25 % per juntes). Amb 50 W, el calefactor hauria de donar uns 10 °C més que l'habitació.

Graus per sobre de l'habitació, suposant que el cabal real és la meitat del nominal:

| Extracció | Llums (30 W) | Llums i 100 W de sol | Llums i 200 W de sol |
|---|---|---|---|
| 1 × 80 mm (proposta anterior) | 2,6 | 11 | 20 |
| 2 × 80 mm | 1,6 | 7 | 12 |
| 1 × 120 mm | 1,4 | 6 | 11 |
| **2 × 120 mm** | **0,8** | **3,5** | **6** |

Un ventilador no pot baixar de la temperatura de l'habitació. A l'estiu:

- Fora del sol directe.
- Llums encesos de nit o a primera hora, quan fa menys calor.
- Per fer al firmware: apagar els llums si la temperatura passa del màxim.

## Alimentació

| Càrrega | Tensió | Potència |
|---|---|---|
| Calefactor PTC | 12 V | 50 W |
| 2 barres LED | 12 V | 29 W |
| 2 extractors de 120 mm i ventilador del mòdul | 12 V | 10 W |
| Bomba | 5 V | 2 W |
| ESP32-S3, sensors i pèrdues | 3,3 V / 5 V | 4 W |
| **Total** | | **uns 95 W (7,9 A a 12 V)** |

Font externa de 12 V i 10 A amb marcatge CE. L'hivernacle no conté mai tensió de xarxa.

**Els llums van a 12 V i no a 5 V.** A 5 V, 30 W són 6 A pels contactes del sostre; a 12 V són 2,5 A. Els connectors magnètics habituals admeten 1 o 2 A per contacte.

## Contactes del sostre

Per abaixar el cost, la versió base porta un connector normal que s'endolla a mà en posar el sostre. Els contactes magnètics que es descriuen aquí són un extra de 6 €, amb la mateixa PCB i els mateixos 8 senyals.

Connector magnètic de molla de 8 contactes, com a mínim de 2 A cadascun:

| Contacte | Senyal |
|---|---|
| 1, 2 | +12 V del sostre |
| 3 | GND |
| 4, 5 | Retorn LED 1 i LED 2 |
| 6 | PWM dels 2 extractors |
| 7 | Tacòmetre (del primer extractor) |
| 8 | Detecció de sostre posat |

- La part exposada de la base no té tensió si el sostre no hi és: un interruptor d'estat sòlid només activa els 12 V amb la detecció tancada.
- Els contactes de la base queden verticals i sota una visera, perquè no s'hi aturi la condensació.
- Els imants centren; el pes del sostre l'aguanten les columnes, no els contactes.

## PCB

- **Mòdul:** ESP32-S3-WROOM-1 (N8). USB natiu, sense xip USB-sèrie.
- **Entrada:** 12 V, fusible de 10 A (5 A a la versió base), protecció de polaritat inversa i TVS.
- **Reguladors:** commutats, 12 V a 5 V i 5 V a 3,3 V.
- **Sortides:** MOSFET SMD de nivell lògic especificats a 3,3 V o menys. Els IRLZ44N de la v1 no garanteixen la resistència a 3,3 V.
- **Muntatge:** la fàbrica solda tot l'SMD. A mà només connectors, portafusibles i borns.
- **Connectors:** JST amb clau de posició, de mides diferents perquè no es puguin intercanviar.

| Funció | GPIO | | Funció | GPIO |
|---|---|---|---|---|
| Humitat del sòl (ADC1) | 4 | | Ventilador del calefactor | 14 |
| Nivell d'aigua | 5 | | PWM extractors | 18 |
| NTC del calefactor (ADC1) | 6 | | Tacòmetre extractor | 15 |
| I2C SDA / SCL | 8 / 9 | | Sostre posat | 17 |
| Calefactor | 10 | | LED verd: connectat | 21 |
| Bomba | 11 | | LED groc: connectant | 47 |
| Llum 1 / 2 | 12 / 13 | | LED vermell: sense connexió | 48 |
| Botó (arrencada / esborrar Wi-Fi) | 0 | | USB D− / D+ | 19 / 20 |
| Humitat del sòl 2, reserva (ADC1) | 7 | | | |

## Cost estimat per unitat (sèrie de 5)

Versió base, sense calefactor. Preus de botiga consultats el 22/12/2026.

| Partida | € | D'on surt |
|---|---|---|
| PETG, uns 2,69 kg a 12 €/kg | 32 | Pes del model. Botigues: de 10,5 a 17 €/kg |
| PCB amb SMD muntat i components | 24 | Estimació |
| PVC espumat de 3 mm, 0,96 m² | 15 | Leroy Merlin: 24,48 € la planxa de 2 m². 3 planxes per a 5 unitats |
| 2 barres LED | 14 | Ledbox: 25,95 € per a 3 unitats. Perfil estimat |
| 2 extractors de 120 mm | 14 | LDLC: 34,75 € el paquet de 5 |
| Font de 12 V i 5 A | 10 | ManoMano: 9,14 €. Falta confirmar CE i endoll |
| Columnes d'alumini | 10 | Leroy Merlin: 12,39 € la barra de 2,5 m. 4 barres per a 5 unitats |
| Bomba i tubs | 9 | Estimació |
| Connector del sostre, cable i cargols | 7 | Connector: 2,25 € a Bits & Parts. La resta, estimació |
| Sensors, sense el de llum | 7 | Estimació |
| Policarbonat cel·lular de 4 mm, 0,55 m² | 6 | Leroy Merlin: 6,63 €/m². 2 planxes per a 5 unitats |
| Safata, repartidor i pinces | 6 | Estimació |
| Recipient d'aigua | 4 | Estimació |
| Cola, silicona i làmina de les aletes | 4 | Estimació |
| **Total** | **162** | |

Les planxes es tallen a casa amb cúter (decidit el 22/12/2026). **No inclou** els enviaments, les eines ni els recanvis.

| Extra | € |
|---|---|
| Calefactor amb separadors, escut i fusible tèrmic (16 €) i font de 10 A (+10 €) | +26 |
| Contactes magnètics al sostre | +6 |
| Porta de metacrilat, més transparent | +5, sense contrastar |
| Sensor de llum | +3 |

Amb calefactor són 188 €. Sense sensor de llum, els llums només poden anar per horari: no s'apaguen sols quan ja hi ha prou claror, com feia la v1. La PCB en conserva el connector i el frontal, el forat.

De la versió 0.2 a la 0.3, el plàstic baixa de 2,94 a 2,60 kg amb el mateix càlcul (el 3,15 kg anterior era una estimació més grollera). El que queda fa feina estructural. El conducte dels cables i la caixa de connexions de la 0.4 n'afegeixen uns 60 g.

## Pendent abans de donar cap unitat

- Identitat i token propis per aparell, fora del binari. Ara el binari de l'OTA porta el `DEVICE_ID` i el token de la v1.
- Sessió d'usuari de veritat a l'API. Ara es refia del `user_id` que envia el navegador.
- Canviar l'`API_TOKEN` actual, que és dins del repositori.
- Límit de polsos de reg seguits al firmware (vegeu «Reg»).
- Llindars nous del sensor de llum al firmware (vegeu «Connexió del sostre i cables»).

## Ordre de treball

1. Comprar un component de cada i mesurar-ne mides, consum i temperatura.
2. Model 3D de l'estructura (build123d, exportat a STEP i STL). Fet en primera versió.
3. Esquema i PCB a KiCad, amb la mida del compartiment ja fixada.
4. Muntar una sola unitat i mesurar-ne temperatura, consum i fuites.
5. Corregir i fabricar les altres quatre.
