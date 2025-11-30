# UE Registration Time Testing Framework for free5GC

This framework automates the testing of UE registration times in a free5GC environment using UERANSIM. It's designed to scale from a few UEs to thousands.

## Features

- ✅ Automatic generation of UE configuration files
- ✅ Subscriber registration via free5GC WebUI API
- ✅ Batch launching of UE containers
- ✅ Parallel execution with configurable batch sizes
- ✅ Registration time measurement for each UE
- ✅ Detailed results analysis and reporting
- ✅ Easy cleanup of test containers
- ✅ Scalable from 3 to 1000+ UEs

## Directory Structure

```
ue-testing/
├── test_ue_registration.py    # Main test script
├── cleanup.sh                  # Cleanup script
├── requirements.txt            # Python dependencies
├── README.md                   # This file
├── config/                     # UE configuration files
│   ├── uecfg-template.yaml    # Template for UE configs
│   └── uecfg_*.yaml           # Generated configs (created during test)
├── results/                    # Test results (JSON format)
└── logs/                       # Test logs
```

## Prerequisites

### 1. Running free5GC Environment

Make sure your free5GC environment is running:

```bash
# Navigate to your free5GC directory
cd /path/to/your/free5gc

# Start all services
docker-compose -f 411551011.yaml up -d

# Verify services are running
docker-compose -f 411551011.yaml ps
```

