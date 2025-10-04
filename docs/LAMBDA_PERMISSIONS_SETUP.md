# Lambda Function Permissions Setup Guide

This guide covers how to configure the Lambda function resource-based policy to allow Amazon Bedrock to invoke your Lambda function. This is a critical step that enables the Bedrock agent to call your Lambda function.

## 📋 Overview

The Lambda function needs a resource-based policy that grants the Bedrock service permission to invoke it. This can be configured in two ways:

1. **Automated Setup** (recommended) - Using the provided scripts
2. **Manual Setup** - Using the AWS Console (step-by-step instructions)

## 🤖 Automated Setup (Recommended)

The setup scripts automatically configure the resource-based policy. This is handled by:

```bash
# Complete automated setup
python setup_master.py

# Or just the infrastructure deployment
python setup_complete_deployment.py
```

The automated setup creates a resource-based policy with these parameters:
- **Statement ID**: `bedrock-agent-invoke`
- **Principal**: `bedrock.amazonaws.com`
- **Action**: `lambda:InvokeFunction`
- **Source Account**: Your AWS account ID

## 🖱️ Manual Setup (AWS Console)

If you prefer to configure the permissions manually or need to troubleshoot, follow these detailed steps:

### Step 1: Navigate to Lambda Function

1. Open the [AWS Lambda Console](https://console.aws.amazon.com/lambda/)
2. Select your region (e.g., `us-east-1`)
3. Click on your Lambda function (e.g., `DateTimeFunction` or `bedrock-agent-datetime-function`)

### Step 2: Configure Resource-Based Policy

1. **Choose the Configuration tab**
2. **Choose Permissions**
3. **Under Resource-based policy statements, choose Add permissions**

### Step 3: Edit Policy Statement

In the **Edit policy statement** dialog, configure the following:

#### Basic Settings
- **Choose AWS service**
- **In Service select Other**

#### Policy Details
- **For Statement ID**: Enter a unique identifier
  ```
  AllowBedrockInvocation
  ```

- **For Principal**: Enter the Bedrock service
  ```
  bedrock.amazonaws.com
  ```

- **For Source ARN**: Enter the Bedrock agent ARN pattern
  ```
  arn:aws:bedrock:region:AWS-account-ID:agent/*
  ```
  
  **Replace the placeholders:**
  - `region` with your AWS Region (e.g., `us-east-1`)
  - `AWS-account-ID` with your AWS account ID (e.g., `123456789012`)
  
  **Example:**
  ```
  arn:aws:bedrock:us-east-1:123456789012:agent/*
  ```

- **For Action**: Select the Lambda invoke permission
  ```
  lambda:InvokeFunction
  ```

### Step 4: Save the Policy

1. **Review your configuration**:
   - Statement ID: `AllowBedrockInvocation`
   - Principal: `bedrock.amazonaws.com`
   - Source ARN: `arn:aws:bedrock:us-east-1:123456789012:agent/*`
   - Action: `lambda:InvokeFunction`

2. **Click Save** to apply the resource-based policy

## 🔍 Verification

### Verify Through AWS Console

1. Go to your Lambda function in the AWS Console
2. Click the **Configuration** tab
3. Click **Permissions**
4. Under **Resource-based policy statements**, you should see:
   - Statement ID: `AllowBedrockInvocation` (or `bedrock-agent-invoke`)
   - Principal: `bedrock.amazonaws.com`
   - Action: `lambda:InvokeFunction`

### Verify Through AWS CLI

```bash
# Get the resource-based policy
aws lambda get-policy --function-name DateTimeFunction

# Expected output should include:
# {
#   "Policy": "{\"Version\":\"2012-10-17\",\"Id\":\"default\",\"Statement\":[{\"Sid\":\"AllowBedrockInvocation\",\"Effect\":\"Allow\",\"Principal\":{\"Service\":\"bedrock.amazonaws.com\"},\"Action\":\"lambda:InvokeFunction\",\"Resource\":\"arn:aws:lambda:us-east-1:123456789012:function:DateTimeFunction\",\"Condition\":{\"StringEquals\":{\"AWS:SourceAccount\":\"123456789012\"}}}]}"
# }
```

### Verify Through Python Script

```python
import boto3
import json

def verify_lambda_permissions(function_name):
    lambda_client = boto3.client('lambda')
    
    try:
        response = lambda_client.get_policy(FunctionName=function_name)
        policy = json.loads(response['Policy'])
        
        print(f"✓ Resource-based policy exists for {function_name}")
        
        # Check for Bedrock permissions
        for statement in policy.get('Statement', []):
            principal = statement.get('Principal', {})
            action = statement.get('Action', '')
            
            if (isinstance(principal, dict) and 
                principal.get('Service') == 'bedrock.amazonaws.com' and
                action == 'lambda:InvokeFunction'):
                print("✓ Bedrock service has lambda:InvokeFunction permission")
                return True
        
        print("❌ Bedrock permission not found in policy")
        return False
        
    except Exception as e:
        print(f"❌ Error checking policy: {e}")
        return False

# Test the function
verify_lambda_permissions('DateTimeFunction')
```

## 🛠️ Troubleshooting

### Common Issues

#### 1. Permission Denied Errors

**Symptoms:**
- Bedrock agent fails to invoke Lambda function
- Error: "User is not authorized to perform: lambda:InvokeFunction"

**Solutions:**
1. **Check Resource-Based Policy:**
   ```bash
   aws lambda get-policy --function-name DateTimeFunction
   ```

2. **Verify Principal:**
   - Ensure principal is `bedrock.amazonaws.com`
   - Check for typos in the service name

3. **Check Source ARN:**
   - Verify the ARN format matches your region and account
   - Ensure the agent ID pattern is correct (`agent/*`)

#### 2. Policy Not Found

**Symptoms:**
- `ResourceNotFoundException` when checking policy
- No resource-based policy visible in console

**Solutions:**
1. **Add the policy manually** using the console steps above
2. **Run the automated setup:**
   ```bash
   python setup_complete_deployment.py
   ```

#### 3. Wrong Account or Region

**Symptoms:**
- Policy exists but Bedrock still can't invoke function
- Cross-account or cross-region errors

**Solutions:**
1. **Verify Account ID:**
   ```bash
   aws sts get-caller-identity
   ```

2. **Check Region:**
   ```bash
   aws configure get region
   ```

3. **Update Source ARN** with correct account and region

### Advanced Troubleshooting

#### Check IAM Role Permissions

The Bedrock agent service role also needs `lambda:InvokeFunction` permission:

```bash
# Get the role policy
aws iam get-role-policy \
  --role-name AmazonBedrockExecutionRoleForAgents_DateTimeAgent \
  --policy-name BedrockAgentLambdaInvoke
```

#### Test Lambda Function Directly

```bash
# Test the Lambda function
aws lambda invoke \
  --function-name DateTimeFunction \
  --payload '{"actionGroup":"TimeActions","apiPath":"/get-current-date-and-time","httpMethod":"GET"}' \
  response.json

cat response.json
```

#### Enable CloudWatch Logging

Add CloudWatch logging to debug invocation issues:

```python
import logging

# In your Lambda function
logger = logging.getLogger()
logger.setLevel(logging.INFO)

def lambda_handler(event, context):
    logger.info(f"Received event: {json.dumps(event)}")
    # Your function logic here
```

## 📚 Policy Examples

### Basic Resource-Based Policy

```json
{
  "Version": "2012-10-17",
  "Id": "default",
  "Statement": [
    {
      "Sid": "AllowBedrockInvocation",
      "Effect": "Allow",
      "Principal": {
        "Service": "bedrock.amazonaws.com"
      },
      "Action": "lambda:InvokeFunction",
      "Resource": "arn:aws:lambda:us-east-1:123456789012:function:DateTimeFunction",
      "Condition": {
        "StringEquals": {
          "AWS:SourceAccount": "123456789012"
        }
      }
    }
  ]
}
```

### Policy with Specific Agent ARN

```json
{
  "Version": "2012-10-17",
  "Id": "default",
  "Statement": [
    {
      "Sid": "AllowSpecificBedrockAgent",
      "Effect": "Allow",
      "Principal": {
        "Service": "bedrock.amazonaws.com"
      },
      "Action": "lambda:InvokeFunction",
      "Resource": "arn:aws:lambda:us-east-1:123456789012:function:DateTimeFunction",
      "Condition": {
        "ArnLike": {
          "AWS:SourceArn": "arn:aws:bedrock:us-east-1:123456789012:agent/ABCD1234EF"
        }
      }
    }
  ]
}
```

## 🔧 Automation Scripts

### Add Resource-Based Policy Script

```python
#!/usr/bin/env python3
"""
Script to add resource-based policy to Lambda function for Bedrock access.
"""

import boto3
import json

def add_bedrock_permission(function_name, account_id, region='us-east-1'):
    lambda_client = boto3.client('lambda', region_name=region)
    
    try:
        # Remove existing permission if it exists
        try:
            lambda_client.remove_permission(
                FunctionName=function_name,
                StatementId='AllowBedrockInvocation'
            )
            print("Removed existing permission")
        except:
            pass
        
        # Add new permission
        lambda_client.add_permission(
            FunctionName=function_name,
            StatementId='AllowBedrockInvocation',
            Action='lambda:InvokeFunction',
            Principal='bedrock.amazonaws.com',
            SourceArn=f'arn:aws:bedrock:{region}:{account_id}:agent/*'
        )
        
        print(f"✓ Added Bedrock permission to {function_name}")
        return True
        
    except Exception as e:
        print(f"❌ Error adding permission: {e}")
        return False

if __name__ == "__main__":
    # Get account ID
    sts_client = boto3.client('sts')
    account_id = sts_client.get_caller_identity()['Account']
    
    # Add permission
    add_bedrock_permission('DateTimeFunction', account_id)
```

### Remove Resource-Based Policy Script

```python
#!/usr/bin/env python3
"""
Script to remove resource-based policy from Lambda function.
"""

import boto3

def remove_bedrock_permission(function_name):
    lambda_client = boto3.client('lambda')
    
    try:
        lambda_client.remove_permission(
            FunctionName=function_name,
            StatementId='AllowBedrockInvocation'
        )
        print(f"✓ Removed Bedrock permission from {function_name}")
        return True
        
    except Exception as e:
        print(f"❌ Error removing permission: {e}")
        return False

if __name__ == "__main__":
    remove_bedrock_permission('DateTimeFunction')
```

## 📋 Checklist

Use this checklist to ensure proper Lambda permissions setup:

- [ ] Lambda function is deployed and working
- [ ] Resource-based policy is configured
- [ ] Principal is set to `bedrock.amazonaws.com`
- [ ] Action is set to `lambda:InvokeFunction`
- [ ] Source ARN matches your account and region
- [ ] Bedrock service role has `lambda:InvokeFunction` permission
- [ ] Policy verification passes
- [ ] End-to-end testing works

## 🔗 Related Documentation

- [AWS Lambda Permissions](https://docs.aws.amazon.com/lambda/latest/dg/lambda-permissions.html)
- [Amazon Bedrock Agent Permissions](https://docs.aws.amazon.com/bedrock/latest/userguide/agents-permissions.html)
- [Resource-Based Policies](https://docs.aws.amazon.com/lambda/latest/dg/access-control-resource-based.html)

This comprehensive guide ensures that your Lambda function is properly configured to work with Amazon Bedrock agents, whether you use the automated setup or prefer manual configuration.