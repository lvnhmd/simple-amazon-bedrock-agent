# Bedrock Agent Configuration Instructions

## Overview
This document provides step-by-step instructions for creating and configuring the Bedrock agent through the AWS console.

## Prerequisites

### AWS Account Permissions
Before you begin this tutorial, make sure you have the following managed policies:
- **AmazonBedrockFullAccess**
- **AWSLambda_FullAccess**
- **IAMFullAccess**

> **Important:** These permissions allow you to run this tutorial and other, unrelated, tasks. In production environments be sure to assign only those permissions that your users need to run your application.

### Additional Requirements
- AWS CLI configured with appropriate permissions
- Lambda function `DateTimeFunction` deployed and accessible

## Automated Setup (Recommended)

1. **Run the setup script:**
   ```bash
   python setup_bedrock_agent.py
   ```

2. **The script will:**
   - Create the IAM service role `AmazonBedrockExecutionRoleForAgents_DateTimeAgent`
   - Add the inline policy `BedrockAgentLambdaInvoke` with Lambda invoke permissions
   - Create the Bedrock agent with the specified configuration
   - Provide the agent ID for further configuration

## Manual Setup (Alternative)

### Step 1: Create IAM Service Role

1. **Go to IAM Console** → Roles → Create role
2. **Select trusted entity:** AWS service
3. **Use case:** Bedrock
4. **Role name:** `AmazonBedrockExecutionRoleForAgents_DateTimeAgent`
5. **Description:** Service role for Bedrock agent to invoke Lambda functions

### Step 2: Add Inline Policy to Role

1. **Go to the created role** → Permissions → Add permissions → Create inline policy
2. **Policy name:** `BedrockAgentLambdaInvoke`
3. **Policy JSON:**
   ```json
   {
     "Version": "2012-10-17",
     "Statement": [
       {
         "Effect": "Allow",
         "Action": [
           "lambda:InvokeFunction"
         ],
         "Resource": "arn:aws:lambda:*:*:function:DateTimeFunction"
       }
     ]
   }
   ```

### Step 3: Create Bedrock Agent

1. **Go to Amazon Bedrock Console** → Agents → Create Agent
2. **Agent details:**
   - **Agent name:** `DateTimeAgent`
   - **Description:** `A friendly chatbot that provides current date and time information using Lambda functions`
3. **Agent configuration:**
   - **Foundation model:** `Claude 3 Haiku`
   - **Instructions:** 
     ```
     You are a friendly chat bot. You have access to a function that returns information about the current date and time. When responding with date or time, please make sure to add the timezone UTC.
     ```
4. **Service role:** Select the role created in Step 1
5. **Idle session timeout:** 15 minutes (900 seconds)

### Step 4: Verify Configuration

1. **Check agent status:** Should show as "Not prepared" initially
2. **Review settings:** Ensure all configuration matches requirements
3. **Note the Agent ID:** You'll need this for action group configuration

## Configuration Details

### Agent Instructions
The agent is configured with specific instructions to:
- Act as a friendly chatbot
- Understand it has access to date/time functions
- Always include UTC timezone information in responses

### Foundation Model
- **Model:** Claude 3 Haiku (`anthropic.claude-3-haiku-20240307-v1:0`)
- **Reasoning:** Provides good performance for conversational tasks while being cost-effective

### Service Role Permissions
The service role includes:
- **Trust policy:** Allows Bedrock service to assume the role
- **Lambda invoke permission:** Specifically for the `DateTimeFunction`
- **Resource scope:** Limited to the specific Lambda function for security

## Next Steps

After completing this configuration:
1. The agent will be created but not yet prepared
2. You'll need to configure action groups (Task 4)
3. Create the OpenAPI schema (Task 5)
4. Prepare and test the agent

## Troubleshooting

### Common Issues
- **Role propagation delay:** Wait 10-15 seconds after creating IAM role
- **Permission errors:** Verify Lambda function name matches exactly
- **Region mismatch:** Ensure all resources are in the same AWS region

### Verification Commands
```bash
# Check if role exists
aws iam get-role --role-name AmazonBedrockExecutionRoleForAgents_DateTimeAgent

# List Bedrock agents
aws bedrock-agent list-agents
```