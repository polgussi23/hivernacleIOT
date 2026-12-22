#pragma once
#include <stdint.h>

// Límits de seguretat del calefactor i de la bomba.
// Lògica pura, sense dependències d'Arduino, perquè es pugui provar fora de la placa.

const float    TEMP_MIN_VALIDA = -20.0f;   // fora d'aquest marge la lectura es considera errònia
const float    TEMP_MAX_VALIDA =  70.0f;
const float    TEMP_TALL       =  40.0f;   // a partir d'aquí el calefactor s'apaga en qualsevol mode
const float    TEMP_REARMAMENT =  37.0f;   // i no es torna a permetre fins que baixa d'aquí
const int      MAX_FALLADES    = 3;        // lectures dolentes seguides per donar el sensor per perdut
const uint32_t BOMBA_MAX_MS    = 6000;     // cap pols de reg pot durar més que això

struct GuardiaTemperatura {
  bool valida    = false;  // fins a la primera lectura bona, no hi ha temperatura
  bool sobretemp = false;
  int  fallades  = 0;

  void actualitza(bool lecturaOk, float t) {
    // Escrit en positiu perquè un NaN també quedi descartat
    bool dinsMarge = (t > TEMP_MIN_VALIDA && t < TEMP_MAX_VALIDA);
    if (!lecturaOk || !dinsMarge) {
      if (fallades < MAX_FALLADES) fallades++;
      if (fallades >= MAX_FALLADES) valida = false;
      return;
    }
    fallades = 0;
    valida   = true;
    if (t >= TEMP_TALL) sobretemp = true;
    else if (t <= TEMP_REARMAMENT) sobretemp = false;
  }

  bool calefactorPermes() const { return valida && !sobretemp; }
};

struct GuardiaBomba {
  bool     encesa = false;
  uint32_t inici  = 0;

  void encen(uint32_t ara) {
    if (encesa) return;  // reencendre no allarga el pols en curs
    encesa = true;
    inici  = ara;
  }

  void apaga() { encesa = false; }

  // La resta sense signe continua sent correcta quan millis() dona la volta
  bool excedida(uint32_t ara) const { return encesa && (uint32_t)(ara - inici) >= BOMBA_MAX_MS; }
};
