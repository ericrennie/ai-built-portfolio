---
description: Report personal AWS Bedrock usage, cost, and token breakdown with cache-hit ratio. Defaults to last 24h; pass -d 7 or -d 30 for longer windows.
allowed-tools: Bash(python:*), Bash(python3:*)
---

Run the Bedrock usage checker to show my personal AWS Bedrock usage, costs, and token breakdown.

Execute the following command and display the results:

```
python ~/.bedrock/bedrock_usage_check.py $ARGUMENTS
```

**Accepted arguments** (passed via $ARGUMENTS):
- No arguments: last 24 hours
- `-d 7`: last 7 days
- `-d 30`: last 30 days
- `--profile NAME`: use a specific AWS profile from ~/.aws/credentials (e.g., duo-sso)
- `--region REGION`: override AWS region (default: us-east-1)
- `--json`: output structured JSON

After running, summarize the output in a clean table format highlighting:
1. Total API calls and token counts
2. Cost breakdown by model
3. Cache hit ratio (cache_read vs total input) -- higher is better and cheaper
4. Any notable patterns (e.g., heavy Opus usage that could shift to Sonnet/Haiku)

If the script fails with a 403 error, note that the user needs to be in the bedrock-access IAM group.
If the script fails with missing credentials, suggest: run duo-sso to refresh SSO session, set env vars, or use --profile <name>.
