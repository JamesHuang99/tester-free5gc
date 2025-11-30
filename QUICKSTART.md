# Quick Start Guide - UE Registration Testing

## 📋 What You Got

A complete automated testing framework for measuring UE registration times in free5GC with UERANSIM. Starting with 3 UEs, scalable to 1000+.

## 🚀 Quick Start (3 UEs)

```bash
# 1. Extract the framework to your system
unzip ue-testing.zip
cd ue-testing

# 2. Run preflight check
./preflight_check.sh

# 3. If all checks pass, run the test
./quick_start.sh
```

That's it! The framework will:
- Generate 3 UE configs
- Register them in free5GC
- Launch UE containers
- Measure registration times
- Show results

## 📁 Files Included

```
ue-testing/
├── quick_start.sh              # Start here!
├── preflight_check.sh          # Check your setup
├── test_ue_registration.py     # Main test script
├── cleanup.sh                  # Clean up after tests
├── progressive_test.sh         # Scale from 3 to 1000 UEs
├── requirements.txt            # Python dependencies
├── README.md                   # Full documentation
├── ARCHITECTURE.md             # System architecture
└── config/
    └── uecfg-template.yaml     # UE config template
```

## ⚙️ Prerequisites

Before running tests, ensure:

1. **free5GC is running**
   ```bash
   docker-compose -f 411551011.yaml up -d
   docker-compose ps  # Verify all services are up
   ```

2. **Python 3 is installed**
   ```bash
   python3 --version  # Should be 3.7+
   ```

3. **PyYAML is installed**
   ```bash
   pip3 install pyyaml
   # Or: pip3 install -r requirements.txt
   ```

## 🎯 Basic Usage

### Test with 3 UEs (Default)
```bash
python3 test_ue_registration.py
```

### Test with 10 UEs in batches of 5
```bash
python3 test_ue_registration.py -n 10 -b 5
```

### Test with 50 UEs
```bash
python3 test_ue_registration.py -n 50 -b 10
```

### Keep containers running for debugging
```bash
python3 test_ue_registration.py -n 3 --skip-cleanup
```

## 📊 Understanding Results

After running a test, check:

```bash
# View latest results
cat results/results_*.json

# View logs
tail -f logs/test_*.log

# Check UE containers
docker ps | grep ue_test
```

Sample output:
```
==========================================================
TEST RESULTS SUMMARY
==========================================================
Total UEs:              3
Successful:             3
Failed:                 0
Success Rate:           100.00%
Avg Registration Time:  2.456s
Min Registration Time:  2.123s
Max Registration Time:  2.789s
==========================================================
```

## 📈 Scaling Up

Use the progressive test script to scale gradually:

```bash
./progressive_test.sh
```

This will guide you through testing:
- 3 UEs → 10 UEs → 50 UEs → 100 UEs → 500 UEs → 1000 UEs

## 🔧 Troubleshooting

### UEs not registering?
```bash
# Check AMF logs
docker logs amf | tail -50

# Check UE logs
docker logs ue_test_1

# Check if gNB is connected
docker logs ueransim | grep -i "connected"
```

### "Network not found" error?
```bash
# List networks
docker network ls | grep uu

# Use correct network name
python3 test_ue_registration.py --network <your_network_name>
```

### Subscriber registration fails?
```bash
# Check WebUI
curl http://localhost:5000

# Check if subscriber exists
docker exec webui ./bin/webconsole --version
```

## 🧹 Cleanup

```bash
# Automatic cleanup
./cleanup.sh

# Manual cleanup
docker ps -a | grep ue_test | awk '{print $1}' | xargs docker rm -f
```

## 📖 Need More Help?

- **Full Documentation**: Read `README.md`
- **Architecture Details**: Read `ARCHITECTURE.md`
- **System Check**: Run `./preflight_check.sh`

## 🎓 Learning Path

1. **Start Small** (Day 1)
   - Run `./quick_start.sh` with 3 UEs
   - Understand the output
   - Check logs and results

2. **Scale Gradually** (Day 2)
   - Test with 10 UEs
   - Then 50 UEs
   - Monitor system resources

3. **Optimize** (Day 3)
   - Adjust batch sizes
   - Fine-tune delays
   - Optimize configurations

4. **Go Big** (Day 4+)
   - Test with 100-500 UEs
   - Monitor performance bottlenecks
   - Scale to 1000+ UEs

## 💡 Pro Tips

1. **Always run preflight check first**
   ```bash
   ./preflight_check.sh
   ```

2. **Monitor system resources**
   ```bash
   watch -n 1 'docker stats --no-stream'
   ```

3. **Start with small batches**
   - Use batch size 3-10 for initial tests
   - Increase gradually based on performance

4. **Save your configurations**
   - Keep successful config files
   - Document what works for your setup

5. **Check logs for insights**
   - Registration failures
   - Network issues
   - Timing problems

## 🚦 Success Indicators

✅ All UEs register successfully (100% success rate)
✅ Registration time < 5 seconds average
✅ No container crashes
✅ Clean logs without errors
✅ PDU sessions established

## 📞 Support

Issues with:
- **This framework**: Check logs in `logs/` directory
- **free5GC**: https://github.com/free5gc/free5gc
- **UERANSIM**: https://github.com/aligungr/UERANSIM

---

**Ready to test? Run `./quick_start.sh` now! 🚀**
