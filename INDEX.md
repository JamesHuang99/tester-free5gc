# 📚 UE Registration Testing Framework - Navigation Guide

## 🚀 Start Here

**New to the framework?** → Read [QUICKSTART.md](QUICKSTART.md) (5 minutes)

**Ready to test?** → Run `./quick_start.sh`

**Need help?** → Check [Common Questions](#common-questions) below

---

## 📖 Documentation Index

### Quick Start (5 minutes)
- **[QUICKSTART.md](QUICKSTART.md)** - Get started immediately with 3 UEs

### Complete Guide (20 minutes)
- **[README.md](README.md)** - Full documentation with all features and options

### Visual Examples (10 minutes)
- **[VISUAL_GUIDE.md](VISUAL_GUIDE.md)** - See real examples of test runs

### Technical Details (15 minutes)
- **[ARCHITECTURE.md](ARCHITECTURE.md)** - System design and architecture diagrams

### Delivery Info
- **[DELIVERY_SUMMARY.md](DELIVERY_SUMMARY.md)** - What's included and how to use it

---

## 🛠️ Scripts Reference

### Essential Scripts

1. **preflight_check.sh** - Verify your setup before testing
   ```bash
   ./preflight_check.sh
   ```

2. **quick_start.sh** - Run a quick test with 3 UEs
   ```bash
   ./quick_start.sh
   ```

3. **test_ue_registration.py** - Main testing script
   ```bash
   python3 test_ue_registration.py -n 10 -b 5
   ```

4. **cleanup.sh** - Clean up after testing
   ```bash
   ./cleanup.sh
   ```

5. **progressive_test.sh** - Scale from 3 to 1000 UEs
   ```bash
   ./progressive_test.sh
   ```

---

## 📋 Configuration Files

- **config/uecfg-template.yaml** - Template for UE configurations
- **requirements.txt** - Python dependencies

---

## 🎯 Quick Command Reference

### First Time Setup
```bash
# 1. Check system readiness
./preflight_check.sh

# 2. Install dependencies (if needed)
pip3 install -r requirements.txt

# 3. Run first test
./quick_start.sh
```

### Testing Commands
```bash
# Test with 3 UEs (default)
python3 test_ue_registration.py

# Test with 10 UEs, batch size 5
python3 test_ue_registration.py -n 10 -b 5

# Test with 50 UEs, skip subscriber registration
python3 test_ue_registration.py -n 50 -b 10 --skip-register

# Test and keep containers running
python3 test_ue_registration.py -n 5 --skip-cleanup
```

### Monitoring Commands
```bash
# Watch resource usage
watch -n 1 'docker stats --no-stream'

# Check running UEs
docker ps | grep ue_test

# View UE logs
docker logs ue_test_1

# Check AMF logs
docker logs amf | tail -50
```

### Results Commands
```bash
# View latest results
cat results/results_*.json | jq '.'

# View latest log
tail -f logs/test_*.log

# List all results
ls -lh results/
```

---

## 🎓 Learning Path

### Level 1: Beginner (Day 1)
1. Read [QUICKSTART.md](QUICKSTART.md)
2. Run `./preflight_check.sh`
3. Run `./quick_start.sh`
4. Check results in `results/` directory
5. Understand the output

**Goal**: Successfully test 3 UEs with 100% success rate

### Level 2: Intermediate (Day 2-3)
1. Read [README.md](README.md)
2. Test with 10 UEs: `python3 test_ue_registration.py -n 10 -b 5`
3. Test with 50 UEs: `python3 test_ue_registration.py -n 50 -b 10`
4. Monitor system resources
5. Understand batch processing

**Goal**: Successfully test 50 UEs and understand performance patterns

### Level 3: Advanced (Day 4+)
1. Read [ARCHITECTURE.md](ARCHITECTURE.md)
2. Test with 100+ UEs
3. Customize UE configurations
4. Optimize batch sizes
5. Analyze bottlenecks

**Goal**: Scale to 500-1000 UEs with optimized performance

---

## 🔍 Common Questions

### Q: Where do I start?
**A:** Run `./preflight_check.sh` first, then `./quick_start.sh`

### Q: How do I test with more UEs?
**A:** Use: `python3 test_ue_registration.py -n <number> -b <batch_size>`

### Q: What if some UEs fail to register?
**A:** Check:
1. AMF logs: `docker logs amf | tail -50`
2. UE logs: `docker logs ue_test_1`
3. System resources: `docker stats`
4. Reduce batch size and retry

### Q: How do I clean up after testing?
**A:** Run `./cleanup.sh` or the test script will auto-cleanup after 5 seconds

### Q: Can I customize the UE configuration?
**A:** Yes, edit `config/uecfg-template.yaml`

### Q: What's a good batch size?
**A:** 
- Start with 3-5 for initial tests
- Use 10-20 for medium scale (50-100 UEs)
- Use 20-50 for large scale (500+ UEs)

### Q: How long does it take to test 100 UEs?
**A:** Approximately 5-8 minutes with batch size 20

### Q: What resources do I need for 1000 UEs?
**A:** Approximately:
- 100GB RAM
- 16+ CPU cores
- 50GB disk space

### Q: Where are the results saved?
**A:** In `results/` directory as JSON files

---

## 🚦 File Purpose Quick Reference

| File | Purpose | When to Use |
|------|---------|-------------|
| **QUICKSTART.md** | 5-minute guide | First time setup |
| **README.md** | Complete docs | Reference and details |
| **VISUAL_GUIDE.md** | Example outputs | See what to expect |
| **ARCHITECTURE.md** | System design | Understanding internals |
| **quick_start.sh** | Quick test | Fast verification |
| **preflight_check.sh** | System check | Before any test |
| **test_ue_registration.py** | Main script | Actual testing |
| **cleanup.sh** | Cleanup | After testing |
| **progressive_test.sh** | Scaling | Gradual scale up |

---

## 📊 Expected Results

### Healthy System (3 UEs)
```
Total UEs:              3
Successful:             3
Failed:                 0
Success Rate:           100.00%
Avg Registration Time:  2.5s
```

### Good Performance (50 UEs)
```
Total UEs:              50
Successful:             50
Failed:                 0
Success Rate:           100.00%
Avg Registration Time:  2.8s
```

### Acceptable Performance (100 UEs)
```
Total UEs:              100
Successful:             98
Failed:                 2
Success Rate:           98.00%
Avg Registration Time:  3.2s
```

---

## 🆘 Troubleshooting Quick Links

| Problem | Solution |
|---------|----------|
| Network not found | Check network name: `docker network ls` |
| UEs not registering | Check AMF logs: `docker logs amf` |
| WebUI not accessible | Verify WebUI: `curl http://localhost:5000` |
| Container fails | Check resources: `docker stats` |
| High failure rate | Reduce batch size |

---

## 📞 Getting Help

1. **Check logs**: `tail -f logs/test_*.log`
2. **Review results**: `cat results/results_*.json`
3. **Check documentation**: Read relevant .md file
4. **System check**: Run `./preflight_check.sh`

---

## 🎯 Quick Start Checklist

- [ ] Read QUICKSTART.md (5 min)
- [ ] Run `./preflight_check.sh`
- [ ] Verify free5GC is running
- [ ] Run `./quick_start.sh`
- [ ] Check results in `results/` directory
- [ ] Review logs if needed
- [ ] Scale up gradually (10, 50, 100 UEs)

---

## 🚀 Ready to Start?

```bash
# Step 1: Check your setup
./preflight_check.sh

# Step 2: Run your first test
./quick_start.sh

# Step 3: Review results
cat results/results_*.json | jq '.'

# Step 4: Scale up
python3 test_ue_registration.py -n 10 -b 5
```

---

**Need more help? Check the detailed documentation in the files above!** 📚
