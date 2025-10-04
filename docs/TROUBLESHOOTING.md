# Bedrock Agent Tutorial - Troubleshooting Guide

This guide helps you diagnose and resolve common issues when setting up and using the Bedrock Agent Tutorial system.

## 📋 Quick Diagnostics

Before diving into specific issues, run these quick diagnostic commands:

```bash
# Check AWS credentials
aws sts get-caller-identity

# Check Bedrock service availability in your region
aws bedrock list-foundation-models --region us-east-1

# Validate your complete setup
python validate_complete_setup.py

# Test agent client with validation
python test_agent_client.py AGENT_ID ALIAS_ID --validate-only
```

## 🚨 Common Issues and Solutions

### 1. AWS Credentials and Permissions

#### Issue: "NoCredentialsError" or "AccessDeniedException"

**Symptoms:**
- `NoCredentialsError: Unable to locate credentials`
- `AccessDeniedException: User is not authorized to perform`
- Authentication failures when running scripts

**Solutions:**

1. **Configure AWS Credentials:**
   ```bash
   # Option 1: AWS CLI
   aws configure
   
   # Option 2: Environment variables
   export AWS_ACCESS_KEY_ID=your_access_key
   export AWS_SECRET_ACCESS_KEY=your_secret_key
   export AWS_DEFAULT_REGION=us-east-1
   
   # Option 3: AWS Profile
   aws configure --profile bedrock-tutorial
   export AWS_PROFILE=bedrock-tutorial
   ```

2. **Required IAM Permissions:**
   Your AWS user/role needs these permissions:
   ```json
   {
     "Version": "2012-10-17",
     "Statement": [
       {
         "Effect": "Allow",
         "Action": [
           "bedrock:*",
           "lambda:*",
           "iam:CreateRole",
           "iam:AttachRolePolicy",
           "iam:PutRolePolicy",
           "iam:PassRole",
           "iam:GetRole",
           "iam:ListRoles"
         ],
         "Resource": "*"
       }
     ]
   }
   ```

3. **Test Credentials:**
   ```bash
   aws sts get-caller-identity
   aws bedrock list-foundation-models --region us-east-1
   ```

### 2. Lambda Function Issues

#### Issue: Lambda function deployment fails

**Symptoms:**
- `InvalidParameterValueException` during Lambda creation
- Function code not updating
- Permission errors when invoking function

**Solutions:**

1. **Check Lambda Function Code:**
   ```bash
   # Verify the function file exists
   ls -la lambda_function.py
   
   # Test function locally
   python -c "
   import lambda_function
   event = {'actionGroup': 'test', 'apiPath': '/test', 'httpMethod': 'GET'}
   result = lambda_function.lambda_handler(event, None)
   print(result)
   "
   ```

2. **Verify IAM Role for Lambda:**
   ```bash
   # Check if Lambda execution role exists
   aws iam get-role --role-name LambdaExecutionRole
   
   # Check role policies
   aws iam list-attached-role-policies --role-name LambdaExecutionRole
   ```

3. **Test Lambda Function:**
   ```bash
   # Test deployed function
   python test_lambda.py
   
   # Or use AWS CLI
   aws lambda invoke --function-name DateTimeFunction --payload '{}' response.json
   cat response.json
   ```

#### Issue: Lambda function returns errors

**Symptoms:**
- Function executes but returns error responses
- Timeout errors
- Memory limit exceeded

**Solutions:**

1. **Check CloudWatch Logs:**
   ```bash
   # View recent logs
   aws logs describe-log-groups --log-group-name-prefix "/aws/lambda/DateTimeFunction"
   
   # Get specific log stream
   aws logs get-log-events --log-group-name "/aws/lambda/DateTimeFunction" --log-stream-name "LATEST"
   ```

2. **Increase Function Resources:**
   ```bash
   # Increase timeout and memory
   aws lambda update-function-configuration \
     --function-name DateTimeFunction \
     --timeout 60 \
     --memory-size 256
   ```

3. **Test Function Locally:**
   ```python
   # Create test_lambda_local.py
   import lambda_function
   
   test_event = {
       "actionGroup": "TimeActions",
       "apiPath": "/get-current-date-and-time",
       "httpMethod": "GET",
       "sessionAttributes": {},
       "promptSessionAttributes": {}
   }
   
   result = lambda_function.lambda_handler(test_event, None)
   print(json.dumps(result, indent=2))
   ```

### 3. Bedrock Agent Configuration Issues

#### Issue: Agent creation fails

**Symptoms:**
- `ValidationException` when creating agent
- `ResourceNotFoundException` for foundation models
- Agent stuck in "Creating" state

**Solutions:**

1. **Verify Foundation Model Availability:**
   ```bash
   # List available models in your region
   aws bedrock list-foundation-models --region us-east-1
   
   # Check specific model
   aws bedrock get-foundation-model \
     --model-identifier anthropic.claude-3-haiku-20240307-v1:0 \
     --region us-east-1
   ```

