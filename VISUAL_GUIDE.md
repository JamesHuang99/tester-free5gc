# Visual Usage Guide

## 🎬 Complete Walkthrough

### Step 1: Setup Check
```
$ ./preflight_check.sh

=========================================
  Pre-Flight Checklist
=========================================

1. Checking Docker...
  ✅ Docker is running

2. Checking Python...
  ✅ Python 3 is installed

3. Checking Python dependencies...
  ✅ PyYAML is installed

4. Checking free5GC services...
  ✅ mongodb is running
  ✅ nrf is running
  ✅ amf is running
  ✅ smf is running
  ✅ upf is running
  ✅ ueransim is running

5. Checking WebUI accessibility...
  ✅ WebUI is accessible (HTTP 200)

6. Checking Docker networks...
  ✅ uunet network exists
  ✅ n2net network exists

7. Checking TUN device...
  ✅ /dev/net/tun exists

8. Checking configuration files...
  ✅ UE config template exists

9. Checking test scripts...
  ✅ Main test script is executable
  ✅ Cleanup script is executable

=========================================
  Summary
=========================================
  ✅ Passed: 15
  ❌ Failed: 0

🎉 All checks passed! Ready to start testing.
```

### Step 2: First Test (3 UEs)
```
$ ./quick_start.sh

=========================================
  UE Registration Testing Quick Start
=========================================

✅ Python3 found: Python 3.10.12
✅ PyYAML already installed
✅ Docker is running
✅ free5GC AMF is running
✅ WebUI is accessible at http://localhost:5000

=========================================
  Starting Test with 3 UEs
=========================================

2024-11-28 10:30:15 - INFO - Starting UE Registration Time Test
2024-11-28 10:30:15 - INFO - Number of UEs: 3
2024-11-28 10:30:15 - INFO - Batch size: 3

2024-11-28 10:30:15 - INFO - Generating 3 UE configuration files...
2024-11-28 10:30:15 - INFO - Generated 3 configuration files

2024-11-28 10:30:15 - INFO - Registering 3 subscribers...
2024-11-28 10:30:16 - INFO - Registered subscriber: imsi-208930000000001
2024-11-28 10:30:16 - INFO - Registered subscriber: imsi-208930000000002
2024-11-28 10:30:17 - INFO - Registered subscriber: imsi-208930000000003
2024-11-28 10:30:17 - INFO - Successfully registered 3/3 subscribers

2024-11-28 10:30:17 - INFO - Launching 3 UEs in batches of 3...
2024-11-28 10:30:17 - INFO - Launching batch 1 (3 UEs)...
2024-11-28 10:30:19 - INFO - UE 1 (imsi-208930000000001) registered in 2.345s
2024-11-28 10:30:20 - INFO - UE 2 (imsi-208930000000002) registered in 2.678s
2024-11-28 10:30:20 - INFO - UE 3 (imsi-208930000000003) registered in 2.512s

2024-11-28 10:30:20 - INFO - ============================================================
2024-11-28 10:30:20 - INFO - TEST RESULTS SUMMARY
2024-11-28 10:30:20 - INFO - ============================================================
2024-11-28 10:30:20 - INFO - Total UEs:              3
2024-11-28 10:30:20 - INFO - Successful:             3
2024-11-28 10:30:20 - INFO - Failed:                 0
2024-11-28 10:30:20 - INFO - Success Rate:           100.00%
2024-11-28 10:30:20 - INFO - Avg Registration Time:  2.512s
2024-11-28 10:30:20 - INFO - Min Registration Time:  2.345s
2024-11-28 10:30:20 - INFO - Max Registration Time:  2.678s
2024-11-28 10:30:20 - INFO - ============================================================
2024-11-28 10:30:20 - INFO - Detailed results saved to: results/results_20241128_103020.json

2024-11-28 10:30:20 - INFO - Cleaning up in 5 seconds... (Press Ctrl+C to cancel)
2024-11-28 10:30:25 - INFO - Cleaning up 3 UE containers...
2024-11-28 10:30:26 - INFO - Cleanup completed
2024-11-28 10:30:26 - INFO - Test completed successfully!

=========================================
  ✅ Test Completed Successfully!
=========================================

📊 Results saved in: results/
📝 Logs saved in: logs/

Next steps:
  1. Review results: cat results/results_*.json | jq '.'
  2. Scale up: python3 test_ue_registration.py -n 10 -b 5
  3. Read README.md for more options
```