Expected services:
- MongoDB (db)
- NRF, AMF, SMF, UPF, AUSF, UDM, UDR, PCF, NSSF, CHF
- WebUI (accessible at http://localhost:5000)
- UERANSIM gNB

### 2. Python Environment

Install Python 3.7+ and required packages:

```bash
# Install Python dependencies
pip3 install -r requirements.txt

# Or install PyYAML directly
pip3 install pyyaml
```

### 3. Docker Network

The script uses the Docker network created by your docker-compose file. Default is `411551011_uunet`.

To check your networks:
```bash
docker network ls | grep uu
```

## Quick Start - Testing with 3 UEs

### Step 1: Verify free5GC is Running

```bash
# Check WebUI is accessible
curl http://localhost:5000

# Check AMF is running
docker logs amf | tail -20
```

### Step 2: Run the Test

```bash
cd ue-testing

# Run with default settings (3 UEs)
python3 test_ue_registration.py

# Or with custom parameters
python3 test_ue_registration.py -n 3 -b 3
```

### Step 3: Monitor Progress

The script will:
1. Generate 3 UE configuration files
2. Register 3 subscribers in free5GC
3. Launch 3 UE containers
4. Measure registration time for each
5. Display results summary
6. Clean up containers after 5 seconds

### Step 4: View Results

```bash
# Check the latest results
cat results/results_*.json | jq '.'

# View logs
tail -f logs/test_*.log
```

## Usage Examples

### Basic Test (3 UEs)
```bash
python3 test_ue_registration.py
```

### Test with 10 UEs in batches of 5
```bash
python3 test_ue_registration.py -n 10 -b 5
```

### Test with 100 UEs (skip subscriber registration if already done)
```bash
python3 test_ue_registration.py -n 100 -b 20 --skip-register
```

### Keep containers running for debugging
```bash
python3 test_ue_registration.py -n 3 --skip-cleanup
```

### Custom network name
```bash
python3 test_ue_registration.py -n 5 --network my_custom_uunet
```

## Command Line Options

| Option | Description | Default |
|--------|-------------|---------|
| `-n, --num-ues` | Number of UEs to test | 3 |
| `-b, --batch-size` | UEs to launch simultaneously | 3 |
| `--skip-register` | Skip subscriber registration | False |
| `--skip-cleanup` | Keep containers after test | False |
| `--network` | Docker network name | 411551011_uunet |
| `--webui-url` | free5GC WebUI URL | http://localhost:5000 |

## Scaling to Larger Tests

### Testing with 50 UEs
```bash
python3 test_ue_registration.py -n 50 -b 10
```

### Testing with 100 UEs
```bash
python3 test_ue_registration.py -n 100 -b 20
```

### Testing with 1000 UEs (Advanced)
```bash
# First test with smaller batches
python3 test_ue_registration.py -n 1000 -b 50

# Monitor system resources
watch -n 1 'docker stats --no-stream'
```

**Important Notes for Large-Scale Testing:**
- Ensure sufficient system resources (RAM, CPU)
- Monitor Docker daemon resources
- Consider increasing batch delay between launches
- Test incrementally (10 → 50 → 100 → 500 → 1000)

## Understanding Results

### Results File Structure
```json
{
  "total_ues": 3,
  "successful": 3,
  "failed": 0,
  "success_rate": 100.0,
  "avg_registration_time": 2.456,
  "min_registration_time": 2.123,
  "max_registration_time": 2.789,
  "detailed_results": [
    {
      "ue_id": 1,
      "supi": "imsi-208930000000001",
      "registration_time": 2.456,
      "success": true
    }
  ]
}
```

## Troubleshooting

### Issue: UEs not registering

**Check AMF logs:**
```bash
docker logs amf | tail -50
```

**Check UE logs:**
```bash
docker logs ue_test_1
```

**Common causes:**
- AMF not ready
- Incorrect network configuration
- gNB not connected to AMF

### Issue: "Network not found" error

**Solution:**
```bash
# Check your docker-compose network name
docker network ls

# Use the correct network name
python3 test_ue_registration.py --network <your_network_name>
```

### Issue: Container launch fails

**Check Docker resources:**
```bash
docker info | grep -i cpu
docker info | grep -i memory
```

**Reduce batch size:**
```bash
python3 test_ue_registration.py -n 10 -b 2
```

### Issue: Subscriber registration fails

**Check WebUI:**
```bash
curl http://localhost:5000/api/subscriber/imsi-208930000000001
```

**Manual registration:**
Use the WebUI at http://localhost:5000 to manually add subscribers.

## Cleanup

### Automatic Cleanup
```bash
# Run the cleanup script
./cleanup.sh
```

### Manual Cleanup
```bash
# Remove all test UE containers
docker ps -a | grep ue_test_ | awk '{print $1}' | xargs docker rm -f

# Remove generated configs
rm config/uecfg_*.yaml

# Remove results and logs
rm -rf results/* logs/*
```

## Performance Tips

1. **Batch Size**: Start with small batches (3-10) and increase gradually
2. **Delay Between Batches**: Add delay if system is overloaded
3. **System Resources**: Monitor CPU and memory usage
4. **Network Capacity**: Ensure Docker networks can handle the load
5. **Database**: MongoDB may become bottleneck with 500+ UEs

## Customization

### Modifying UE Configuration Template

Edit `config/uecfg-template.yaml` to customize:
- MCC/MNC values
- Security keys (K, OPC)
- Network slice configuration
- APN settings

### Changing Base IMSI/IMEI

Edit the `UEConfig` class in `test_ue_registration.py`:
```python
def __init__(self, base_imsi: str = "208930000000000"):
    self.base_imsi = base_imsi  # Change this
    self.base_imei = "356938035643800"  # And this
```

## Expected Results

For a healthy free5GC deployment with 3 UEs:
- **Success Rate**: 100%
- **Avg Registration Time**: 2-5 seconds
- **All UEs**: Should establish PDU sessions

## Next Steps

1. **Start Small**: Test with 3 UEs first
2. **Verify Success**: Check all 3 UEs register successfully
3. **Scale Gradually**: Move to 10, 50, 100 UEs
4. **Monitor Resources**: Watch CPU, RAM, and network usage
5. **Optimize**: Adjust batch sizes based on performance

## Contributing

Feel free to modify and extend this framework for your specific testing needs!

## Support

For issues related to:
- **free5GC**: Check https://github.com/free5gc/free5gc
- **UERANSIM**: Check https://github.com/aligungr/UERANSIM
- **This framework**: Review logs in `logs/` directory

---

**Happy Testing! 🚀**
