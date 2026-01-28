#include <SPI.h>
#include "DW1000Ranging.h"

// Pin definitions from your board
#define PIN_RST 27
#define PIN_IRQ 4
#define PIN_SS 5
#define LED1 17
#define LED2 26

// CHANGE THIS FOR EACH ANCHOR
// Anchor A: "A0:00", position (0, 0)
// Anchor B: "B0:00", position (0, 3.7)
// Anchor C: "C0:00", position (2.75, 3.7)
// Anchor D: "D0:00", position (2.75, 0)
#define ANCHOR_ID "A0:00"  // Change this for each anchor

void setup() {
  Serial.begin(115200);
  delay(1000);
  
  pinMode(LED1, OUTPUT);
  pinMode(LED2, OUTPUT);
  
  Serial.println("Anchor " + String(ANCHOR_ID) + " Starting...");
  
  // Initialize DW1000
  DW1000Ranging.initCommunication(PIN_RST, PIN_SS, PIN_IRQ);
  
  // Set antenna delay (you may need to calibrate this)
  DW1000Ranging.attachNewRange(newRange);
  DW1000Ranging.attachNewDevice(newDevice);
  DW1000Ranging.attachInactiveDevice(inactiveDevice);
  
  // Start as anchor
  DW1000Ranging.startAsAnchor(ANCHOR_ID, DW1000.MODE_LONGDATA_RANGE_LOWPOWER, false);
  
  digitalWrite(LED1, HIGH); // Indicate anchor is ready
  Serial.println("Anchor Ready");
}

void loop() {
  DW1000Ranging.loop();
}

void newRange() {
  digitalWrite(LED2, !digitalRead(LED2)); // Blink on ranging
  Serial.print("Range from: ");
  Serial.print(DW1000Ranging.getDistantDevice()->getShortAddress(), HEX);
  Serial.print(" = ");
  Serial.print(DW1000Ranging.getDistantDevice()->getRange());
  Serial.println(" m");
}

void newDevice(DW1000Device *device) {
  Serial.print("New device: ");
  Serial.println(device->getShortAddress(), HEX);
}

void inactiveDevice(DW1000Device *device) {
  Serial.print("Delete inactive device: ");
  Serial.println(device->getShortAddress(), HEX);
}