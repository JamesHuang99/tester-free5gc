# UE Registration Testing Architecture

## System Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                    Testing Framework                            │
│  (test_ue_registration.py)                                      │
└─────────────────────────────────────────────────────────────────┘
                              │
                              │
        ┌─────────────────────┼─────────────────────┐
        │                     │                     │
        ▼                     ▼                     ▼
┌──────────────┐      ┌──────────────┐     ┌──────────────┐
│   Generate   │      │  Register    │     │   Launch     │
│   UE Configs │──────│  Subscribers │─────│   UEs        │
└──────────────┘      └──────────────┘     └──────────────┘
        │                     │                     │
        │                     │                     │
        ▼                     ▼                     ▼
    uecfg_1.yaml       free5GC WebUI        Docker Container
    uecfg_2.yaml          (API)                  (ue_test_1)
    uecfg_3.yaml                                  (ue_test_2)
         ...                                      (ue_test_3)
```

## Network Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                     Docker Networks                             │
└─────────────────────────────────────────────────────────────────┘

    ┌──────────────┐
    │  sbinet      │  ◄─── Service-Based Interface Network
    │  10.100.163  │       (AMF, SMF, NRF, UDM, etc.)
    └──────────────┘

    ┌──────────────┐
    │  n2net       │  ◄─── N2 Interface (gNB ↔ AMF)
    │  10.100.2    │
    └──────────────┘

    ┌──────────────┐
    │  n3net       │  ◄─── N3 Interface (gNB ↔ UPF)
    │  10.100.3    │
    └──────────────┘

    ┌──────────────┐
    │  uunet       │  ◄─── Radio Interface (UE ↔ gNB)
    │  10.100.1    │       ★ Testing happens here!
    └──────────────┘
           │
           │
    ┌──────┴───────┐
    │              │
┌───▼───┐      ┌───▼───┐
│ gNB   │      │  UE1  │
│       │◄─────│  UE2  │  (UERANSIM containers)
│       │      │  UE3  │
└───────┘      └───────┘
```

## Registration Flow

```
UE Container           gNB               AMF              MongoDB
    │                   │                 │                  │
    │  1. Start         │                 │                  │
    ├──────────────────►│                 │                  │
    │                   │                 │                  │
    │  2. Attach        │                 │                  │
    │  Request          │                 │                  │
    ├──────────────────►│  3. N2 Setup    │                  │
    │                   ├────────────────►│                  │
    │                   │                 │                  │
    │                   │  4. Auth Req    │  5. Get Sub     │
    │                   │◄────────────────┤  Data           │
    │                   │                 ├─────────────────►│
    │  6. Auth Response │                 │◄─────────────────┤
    │◄──────────────────┤◄────────────────┤                  │
    │                   │                 │                  │
    │  7. NAS Security  │                 │                  │
    ├──────────────────►┼────────────────►│                  │
    │                   │                 │                  │
    │  8. Registration  │                 │                  │
    │     Accept        │                 │                  │
    │◄──────────────────┼◄────────────────┤                  │
    │                   │                 │                  │
    ✓ REGISTERED        │                 │                  │
    (Time measured)     │                 │                  │
```

## Testing Workflow

```
1. PREPARATION
   ├── Read uecfg-template.yaml
   ├── Generate N config files (uecfg_1.yaml ... uecfg_N.yaml)
   └── Each with unique: IMSI, IMEI, IMEISV

2. SUBSCRIBER REGISTRATION
   ├── Extract IMSI from each config
   ├── Prepare subscriber data (keys, NSSAI, DNN, etc.)
   └── POST to WebUI API: /api/subscriber/imsi-{IMSI}

3. BATCH LAUNCHING
   For each batch of B UEs:
      ├── Create B threads
      ├── Each thread:
      │   ├── docker run with unique config
      │   ├── Start timer
      │   ├── Monitor logs for "Registration successful"
      │   └── Record registration time
      └── Wait for all threads to complete

4. RESULTS ANALYSIS
   ├── Collect all registration times
   ├── Calculate: avg, min, max, success rate
   ├── Save to JSON file
   └── Display summary

5. CLEANUP
   └── docker rm -f ue_test_*
```

## Scaling Considerations

```
UE Count    Batch Size    Expected Time    Memory Usage
─────────────────────────────────────────────────────────
3           3             ~10-15 sec       ~500 MB
10          5             ~30-45 sec       ~1.5 GB
50          10            ~2-3 min         ~6 GB
100         20            ~5-8 min         ~12 GB
500         50            ~20-30 min       ~50 GB
1000        50            ~40-60 min       ~100 GB
```

## File Structure

```
ue-testing/
│
├── test_ue_registration.py    ◄─── Main script
│   ├── UEConfig               ◄─── Generate configs
│   ├── SubscriberManager      ◄─── Register in WebUI
│   ├── UELauncher             ◄─── Launch containers
│   └── ResultsAnalyzer        ◄─── Analyze results
│
├── config/
│   ├── uecfg-template.yaml    ◄─── Template
│   └── uecfg_*.yaml           ◄─── Generated configs
│
├── results/
│   └── results_*.json         ◄─── Test results
│
└── logs/
    └── test_*.log             ◄─── Detailed logs
```

## Key Components

### 1. UEConfig Class
- Generates unique IMSI, IMEI for each UE
- Creates config files from template
- Base IMSI: 208930000000000 + offset

### 2. SubscriberManager Class
- Registers subscribers via WebUI API
- Handles authentication data (K, OPC)
- Sets up DNN, NSSAI, QoS profiles

### 3. UELauncher Class
- Launches Docker containers
- Monitors logs for registration
- Measures time from start to "Registration successful"
- Supports batch processing with threading

### 4. ResultsAnalyzer Class
- Collects all registration times
- Calculates statistics
- Generates JSON reports
- Displays summary

## Success Criteria

✅ Container starts successfully
✅ UE attaches to gNB
✅ Registration with AMF completes
✅ PDU Session established
✅ Registration time < 30 seconds

## Common Issues

❌ Network not found
   → Check docker-compose network name
   → Use: docker network ls

❌ Container fails to start
   → Check /dev/net/tun device
   → Verify NET_ADMIN capability

❌ Registration fails
   → Check subscriber is registered
   → Verify AMF is running
   → Check keys match (K, OPC)

❌ Timeout
   → Increase max_wait time in script
   → Check system resources
   → Reduce batch size
```
