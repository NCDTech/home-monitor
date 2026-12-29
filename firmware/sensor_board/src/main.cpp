// Sensor board for home-monitor: one JSON line over USB every 5 seconds.
//   {"t":22.91,"h":38.4,"lux":310,"co2":612}
// A sensor that does not answer gives null. Wiring: docs/wiring.svg
#include <Arduino.h>
#include <Wire.h>
#include <BH1750.h>
#include <SparkFun_SCD4x_Arduino_Library.h>

static const uint8_t PIN_SDA = 6;
static const uint8_t PIN_SCL = 7;
static const uint8_t ADDR_BH1750 = 0x23;  // ADDR pin to GND
static const uint32_t PERIOD_MS = 5000;   // the SCD40 makes a new value every 5 s

static BH1750 light(ADDR_BH1750);
static SCD4x air;
static bool light_ok = false;
static bool air_ok = false;
static bool air_has_value = false;

static void print_value(const char* key, bool ok, float value, int digits) {
    Serial.print(key);
    if (ok) Serial.print(value, digits);
    else Serial.print("null");
}

void setup() {
    Serial.begin(115200);
    Wire1.setSDA(PIN_SDA);
    Wire1.setSCL(PIN_SCL);
    Wire1.begin();
    Wire1.setClock(100000);
    delay(1000);  // sensor power-up
    light_ok = light.begin(BH1750::CONTINUOUS_HIGH_RES_MODE, ADDR_BH1750, &Wire1);
    air_ok = air.begin(Wire1);
}

void loop() {
    static uint32_t last = 0;
    if (millis() - last < PERIOD_MS) return;
    last = millis();

    if (air_ok && air.readMeasurement()) air_has_value = true;
    const float lux = light_ok ? light.readLightLevel() : -1;

    print_value("{\"t\":", air_has_value, air.getTemperature(), 2);
    print_value(",\"h\":", air_has_value, air.getHumidity(), 1);
    print_value(",\"lux\":", lux >= 0, lux, 0);
    print_value(",\"co2\":", air_has_value, air.getCO2(), 0);
    Serial.println("}");
}
