# Testing Guide - Ensuring Code Reproducibility

## Quick Verification

Run the structure verification script:
```bash
python3 verify_structure.py
```

## Manual Testing Steps

### 1. Verify File Structure
All files should be in place:
- ✅ 11 essential files in root
- ✅ 4 strategy files in `src/strategies/`
- ✅ 4 utility files in `src/utils/`
- ✅ 3 test files in `tests/`
- ✅ Documentation in `docs/`

### 2. Test Imports

#### Test Strategy Imports
```bash
python3 -c "from src.strategies.rsi_strategy import RSITradingStrategy; print('✅ RSI')"
python3 -c "from src.strategies.moving_average_strategy import MovingAverageStrategy; print('✅ MA')"
python3 -c "from src.strategies.bollinger_bands_strategy import BollingerBandsStrategy; print('✅ BB')"
python3 -c "from src.strategies.macd_strategy import MACDStrategy; print('✅ MACD')"
```

#### Test Utility Imports
```bash
python3 -c "from src.utils.cache_manager import CacheManager; print('✅ Cache')"
python3 -c "from src.utils.config_manager import ConfigManager; print('✅ Config')"
python3 -c "from src.utils.risk_metrics import RiskMetrics; print('✅ Risk')"
python3 -c "from src.utils.transaction_costs import TransactionCosts; print('✅ Costs')"
```

#### Test Main Module
```bash
python3 -c "from main import UniversalStockAnalyzer; print('✅ Main')"
```

#### Test Web App
```bash
python3 -c "from web_app import app; print('✅ Web App')"
```

### 3. Run Test Suite
```bash
python3 -m pytest tests/ -v
```

### 4. Test Web Interface
```bash
python3 simple_web_app.py
# Visit http://localhost:3000
```

### 5. Test Example Script
```bash
python3 examples/basic_usage.py
```

## Expected Results

✅ All imports should succeed without `ModuleNotFoundError`  
✅ Tests should pass  
✅ Web app should start on port 3000  
✅ Examples should run without errors  

## Troubleshooting

### Import Errors
If you get `ModuleNotFoundError`:
1. Ensure you're in the project root directory
2. Check that `src/` directory exists
3. Verify import paths use `from src.strategies.*` or `from src.utils.*`

### File System Timeouts
If you encounter timeout errors when reading files:
- This may be a transient file system issue
- Try running the verification script again
- Check file permissions: `ls -la <file>`

### Syntax Errors
Check syntax with:
```bash
python3 -m py_compile <file>
```

## Verification Checklist

- [ ] All files exist in correct locations
- [ ] Import paths use `src/` structure
- [ ] All strategies can be imported
- [ ] All utilities can be imported
- [ ] Main module imports work
- [ ] Web app imports work
- [ ] Tests run successfully
- [ ] Web interface starts
- [ ] Examples work correctly

---

**Status**: ✅ Structure Verified | ✅ Import Paths Updated | Ready for Testing
