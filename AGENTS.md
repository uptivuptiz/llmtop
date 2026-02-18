# AGENTS.md - Guidelines for AI Agents Working on llmtop

## Project Overview
`llmtop` is an LLM-powered system monitoring CLI tool with real-time performance insights. It combines system metrics (CPU, Memory, Disk, Network, GPU) with AI-driven analysis using OpenAI or Ollama.

## Build/Development Commands

### Installation & Setup
```bash
# Install in development mode
pip install -e .

# Install dependencies
pip install -r requirements.txt
```

### Build & Distribution
```bash
# Build package
python setup.py sdist bdist_wheel

# Or using build
python -m build

# Install from PyPI
pip install llmtop
```

### Running the Application
```bash
# Run with default settings (Ollama backend)
python -m llmtop.llmtop

# Or using the console script
llmtop

# Run with OpenAI
llmtop --use-openai

# Debug mode
llmtop --debug

# Custom update frequency
llmtop --update-frequency 5
```

### Testing
**Note**: This project currently has no formal test suite. Tests should be:
- Created in a `tests/` directory
- Named with `test_*.py` pattern
- Run with: `python -m pytest` (after adding pytest to requirements)

### Linting & Formatting
**Note**: No linting configuration exists yet. Recommended setup:
```bash
# Install linting tools (suggested)
pip install ruff black mypy

# Format code
black llmtop/

# Lint
ruff check llmtop/

# Type check
mypy llmtop/
```

## Code Style Guidelines

### Imports
- **Order**: Standard library → Third-party → Local
- **Style**: Absolute imports preferred; relative imports for local modules
- **Optional deps**: Use try/except blocks with fallback to None
```python
import psutil
from rich.console import Console
from . import gpu_utils  # relative for local
```

### Type Hints
- Use `typing` module: `Dict`, `List`, `Any`, `Optional`
- Function return types required
- Modern walrus operator (`:=`) acceptable for Python 3.8+
```python
def _get_cpu_info(self) -> Dict:
    cpu_data: Dict = {}
```

### Naming Conventions
- **Classes**: PascalCase (`SystemMetricsCollector`)
- **Functions/Variables**: snake_case (`update_frequency`)
- **Constants**: UPPER_CASE (`kCFStringEncodingUTF8`)
- **Private**: Leading underscore (`_get_gpu_info`)
- **Module-level**: Leading underscore for private (`_frameworks_loaded`)

### Formatting
- **Indentation**: 4 spaces (no tabs)
- **Line length**: ~100-120 characters
- **Quotes**: Single or double (be consistent within file)
- **Trailing whitespace**: Avoid

### Error Handling
- **Always** use try/except for external calls (APIs, system commands)
- Log errors with `logging` module at appropriate level
- Return safe defaults instead of crashing
- Use `exc_info=True` for detailed tracebacks in logs
```python
try:
    result = risky_operation()
except Exception as e:
    logging.error(f"Operation failed: {e}", exc_info=True)
    return default_value
```

### Documentation
- Docstrings for all classes and public methods
- Use triple double quotes (`"""`)
- Include Args, Returns for complex functions
- Inline comments for non-obvious logic

### Logging
- Use module-level logger: `logging.info()`, `logging.debug()`
- Log file: `system_monitor.log`
- Levels: DEBUG (verbose), INFO (normal), WARNING (issues), ERROR (failures)

## Architecture

### Key Components
1. **SystemMetricsCollector**: Gathers system metrics (CPU, memory, disk, network, GPU)
2. **AlertManager**: Monitors thresholds and generates alerts
3. **SystemAnalyzer**: AI-powered analysis using OpenAI or Ollama
4. **UIComponent**: Rich-based terminal UI rendering
5. **SystemMonitor**: Main orchestrator and event loop

### GPU Support
- NVIDIA: Via GPUtil library
- Apple Silicon: Custom `gpu_utils.py` using ioreg/IOReport
- Graceful degradation if GPU unavailable

### Platform Support
- Primary: macOS (Apple Silicon optimized)
- Secondary: Linux
- Experimental: Windows

## Environment Variables
- `OPENAI_API_KEY`: Required for OpenAI backend

## Adding Features
1. Maintain backward compatibility (Python 3.8+)
2. Handle all platforms gracefully
3. Add appropriate logging
4. Update README.md if user-facing
5. Follow existing code patterns in nearby files

## Known Issues & TODOs
- Windows support is experimental
- No formal test suite exists
- No CI/CD pipeline configured
