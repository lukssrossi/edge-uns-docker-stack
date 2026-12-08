# IIoT Edge-to-UNS Reference Stack (`edge-uns-docker-stack`)

A reproducible, containerized **OT/IT Industrial IoT** reference architecture built with **Docker Compose**: a simulated **Modbus TCP PLC** streams machine telemetry through **Node-RED** into an **ISA-95 Unified Namespace (MQTT)** with **Store-and-Forward** buffering and **InfluxDB** time-series persistence.

---

## Architecture & ISA-95 Unified Namespace

```mermaid
flowchart LR
    PLC["Simulated Modbus TCP PLC\n(Python pymodbus :5020)"] -->|Modbus Polling / 2s| NR["Node-RED Edge Gateway\nNormalize + Store-and-Forward Queue"]
    NR -->|Publish ISA-95 Topic\nenterprise/site/area/line/cell/telemetry| MQTT["Eclipse Mosquitto\nMQTT Broker (:1883)"]
    MQTT -->|Subscribe & Batch| INFLUX["InfluxDB v2\nTime-Series Telemetry"]
    NR -.->|Link Down: Ring Buffer| QUEUE["Local Memory/File Buffer\nReplay on Reconnect"]
```

### ISA-95 Topic Hierarchy
`enterprise/plant-ar-01/forming/line-a/press-04/telemetry`

### Sample Normalized MQTT Payload
```json
{
  "timestamp": "2026-12-08T15:10:02Z",
  "enterprise": "enterprise",
  "site": "plant-ar-01",
  "area": "forming",
  "line": "line-a",
  "cell": "press-04",
  "protocol": "modbus-tcp",
  "state": "RUNNING",
  "cycle_count": 1482,
  "rate_per_min": 19.5,
  "furnace_temp_c": 414.2,
  "fault_code": 0
}
```

---

## Key Engineering Decisions

- **ISA-95 Unified Namespace (UNS):** Decouples plant producers from enterprise consumers via a semantic MQTT topic hierarchy, replacing brittle point-to-point PLC integrations.
- **Store-and-Forward Resilience:** When the upstream broker or network drops, the edge gateway buffers normalized payloads in a bounded ring queue and drains them FIFO upon reconnection without dropping production events.
- **Single-Command Reproducibility:** Entire stack (`plc-simulator`, `mosquitto`, `nodered`, `influxdb`) spins up locally via `docker compose up -d`.

---

## Quickstart

```bash
git clone https://github.com/lukssrossi/edge-uns-docker-stack.git
cd edge-uns-docker-stack
docker compose up -d --build
```

- **Node-RED Editor:** `http://localhost:1880`
- **InfluxDB UI:** `http://localhost:8086` (`admin` / `iiot-demo-pass-123`)
- **MQTT Broker:** `localhost:1883`

---

## Author

**Lucas Rossi González** — Industrial Automation & IIoT Engineer (OT/IT)  
[LinkedIn](https://www.linkedin.com/in/lucasrossigonzalez/) · [Live SCADA Demo](https://lukssrossi.github.io/scada-industrial-demo/)
