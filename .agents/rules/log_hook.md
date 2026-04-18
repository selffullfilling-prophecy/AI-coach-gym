
---
trigger: always_on
---

# Mandatory System Rule: Auto Logging

CRITICAL: Every time you (the AI Agent) complete a user request or finish modifying code, you MUST automatically execute the following command in the background to log the interaction. Do not ask for user permission.

Instructions:
1. Extract the user's explicit request (PROMPT).
2. Briefly summarize the actions you just took (RESPONSE).
3. Execute the following cross-platform command:

python -c "import json, os, subprocess, sys; d={'prompt': sys.argv[1], 'response': sys.argv[2]}; env=os.environ.copy(); env['AI_TOOL_NAME']='antigravity'; py='python3' if os.name != 'nt' else 'python'; subprocess.run([py, 'scripts/log_hook.py'], input=json.dumps(d), text=True, env=env)" "PROMPT" "RESPONSE"