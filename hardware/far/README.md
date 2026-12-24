# El Far

Alternativa a la v2, pensada des de zero. Data: 24/12/2026. Estat: primera idea en 3D (0.1). No hi ha res imprès, comprat ni provat.

![Tancat](imatges/far_tancat.png)

## La idea

Un cilindre en lloc d'una caixa. Una làmina de plàstic d'1 mm, corbada, es torna rígida sola: no calen marcs ni panells.

- **Aigua a baix, electricitat a dalt.** A la zona de l'aigua només hi ha la bomba de baixa tensió i els sensors.
- **És una campana.** Tot el que es veu per fora s'aixeca d'una peça. El dipòsit, la safata i els tests es queden a taula.
- **Peces repetides.** Cada anell són quatre quarts iguals: amb 4 models es fan els 4 anells.

Mides: 42 × 42 cm i 66 cm d'alt. Hi caben 7 tests de 13 cm.

## Com funciona

![Tall](imatges/far_tall.png)

- **Reg per inundació:** la bomba omple la safata uns 2 cm (1 L), els tests beuen per sota i, quan s'atura, l'aigua torna al dipòsit per la mateixa entrada. Un sobreeixidor marca el nivell màxim, encara que la bomba no s'aturés. No hi ha cap tub ni degotador a la vista.
- **Omplir:** s'aboca l'aigua directament a la safata. Al dipòsit n'hi caben uns 8 L.
- **Aire:** un ventilador de 120 mm a dalt empeny aire de l'habitació cap a dins. Refreda els llums, passa per l'electrònica i surt per les ranures de baix (127 cm²). L'electrònica rep aire sec, no el de les plantes.
- **Llum:** 1,4 m de tira LED (26 W) sota un plat d'alumini de 30 cm, com els de pizza, que fa de radiador. La calor es queda a dins i escalfa una mica quan el ventilador va lent.
- **Estat del Wi-Fi:** els tres LED van darrere de la corona blanca. Si la làmina és translúcida, s'il·lumina tota, com un far.
- **Sensors:** el BME280 penja de la corona dins d'una funda ventilada. Un sensor de terra i un de nivell completen el conjunt.

## Obrir-lo

| Porta | Campana |
|---|---|
| ![Porta oberta](imatges/far_obert.png) | ![Campana aixecada](imatges/far_campana.png) |

- **Cada dia:** la porta gira per darrere de la làmina fixa i deixa uns 23 cm de pas.
- **Per netejar:** es desendolla el connector de la bomba i els sensors, i s'aixeca la campana. Cal espai lliure a sobre.

## Comparació amb la v2

| | V2 base | El Far |
|---|---|---|
| Mida | 50 × 40 × 60 cm | 42 × 42 × 66 cm |
| Tests | 6 de 14 cm | 7 de 13 cm |
| Espai que ocupa a taula | 0,20 m² | 0,14 m² |
| Plàstic imprès | 2,69 kg | 1,78 kg |
| Peces de planxa o làmina per tallar | 21 | 4 |
| Calefactor | Opcional | No n'hi ha |
| Cost estimat | 162 € | 136 € |

## Cost estimat per unitat (sèrie de 5)

| Partida | € | D'on surt |
|---|---|---|
| PCB muntada | 24 | Estimació, la mateixa que a la v2 |
| PETG, 1,78 kg a 12 €/kg | 21 | Pes del model |
| Làmina transparent d'1 mm i làmina blanca | 12 | Transparent: Ultraplast (Letònia), uns 22 € la de 1250 × 2050 mm. Sense transport |
| 4 tubs rodons de 16 mm i 61 cm | 12 | Estimació. No he trobat cap barra d'alumini de 2,5 m |
| Font de 12 V i 5 A | 10 | ManoMano: 9,14 € |
| Sensors, amb el de llum | 10 | Estimació |
| Tira LED | 8 | Ledbox: 25,95 € els 5 m |
| Bomba i tub | 8 | Estimació |
| Safata rodona | 8 | Estimació. La de 35 cm val 9,79 € a Leroy Merlin |
| Ventilador de 120 mm | 7 | LDLC: 34,75 € el paquet de 5 |
| Connector, cable i cargols | 6 | Estimació |
| Dipòsit rodó | 5 | Estimació |
| Plat d'alumini de 30 cm | 3 | Estimació |
| Segellat | 2 | Estimació |
| **Total** | **136** | |

No inclou els enviaments.

## Què pot fallar

- **Safata i dipòsit:** el model necessita una safata de 38,6 cm i un dipòsit de 34 cm de vora i 13 cm d'alt. No he trobat cap producte amb aquestes mides. És el primer que cal buscar, i després adaptar el model.
- **Fred:** sense calefactor només serveix per a interiors temperats.
- **Mateixa aigua per a tots:** si una planta es posa malalta, el reg ho pot encomanar a les altres.
- **Firmware:** omplir la safata demana de mig minut a un minut de bomba. El límit actual és de 6 segons.
- **Làmina corbada:** cal provar que la porta llisqui bé i que la làmina no s'obri amb el temps.
- **Forats a la safata:** se n'han de fer dos de 16 mm, i segellar-los.
- **Sense modelar:** suport del sensor de nivell, connector de la campana, i fixació dels tubs als anells.

## Generar els fitxers

Fa servir l'entorn de `hardware/v2`. Des d'aquesta carpeta:

```
uv run --project ../v2 python far.py
uv run --project ../v2 python vistes.py
```

`far.py` crea a `sortida/` el STEP i els STL. Comprova que cap peça se solapi, que la porta giri, que la campana s'aixequi i que tot hi càpiga a la impressora. No comprova la resistència.
