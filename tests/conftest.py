import os
import sys
from pathlib import Path

# Let tests import tools.py and agents.py from the project root.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

# The code creates API clients at import time. Dummy keys let it import;
# no test calls a real API.
os.environ.setdefault("EXA_API_KEY", "dummy-key-for-tests")
os.environ.setdefault("GROQ_API_KEY", "dummy-key-for-tests")