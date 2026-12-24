# Muntatge de la V3

Versió 0.2 del model. **No s'ha muntat mai:** la primera unitat servirà per corregir aquesta guia.

## Abans de tallar res

1. Compra una caixa TROFAST de 42 × 30 × 10 cm i la tapa, i un tub de PVC de 16 mm.
2. Mesura el fons de la caixa per fora. Si no fa 38,4 × 26,4 cm, canvia `CAIXA_BASE` a `estructura.py` i torna a generar-ho tot.
3. Imprimeix un `peu`, un `escaire` i un `clip_cable` (uns 26 g). El tub hi ha d'entrar sense joc, i el policarbonat ha d'encaixar al canal del peu.

## Peces

**Tallar**

- [Mides i forats de cada peça](planols/mides_i_forats.svg)
- Policarbonat: [1 unitat](planols/tall_policarbonat_1u.svg) o [5 unitats](planols/tall_policarbonat_5u.svg)
- PVC: [1 unitat](planols/tall_pvc_1u.svg) o [5 unitats](planols/tall_pvc_5u.svg)
- 4 tubs de 579 mm
- Suro blanc: 456 × 572 mm per al darrere; per al sostre, 330 × 96 mm (2) i 153 × 124 mm (1)

Els canals del policarbonat van sempre en vertical.

**Imprimir (PETG, 0,36 kg)**

| Peça | Quantitat | | Peça | Quantitat |
|---|---|---|---|---|
| peu | 4 | | suport_llum | 6 |
| escaire | 8 | | pota_placa | 4 |
| columna | 3 | | reixa_valvula | 1 |
| separador | 7 | | barret | 1 |
| sobreeixidor | 1 | | sonda | 1 |
| entrada_aigua | 1 | | pom | 1 |
| suport_nivell | 1 | | clip_cable | 2 |

**Cargols**

| On | Quantitat | Mida |
|---|---|---|
| Panells als escaires | 12 | M3 × 12 |
| Tapa als escaires | 8 | M3 × 16 |
| Ventilador, de sota el sostre fins al barret | 4 | M3 × 45 |
| Suports dels llums | 12 | M3 × 8 |
| Placa electrònica | 4 | M3 × 16 i femella |
| Pom | 1 | M3 × 12 |
| Resistències | 12 | M3 × 6 i femella |
| Plaques del calefactor | 8 | Separador de niló M3 × 8, amb cargols de niló |

També calen 4 imants de 10 mm de diàmetre: 2 de 3 mm de gruix i 2 de 2 mm.

## Ordre

**1. Sostre, sobre la taula**

1. Cargola els 6 suports i les 2 barres de llum per sota del sostre.
2. Per sobre, posa la placa electrònica i els trossos de suro.
3. Enganxa la sonda per sota i passa'n el cable.

**2. Esquelet**

1. Clava els 4 tubs als peus.
2. Enfila un escaire a cada tub, amb la ranura del cable cap avall. Als dos del davant, enganxa-hi abans els imants de 3 mm.
3. Posa el sostre a sobre, i després els altres 4 escaires amb la ranura cap amunt.
4. Passa els cables per dins dels tubs del darrere: per un, l'alimentació; per l'altre, la bomba, el calefactor i els sensors.

**3. Panells**

1. Presenta els laterals als canals dels peus i cargola'ls als escaires. Fes el mateix amb el darrere.
2. Comprova que tot quedi a escaire i enganxa: un cordó de silicona **neutra** entre cada panell i els dos tubs que toca, de dalt a baix, i entre el sostre i els tres panells.
3. Enganxa la biga davantera entre els dos escaires del davant, dreta i tocant el sostre.
4. Deixa-ho assecar un dia sense moure-ho.
5. Enganxa el suro del darrere i el vinil blanc fins a 22 cm d'alçada.

La silicona no és només per segellar: és el que fa rígida la caixa.

**4. Tapa i vàlvula**

1. Posa el ventilador al sostre, bufant cap amunt.
2. Posa la biga i la tapa en contacte amb un cordó fi de silicona, i cargola la tapa.
3. Reixa a sobre, disc d'acetat de 120 mm entre les pues, i barret. Els 4 cargols llargs entren per sota del sostre.
4. El disc ha de pujar i baixar sol, sense encallar-se.

**5. Aigua i calor**

1. Fes 2 forats de 16 mm al fons de la safata, a 6,5 cm del centre a banda i banda. A la tapa del dipòsit, 2 de 25 mm als mateixos punts, i un de 16 mm a 10,7 cm del centre per al flotador.
2. Posa el sobreeixidor i l'entrada d'aigua amb silicona. Prova la safata plena durant unes hores **abans** de posar-hi electricitat a sota.
3. Munta les resistències, els tèrmics i la NTC a les plaques, i les plaques a la tapa del dipòsit.
4. Posa les 3 columnes dins del dipòsit, la tapa, els 7 separadors i la safata.

**6. Porta**

1. Enganxa els imants de 2 mm a la porta, encarats amb els altres. Comprova abans que s'atreguin.
2. Posa una tira fina d'escuma on la porta toca els tubs.
3. Per obrir: estira el pom, i la porta s'inclina. Després aixeca-la un centímetre.

## Provar-la

1. **Reg:** l'aigua s'ha d'aturar a uns 2 cm i ha de tornar tota al dipòsit.
2. **Calefactor:** una hora a tota potència, sense plantes i vigilant-lo. Mesura la temperatura de les plaques al costat de cada resistència: no ha de passar de 60 °C.
3. **Rigidesa:** empeny-la suaument per dalt, de costat. No s'ha de notar moviment.