2. **Check Service Role:**
   ```bash
   # Verify Bedrock service role exists
   aws iam get-role --role-name AmazonBedrockExecutionRoleForAgents_DateTimeAgent
   
   # Check trust policy allows Bedrock service
   aws iam get-role --role-name AmazonBedrockExecutionRoleForAgents_DateTimeAgent \
     --query 'Role.AssumeRolePolicyDocument'
   ```

3. **Validate Agent Configuration:**
   ```bash
   # Check agent status
   python -c "
   import boto3
   client = boto3.client('bedrock-agent', region_name='us-east-1')
   agents = client.list_agents()
   for agent in agents['agentSummaries']:
       print(f'Agent: {agent[\"agentName\"]} - Status: {agent[\"agentStatus\"]}')
   "
   ```

#### Issue: Action Group configuration fails

**Symptoms:**
- Action group creation fails
- OpenAPI schema validation errors
- Lambda function not linked properly

**Solutions:**

1. **Validate OpenAPI Schema:**
   ```bash
   # Check schema file exists and is valid YAML
   python -c "
   import yaml
   with open('action_group_schema.yaml', 'r') as f:
       schema = yaml.safe_load(f)
       print('Schema is valid YAML')
       print(f'Paths: {list(schema.get(\"paths\", {}).keys())}')
   "
   ```

2. **Verify Lambda Function ARN:**
   ```bash
   # Get Lambda function ARN
   aws lambda get-function --function-name DateTimeFunction \
     --query 'Configuration.FunctionArn'
   
   # Check if ARN matches what's in the action group configuration
   ```

3. **Test Action Group Manually:**
   ```bash
   # Use the manage_action_groups.py script
   python manage_action_groups.py --test
   ```

### 4. Agent Invocation Issues

#### Issue: "ResourceNotFoundException" when invoking agent

**Symptoms:**
- Agent ID or Alias ID not found
- Agent exists but can't be invoked

**Solutions:**

1. **Verify Agent and Alias:**
   ```bash
   # List all agents
   aws bedrock-agent list-agents --region us-east-1
   
   # List aliases for specific agent
   aws bedrock-agent list-agent-aliases --agent-id YOUR_AGENT_ID --region us-east-1
   
   # Check agent status
   aws bedrock-agent get-agent --agent-id YOUR_AGENT_ID --region us-east-1
   ```

2. **Ensure Agent is Prepared:**
   ```bash
   # Prepare agent (required before creating alias)
   aws bedrock-agent prepare-agent --agent-id YOUR_AGENT_ID --region us-east-1
   
   # Create or update alias
   aws bedrock-agent create-agent-alias \
     --agent-id YOUR_AGENT_ID \
     --agent-alias-name TestAlias \
     --region us-east-1
   ```

3. **Test with Correct IDs:**
   ```bash
   # Use the test client with validation
   python test_agent_client.py YOUR_AGENT_ID YOUR_ALIAS_ID "Hello" --validate-only
   ```

#### Issue: Agent responds but doesn't call Lambda function

**Symptoms:**
- Agent responds with generic text
- No function invocation in trace logs
- Lambda function not being called

**Solutions:**

1. **Check Action Group Status:**
   ```bash
   # Verify action group is enabled
   python -c "
   import boto3
   client = boto3.client('bedrock-agent', region_name='us-east-1')
   response = client.get_agent(agentId='YOUR_AGENT_ID')
   print('Agent status:', response['agent']['agentStatus'])
   "
   ```

2. **Verify Lambda Permissions:**
   ```bash
   # Check resource-based policy on Lambda
   aws lambda get-policy --function-name DateTimeFunction
   
   # Should allow bedrock.amazonaws.com to invoke
   ```
   
   **If resource-based policy is missing, see [LAMBDA_PERMISSIONS_SETUP.md](LAMBDA_PERMISSIONS_SETUP.md) for detailed setup instructions including:**
   - Manual AWS Console configuration steps
   - Automated script setup
   - Policy verification methods

3. **Test with Explicit Function Request:**
   ```python
   # Try queries that clearly need the function
   queries = [
       "What time is it right now?",
       "Can you tell me the current date?",
       "I need to know today's date and time"
   ]
   ```

### 5. Regional and Service Availability Issues

#### Issue: Services not available in region

**Symptoms:**
- `UnrecognizedClientException`
- Foundation models not available
- Bedrock service not found

**Solutions:**

1. **Check Service Availability:**
   ```bash
   # Use region selector to check availability
   python config/region_selector.py --list
   
   # Test specific region
   aws bedrock list-foundation-models --region us-west-2
   ```

2. **Switch to Supported Region:**
   ```bash
   # Update AWS CLI default region
   aws configure set region us-east-1
   
   # Or use environment variable
   export AWS_DEFAULT_REGION=us-east-1
   ```

3. **Use Region Configuration:**
   ```bash
   # Generate region-specific config
   python config/region_selector.py --region us-east-1 --output us-east-1-config.json
   ```

### 6. Network and Connectivity Issues

#### Issue: Connection timeouts or network errors

**Symptoms:**
- `ConnectTimeoutError`
- `EndpointConnectionError`
- Intermittent failures

**Solutions:**

