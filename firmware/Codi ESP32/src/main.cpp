#include <Arduino.h>
#include <Wire.h>
#include <WiFiManager.h>
#include <Adafruit_Sensor.h>
#include <Adafruit_BME280.h>
#include "Adafruit_VEML7700.h"
#include "time.h"
#include <HTTPClient.h>
#include <ArduinoJson.h>
#include <HTTPUpdate.h>
#include <WiFiClientSecure.h>
#include <esp_task_wdt.h>
#include <esp_timer.h>
#include "seguretat.h"

#define WDT_TIMEOUT 15

const char* FIRMWARE_VERSION = "0.2.3";

const char* DEVICE_ID      = "H_POL";
const char* API_TOKEN      = "uySJYyqvyiLaoKEXDudoplp8tPsv1HVXT3W8U5mXHFz1iEDYw5IfHQV0Whr4XWCS";
const char* serverUrl      = "https://hivernacle-api.polgussi23.workers.dev/api";
const char* updateCheckUrl = "https://hivernacle-api.polgussi23.workers.dev/api/check-update";

// Pins dels actuadors
const int PIN_PUMP_LED = 25;
const int PIN_GROW_LED = 27;
const int PIN_FAN      = 26;
const int PIN_HEATER   = 33;

// Canals PWM (LEDC). Fan i calefactor van per PWM; bomba i llums on/off.
const int PWM_CH_FAN    = 0;
const int PWM_CH_HEATER = 1;
const int PWM_FREQ      = 25000;  // 5 kHz
const int PWM_BITS      = 8;     // 0-255

// Sensor d'humitat del sòl (analògic)
const int PIN_SOIL    = 34;
const int AIR_VALUE   = 3500;
const int WATER_VALUE = 1200;

float smoothedSoil = -1.0;

// PID de temperatura.
// Kp: força per cada grau d'error.
// Ki: corregeix errors persistents (steady-state).
// Kd: frena la resposta si l'error canvia ràpid (evita overshoot).
// cooling_multiplier: el ventilador rep més potència que el calefactor
//   davant el mateix error (3x per defecte), perquè refredar és més urgent.
struct PIDController {
  float Kp = 20.0f;
  float Ki =  0.08f;
  float Kd =  5.0f;
  float cooling_multiplier = 3.0f;

  float integral   = 0.0f;
  float prev_error = 0.0f;
  unsigned long last_time = 0;

  const float OUT_MIN = -255.0f;  // màxim fred (ventilador a tope)
  const float OUT_MAX =  255.0f;  // màxim calor (calefactor a tope)

  // Cal cridar-lo quan canvia el mode o el setpoint per evitar transients
  void reset() {
    integral   = 0.0f;
    prev_error = 0.0f;
    last_time  = 0;
  }

  // Retorna un valor entre -255 (fred) i +255 (calor)
  float compute(float setpoint, float current) {
    unsigned long now = millis();

    if (last_time == 0) {
      last_time  = now;
      prev_error = setpoint - current;
      return 0.0f;
    }

    float dt = (now - last_time) / 1000.0f;
    last_time = now;

    // Descartem dt anormals (p.ex. rearranques del watchdog)
    if (dt <= 0.0f || dt > 30.0f) return 0.0f;

    float error      = setpoint - current;
    float derivative = (error - prev_error) / dt;

    // Si fa massa calor (error negatiu), apliquem el multiplicador del ventilador
    float mult = (error < 0) ? cooling_multiplier : 1.0f;

    // Anti-windup: acumulem integral només si la sortida no és saturada
    float tentative = (Kp * error + Ki * (integral + error * dt) + Kd * derivative) * mult;
    if (tentative > OUT_MIN && tentative < OUT_MAX) {
      integral += error * dt;
    }

    prev_error = error;

    float output = (Kp * error + Ki * integral + Kd * derivative) * mult;
    return constrain(output, OUT_MIN, OUT_MAX);
  }
} pid;

