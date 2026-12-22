# Hivernacle v2: disseny de partida

Data: 22/12/2026. Estat: proposta sobre paper. No hi ha res modelat, comprat ni provat.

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
- **Peces impreses:** cantonades, guies dels panells, suports i tapes, totes de menys de 220 mm. Les parets grans no s'imprimeixen: són planxa tallada.
- **Panells:** policarbonat cel·lular de 4 mm als laterals, al darrere i al sostre. Porta frontal de metacrilat de 3 mm.
- **Aigua:** recipient alimentari comercial d'uns 4 L dins d'un calaix frontal. No s'imprimeix, perquè les peces FDM solen filtrar.
- **Compartiment sec:** envà complet entre aigua i electrònica, PCB sobre separadors i cap forat al sostre del compartiment. Els cables entren amb un bucle de degoteig.
- **Material imprès:** PETG. Res imprès en contacte amb el calefactor.

## Components triats

Cal comprar-ne un de cada i mesurar-lo abans de fer les 5 unitats.

| Funció | Model | Dades del venedor |
|---|---|---|
| Calefactor | PTC aïllat amb ventilador, 12 V 50 W, 87,5 × 60 × 42 mm (Yidu MZ60-FJ50-12V-JY o equivalent) | Aletes sense tensió, cables separats per al calefactor i el ventilador, forats a 75 × 40 mm |
| Fusible tèrmic | Cantherm SDF DF077S, 77 °C, 10 A | S'ha de crimpar, no soldar. Confirmar l'ús en contínua |
| Llums | Tira Ledbox SMD2835 de 12 V, 4000 K, IP65 (ref. LD1050332) sobre perfil d'alumini | 18 W/m, CRI 85, es talla cada 25 mm |
| Bomba | Elecrow de 5 V sense escombretes, submergible | Fins a 200 L/h, elevació de 0,4 a 1,5 m, de 3,5 a 9 V |
| Extracció | 2 × Arctic P12 PWM PST de 120 mm | 95,7 m³/h i 0,08 A cadascun |

- **Llums:** 4 trams de 40 cm, 2 per barra. Són 1,6 m i 29 W. Cada rotllo de 5 m dona per a 3 unitats. Estimació de 150 a 200 µmol/m²/s, suficient per a planters, enciam i aromàtiques, però no per a tomàquets.
- **Bomba:** l'aigua ha de pujar uns 35 cm. Cal mesurar els ml per segon i ajustar la durada del pols (vegeu «Reg»).
- **Calefactor:** el fabricant no diu la temperatura de la superfície i avisa que no hi pot degotar aigua. Va sota una visera, dins d'un conducte metàl·lic, i el seu ventilador ha de continuar girant una estona després d'apagar-lo.

## Reg

Degoteig amb una sortida per test i retorn del sobrant al dipòsit.

1. **Dipòsit:** bomba submergida al recipient de 4 L. El calaix s'estira uns 15 cm per omplir-lo sense desconnectar res. Per netejar-lo del tot, el tub i el cable es desendollen.
2. **Pujada:** tub de silicona per dins de la columna esquerra del darrere, sense unions amagades.
3. **Repartidor:** tub horitzontal al fons, d'uns 10 mm de diàmetre interior i amb 6 sortides, sobre suports d'alçada ajustable. Cap unió ni sortida per sobre del mòdul de calor. L'aigua no arriba al sostre.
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
| Consum estimat | 39 W (3,3 A) | 89 W (7,4 A) |
| Font de 12 V | 5 A | 10 A |

- **Mateixa PCB i mateixa estructura.** La base deixa lliures els connectors i els forats del mòdul, per poder-lo afegir després.
- **Detecció:** la NTC va amb el mòdul de calor. Si la placa no la detecta, el firmware bloqueja la sortida del calefactor i la web no l'ha de mostrar.
- **Afegir-lo després obliga a canviar la font** per la de 10 A i el fusible d'entrada. S'ha d'indicar a la tapa del connector.
- **La primera unitat el porta**, per validar les dues versions.
- **Sense mòdul no hi ha ventilador interior:** els extractors giren al mínim de tant en tant per moure l'aire.

## Calor i aire

- **Escalfar:** el ventilador del mòdul fa circular l'aire interior. Els extractors estan aturats.
- **Refrigerar:** els dos ventiladors de 120 mm extreuen pel sostre. L'aire entra per una reixa baixa amb malla, d'almenys 200 cm² en total.

Pèrdues estimades de la cambra: 4,8 W/°C (U de 3,9 al policarbonat i 5,5 al metacrilat, +25 % per juntes). Amb 50 W, el calefactor hauria de donar uns 10 °C més que l'habitació.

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
| 2 extractors de 120 mm i ventilador del mòdul | 12 V | 4 W |
| Bomba | 5 V | 2 W |
| ESP32-S3, sensors i pèrdues | 3,3 V / 5 V | 4 W |
| **Total** | | **uns 89 W (7,4 A a 12 V)** |

Font externa de 12 V i 10 A amb marcatge CE. L'hivernacle no conté mai tensió de xarxa.

**Els llums van a 12 V i no a 5 V.** A 5 V, 30 W són 6 A pels contactes del sostre; a 12 V són 2,5 A. Els connectors magnètics habituals admeten 1 o 2 A per contacte.

## Contactes del sostre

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

Estimació pròpia, amb una part dels preus contrastats a botigues el 22/12/2026. No inclou eines, recanvis ni enviaments als amics.

| Partida | € |
|---|---|
| PCB amb SMD muntat i components | 24 |
| Font de 12 V i 10 A | 20 |
| Panells transparents | 16 |
| Planxes de la base i el sostre | 16 |
| 2 barres LED | 14 |
| Contactes, imants, connectors, cable i cargols | 13 |
| Calefactor amb ventilador, conducte i fusible tèrmic | 16 |
| PETG | 12 |
| Sensors | 10 |
| 2 extractors de 120 mm | 17 |
| Bomba i tubs | 9 |
| Safata, repartidor i pinces | 6 |
| Columnes d'alumini | 5 |
| Recipient d'aigua | 4 |
| **Total** | **182** |

Aquest total és el de la versió completa, amb calefactor. Sense calefactor i amb la font de 5 A s'estalvien 24 €.

| Versió | Amb calefactor | Base, sense calefactor |
|---|---|---|
| Sense retalls | 182 € | 158 € |
| Connector normal al sostre, sense imants (−6 €) | 176 € | 152 € |
| A més, porta de policarbonat (−5 €) | 171 € | 147 € |
| A més, sense sensor de llum (−3 €) | 168 € | 144 € |

Els 100 € no són realistes amb aquesta mida.

## Pendent abans de donar cap unitat

- Identitat i token propis per aparell, fora del binari. Ara el binari de l'OTA porta el `DEVICE_ID` i el token de la v1.
- Sessió d'usuari de veritat a l'API. Ara es refia del `user_id` que envia el navegador.
- Canviar l'`API_TOKEN` actual, que és dins del repositori.
- Límit de polsos de reg seguits al firmware (vegeu «Reg»).

## Ordre de treball

1. Comprar un component de cada i mesurar-ne mides, consum i temperatura.
2. Model 3D de l'estructura (build123d, exportat a STEP i STL).
3. Esquema i PCB a KiCad, amb la mida del compartiment ja fixada.
4. Muntar una sola unitat i mesurar-ne temperatura, consum i fuites.
5. Corregir i fabricar les altres quatre.
