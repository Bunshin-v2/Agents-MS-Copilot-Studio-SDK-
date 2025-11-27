# ⚡ Quick Start Guide - Development Infrastructure

**5-Minute Setup for Microsoft 365 Agents SDK Python Development**

---

## 📥 Installation (Option 2 Execution)

### Step 1: Install Development Dependencies (30 seconds)

```bash
# Install pytest and all development tools
pip install -r requirements-dev.txt
```

**This installs**:
- ✅ pytest + plugins (testing)
- ✅ black, isort, flake8, pylint, mypy (code quality)
- ✅ bandit, safety (security)
- ✅ pre-commit (automation)
- ✅ profiling tools
- ✅ documentation tools

### Step 2: Verify Installation (15 seconds)

```bash
# Check pytest
pytest --version
# Expected: pytest 7.4.0+

# Check formatters
black --version && isort --version

# Check linters
flake8 --version && pylint --version
```

### Step 3: Setup Pre-commit Hooks (15 seconds)

```bash
# Install git hooks
pre-commit install

# Output: "pre-commit installed at .git/hooks/pre-commit"
```

✅ **Done!** Your development environment is ready.

---

## 🧪 Testing the Logging Module (2 minutes)

### Run the Examples

```bash
cd samples/python/common/util/examples
python logging_example.py
```

**You'll see**:
- 11 different logging examples
- Console output with colors
- Structured JSON logs
- Correlation ID tracking
- Metric and event logging
- Error handling demonstrations

### Try It in Your Code

```python
from util.logging import setup_logging, get_logger

# Quick setup
setup_logging(level="INFO", structured=True)
logger = get_logger(__name__)

# Use it
logger.info("Hello, Agents SDK!", extra={"user_id": "123"})
```

---

## 🎨 Code Quality Tools (2 minutes)

### Format Your Code

```bash
# Auto-format with black
black samples/python/

# Sort imports
isort samples/python/
```

### Lint Your Code

```bash
# Quick check
flake8 samples/python/

# Detailed analysis
pylint samples/python/

# Type checking
mypy samples/python/
```

### Security Scan

```bash
# Check for security issues
bandit -r samples/python/

# Check dependency vulnerabilities
safety check
```

---

## 🧪 Running Tests (when test suite exists)

### Basic Test Run

```bash
# Run all tests
pytest

# Run with verbose output
pytest -v

# Run specific markers
pytest -m unit          # Only unit tests
pytest -m integration   # Only integration tests
pytest -m "not slow"    # Skip slow tests
```

### With Coverage

```bash
# Generate coverage report
pytest --cov=samples/python --cov-report=html

# View in browser
open htmlcov/index.html  # macOS
xdg-open htmlcov/index.html  # Linux
```

### Parallel Execution

```bash
# Run tests in parallel (faster!)
pytest -n auto
```

---

## 📚 Documentation

### Read the Docs

1. **Blueprint Document** (comprehensive planning):
   ```bash
   cat OPTION_2_BLUEPRINT.md
   ```

2. **Logging Module Documentation**:
   ```bash
   cat samples/python/common/util/README.md
   ```