struct Config {
  String mode            = "AUTO";
  float  target_t_max    = 30.0;
  float  target_t_min    = 15.0;
  int    target_soil_min = 30;
  int    hour_on         = 8;
  int    hour_off        = 20;
  bool   man_fan    = false;
  bool   man_pump   = false;
  bool   man_light  = false;
  bool   man_heater = false;
} config;

// Estat anterior dels actuadors, per detectar canvis i logar-los
struct ActuatorState {
  bool   fan    = false;
  bool   pump   = false;
  bool   light  = false;
  bool   heater = false;
  String mode   = "AUTO";
} prevState;

const char* ntpServer          = "pool.ntp.org";
const long  gmtOffset_sec      = 3600;
const int   daylightOffset_sec = 3600;

WiFiManager       wifiManager;
Adafruit_BME280   bme;
Adafruit_VEML7700 veml = Adafruit_VEML7700();

bool  bmeFound  = false;
bool  vemlFound = false;
float currentTemp    = 0;
float currentHum     = 0;
int   currentSoilPct = 0;
float currentLux     = 0;
int   currentFanPct    = 0;
int   currentHeaterPct = 0;

unsigned long lastCloudSend     = 0;
unsigned long lastCloudReceived = 0;
unsigned long lastPidRun        = 0;

const long SEND_DATA_TO_CLOUD    = 60000;
const long GET_CONFIG_FROM_CLOUD = 5000;
const long PID_INTERVAL          = 10000;

// Reg automàtic: 5 s regant + 2 min de pausa perquè l'aigua arribi al sensor.
// Manual: pols únic de 5 s, s'apaga sol.
const long WATERING_DURATION        = 5000;
const long WATERING_PAUSE           = 120000;
const long MANUAL_WATERING_DURATION = 5000;
bool          wateringActive    = false;
unsigned long wateringStart     = 0;
unsigned long lastWateringEnd   = 0;
bool          manualPulseActive = false;

// Seguretat: el control local funciona encara que no hi hagi Wi-Fi ni núvol
const long     WIFI_RETRY_INTERVAL   = 30000;
const long     BME_RETRY_INTERVAL    = 30000;
const int      PORTAL_TIMEOUT_S      = 180;
const uint32_t MAX_SENSE_CONTROL     = 30000;  // si el bucle es bloqueja més d'això, calefactor a 0
const uint8_t  BME_REG_CTRL_MEAS     = 0xF4;
const uint8_t  BME_MODE_NORMAL       = 0x03;

GuardiaTemperatura guardiaTemp;
GuardiaBomba       guardiaBomba;
portMUX_TYPE       muxBomba      = portMUX_INITIALIZER_UNLOCKED;
volatile uint32_t  ultimControl  = 0;
uint8_t            bmeAddr       = 0x76;
unsigned long      lastBmeTry    = 0;
unsigned long      lastWifiTry   = 0;
String             avisPendent   = "";  // s'envia quan hi hagi connexió

int parseHour(String timeStr) {
  return (timeStr.length() >= 2) ? timeStr.substring(0, 2).toInt() : 8;
}

// Cada petició té un temps màxim curt i reinicia el watchdog, perquè un tall
// d'Internet (amb el Wi-Fi viu) no acabi reiniciant la placa.
void preparaHttp(HTTPClient& http) {
  esp_task_wdt_reset();
  http.setConnectTimeout(4000);
  http.setTimeout(4000);
}

// Únic punt que toca el pin de la bomba, juntament amb la guàrdia de sota
void setPump(bool on) {
  portENTER_CRITICAL(&muxBomba);
  if (on) guardiaBomba.encen(millis());
  else    guardiaBomba.apaga();
  digitalWrite(PIN_PUMP_LED, on ? HIGH : LOW);
  portEXIT_CRITICAL(&muxBomba);
}

