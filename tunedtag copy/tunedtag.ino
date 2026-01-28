#include <SPI.h>
#include "DW1000Ranging.h"

#define PIN_RST 27
#define PIN_IRQ 4
#define PIN_SS 5
#define LED1 17
#define LED2 26

#define TAG_ID "7D:00"
#define ANTENNA_DELAY 16555

struct Anchor {
  uint16_t address;
  char name;
  float x;
  float y;
  float distance;
  unsigned long lastUpdate;
  bool valid;
};

// FIXED ADDRESSES based on your output
Anchor anchors[4] = {
  {0xA0, 'A', 0.0, 0.0, 0.0, 0, false},      // Anchor A at (0, 0)
  {0xB0, 'B', 5.0, 0.0, 0.0, 0, false},      // Anchor B at (0, 3.7)
  {0xC0, 'C', 5.0, 7.0, 0.0, 0, false},     // Anchor C at (2.75, 3.7)
  {0xD0, 'D', 0.0, 4.0, 0.0, 0, false}      // Anchor D at (2.75, 0)
};

unsigned long lastCalculation = 0;
const unsigned long CALC_INTERVAL = 1000;
const unsigned long ANCHOR_TIMEOUT = 5000;

void setup() {
  Serial.begin(115200);
  delay(1000);
  
  pinMode(LED1, OUTPUT);
  pinMode(LED2, OUTPUT);
  
  Serial.println("===========================");
  Serial.println("UWB TAG STARTING");
  Serial.println("Room: 5m x 7m");
  Serial.println("===========================");
  
  DW1000Ranging.initCommunication(PIN_RST, PIN_SS, PIN_IRQ);
  DW1000.setAntennaDelay(ANTENNA_DELAY);
  
  DW1000Ranging.attachNewRange(newRange);
  DW1000Ranging.attachNewDevice(newDevice);
  DW1000Ranging.attachInactiveDevice(inactiveDevice);
  
  DW1000Ranging.startAsTag(TAG_ID, DW1000.MODE_LONGDATA_RANGE_LOWPOWER, false);
  
  digitalWrite(LED1, HIGH);
  Serial.println("Tag ACTIVE");
}

void loop() {
  DW1000Ranging.loop();
  
  if (millis() - lastCalculation > CALC_INTERVAL) {
    calculatePosition();
    lastCalculation = millis();
  }
}

void newRange() {
  digitalWrite(LED2, HIGH);
  
  uint16_t anchorAddr = DW1000Ranging.getDistantDevice()->getShortAddress();
  float distance = DW1000Ranging.getDistantDevice()->getRange();
  
  // Update matching anchor
  for (int i = 0; i < 4; i++) {
    if (anchors[i].address == anchorAddr) {
      anchors[i].distance = distance;
      anchors[i].lastUpdate = millis();
      anchors[i].valid = true;
      
//      Serial.print("Anchor ");
//      Serial.print(anchors[i].name);
 //     Serial.print(": ");
 //     Serial.print(distance, 2);
 //     Serial.println(" m");
      break;
    }
  }
  
  digitalWrite(LED2, LOW);
}

void calculatePosition() {
  int validCount = 0;
  
 // Serial.println("\n--- Anchor Status ---");
  
  for (int i = 0; i < 4; i++) {
    unsigned long timeSinceUpdate = millis() - anchors[i].lastUpdate;
    bool isValid = anchors[i].valid && 
                   timeSinceUpdate < ANCHOR_TIMEOUT &&
                   anchors[i].distance > 0.1 && 
                   anchors[i].distance < 10.0;
    
//    Serial.print("Anchor ");
//    Serial.print(anchors[i].name);
 //   Serial.print(": ");
    
    if (!anchors[i].valid) {
      Serial.println("No data");
    } else if (timeSinceUpdate >= ANCHOR_TIMEOUT) {
  //    Serial.println("Timeout");
      anchors[i].valid = false;
    } else if (anchors[i].distance < 0.1 || anchors[i].distance > 10.0) {
  //    Serial.print(anchors[i].distance, 2);
   //   Serial.println(" m - Out of range");
    } else {
  //    Serial.print(anchors[i].distance, 2);
  //    Serial.println(" m - OK");
      validCount++;
    }
  }
  
  //Serial.print("Valid: ");
  //Serial.print(validCount);
  //Serial.println("/4");
  
  if (validCount < 3) {
    Serial.println("Need at least 3 anchors\n");
    return;
  }
  
  // Get first 3 valid anchors for trilateration
  float x1, y1, r1, x2, y2, r2, x3, y3, r3;
  int count = 0;
  
  for (int i = 0; i < 4 && count < 3; i++) {
    unsigned long timeSinceUpdate = millis() - anchors[i].lastUpdate;
    
    if (anchors[i].valid && 
        timeSinceUpdate < ANCHOR_TIMEOUT &&
        anchors[i].distance > 0.1 && 
        anchors[i].distance < 10.0) {
      
      if (count == 0) {
        x1 = anchors[i].x; y1 = anchors[i].y; r1 = anchors[i].distance;
      } else if (count == 1) {
        x2 = anchors[i].x; y2 = anchors[i].y; r2 = anchors[i].distance;
      } else if (count == 2) {
        x3 = anchors[i].x; y3 = anchors[i].y; r3 = anchors[i].distance;
      }
      count++;
    }
  }
  
  // 2D Trilateration
  float A = 2*x2 - 2*x1;
  float B = 2*y2 - 2*y1;
  float C = r1*r1 - r2*r2 - x1*x1 + x2*x2 - y1*y1 + y2*y2;
  float D = 2*x3 - 2*x2;
  float E = 2*y3 - 2*y2;
  float F = r2*r2 - r3*r3 - x2*x2 + x3*x3 - y2*y2 + y3*y3;
  
  float denominator = (E*A - B*D);
  if (abs(denominator) < 0.001) {
    Serial.println("Calculation error\n");
    return;
  }
  
  float x = (C*E - F*B) / denominator;
  float y = (C*D - A*F) / (B*D - A*E);
  
  // Constrain to room boundaries
  x = constrain(x, -0.5, 5.0);
  y = constrain(y, -0.5, 7.0);
  
  // Output for visualization (parseable format)
  Serial.print("POS:");
  Serial.print(x, 2);
  Serial.print(",");
  Serial.println(y, 2);
  
  // Human-readable output
  Serial.println("=============================");
  Serial.println("   TAG POSITION:");
  Serial.print("   X = ");
  Serial.print(x, 2);
  Serial.println(" m");
  Serial.print("   Y = ");
  Serial.print(y, 2);
  Serial.println(" m");
  Serial.println("=============================\n");
}

void newDevice(DW1000Device *device) {
//  Serial.print("New anchor: 0x");
//  Serial.println(device->getShortAddress(), HEX);
}

void inactiveDevice(DW1000Device *device) {
//  Serial.print("Lost anchor: 0x");
//  Serial.println(device->getShortAddress(), HEX);
}