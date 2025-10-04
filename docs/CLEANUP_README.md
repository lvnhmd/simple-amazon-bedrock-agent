# Bedrock Agent Tutorial Cleanup Utilities

This directory contains cleanup utilities to remove AWS resources created during the Bedrock Agent Tutorial. These scripts help ensure you don't incur ongoing charges after completing the tutorial.

## Available Cleanup Scripts

### 1. Complete Cleanup (`cleanup_bedrock_tutorial.py`)
**Recommended for most users**

Removes all tutorial resources in the correct order:
- Bedrock agents and aliases
- Action groups
- Lambda functions
- IAM roles and policies
- Local configuration files

```bash
python cleanup_bedrock_tutorial.py
```

### 2. Individual Component Cleanup

For more granular control, you can use individual cleanup scripts:

#### Lambda Functions (`cleanup_lambda_function.py`)
Removes Lambda functions created for the tutorial:
```bash
python cleanup_lambda_function.py
```

#### IAM Roles (`cleanup_iam_roles.py`)
Removes IAM roles and their associated policies:
```bash
python cleanup_iam_roles.py
```

#### Bedrock Agents (`cleanup_bedrock_agent.py`)
Removes Bedrock agents, aliases, and action groups:
```bash
python cleanup_bedrock_agent.py
```

## What Gets Cleaned Up

### AWS Resources
- **Bedrock Agents**: DateTimeAgent and any variants
- **Agent Aliases**: All production aliases (test alias is preserved)
- **Action Groups**: TimeActions and related action groups
- **Lambda Functions**: DateTimeFunction, bedrock-agent-datetime-function
- **IAM Roles**: 
  - BedrockAgentServiceRole
  - LambdaExecutionRole
  - DateTimeFunction-execution-role
  - AmazonBedrockExecutionRoleForAgents_DateTimeAgent

### Local Files
- `deployment_info.json`
- `agent_info.json`
- `lambda_function.zip`
- `lambda_deployment.zip`

## Safety Features

### Confirmation Prompts
All scripts include confirmation prompts by default. You'll see:
- List of resources to be deleted
- Warning about irreversible actions
- Option to cancel before deletion

### Discovery Mode
Scripts automatically discover tutorial-related resources beyond the configured names, helping identify resources that might have been created with different naming.

### Error Handling
- Graceful handling of already-deleted resources
- Detailed logging of any issues
- Partial cleanup support (continues even if some resources fail)

## Usage Examples

### Quick Complete Cleanup
```bash
# Remove everything with confirmation
python cleanup_bedrock_tutorial.py

# Remove everything without confirmation (use with caution)
python cleanup_bedrock_tutorial.py --no-confirm
```

### Step-by-Step Cleanup
```bash
# 1. Remove Bedrock agents first
python cleanup_bedrock_agent.py

# 2. Remove Lambda functions
python cleanup_lambda_function.py

# 3. Remove IAM roles last
python cleanup_iam_roles.py
```

## Prerequisites

### AWS Credentials
Ensure your AWS credentials are configured with permissions to:
- Delete Bedrock agents and related resources
- Delete Lambda functions
- Delete IAM roles and policies

### Python Dependencies
```bash
pip install boto3
```

## Troubleshooting

### Permission Errors
If you encounter permission errors:
1. Verify your AWS credentials have the necessary permissions
2. Check that you're in the correct AWS region
3. Ensure the resources exist in your account

### Resource Not Found Errors
These are normal and indicate resources were already deleted or never created.

### Partial Cleanup
If cleanup fails partway through:
1. Check the error logs for specific issues
2. Run individual cleanup scripts for remaining resources
3. Manually verify cleanup in the AWS console

## Manual Verification

After running cleanup scripts, verify in the AWS Console:

1. **Bedrock Console** → Agents: No tutorial agents should remain
2. **Lambda Console** → Functions: No DateTimeFunction or similar
3. **IAM Console** → Roles: No tutorial-related roles
4. **CloudWatch Logs**: Log groups may remain but won't incur charges

## Cost Considerations

After successful cleanup:
- ✅ No ongoing charges for Lambda functions
- ✅ No ongoing charges for Bedrock agents
- ✅ No ongoing charges for IAM roles
- ⚠️ CloudWatch logs may remain (minimal cost)
- ⚠️ Any data stored in S3 (if used) needs separate cleanup

## Support

If you encounter issues with cleanup:
1. Check the script logs for detailed error information
2. Verify resources exist in the AWS console
3. Ensure you have the necessary AWS permissions
4. Try individual cleanup scripts for more granular control