// S'executa cada 100 ms des d'un temporitzador, independent de loop():
// talla la bomba i el calefactor encara que una petició HTTP tingui el bucle aturat.
void guardiaActuadors(void*) {
  portENTER_CRITICAL(&muxBomba);
  if (guardiaBomba.excedida(millis())) {
    guardiaBomba.apaga();
    digitalWrite(PIN_PUMP_LED, LOW);
  }
  portEXIT_CRITICAL(&muxBomba);

  if ((int32_t)(millis() - ultimControl) > (int32_t)MAX_SENSE_CONTROL) {
    ledcWrite(PWM_CH_HEATER, 0);
  }
}

bool sendLog(const String& missatge) {
  if (WiFi.status() != WL_CONNECTED) return false;
  HTTPClient http;
  preparaHttp(http);
  http.begin(String(serverUrl) + "/log");
  http.addHeader("Content-Type", "application/json");
  http.addHeader("X-Auth-Token", API_TOKEN);
  JsonDocument doc;
  doc["device_id"] = DEVICE_ID;
  doc["missatge"]  = missatge;
  String body;
  serializeJson(doc, body);
  Serial.print("📝 Log: ");
  Serial.println(missatge);
  bool enviat = (http.POST(body) == 200);
  http.end();
  return enviat;
}

// Avisa al Worker que apagui manual_pump a la BBDD.
// La web ho veurà al proper refresc i desactivarà el botó automàticament.
void resetPumpCloud() {
  if (WiFi.status() != WL_CONNECTED) return;
  HTTPClient http;
  preparaHttp(http);
  http.begin(String(serverUrl) + "/actuator-reset");
  http.addHeader("Content-Type", "application/json");
  http.addHeader("X-Auth-Token", API_TOKEN);
  JsonDocument doc;
  doc["device_id"] = DEVICE_ID;
  doc["actuator"]  = "pump";
  String body;
  serializeJson(doc, body);
  http.POST(body);
  http.end();
}

// Fan i calefactor mai encesos alhora (un exclou l'altre via lògica del PID)
void setPWM(int fan_pwm, int heater_pwm) {
  int c_fan    = constrain(fan_pwm,    0, 255);
  int c_heater = constrain(heater_pwm, 0, 255);
  // Sense temperatura fiable, o massa calenta, el calefactor no s'encén en cap mode
  if (!guardiaTemp.calefactorPermes()) c_heater = 0;
  ledcWrite(PWM_CH_FAN,    c_fan);
  ledcWrite(PWM_CH_HEATER, c_heater);
  currentFanPct    = (c_fan    * 100) / 255;
  currentHeaterPct = (c_heater * 100) / 255;
}

// Comprova que el BME280 respon i està mesurant. La llibreria no avisa si falla l'I2C:
// retorna un valor qualsevol, i un sensor que s'ha reiniciat dona una temperatura fixa creïble.
bool bmeOperatiu() {
  Wire.beginTransmission(bmeAddr);
  Wire.write(BME_REG_CTRL_MEAS);
  if (Wire.endTransmission() != 0) return false;
  if (Wire.requestFrom(bmeAddr, (uint8_t)1) != 1) return false;
  return (Wire.read() & 0x03) == BME_MODE_NORMAL;
}

bool iniciaBme() {
  if (bme.begin(0x76)) { bmeAddr = 0x76; return true; }
  if (bme.begin(0x77)) { bmeAddr = 0x77; return true; }
  return false;
}

