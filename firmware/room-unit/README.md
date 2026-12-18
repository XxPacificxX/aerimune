# Room unit prototype (safe, low voltage)

A real, buildable version of the Aerimune room unit. It measures **CO2** as a stand-in for "how stale is this room's air" and runs the same Sense, Decide, Respond loop as the simulation. CO2 is a well-established signal for poor ventilation, which is linked to the spread of airborne illness. It does **not** detect viruses.

## Parts (about $40 to $60)

| Part | Notes |
| --- | --- |
| ESP32 dev board | Any ESP32-WROOM-32 board with USB |
| Sensirion SCD40 or SCD41 CO2 sensor breakout | I2C, 3.3 V |
| Logic-level MOSFET switch module | Switches the fan from an ESP32 pin |
| 5 V USB fan | Stands in for "boost fresh air" |
| USB power supply, jumper wires, breadboard | |

## Wiring

| From | To |
| --- | --- |
| SCD40 VCC | ESP32 3V3 |
| SCD40 GND | ESP32 GND |
| SCD40 SDA | ESP32 GPIO 21 |
| SCD40 SCL | ESP32 GPIO 22 |
| MOSFET module signal | ESP32 GPIO 25 |
| MOSFET module output | 5 V USB fan |

## Setup

1. Install the Arduino IDE, the ESP32 board package, and the "Sensirion I2C SCD4x" library.
2. Edit the settings at the top of `room-unit.ino`: Wi-Fi name and password, the hub's address, and a device key.
3. On a computer on the same network, start the hub with the same key:
   `python -m aerimune.hub --host 0.0.0.0 --port 8080 --key YOUR_KEY`
   (Only use `--host 0.0.0.0` on a network you control, such as a home network.)
4. Upload the sketch and open the Serial Monitor at 115200 baud. Breathe near the sensor and watch the index rise and the fan switch on after two high readings.

## Safety rules for this prototype

- **Low voltage only.** Everything runs from USB 5 V. Do not connect mains-powered equipment.
- **No UV-C.** UV-C lamps can injure eyes and skin; they stay out of the student prototype. The firmware only drives a fan.
- **No biological material** of any kind.
- **Your own network only.** Use a home or lab network you have permission to use, and change the demo key.

Note: this sketch has not been compiled in this repository's environment. If the Sensirion library version you install uses different function names, follow its example sketch.
