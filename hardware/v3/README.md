# V3: el millor de la v2 i del Far

Data: 24/12/2026. Estat: model 3D 0.2, amb plànols de tall i [guia de muntatge](MUNTATGE.md). No hi ha res imprès, comprat ni provat.

![Tancat](imatges/v3_tancat.png)

| | V2 amb calefactor | El Far | **V3** |
|---|---|---|---|
| Cost estimat, amb sensor de llum | 191 € | 136 € | **128 €** |
| Calefactor | 50 W | No | **32 W, inclòs** |
| Escalfa per sobre de l'habitació | +10 °C | 0 | **+5 a +8 °C** |
| Plàstic imprès | més de 2,69 kg | 1,78 kg | **0,36 kg** |
| Peces de planxa o làmina | 21 | 4 | 7, i 4 tires d'alumini i 4 de suro |
| Tests | 5 de 14 cm | 7 de 13 cm | 6 de 13 cm |
| Mida (cm) | 50 × 40 × 60 | 42 × 42 × 66 | 47 × 38 × 63 |

## Cal calefactor?

Sí. Un hivernacle sense calefactor només pot refredar: de nit, amb els llums apagats, en unes hores queda gairebé a la temperatura de l'habitació.

| Habitació, de nit | Sense calefactor | Amb 32 W, com a màxim | Què vol dir |
|---|---|---|---|
| 18 °C | 18 °C | 26 °C | Prescindible, excepte per germinar més de pressa |
| 15 °C | 15 °C | 23 °C | El pebrot necessita 16 °C o més per germinar |
| 10 °C (galeria) | 10 °C | 18 °C | L'alfàbrega es fa malbé per sota de 10 a 12 °C |
| 5 °C | 5 °C | 13 °C | No és un aparell per a l'exterior a l'hivern |

El que no cal és el calefactor de la v2. De dia, els llums ja donen uns +6 °C. El calefactor fa falta sobretot de nit, quan els llums estan apagats, i per això els dos comparteixen la **mateixa font de 5 A**.

Aquesta taula suposa els 32 W sencers. Si s'han de limitar les plaques (vegeu «Seguretat del calefactor»), pot quedar en uns 5 °C de més en lloc de 8.

Gasta uns 0,2 kWh per nit de 10 hores amb l'habitació a 15 °C i l'interior a 20 °C.

## El problema de control de la v1

`docs/export.csv` té les dades de la nit del 4 de maig de 2026. Entre les 0 i les 6 h, el calefactor i el ventilador es van anar tornant: escalfar fins a uns 23,3 °C, ventilar fins a uns 22 °C, i tornar a començar cada 45 minuts.

El programa apunta al punt mig entre el mínim i el màxim, i corregeix cap als dos costats. La solució no costa res: **escalfar només per sota del mínim, ventilar només per sobre del màxim, i no fer res entremig.** Està per fer al firmware.

## Com funciona

![Tall](imatges/v3_tall.png)

- **Campana:** la part de dalt és tancada i l'aire només pot entrar per baix, pel darrere. L'aire calent puja i es queda dins.
- **Vàlvula sense motor:** un disc de plàstic de 4 g tapa la sortida. El ventilador l'aixeca i, quan s'atura, cau i tanca.
- **Aïllament:** policarbonat cel·lular i 2 cm de suro blanc al darrere i al sostre. El suro costa 1 € i baixa les pèrdues de 5,1 a 4,0 W/°C.
- **Calor des de baix:** dues plaques d'alumini amb sis resistències, sota la safata. Escalfen les arrels i l'aire puja sol: no cal cap altre ventilador.
- **Reg per inundació,** com al Far: la bomba omple uns 2 cm, els tests beuen i l'aigua torna al dipòsit.
- **Electrònica al sostre,** separada de la humitat. Els cables baixen per dins dels tubs del darrere.

![Safata, calefactor i dipòsit](imatges/v3_calor.png)

La safata i el dipòsit són la mateixa caixa d'IKEA (TROFAST, 42 × 30 × 10 cm). El dipòsit fa uns 8 L.

![Obert](imatges/v3_obert.png)

La porta s'aguanta amb imants: s'inclina, s'aixeca un centímetre i surt sencera. Llavors la safata i el dipòsit surten per davant.

## D'on surt l'estalvi

- **Els panells aguanten i les cantonades només uneixen.** No hi ha marcs ni guies: 41 peces petites de 14 models, i cap de més de 17 cm.
- **Tubs elèctrics de PVC** en lloc de perfils d'alumini: de 10 a 2 €.
- **Un ventilador en lloc de dos.** Al sol farà una mica més de calor (vegeu la taula).
- **La mateixa font** amb calefactor o sense: 10 € menys.
- **Dues caixes estàndard** substitueixen el calaix, el terra i el repartidor d'aigua.

| Per sobre de l'habitació, ventilant | V2 | V3 |
|---|---|---|
| Només els llums | +0,8 °C | +1,0 °C |
| Llums i 100 W de sol | +3,5 °C | +4,9 °C |
| Llums i 200 W de sol | +6 °C | +8,7 °C |