void llegeixTemperatura() {
  if (!bmeFound && millis() - lastBmeTry >= BME_RETRY_INTERVAL) {
    lastBmeTry = millis();
    bmeFound   = iniciaBme();
  }

  bool  ok = bmeFound && bmeOperatiu();
  float t  = ok ? bme.readTemperature() : 0.0f;
  float h  = ok ? bme.readHumidity()    : 0.0f;
  ok = ok && bmeOperatiu();  // també després, per si ha fallat a mitja lectura

  guardiaTemp.actualitza(ok, t);
  if (ok && guardiaTemp.fallades == 0) {
    currentTemp = t;
    currentHum  = h;
  }
  if (!guardiaTemp.valida) bmeFound = false;  // el tornarem a inicialitzar

  // Només avisem quan canvia l'estat
  static bool avisatSensor = false, avisatSobretemp = false;
  if (guardiaTemp.fallades >= MAX_FALLADES && !avisatSensor) {
    avisatSensor = true;
    avisPendent  = "⚠️ Sensor de temperatura sense resposta. Calefactor bloquejat.";
  } else if (guardiaTemp.valida && avisatSensor) {
    avisatSensor = false;
    avisPendent  = "✅ Sensor de temperatura recuperat.";
    pid.reset();
  }
  if (guardiaTemp.sobretemp != avisatSobretemp) {
    avisatSobretemp = guardiaTemp.sobretemp;
    avisPendent = avisatSobretemp
      ? "⚠️ Massa calor (" + String(currentTemp, 1) + "°C). Calefactor bloquejat."
      : "✅ Temperatura segura. Calefactor desbloquejat.";
  }
}

void mantenWiFi() {
  if (WiFi.status() == WL_CONNECTED) {
    lastWifiTry = millis();
    return;
  }
  if (millis() - lastWifiTry >= WIFI_RETRY_INTERVAL) {
    lastWifiTry = millis();
    WiFi.disconnect();
    WiFi.reconnect();
  }
}

void checkFirmwareUpdate() {
  if (WiFi.status() != WL_CONNECTED) return;
  HTTPClient http;
  preparaHttp(http);
  http.begin(updateCheckUrl);
  http.addHeader("Content-Type", "application/json");
  JsonDocument doc;
  doc["device_id"]       = DEVICE_ID;
  doc["current_version"] = FIRMWARE_VERSION;
  String body;
  serializeJson(doc, body);
  if (http.POST(body) == 200) {
    JsonDocument resp;
    deserializeJson(resp, http.getString());
    if (resp["update_available"]) {
      WiFiClientSecure client;
      client.setInsecure();
      httpUpdate.setFollowRedirects(HTTPC_STRICT_FOLLOW_REDIRECTS);
      // La descàrrega bloqueja el bucle: res encès mentre dura
      setPump(false);
      setPWM(0, 0);
      esp_task_wdt_delete(NULL);
      httpUpdate.update(client, resp["bin_url"].as<String>());
      esp_task_wdt_add(NULL);
    }
  }
  http.end();
}

void sendDataToCloud() {
  if (WiFi.status() != WL_CONNECTED) return;
  HTTPClient http;
  preparaHttp(http);
  http.begin(String(serverUrl) + "/upload");
  http.addHeader("Content-Type", "application/json");
  http.addHeader("X-Auth-Token", API_TOKEN);
  JsonDocument doc;
  doc["device_id"]    = DEVICE_ID;
  doc["temp"]         = currentTemp;
  doc["hum"]          = currentHum;
  doc["light"]        = currentLux;
  doc["soil"]         = currentSoilPct;
  doc["pid_fan"]      = currentFanPct;
  doc["pid_heater"]   = currentHeaterPct;
  String body;
  serializeJson(doc, body);
  Serial.print("☁️ Enviant dades... ");
  Serial.println(http.POST(body) == 200 ? "OK" : "Error");
  http.end();
}

