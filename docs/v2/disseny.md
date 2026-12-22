# Hivernacle v2: disseny de partida

Data: 22/12/2026. Estat: proposta sobre paper. No hi ha res modelat, comprat ni provat.

![Secció frontal](estructura.svg)

## Requisits

- 50 × 40 cm de planta i 60 cm d'alçada.
- 2 ventiladors, 1 calefactor, 2 llums, 1 bomba.
- Cables amagats, compartiment per a l'aigua i compartiment per a la PCB.
- Sostre extraïble amb pas de corrent per contacte.
- 5 unitats per a beta testers. Màxim 150 € per unitat, idealment 100 €.
- Fabricable amb una Ender-3 V3 KE (220 × 220 × 240 mm) i soldant només components grans.

## Estructura

| Zona | Alçada | Contingut |
|---|---|---|
| Sostre | 70 mm | 2 barres LED, ventilador d'extracció, contactes |
| Cambra | 390 mm | Plantes, sensors, mòdul de calor |
| Base | 140 mm | Dipòsit a l'esquerra, compartiment sec a la dreta |

- **Esquelet:** la base i el sostre són dues caixes, unides per 4 columnes de tub quadrat d'alumini de 20 × 20 mm. Els cables i el tub de reg pugen per dins de les columnes del darrere.
- **Peces impreses:** cantonades, guies dels panells, suports i tapes, totes de menys de 220 mm. Les parets grans no s'imprimeixen: són planxa tallada.
- **Panells:** policarbonat cel·lular de 4 mm als laterals, al darrere i al sostre. Porta frontal de metacrilat de 3 mm.
- **Aigua:** recipient alimentari comercial d'uns 4 L dins d'un calaix frontal. No s'imprimeix, perquè les peces FDM solen filtrar.
- **Compartiment sec:** envà complet entre aigua i electrònica, PCB sobre separadors i cap forat al sostre del compartiment. Els cables entren amb un bucle de degoteig.
- **Material imprès:** PETG. Res imprès en contacte amb el calefactor.

## Calor i aire

Els dos ventiladors tenen funcions diferents:

1. **Recirculació:** fa passar l'aire interior pel calefactor. No porta aire fred de fora quan s'està escalfant.
2. **Extracció:** al sostre, amb una entrada d'aire passiva a baix.

Estimacions, a validar amb la primera unitat:

| Càlcul | Resultat |
|---|---|
| Pèrdues de la cambra (U de 3,9 al policarbonat i 5,5 al metacrilat, +25 % per juntes) | uns 4,8 W/°C |
| Calefactor de 50 W | uns 10 °C per sobre de l'habitació |
| Extracció a 20 m³/h (la meitat del cabal nominal) amb 30 W de llums | uns 3 °C per sobre de l'habitació |
| El mateix amb 100 W més de sol directe | uns 11 °C per sobre de l'habitació |

Un ventilador no pot baixar de la temperatura de l'habitació. A l'estiu, l'hivernacle no pot estar a ple sol.

**Calefactor:** els PTC de 12 V i 50 W poden arribar a uns 200 °C a la superfície segons el model. Va dins d'un conducte metàl·lic, amb reixa i amb un fusible tèrmic en sèrie que talli encara que falli el firmware o el MOSFET.

## Alimentació

| Càrrega | Tensió | Potència |
|---|---|---|
| Calefactor PTC | 12 V | 50 W |
| 2 barres LED | 12 V | 30 W |
| 2 ventiladors de 80 mm PWM | 12 V | 3 W |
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
| 6 | PWM del ventilador |
| 7 | Tacòmetre |
| 8 | Detecció de sostre posat |

- La part exposada de la base no té tensió si el sostre no hi és: un interruptor d'estat sòlid només activa els 12 V amb la detecció tancada.
- Els contactes de la base queden verticals i sota una visera, perquè no s'hi aturi la condensació.
- Els imants centren; el pes del sostre l'aguanten les columnes, no els contactes.

## PCB

- **Mòdul:** ESP32-S3-WROOM-1 (N8). USB natiu, sense xip USB-sèrie.
- **Entrada:** 12 V, fusible de 10 A, protecció de polaritat inversa i TVS.
- **Reguladors:** commutats, 12 V a 5 V i 5 V a 3,3 V.
- **Sortides:** MOSFET SMD de nivell lògic especificats a 3,3 V o menys. Els IRLZ44N de la v1 no garanteixen la resistència a 3,3 V.
- **Muntatge:** la fàbrica solda tot l'SMD. A mà només connectors, portafusibles i borns.
- **Connectors:** JST amb clau de posició, de mides diferents perquè no es puguin intercanviar.

| Funció | GPIO | | Funció | GPIO |
|---|---|---|---|---|
| Humitat del sòl (ADC1) | 4 | | PWM recirculació | 14 |
| Nivell d'aigua | 5 | | PWM extracció | 18 |
| NTC del calefactor (ADC1) | 6 | | Tacòmetre 1 / 2 | 15 / 16 |
| I2C SDA / SCL | 8 / 9 | | Sostre posat | 17 |
| Calefactor | 10 | | LED verd: connectat | 21 |
| Bomba | 11 | | LED groc: connectant | 47 |
| Llum 1 / 2 | 12 / 13 | | LED vermell: sense connexió | 48 |
| Botó (arrencada / esborrar Wi-Fi) | 0 | | USB D− / D+ | 19 / 20 |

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
| Calefactor, conducte i fusible tèrmic | 12 |
| PETG | 12 |
| Sensors | 10 |
| 2 ventiladors | 10 |
| Bomba i tubs | 5 |
| Columnes d'alumini | 5 |
| Recipient d'aigua | 4 |
| **Total** | **161** |

| Retall | Estalvi | Què es perd |
|---|---|---|
| Connector normal al sostre, sense imants | 6 € | S'ha d'endollar a mà |
| Porta de policarbonat | 5 € | No es veuen bé les plantes |
| Sense sensor de llum | 3 € | Els llums van només per horari |
| Sense calefactor, amb una font de 5 A | 20 € | No escalfa a l'hivern |

Amb els dos primers retalls queda a 150 €. Amb tots, a 127 €. Els 100 € no són realistes amb aquesta mida.

## Pendent abans de donar cap unitat

- Identitat i token propis per aparell, fora del binari. Ara el binari de l'OTA porta el `DEVICE_ID` i el token de la v1.
- Sessió d'usuari de veritat a l'API. Ara es refia del `user_id` que envia el navegador.
- Canviar l'`API_TOKEN` actual, que és dins del repositori.
- Límit de polsos de reg seguits: un sensor de sòl desconnectat es pot llegir com a terra seca.

## Ordre de treball

1. Triar calefactor, barres LED i bomba concrets, i comprar-ne un de cada.
2. Model 3D de l'estructura (build123d, exportat a STEP i STL).
3. Esquema i PCB a KiCad, amb la mida del compartiment ja fixada.
4. Muntar una sola unitat i mesurar-ne temperatura, consum i fuites.
5. Corregir i fabricar les altres quatre.
