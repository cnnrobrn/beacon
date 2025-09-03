# Beacon System - Python Setup (No Docker Required)

## Quick Start

1. **Setup virtual environment:**
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

2. **Start the server:**
```bash
./scripts/start_server.py
```

3. **Test the system (in a new terminal):**
```bash
source venv/bin/activate
./scripts/test_beacon.py --mode auto
```

4. **Open dashboard:**
```bash
open http://localhost:3000
```

## Alternative Commands

If you prefer direct commands:

**Start server manually:**
```bash
source venv/bin/activate
cd server
python beacon_server.py
```

**Or with uvicorn:**
```bash
source venv/bin/activate
cd server
uvicorn beacon_server:app --host 0.0.0.0 --port 3000 --reload
```

## Benefits of Python Approach

- ✅ No Docker installation required
- ✅ Faster startup time
- ✅ Direct access to logs
- ✅ Easy debugging with `--reload`
- ✅ Works on any system with Python 3.8+

## Switching Between Approaches

- **Docker approach:** Use `./scripts/deploy_server.sh` (requires Docker)
- **Python approach:** Use `./scripts/start_server.py` (no Docker needed)