void getConfigFromCloud() {
  if (WiFi.status() != WL_CONNECTED) return;
  HTTPClient http;
  preparaHttp(http);
  http.begin(String(serverUrl) + "/config?device_id=" + String(DEVICE_ID) + "&nocache=" + String(millis()));
  http.addHeader("X-Auth-Token", API_TOKEN);

  // Acumulem els logs aquí i els enviem DESPRÉS de tancar la connexió HTTP,
  // perquè sendLog() obre una connexió nova i si la fem amb http encara obert peta.
  String logMode   = "";
  String logFan    = "";
  String logPump   = "";
  String logLight  = "";
  String logHeater = "";

  if (http.GET() == 200) {
    JsonDocument docIn;
    if (!deserializeJson(docIn, http.getString())) {
      String nouMode = docIn["mode"].as<String>();

      if (nouMode != prevState.mode) {
        pid.reset();
        setPWM(0, 0);
        setPump(false);  // un pols a mitges no pot sobreviure al canvi de mode
        wateringActive    = false;
        manualPulseActive = false;
        logMode        = (nouMode == "MANUAL") ? "🎛️ Activat mode manual" : "⚡ Activat mode automàtic";
        prevState.mode = nouMode;
      }

      config.mode            = nouMode;
      config.man_fan         = docIn["manual"]["fan"];
      config.man_pump        = docIn["manual"]["pump"];
      config.man_light       = docIn["manual"]["light"];
      config.man_heater      = docIn["manual"]["heater"];
      config.target_t_max    = docIn["auto"]["t_max"];
      config.target_t_min    = docIn["auto"]["t_min"];
      config.target_soil_min = docIn["auto"]["soil_min"];
      config.hour_on  = parseHour(docIn["auto"]["light_on"].as<String>());
      config.hour_off = parseHour(docIn["auto"]["light_off"].as<String>());

      if (config.mode == "MANUAL") {
        if (config.man_fan    != prevState.fan)
          logFan    = String("💨 Ventilador ")  + (config.man_fan    ? "activat"   : "desactivat")   + " (mode manual)";
        if (config.man_pump   != prevState.pump)
          logPump   = String("💧 Bomba ")       + (config.man_pump   ? "activada"  : "desactivada")  + " (mode manual)";
        if (config.man_light  != prevState.light)
          logLight  = String("💡 Llums ")       + (config.man_light  ? "activades" : "desactivades") + " (mode manual)";
        if (config.man_heater != prevState.heater)
          logHeater = String("🔥 Calefacció ")  + (config.man_heater ? "activada"  : "desactivada")  + " (mode manual)";

        prevState.fan    = config.man_fan;
        prevState.pump   = config.man_pump;
        prevState.light  = config.man_light;
        prevState.heater = config.man_heater;
      }
    }
  }

  http.end();

  if (logMode.length()   > 0) sendLog(logMode);
  if (logFan.length()    > 0) sendLog(logFan);
  if (logPump.length()   > 0) sendLog(logPump);
  if (logLight.length()  > 0) sendLog(logLight);
  if (logHeater.length() > 0) sendLog(logHeater);
}