1. **Check Internet Connectivity:**
   ```bash
   # Test AWS endpoint connectivity
   curl -I https://bedrock-agent-runtime.us-east-1.amazonaws.com
   
   # Test with AWS CLI
   aws bedrock list-foundation-models --region us-east-1
   ```

2. **Configure Proxy (if needed):**
   ```bash
   # Set proxy environment variables
   export HTTP_PROXY=http://proxy.company.com:8080
   export HTTPS_PROXY=http://proxy.company.com:8080
   
   # Or configure in AWS CLI
   aws configure set proxy_url http://proxy.company.com:8080
   ```

3. **Increase Timeout Settings:**
   ```python
   # In your Python code
   import boto3
   from botocore.config import Config
   
   config = Config(
       read_timeout=60,
       connect_timeout=60,
       retries={'max_attempts': 3}
   )
   
   client = boto3.client('bedrock-agent-runtime', config=config)
   ```

## 🔧 Diagnostic Tools

### 1. Comprehensive Setup Validation

```bash
# Run complete validation
python validate_complete_setup.py

# Check specific components
python validate_complete_setup.py --lambda-only
python validate_complete_setup.py --agent-only
```

### 2. Agent Client Testing

```bash
# Basic test
python test_agent_client.py AGENT_ID ALIAS_ID "Hello"

# With debugging
python test_agent_client.py AGENT_ID ALIAS_ID "Hello" --trace

# Validation only
python test_agent_client.py AGENT_ID ALIAS_ID --validate-only
```

### 3. Lambda Function Testing

```bash
# Test Lambda directly
python test_lambda.py

# Test with error scenarios
python test_lambda_error_handling.py
```

### 4. Configuration Validation

```bash
# Check region configuration
python config/region_selector.py --region us-east-1

# Interactive region selection
python config/region_selector.py --interactive
```

## 📊 Monitoring and Logging

### CloudWatch Logs

1. **Lambda Function Logs:**
   - Log Group: `/aws/lambda/DateTimeFunction`
   - Check for execution errors and timeouts

2. **Bedrock Agent Logs:**
   - Enable logging in agent configuration
   - Check for invocation and trace information

### AWS CLI Debugging

```bash
# Enable AWS CLI debug mode
aws --debug bedrock-agent-runtime invoke-agent \
  --agent-id YOUR_AGENT_ID \
  --agent-alias-id YOUR_ALIAS_ID \
  --session-id test-session \
  --input-text "Hello"
```

### Python Logging

```python
import logging

# Enable debug logging
logging.basicConfig(level=logging.DEBUG)

# For boto3 specifically
boto3.set_stream_logger('boto3', logging.DEBUG)
boto3.set_stream_logger('botocore', logging.DEBUG)
```

## 🆘 Getting Help

### 1. Check AWS Service Health
- [AWS Service Health Dashboard](https://status.aws.amazon.com/)
- Check for ongoing issues in your region

### 2. AWS Documentation
- [Amazon Bedrock User Guide](https://docs.aws.amazon.com/bedrock/)
- [AWS Lambda Developer Guide](https://docs.aws.amazon.com/lambda/)
- [IAM User Guide](https://docs.aws.amazon.com/iam/)

### 3. Community Resources
- [AWS re:Post](https://repost.aws/)
- [AWS Developer Forums](https://forums.aws.amazon.com/)
- [Stack Overflow](https://stackoverflow.com/questions/tagged/amazon-bedrock)

### 4. AWS Support
- For production issues, consider AWS Support plans
- Use AWS Support Center for technical assistance

## 🧹 Cleanup and Reset

If you need to start over:

```bash
# Clean up all resources
python cleanup_bedrock_tutorial.py

# Or clean up individually
python cleanup_bedrock_agent.py
python cleanup_lambda_function.py
python cleanup_iam_roles.py

# Remove generated files
rm -f agent_info.json deployment_info.json
rm -f lambda_deployment.zip
```

## 📝 Reporting Issues

When reporting issues, please include:

1. **Error Messages:** Full error text and stack traces
2. **Configuration:** Region, agent ID, alias ID (if applicable)
3. **Environment:** Python version, boto3 version, OS
4. **Steps to Reproduce:** Exact commands or code that caused the issue
5. **Logs:** Relevant CloudWatch logs or debug output

### Collect Debug Information

```bash
# Create debug report
echo "=== System Information ===" > debug_report.txt
python --version >> debug_report.txt
pip show boto3 >> debug_report.txt
aws --version >> debug_report.txt

echo "=== AWS Configuration ===" >> debug_report.txt
aws configure list >> debug_report.txt
aws sts get-caller-identity >> debug_report.txt

echo "=== Bedrock Availability ===" >> debug_report.txt
aws bedrock list-foundation-models --region us-east-1 >> debug_report.txt 2>&1

echo "=== Validation Results ===" >> debug_report.txt
python validate_complete_setup.py >> debug_report.txt 2>&1
```

This troubleshooting guide should help you resolve most common issues. If you continue to experience problems, use the diagnostic tools and information gathering steps to get more details about the specific issue.