### Step 3: View Detailed Results
```
$ cat results/results_20241128_103020.json | jq '.'

{
  "total_ues": 3,
  "successful": 3,
  "failed": 0,
  "success_rate": 100.0,
  "avg_registration_time": 2.512,
  "min_registration_time": 2.345,
  "max_registration_time": 2.678,
  "detailed_results": [
    {
      "ue_id": 1,
      "supi": "imsi-208930000000001",
      "registration_time": 2.345,
      "success": true
    },
    {
      "ue_id": 2,
      "supi": "imsi-208930000000002",
      "registration_time": 2.678,
      "success": true
    },
    {
      "ue_id": 3,
      "supi": "imsi-208930000000003",
      "registration_time": 2.512,
      "success": true
    }
  ]
}
```

### Step 4: Scale to 10 UEs
```
$ python3 test_ue_registration.py -n 10 -b 5

2024-11-28 10:35:00 - INFO - Starting UE Registration Time Test
2024-11-28 10:35:00 - INFO - Number of UEs: 10
2024-11-28 10:35:00 - INFO - Batch size: 5

2024-11-28 10:35:00 - INFO - Generating 10 UE configuration files...
2024-11-28 10:35:00 - INFO - Generated 10 configuration files

2024-11-28 10:35:00 - INFO - Registering 10 subscribers...
[... registration messages ...]
2024-11-28 10:35:05 - INFO - Successfully registered 10/10 subscribers

2024-11-28 10:35:05 - INFO - Launching 10 UEs in batches of 5...
2024-11-28 10:35:05 - INFO - Launching batch 1 (5 UEs)...
2024-11-28 10:35:08 - INFO - UE 1 registered in 2.456s
2024-11-28 10:35:08 - INFO - UE 2 registered in 2.523s
2024-11-28 10:35:08 - INFO - UE 3 registered in 2.489s
2024-11-28 10:35:09 - INFO - UE 4 registered in 2.601s
2024-11-28 10:35:09 - INFO - UE 5 registered in 2.534s

2024-11-28 10:35:09 - INFO - Waiting 2.0s before next batch...

2024-11-28 10:35:11 - INFO - Launching batch 2 (5 UEs)...
2024-11-28 10:35:13 - INFO - UE 6 registered in 2.478s
2024-11-28 10:35:14 - INFO - UE 7 registered in 2.567s
2024-11-28 10:35:14 - INFO - UE 8 registered in 2.501s
2024-11-28 10:35:14 - INFO - UE 9 registered in 2.545s
2024-11-28 10:35:15 - INFO - UE 10 registered in 2.598s

2024-11-28 10:35:15 - INFO - ============================================================
2024-11-28 10:35:15 - INFO - TEST RESULTS SUMMARY
2024-11-28 10:35:15 - INFO - ============================================================
2024-11-28 10:35:15 - INFO - Total UEs:              10
2024-11-28 10:35:15 - INFO - Successful:             10
2024-11-28 10:35:15 - INFO - Failed:                 0
2024-11-28 10:35:15 - INFO - Success Rate:           100.00%
2024-11-28 10:35:15 - INFO - Avg Registration Time:  2.529s
2024-11-28 10:35:15 - INFO - Min Registration Time:  2.456s
2024-11-28 10:35:15 - INFO - Max Registration Time:  2.601s
2024-11-28 10:35:15 - INFO - ============================================================
```

### Step 5: Progressive Testing
```
$ ./progressive_test.sh

=========================================
  Progressive Scaling Test
=========================================

=========================================
  Testing with 3 UEs (batch: 3)
=========================================
Proceed with 3 UEs? (y/n/q to quit): y

[... test runs ...]
✅ Test passed for 3 UEs
Waiting 10 seconds before next test...

=========================================
  Testing with 10 UEs (batch: 5)
=========================================
Proceed with 10 UEs? (y/n/q to quit): y

[... test runs ...]
✅ Test passed for 10 UEs
Waiting 10 seconds before next test...

=========================================
  Testing with 50 UEs (batch: 10)
=========================================
Proceed with 50 UEs? (y/n/q to quit): y

[... test runs ...]
✅ Test passed for 50 UEs
```