void runControl() {
  struct tm timeinfo;
  int currentHour = getLocalTime(&timeinfo, 10) ? timeinfo.tm_hour : 12;

  ultimControl = millis();

  // Sense temperatura vàlida o massa calor: tallem ja, sense esperar el pròxim PID
  if (!guardiaTemp.calefactorPermes() && currentHeaterPct > 0) setPWM(0, 0);

  // Mode manual: apliquem directament el que diu la config
  if (config.mode == "MANUAL") {
    setPWM(config.man_fan ? 255 : 0, config.man_heater ? 255 : 0);
    digitalWrite(PIN_GROW_LED, config.man_light ? HIGH : LOW);

    // La bomba fa un pols únic de 5 s i s'apaga sola (no es queda en HIGH indefinit)
    if (config.man_pump && !manualPulseActive) {
      manualPulseActive = true;
      wateringActive    = true;
      wateringStart     = millis();
      setPump(true);
      sendLog("💧 Reg manual iniciat (5 s)");
    }
    if (manualPulseActive && wateringActive) {
      if (millis() - wateringStart >= MANUAL_WATERING_DURATION) {
        wateringActive    = false;
        manualPulseActive = false;
        config.man_pump   = false;  // evita re-trigger fins que la web enviï un nou true
        setPump(false);
        sendLog("💧 Reg manual acabat");
        resetPumpCloud();
      }
    }
    return;
  }

  // Mode AUTO: PID de temperatura (s'executa cada PID_INTERVAL ms)
  if (millis() - lastPidRun >= PID_INTERVAL) {
    lastPidRun = millis();

    float setpoint = (config.target_t_min + config.target_t_max) / 2.0f;
    // Sense sensor no hi ha control possible: calefactor a 0 i ventilació al màxim
    float output   = guardiaTemp.valida ? pid.compute(setpoint, currentTemp) : pid.OUT_MIN;

    Serial.printf("🌡 PID · SP=%.1f  T=%.1f  err=%.2f  out=%.1f\n",
                  setpoint, currentTemp, setpoint - currentTemp, output);

    if (output > 0) {
      int pwm = (int)output;
      setPWM(0, pwm);
      if (!prevState.heater) {
        sendLog("🔥 Temperatura baixa (" + String(currentTemp, 1) + "°C, SP " +
                String(setpoint, 1) + "°C). Calefacció al " + String(pwm * 100 / 255) + "%");
        prevState.heater = true;
        prevState.fan    = false;
      }
    } else if (output < -10) {
      // Llindar de -10 per no activar el ventilador amb errors mínims
      int pwm = (int)(-output);
      setPWM(pwm, 0);
      if (!prevState.fan && guardiaTemp.valida) {
        sendLog("💨 Temperatura alta (" + String(currentTemp, 1) + "°C, SP " +
                String(setpoint, 1) + "°C). Ventilador al " + String(pwm * 100 / 255) + "%");
        prevState.fan    = true;
        prevState.heater = false;
      }
    } else {
      setPWM(0, 0);
      if (prevState.fan || prevState.heater) {
        sendLog("✅ Temperatura estabilitzada a " + String(currentTemp, 1) + "°C");
        prevState.fan    = false;
        prevState.heater = false;
      }
    }
  }

  // Mode AUTO: reg per polsos (5 s ON → 2 min pausa → repetir si cal)
  static int estatReg = 0;  // 0: esperant, 1: regant, 2: filtrant
  unsigned long now = millis();

  switch (estatReg) {
    case 0:
      if (currentSoilPct < config.target_soil_min) {
        estatReg = 1;
        wateringStart = now;
        setPump(true);
        sendLog("💧 Sòl sec (" + String(currentSoilPct) + "%). Iniciant reg.");
      }
      break;

    case 1:
      if (now - wateringStart >= WATERING_DURATION) {
        setPump(false);
        lastWateringEnd = now;
        estatReg = 2;
        sendLog("⏳ Pols acabat. Esperant que l'aigua filtri...");
      }
      break;

    case 2:
      if (now - lastWateringEnd >= WATERING_PAUSE) {
        if (currentSoilPct >= config.target_soil_min) {
          sendLog("✅ Humitat correcte (" + String(currentSoilPct) + "%). Reg finalitzat.");
          estatReg = 0;
        } else {
          // Encara sec: tornem a regar directament sense esperar
          estatReg = 1;
          wateringStart = now;
          setPump(true);
          sendLog("💧 Encara està sec (" + String(currentSoilPct) + "%). Nou pols de reg.");
        }
      }
      break;
  }

  // Mode AUTO: llum de creixement (on/off segons hora i lux ambient)
  bool isDayTime = (currentHour >= config.hour_on && currentHour < config.hour_off);
  bool newLight  = prevState.light;

  if (isDayTime) {
    if (!prevState.light && currentLux < 250) {
      newLight = true;
    } else if (prevState.light && currentLux > 375) {
      newLight = false;
    }
  } else {
    newLight = false;
  }

  if (newLight != prevState.light) {
    sendLog(newLight
      ? "💡 Poca llum natural. Activant LEDs de creixement."
      : "💡 Llum natural suficient (o és de nit). Desactivant LEDs.");
    prevState.light = newLight;
  }
  digitalWrite(PIN_GROW_LED, newLight ? HIGH : LOW);
}