3. **Session Summary** (this session's work):
   ```bash
   cat SESSION_SUMMARY.md
   ```

### Workshop Questionnaire

To customize your development plan:
1. Open `OPTION_2_BLUEPRINT.md`
2. Go to "Section 3: Workshop Questionnaire"
3. Answer the 50+ guided questions
4. Use responses to prioritize development

---

## 🚀 Pre-commit Hooks in Action

Once installed, hooks run automatically on every commit:

```bash
git add .
git commit -m "feat: Add new feature"

# Hooks will automatically:
# ✓ Remove trailing whitespace
# ✓ Fix end-of-file
# ✓ Format code with black
# ✓ Sort imports with isort
# ✓ Lint with flake8
# ✓ Check types with mypy
# ✓ Scan security with bandit
# ✓ Validate docstrings
```

If a hook fails, fix the issues and try again.

---

## 🔍 Common Commands Reference

### Testing
```bash
pytest                              # Run all tests
pytest -v                          # Verbose output
pytest -k test_something           # Run specific test
pytest --lf                        # Run last failed
pytest --cov                       # With coverage
pytest -m unit                     # Run marked tests
```

### Code Quality
```bash
black .                            # Format code
isort .                            # Sort imports
flake8 .                           # Lint code
pylint path/to/file.py            # Detailed lint
mypy path/to/file.py              # Type check
bandit -r .                        # Security scan
```

### Pre-commit
```bash
pre-commit run                     # Run on staged files
pre-commit run --all-files        # Run on all files
pre-commit autoupdate             # Update hooks
```

### Git
```bash
git status                         # Check status
git add .                          # Stage all
git commit -m "message"           # Commit
git push -u origin branch-name    # Push
```

---

## 📊 Configuration Files Overview

| File | Purpose | Key Settings |
|------|---------|--------------|
| `pytest.ini` | Test configuration | Coverage 70%, 7 markers, async support |
| `pyproject.toml` | Tool settings | Black, isort, pylint, mypy configs |
| `.pre-commit-config.yaml` | Git hooks | 11 hook groups, auto-formatting |
| `requirements-dev.txt` | Dependencies | 25+ dev packages |

---

## 🎯 What's Next?

Based on where you are in Option 2:

### ✅ Completed So Far
1. ✓ pytest infrastructure
2. ✓ util/logging.py module
3. ✓ Linting configuration
4. ✓ Pre-commit hooks

### ⏳ Pending Tasks
5. Create test suite for Python samples
6. Setup CI/CD pipeline
7. Generate DIATAXIS documentation
8. Performance optimization

### 📋 To Continue Development

1. **Answer the workshop questionnaire** in `OPTION_2_BLUEPRINT.md`
2. **Prioritize remaining tasks** based on your needs
3. **Start with tests** (recommended next step):
   ```bash
   # Create test directory
   mkdir -p samples/python/quickstart/tests

   # Create first test file
   touch samples/python/quickstart/tests/test_agent.py
   ```

---

## 💡 Pro Tips

### 1. Use IPython for Development
```bash
# Install included in requirements-dev.txt
ipython

# Try the logging module interactively
from util.logging import quick_setup
logger = quick_setup(level="DEBUG")
logger.info("Testing!")
```

### 2. Use Rich for Better Output
```python
from rich.console import Console
from rich.table import Table

console = Console()
console.print("[bold green]Success![/bold green]")
```

### 3. Profile Performance
```bash
# Memory profiling
python -m memory_profiler script.py

# CPU profiling
python -m cProfile -o output.prof script.py
python -m pstats output.prof
```

### 4. Debug with ipdb
```python
import ipdb; ipdb.set_trace()  # Add breakpoint
```

---

## 🆘 Troubleshooting

### pytest not found
```bash
# Reinstall
pip install --upgrade pytest

# Verify
pytest --version
```

### Pre-commit hooks failing
```bash
# Run manually to see errors
pre-commit run --all-files

# Skip hooks temporarily (not recommended)
git commit --no-verify
```

### Import errors for util.logging
```bash
# Add to Python path
export PYTHONPATH="${PYTHONPATH}:/path/to/samples/python/common"

# Or use relative imports in your code
```

### Black and flake8 conflicts
```bash
# These are already configured to work together
# in pyproject.toml and .pre-commit-config.yaml
# Just run both and they'll agree
```

---

## 📞 Getting Help

1. **Check the documentation**:
   - `OPTION_2_BLUEPRINT.md` - Comprehensive guide
   - `samples/python/common/util/README.md` - Logging docs
   - `SESSION_SUMMARY.md` - Session overview

2. **Review examples**:
   - `samples/python/common/util/examples/logging_example.py`

3. **Workshop questionnaire**:
   - Complete it to get customized guidance

---

## ⏱️ Time Estimates

| Task | Time |
|------|------|
| Install dependencies | 1-2 minutes |
| Setup pre-commit | 30 seconds |
| Run logging examples | 1 minute |
| Read logging docs | 10 minutes |
| Read blueprint | 30 minutes |
| Answer questionnaire | 15 minutes |
| Write first test | 10 minutes |

**Total to get started**: ~5 minutes
**Total to fully understand**: ~1 hour

---

## 🎓 Learning Path

### Beginner
1. Run logging examples
2. Read `samples/python/common/util/README.md`
3. Try logging in your own code
4. Run `pre-commit run --all-files`

### Intermediate
1. Complete workshop questionnaire
2. Write your first test
3. Configure pytest markers
4. Set up CI/CD pipeline

### Advanced
1. Create custom logging formatters
2. Implement performance profiling
3. Build comprehensive test suite
4. Optimize for production

---

## ✅ Success Checklist

Before moving forward, verify:

- [ ] `pip install -r requirements-dev.txt` completed successfully
- [ ] `pytest --version` shows 7.4.0+
- [ ] `pre-commit install` completed
- [ ] Logging examples run without errors
- [ ] `black .` and `isort .` work
- [ ] `flake8 .` runs (may have warnings, that's OK)
- [ ] Read `SESSION_SUMMARY.md`
- [ ] Reviewed `OPTION_2_BLUEPRINT.md` (at least skimmed)

**All checked?** 🎉 You're ready to continue development!

---

**Quick Start Complete!**

For detailed information, see:
- 📘 `OPTION_2_BLUEPRINT.md` - Complete strategy and planning
- 📊 `SESSION_SUMMARY.md` - What was accomplished
- 📚 `samples/python/common/util/README.md` - Logging documentation

---

*Last Updated: 2025-11-27*
