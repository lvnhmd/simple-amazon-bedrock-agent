# Bedrock Agent Tutorial - Date/Time Agent

This project demonstrates how to create an Amazon Bedrock agent that can respond to natural language queries about the current date and time by invoking AWS Lambda functions.

## Prerequisites

Before you begin this tutorial, make sure you have the following:

### AWS Account with Required Permissions
Your AWS account must have the following managed policies:
- **AmazonBedrockFullAccess**
- **AWSLambda_FullAccess** 
- **IAMFullAccess**

> **Important:** These permissions allow you to run this tutorial and other, unrelated, tasks. In production environments be sure to assign only those permissions that your users need to run your application.

## Project Structure

```
├── lambda_function.py              # Lambda function for date/time functionality
├── test_lambda.py                  # Lambda function tests
├── bedrock_agent_config.json       # Agent configuration parameters
├── check_aws_permissions.py        # AWS permissions verification
├── setup_bedrock_agent.py          # Automated setup script
├── verify_bedrock_setup.py         # Verification script
├── bedrock_agent_instructions.md   # Detailed setup instructions
├── requirements.txt                # Python dependencies
└── README.md                       # This file
```

## Quick Start

1. **Check AWS permissions:**
   ```bash
   python check_aws_permissions.py
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Deploy the Lambda function** (if not already done):
   - Upload `lambda_function.py` to AWS Lambda
   - Function name: `DateTimeFunction`
   - Runtime: Python 3.9+

4. **Run the automated setup:**
   ```bash
   python setup_bedrock_agent.py
   ```

5. **Verify the setup:**
   ```bash
   python verify_bedrock_setup.py
   ```

## What Gets Created

### IAM Service Role
- **Name:** `AmazonBedrockExecutionRoleForAgents_DateTimeAgent`
- **Purpose:** Allows Bedrock agent to invoke Lambda functions
- **Permissions:** `lambda:InvokeFunction` for `DateTimeFunction`

### Bedrock Agent
- **Name:** `DateTimeAgent`
- **Model:** Claude 3 Haiku
- **Instructions:** Configured to be a friendly chatbot with date/time capabilities
- **Timezone:** Always includes UTC timezone in responses

## Agent Configuration

The agent is configured with these specific instructions:
```
You are a friendly chat bot. You have access to a function that returns information about the current date and time. When responding with date or time, please make sure to add the timezone UTC.
```

## Next Steps

After running the setup:
1. Configure action groups (Task 4)
2. Create OpenAPI schema (Task 5)
3. Set up IAM permissions (Task 6)
4. Test the agent functionality

## Manual Setup

If you prefer manual setup, see `bedrock_agent_instructions.md` for detailed console instructions.

## Troubleshooting

- **Permission errors:** Ensure your AWS credentials have IAM and Bedrock permissions
- **Region issues:** Make sure all resources are in the same AWS region
- **Role propagation:** Wait 10-15 seconds after creating IAM roles

## Requirements Satisfied

This implementation satisfies requirements:
- **2.1:** Agent configured with Claude 3 Haiku foundation model
- **2.2:** Agent instructions set for friendly chatbot behavior
- **2.3:** UTC timezone specification included in instructions