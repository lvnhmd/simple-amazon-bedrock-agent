# Bedrock Agent Deployment Configuration

This directory contains all the configuration files needed to deploy the Bedrock Agent Tutorial system.

## Directory Structure

```
deployment/
├── README.md                           # This file
├── deployment_config.json              # Main deployment configuration
├── lambda_package/                     # Lambda function deployment package
│   ├── lambda_function.py             # Main Lambda function code
│   └── requirements.txt               # Python dependencies
├── iam_policies/                      # IAM policy templates
│   ├── bedrock_agent_service_role_policy.json
│   ├── bedrock_lambda_invoke_policy.json
│   ├── lambda_execution_role_policy.json
│   └── lambda_basic_execution_policy.json
├── lambda_policies/                   # Lambda resource-based policies
│   └── resource_based_policy.json
└── api_schema/                        # OpenAPI schema definitions
    └── time_api_schema.yaml
```

## Configuration Files

### Lambda Package
- **lambda_function.py**: Contains the main Lambda handler that returns current date and time
- **requirements.txt**: Lists Python dependencies (none required for this basic function)

### IAM Policies
- **bedrock_agent_service_role_policy.json**: Trust policy for Bedrock service role
- **bedrock_lambda_invoke_policy.json**: Inline policy allowing Bedrock to invoke Lambda
- **lambda_execution_role_policy.json**: Trust policy for Lambda execution role
- **lambda_basic_execution_policy.json**: Basic CloudWatch logging permissions for Lambda

### Lambda Policies
- **resource_based_policy.json**: Resource-based policy allowing Bedrock service to invoke the Lambda function

### API Schema
- **time_api_schema.yaml**: OpenAPI 3.0 specification for the date/time API endpoint

## Usage

1. Replace `${AWS_ACCOUNT_ID}` placeholders in policy files with your actual AWS account ID
2. Update the AWS region in deployment_config.json if needed
3. Use these files as templates for automated deployment scripts
4. Follow the deployment order: IAM roles → Lambda function → Bedrock agent → Action groups

## Security Considerations

- All policies follow the principle of least privilege
- Resource-based policies include account and source ARN conditions
- Lambda function has minimal permissions (CloudWatch logs only)
- Bedrock service role can only invoke the specific Lambda function