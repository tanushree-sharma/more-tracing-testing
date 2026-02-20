import subprocess
import sys
import os

scripts = [
    "oai-chat-completions.py",
    "oai-responses-api.py",
    "oai-agents-sdk.py",
    "anthropic-api.py",
    "claude-agents-sdk.py",
    "langchain-agent.py",
    "langgraph-agent.py",
    "deepagent.py",
]

tracing_dir = os.path.dirname(__file__)

for script in scripts:
    path = os.path.join(tracing_dir, script)
    print(f"\n{'='*50}")
    print(f"Running: {script}")
    print('='*50)
    result = subprocess.run([sys.executable, path], capture_output=False)
    if result.returncode != 0:
        print(f"ERROR: {script} exited with code {result.returncode}")
