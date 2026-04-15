# Contributing to TITAN Market Intelligence

First off, thank you for considering contributing to TITAN! It's people like you that make TITAN such a great tool.

## Code of Conduct

This project and everyone participating in it is governed by basic respect and professionalism. Be kind, constructive, and helpful.

## How Can I Contribute?

### Report Bugs

Bugs are tracked as [GitHub issues](https://github.com/mahmoud20138/TITAN-Market-Intelligence/issues). Create an issue and use the **Bug Report** template.

**Great bug reports tend to have:**
- A quick summary and/or background
- Steps to reproduce
- What you expected would happen
- What actually happens
- Notes (possibly including why you think this might be happening)

### Suggest Enhancements

Enhancement suggestions are tracked as [GitHub issues](https://github.com/mahmoud20138/TITAN-Market-Intelligence/issues). Create an issue and use the **Feature Request** template.

**Great enhancement suggestions tend to have:**
- A clear use case
- Expected behavior
- Why it would be useful to most TITAN users
- Possible implementation approach (optional)

### Pull Requests

1. Fork the repo and create your branch from `master`
2. If you've added code that should be tested, add tests
3. Ensure the test suite passes (`pytest tests/ -v`)
4. Make sure your code follows the existing style
5. Issue that pull request!

## Development Setup

```bash
# Clone your fork
git clone https://github.com/YOUR_USERNAME/TITAN-Market-Intelligence.git
cd TITAN-Market-Intelligence

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Linux/Mac
# venv\Scripts\activate   # Windows

# Install dependencies
cd titan
pip install -r requirements.txt

# Run tests
pytest tests/ -v

# Start development server
python -m titan.web.app
```

## Coding Standards

- **Python 3.10+** with type hints
- Follow PEP 8 style guide
- Use meaningful variable and function names
- Add docstrings to public functions and classes
- Keep functions focused and small
- Use Pydantic models for data validation
- Use async/await for I/O operations
- Handle errors gracefully with fallbacks

## Project Structure

Follow the existing module organization:
- `titan/core/` - Core engine components
- `titan/analysts/` - Analyst implementations
- `titan/ai/` - AI/LLM integration
- `titan/data/` - Data sources and management
- `titan/alerts/` - Notification system
- `titan/web/` - FastAPI dashboard
- `titan/models/` - Data models
- `titan/config/` - Configuration files

## Adding a New Sub-Agent

1. Create a new file in the appropriate `titan/analysts/<analyst>/sub_agents/` directory
2. Extend `SubAgentBase` from `titan/core/agent_framework.py`
3. Implement the required abstract methods:
   - `agent_id` property (format: `"{analyst_number}.{sub_number}_{name}"`)
   - `_analyze(input_data)` method
4. Register the sub-agent in the analyst's `__init__.py`
5. Add tests in `titan/tests/`

Example:
```python
from titan.core.agent_framework import SubAgentBase

class MyNewSubAgent(SubAgentBase):
    @property
    def agent_id(self) -> str:
        return "2.9_my_new_agent"

    def _analyze(self, input_data) -> dict:
        # Your analysis logic here
        return {
            "verdict": 0.5,
            "confidence": 0.75,
            "signals": [...],
            "summary": "..."
        }
```

## Adding a New Data Source

1. Create a new file in `titan/data/apis/`
2. Follow the existing pattern (see `alpha_vantage.py` or `fred_api.py`)
3. Add configuration to `titan/config/settings.yaml`
4. Integrate with `DataManager` if needed
5. Add proper rate limiting and error handling

## Questions?

Feel free to open an issue with the "question" label or start a discussion.

Thank you for your contributions!
