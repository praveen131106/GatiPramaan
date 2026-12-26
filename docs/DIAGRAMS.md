# Architecture diagrams

These Mermaid diagrams display on GitHub or at mermaid.live.

## System
```mermaid
flowchart LR
  V[Approaching vehicle] --> G[Sign unit at village entry<br/>radar + ESP32 + display]
  S[Published seed<br/>random ON/OFF timetable] --> G
  G -->|display ON or OFF| V
  V --> W[Witness unit inside village<br/>radar + ESP32, no display]
  W -->|log.csv over local Wi-Fi| A[Analysis on phone or laptop]
  S --> A
  A --> D{Verdict}
  D --> K[KEEP the sign]
  D --> U[UPGRADE to physical calming]
  D --> M[KEEP MEASURING]
```

## Decision flow
```mermaid
flowchart TD
  A[Day 7 or day 14] --> B[Drop first 5 min of each half hour]
  B --> C[Average speed per half-hour block]
  C --> D[OFF minus ON for each pair of blocks]
  D --> E[Mean and 97.5% interval]
  E --> F{Interval above 0 AND mean at least 2 km/h?}
  F -->|yes| K[KEEP]
  F -->|no| G{Whole interval below 2 km/h?}
  G -->|yes| U[UPGRADE]
  G -->|no| M[KEEP MEASURING]
```

## Firmware states
```mermaid
stateDiagram-v2
  [*] --> SelfCheck
  SelfCheck --> Listening: clock and storage reported
  Listening --> Tracking: valid radar frame
  Tracking --> Logging: vehicle has passed
  Logging --> Listening
  Tracking --> Blank: no frame for 1 s
  Blank --> Listening
```
