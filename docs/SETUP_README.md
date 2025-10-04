# Bedrock Agent Tutorial - Setup and Deployment Scripts

This directory contains comprehensive setup and deployment scripts for the Bedrock Agent Tutorial. These scripts automate the entire process of creating and configuring your Bedrock agent with Lambda functions.

## 📋 Prerequisites

Before running the setup scripts, ensure you have:

1. **AWS CLI configured** with appropriate permissions
2. **Python 3.9+** installed
3. **boto3** library installed (`pip install boto3`)
4. **Required files** in your project directory:
   - `lambda_function.py` (the Lambda function code)
   - `deployment/deployment_config.json` (deployment configuration)
   - `action_group_schema.yaml` (OpenAPI schema)

## 🚀 Quick Start

### Option 1: Complete Automated Setup (Recommended)

Run the master setup script for a fully automated deployment:

```bash
python setup_master.py
```

This script will:
1. Deploy Lambda function with proper IAM roles
2. Configure Bedrock agent with action groups
3. Validate the complete setup
4. Provide testing instructions

### Option 2: Quick Setup (Minimal Configuration)

For a simple setup with default configurations:

```bash
python quick_setup.py
```

This creates a basic working setup with minimal configuration options.

## 🔧 Manual Step-by-Step Setup

If you prefer to run each step manually:

### Step 1: Deploy Infrastructure

```bash
python setup_complete_deployment.py
```

This script:
- Creates Lambda execution role
- Deploys Lambda function with proper permissions
- Creates Bedrock service role with Lambda invoke permissions
- Tests Lambda function functionality
- Saves deployment info to `deployment_info.json`

### Step 2: Configure Bedrock Agent

```bash
python configure_bedrock_agent.py
```

This script:
- Creates Bedrock agent with foundation model
- Configures action groups with OpenAPI schema
- Prepares the agent for use
- Creates production alias
- Saves agent info to `agent_info.json`

### Step 3: Validate Setup

```bash
python validate_complete_setup.py
```

This script performs comprehensive validation:
- Lambda function deployment and functionality
- IAM roles and permissions
- Bedrock agent configuration
- Action groups and API schema
- End-to-end testing with sample prompts

## 📁 Generated Files

The setup scripts create several files to track deployment:

- **`deployment_info.json`** - Infrastructure deployment details
- **`agent_info.json`** - Bedrock agent configuration details
- **`lambda_deployment.zip`** - Temporary Lambda deployment package (auto-deleted)

## 🧪 Testing Your Agent

After successful setup, test your agent with these prompts:

- "What time is it?"
- "Can you tell me today's date?"
- "What's the current date and time in UTC?"

### Testing Options:

1. **AWS Bedrock Console** - Use the built-in test interface
2. **Python SDK** - Use the provided client examples
3. **Validation Script** - Automated end-to-end testing

## 🛠️ Individual Script Details

### `setup_complete_deployment.py`
- **Purpose**: Deploy Lambda function and IAM infrastructure
- **Configuration**: Uses `deployment/deployment_config.json`
- **Output**: `deployment_info.json`

### `configure_bedrock_agent.py`
- **Purpose**: Create and configure Bedrock agent
- **Dependencies**: Requires `deployment_info.json`
- **Output**: `agent_info.json`

### `validate_complete_setup.py`
- **Purpose**: Comprehensive validation of entire setup
- **Dependencies**: Requires both `deployment_info.json` and `agent_info.json`
- **Features**: Tests Lambda, IAM, Bedrock agent, and end-to-end functionality

### `setup_master.py`
- **Purpose**: Orchestrates complete deployment process
- **Features**: Runs all scripts in sequence with error handling

### `quick_setup.py`
- **Purpose**: Minimal setup with default configurations
- **Use Case**: Quick testing and development

## ⚙️ Configuration

### Deployment Configuration

Edit `deployment/deployment_config.json` to customize:

- Lambda function settings (runtime, memory, timeout)
- IAM role names and policies
- Bedrock agent configuration
- Action group settings

### Example Configuration Structure:

```json
{
  "deployment": {
    "lambda_function": {
      "name": "bedrock-agent-datetime-function",
      "runtime": "python3.9",
      "handler": "lambda_function.lambda_handler",
      "timeout": 30,
      "memory_size": 128
    },
    "bedrock_agent": {
      "name": "DateTimeAgent",
      "description": "Agent that provides current date and time information",
      "foundation_model": "anthropic.claude-3-haiku-20240307-v1:0",
      "instructions": "You are a friendly chat bot..."
    }
  }
}
```

## 🔍 Troubleshooting

### Common Issues:

1. **IAM Permission Errors**
   - Ensure your AWS credentials have sufficient permissions
   - Check that roles can be created and policies attached

2. **Lambda Deployment Failures**
   - Verify `lambda_function.py` exists and is valid
   - Check that the deployment package is created correctly

3. **Bedrock Agent Creation Errors**
   - Ensure Bedrock service is available in your region
   - Verify the foundation model is accessible

4. **Action Group Configuration Issues**
   - Check that the OpenAPI schema is valid YAML
   - Ensure Lambda function ARN is correct

### Validation Failures:

Run the validation script to identify specific issues:

```bash
python validate_complete_setup.py
```

The script provides detailed error messages and suggested fixes.

## 🧹 Cleanup

When you're done testing, use the cleanup scripts to remove resources:

```bash
# Clean up Bedrock agent
python cleanup_bedrock_agent.py

# Clean up Lambda function and IAM roles
python cleanup_infrastructure.py
```

## 📚 Additional Resources

- **AWS Bedrock Documentation**: [Amazon Bedrock User Guide](https://docs.aws.amazon.com/bedrock/)
- **Lambda Documentation**: [AWS Lambda Developer Guide](https://docs.aws.amazon.com/lambda/)
- **IAM Best Practices**: [IAM User Guide](https://docs.aws.amazon.com/iam/)

## 🤝 Support

If you encounter issues:

1. Check the validation script output for specific error messages
2. Review AWS CloudWatch logs for Lambda and Bedrock
3. Ensure all prerequisites are met
4. Verify AWS credentials and permissions

## 📝 Notes

- The scripts use default AWS region from your configuration
- All resources are created with descriptive names for easy identification
- The setup is designed to be idempotent - you can run scripts multiple times safely
- Generated files contain sensitive information - keep them secure