void setup() {
  Serial.begin(115200);
  delay(1000);

  // Bomba i llums: on/off simple
  pinMode(PIN_PUMP_LED, OUTPUT);
  pinMode(PIN_GROW_LED, OUTPUT);
  setPump(false);
  digitalWrite(PIN_GROW_LED, LOW);

  // Ventilador i calefactor: PWM via LEDC
  ledcSetup(PWM_CH_FAN,    PWM_FREQ, PWM_BITS);
  ledcSetup(PWM_CH_HEATER, PWM_FREQ, PWM_BITS);
  ledcAttachPin(PIN_FAN,    PWM_CH_FAN);
  ledcAttachPin(PIN_HEATER, PWM_CH_HEATER);
  setPWM(0, 0);

  // Guàrdia independent del bucle, activa abans de qualsevol cosa que pugui bloquejar
  const esp_timer_create_args_t guardiaArgs = { .callback = &guardiaActuadors, .name = "guardia" };
  esp_timer_handle_t guardiaTimer;
  ESP_ERROR_CHECK(esp_timer_create(&guardiaArgs, &guardiaTimer));
  ESP_ERROR_CHECK(esp_timer_start_periodic(guardiaTimer, 100000));

  pinMode(PIN_SOIL, INPUT);

  // Si ja hi ha una xarxa guardada (p. ex. el router triga a tornar després d'un tall de llum),
  // el portal es tanca sol i seguim en local. Sense cap xarxa guardada, el portal espera.
  WiFi.mode(WIFI_STA);
  if (wifiManager.getWiFiIsSaved()) wifiManager.setConfigPortalTimeout(PORTAL_TIMEOUT_S);
  if (!wifiManager.autoConnect("HIVERNACLE-SETUP")) {
    Serial.println("⚠️ Sense Wi-Fi: seguim amb el control local");
    WiFi.mode(WIFI_STA);
  }
  configTime(gmtOffset_sec, daylightOffset_sec, ntpServer);
  Wire.begin();

  bmeFound = iniciaBme();
  if (veml.begin()) {
    vemlFound = true;
    veml.setGain(VEML7700_GAIN_1);
    veml.setIntegrationTime(VEML7700_IT_800MS);
  }

  Serial.println("✅ SISTEMA LLEST");
  esp_task_wdt_init(WDT_TIMEOUT, true);
  esp_task_wdt_add(NULL);
}

void loop() {
  esp_task_wdt_reset();

  mantenWiFi();

  // Lectura de sensors
  llegeixTemperatura();
  if (vemlFound)   currentLux  = veml.readLux();

  // Filtre exponencial pel sensor de sòl per suavitzar pics de soroll analògic
  int rawSoil = constrain(map(analogRead(PIN_SOIL), AIR_VALUE, WATER_VALUE, 0, 100), 0, 100);
  if (smoothedSoil < 0) smoothedSoil = rawSoil;
  smoothedSoil  = (rawSoil * 0.05) + (smoothedSoil * 0.95);
  currentSoilPct = (int)smoothedSoil;

  // Primer el control, amb la lectura acabada de fer; la xarxa, que pot bloquejar, després
  runControl();

  if (WiFi.status() == WL_CONNECTED && millis() - lastCloudReceived > GET_CONFIG_FROM_CLOUD) {
    getConfigFromCloud();
    if (avisPendent.length() > 0 && sendLog(avisPendent)) avisPendent = "";
    lastCloudReceived = millis();
    if (millis() - lastCloudSend > SEND_DATA_TO_CLOUD) {
      sendDataToCloud();
      lastCloudSend = millis();
      checkFirmwareUpdate();
    }
  }

  delay(200);
}