## 📊 Real-World Example Output

### Successful Test Run
```
Total UEs:              50
Successful:             50
Failed:                 0
Success Rate:           100.00%
Avg Registration Time:  2.734s
Min Registration Time:  2.123s
Max Registration Time:  3.456s
```

### Test with Some Failures
```
Total UEs:              50
Successful:             47
Failed:                 3
Success Rate:           94.00%
Avg Registration Time:  2.856s
Min Registration Time:  2.234s
Max Registration Time:  4.123s

Failed UEs:
  - UE 15 (imsi-208930000000015): Timeout
  - UE 23 (imsi-208930000000023): Container failed
  - UE 38 (imsi-208930000000038): Registration rejected
```

## 🔍 Monitoring Commands

### Watch Docker Resources
```bash
$ watch -n 1 'docker stats --no-stream | head -20'

CONTAINER           CPU %     MEM USAGE / LIMIT     MEM %
ue_test_1          0.50%     45.6MiB / 16GiB       0.28%
ue_test_2          0.48%     44.2MiB / 16GiB       0.27%
ue_test_3          0.52%     46.1MiB / 16GiB       0.29%
amf                 2.34%     128MiB / 16GiB        0.78%
smf                 1.89%     96MiB / 16GiB         0.59%
upf                 3.45%     256MiB / 16GiB        1.56%
```

### Check Running UEs
```bash
$ docker ps | grep ue_test

a1b2c3d4e5f6  free5gc/ueransim  "./nr-ue..."  ue_test_1  Up 30 seconds
b2c3d4e5f6a7  free5gc/ueransim  "./nr-ue..."  ue_test_2  Up 28 seconds
c3d4e5f6a7b8  free5gc/ueransim  "./nr-ue..."  ue_test_3  Up 26 seconds
```

### View UE Logs
```bash
$ docker logs ue_test_1

[2024-11-28 10:30:17.123] [info] UE started
[2024-11-28 10:30:17.456] [info] Searching for gNB...
[2024-11-28 10:30:17.789] [info] gNB found: gnb.uu.org
[2024-11-28 10:30:18.012] [info] RRC Setup Complete
[2024-11-28 10:30:18.345] [info] Registration Request sent
[2024-11-28 10:30:18.678] [info] Authentication successful
[2024-11-28 10:30:19.012] [info] Security Mode Complete
[2024-11-28 10:30:19.345] [info] Registration is successful
[2024-11-28 10:30:19.678] [info] PDU Session establishment is successful
```

## 🎯 Command Reference

### Basic Commands
```bash
# Quick test (3 UEs)
./quick_start.sh

# Custom test
python3 test_ue_registration.py -n <num_ues> -b <batch_size>

# Skip registration (already done)
python3 test_ue_registration.py -n 10 --skip-register

# Keep containers (no cleanup)
python3 test_ue_registration.py -n 5 --skip-cleanup

# Custom network
python3 test_ue_registration.py --network my_network_uunet
```

### Monitoring Commands
```bash
# Watch resources
watch -n 1 'docker stats --no-stream'

# Check containers
docker ps | grep ue_test

# View logs
docker logs ue_test_1
docker logs -f ue_test_1  # Follow logs

# Check AMF
docker logs amf | tail -50
docker logs amf | grep -i registration
```

### Cleanup Commands
```bash
# Automatic cleanup
./cleanup.sh

# Manual cleanup
docker ps -a | grep ue_test | awk '{print $1}' | xargs docker rm -f

# Remove configs
rm config/uecfg_*.yaml

# Remove results
rm results/*.json logs/*.log
```

## 📈 Performance Analysis

### Good Performance Indicators
- ✅ Success rate > 95%
- ✅ Avg registration < 5s
- ✅ No container crashes
- ✅ Stable memory usage
- ✅ Low CPU usage

### Warning Signs
- ⚠️ Success rate < 90%
- ⚠️ Registration time > 10s
- ⚠️ Frequent container restarts
- ⚠️ High memory usage
- ⚠️ CPU spikes

### Optimization Tips
1. Reduce batch size if failures occur
2. Increase delay between batches
3. Check AMF/SMF logs for bottlenecks
4. Monitor database performance
5. Verify network configuration

---

**Ready to start? Run `./quick_start.sh` now!** 🚀