## Rigidesa

Calculat amb `rigidesa.py`, amb valors habituals dels materials:

| Què | Model 0.1 | Model 0.2 |
|---|---|---|
| Fons de la safata, amb 9 kg de tests molls | baixava 14 mm | 2,4 mm, amb una columna central |
| Sostre, amb el ventilador i els llums | baixava uns 22 mm | uns 3 mm, enganxat als panells i amb una biga davant |

- **Els panells són l'estructura.** Enganxats amb silicona, una empenta de 2 kg a dalt mou la caixa menys d'1 mm. Sense enganxar-los, els tubs sols cedirien uns 7 cm.
- **Els tubs** aguanten uns 15 kg cadascun abans de vinclar-se: no s'hi ha de seure ningú, però un llibre a sobre no és cap problema.

El càlcul suposa que la silicona agafa bé i que el fons de la caixa fa 2 mm de gruix. El fred, la calor i el temps no hi compten.

## Cost estimat per unitat (sèrie de 5)

| Partida | € | D'on surt |
|---|---|---|
| PCB muntada | 24 | Estimació, la mateixa que a la v2 |
| 2 caixes TROFAST i una tapa | 10 | IKEA: de 3 a 5,50 € la caixa segons l'oferta. Tapa estimada |
| Font de 12 V i 5 A | 10 | ManoMano: 9,14 € |
| Sensors, amb el de llum | 10 | Estimació |
| Planxa d'alumini de 500 × 250 × 0,5 mm | 9 | Leroy Merlin: 8,79 €. Serveix per als llums i el calefactor |
| Policarbonat cel·lular de 4 mm | 8 | Leroy Merlin: 6,63 €/m². 3 planxes per a 5 unitats |
| 6 resistències de 27 Ω i 25 W, 2 tèrmics, NTC i separadors de niló | 10 | Estimació. A RS, una de semblant val 5,45 €: cal comprar-les en un altre lloc |
| Tira LED, 1,44 m | 8 | Ledbox: 25,95 € els 5 m |
| Bomba i tub | 8 | Estimació |
| Ventilador de 120 mm | 7 | LDLC: 34,75 € el paquet de 5 |
| Connectors, cable i cargols | 7 | Estimació |
| PVC espumat de 3 mm | 5 | Leroy Merlin: 24,48 €. 1 planxa per a 5 unitats |
| Imants, silicona, vinil i acetat | 5 | Estimació |
| PETG, 0,36 kg a 12 €/kg | 4 | Pes del model |
| 4 tubs de PVC de 16 mm | 2 | Leroy Merlin França: 1,49 € la barra de 2,4 m |
| Suro blanc de 20 mm | 1 | Leroy Merlin: 1,60 €/m² |
| **Total** | **128** | |

No inclou enviaments ni eines. La primera unitat sola surt més cara, perquè les planxes es compren senceres.

## Seguretat del calefactor

- Tot va a 12 V. No hi ha cap element al roig ni cap ventilador que es pugui encallar.
- **Les plaques s'escalfen força:** amb tota la potència, el punt més calent queda de 39 a 58 °C per sobre de l'aire que l'envolta, segons com circuli. Amb l'aire a 22 °C són de 61 a 80 °C, i el PETG s'estova cap als 75 o 80 °C.
- Per això cal pintar-les de negre mat, limitar-les a 60 °C amb la NTC i posar a cada una un tèrmic de 70 °C en sèrie, que talla encara que falli el programa. Si l'aire hi circula malament, aquest límit deixa el calefactor en uns +5 °C en lloc de +8.
- Els contactes de les resistències han d'anar aïllats: tenen aigua a sobre i a sota.

## Per comprovar abans de fer-ne cinc

1. **Calefactor:** muntar una placa i mesurar-ne la temperatura. És el que més pot canviar el disseny.
2. **Caixa TROFAST:** mesurar-la. El model suposa un fons de 38,4 × 26,4 cm. També cal veure si aguanta uns 9 kg amb els suports del model.
3. **Rigidesa:** comprovar a la primera unitat el que diu el càlcul.
4. **Vàlvula:** que el disc s'aixequi amb el ventilador a poca velocitat i tanqui bé.
5. **Firmware:** el control nou de temperatura, el límit de la bomba (ara 6 s, i inundar demana de mig minut a un minut) i el límit de les plaques.
6. **Reg compartit:** si una planta es posa malalta, l'aigua ho pot encomanar a les altres.

Sense modelar: el connector que permet treure la safata i el dipòsit, i les brides dels cables.

## Generar els fitxers

```
uv run --project ../v2 python estructura.py
uv run --project ../v2 python vistes.py
uv run --project ../v2 python tall.py
uv run --project ../v2 python termica.py
uv run --project ../v2 python rigidesa.py
```

`estructura.py` crea a `sortida/` el STEP, els STL i les llistes de peces i de forats. `tall.py` en fa els plànols. Comprova que cap peça se solapi, que la porta, la safata i el dipòsit puguin sortir, que cada cargol tingui material al voltant i que tot càpiga a la impressora.
