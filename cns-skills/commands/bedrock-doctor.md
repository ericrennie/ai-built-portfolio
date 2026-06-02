Run the Bedrock doctor to diagnose Claude Code + AWS Bedrock configuration issues.

Execute the following command and display the results:

```
python ~/.bedrock/bedrock_doctor.py $ARGUMENTS
```

**Accepted arguments** (passed via $ARGUMENTS):
- No arguments: diagnose only, print fix suggestions
- `--fix`: auto-fix safe issues (settings.json, expired tokens, conflicting env vars)
- `--dry-run`: show what --fix would do without changing anything
- `--unsetaws`: remove awsAuthRefresh, awsCredentialExport, and env.AWS_PROFILE from settings.json

After running, display the full output as-is (it uses color-coded PASS/WARN/FAIL markers).
If any checks show FAIL, explain what each failure means and suggest specific fixes.
Common issues:
- Missing env vars: user needs to re-run the Things deploy script
- AWS_SESSION_TOKEN set: stale duo-sso token overriding static creds
- [default] profile in ~/.aws/credentials: shadowing env var creds
- STS 403: credentials are invalid or expired, re-deploy
- Bedrock 403: IAM user missing bedrock permissions
