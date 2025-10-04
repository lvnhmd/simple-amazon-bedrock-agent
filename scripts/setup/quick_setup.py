#!/usr/bin/env python3
"""
Quick setup script for Bedrock Agent Tutorial.
This script provides a simplified deployment with minimal configuration.
"""

import json
import boto3
import zipfile
import os
import time
import logging
from botocore.exceptions import ClientError

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def create_lambda_package():
    """Create a simple Lambda deployment package."""
    zip_filename = 'quick_lambda.zip'
    
    with zipfile.ZipFile(zip_filename, 'w', zipfile.ZIP_DEFLATED) as zipf:
        if os.path.exists('lambda_function.py'):
            zipf.write('lambda_function.py')
        elif os.path.exists('deployment/lambda_package/lambda_function.py'):
            zipf.write('deployment/lambda_package/lambda_function.py', 'lambda_function.py')
        else:
            raise FileNotFoundError("Lambda function code not found")
    
    return zip_filename

def quick_deploy():
    """Quick deployment with minimal configuration."""
    print("🚀 Quick Setup for Bedrock Agent Tutorial")
    print("This will create a basic working setup with default configurations.")
    print()
    
    # Get AWS clients
    lambda_client = boto3.client('lambda')
    iam_client = boto3.client('iam')
    bedrock_client = boto3.client('bedrock-agent')
    account_id = boto3.client('sts').get_caller_identity()['Account']
    region = boto3.Session().region_name or 'us-east-1'
    
    function_name = 'QuickDateTimeFunction'
    role_name = 'QuickBedrockAgentRole'
    agent_name = 'QuickDateTimeAgent'
    
    try:
        # Step 1: Create Lambda execution role
        print("Step 1: Creating Lambda execution role...")
        trust_policy = {
            "Version": "2012-10-17",
            "Statement": [
                {"Effect": "Allow", "Principal": {"Service": "lambda.amazonaws.com"}, "Action": "sts:AssumeRole"}
            ]
        }
        
        try:
            iam_client.create_role(
                RoleName=f'{role_name}-Lambda',
                AssumeRolePolicyDocument=json.dumps(trust_policy),
                Description='Quick setup Lambda execution role'
            )
            iam_client.attach_role_policy(
                RoleName=f'{role_name}-Lambda',
                PolicyArn='arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole'
            )
            print("✓ Lambda execution role created")
        except ClientError as e:
            if e.response['Error']['Code'] == 'EntityAlreadyExists':
                print("✓ Lambda execution role already exists")
            else:
                raise
        
        lambda_role_arn = f'arn:aws:iam::{account_id}:role/{role_name}-Lambda'
        
        # Step 2: Deploy Lambda function
        print("Step 2: Deploying Lambda function...")
        zip_file = create_lambda_package()
        
        with open(zip_file, 'rb') as f:
            zip_content = f.read()
        
        try:
            lambda_client.create_function(
                FunctionName=function_name,
                Runtime='python3.9',
                Role=lambda_role_arn,
                Handler='lambda_function.lambda_handler',
                Code={'ZipFile': zip_content},
                Description='Quick setup date/time function',
                Timeout=30,
                MemorySize=128
            )
            print("✓ Lambda function created")
        except ClientError as e:
            if e.response['Error']['Code'] == 'ResourceConflictException':
                lambda_client.update_function_code(
                    FunctionName=function_name,
                    ZipFile=zip_content
                )
                print("✓ Lambda function updated")
            else:
                raise
        
        lambda_arn = f'arn:aws:lambda:{region}:{account_id}:function:{function_name}'
        
        # Add resource policy
        try:
            lambda_client.add_permission(
                FunctionName=function_name,
                StatementId='bedrock-invoke',
                Action='lambda:InvokeFunction',
                Principal='bedrock.amazonaws.com',
                SourceAccount=account_id
            )
            print("✓ Lambda permissions configured")
        except ClientError as e:
            if e.response['Error']['Code'] == 'ResourceConflictException':
                print("✓ Lambda permissions already configured")
            else:
                raise
        
        # Step 3: Create Bedrock service role
        print("Step 3: Creating Bedrock service role...")
        bedrock_trust_policy = {
            "Version": "2012-10-17",
            "Statement": [
                {"Effect": "Allow", "Principal": {"Service": "bedrock.amazonaws.com"}, "Action": "sts:AssumeRole"}
            ]
        }
        
        try:
            iam_client.create_role(
                RoleName=role_name,
                AssumeRolePolicyDocument=json.dumps(bedrock_trust_policy),
                Description='Quick setup Bedrock agent role'
            )
            print("✓ Bedrock service role created")
        except ClientError as e:
            if e.response['Error']['Code'] == 'EntityAlreadyExists':
                print("✓ Bedrock service role already exists")
            else:
                raise
        
        # Add inline policy
        inline_policy = {
            "Version": "2012-10-17",
            "Statement": [
                {"Effect": "Allow", "Action": ["lambda:InvokeFunction"], "Resource": lambda_arn}
            ]
        }
        
        iam_client.put_role_policy(
            RoleName=role_name,
            PolicyName='LambdaInvokePolicy',
            PolicyDocument=json.dumps(inline_policy)
        )
        print("✓ Bedrock service role policy configured")
        
        bedrock_role_arn = f'arn:aws:iam::{account_id}:role/{role_name}'
        
        # Wait for role propagation
        print("Waiting for IAM roles to propagate...")
        time.sleep(15)
        
        # Step 4: Create Bedrock agent
        print("Step 4: Creating Bedrock agent...")
        try:
            agent_response = bedrock_client.create_agent(
                agentName=agent_name,
                description='Quick setup date/time agent',
                foundationModel='anthropic.claude-3-haiku-20240307-v1:0',
                instruction='You are a friendly chatbot that provides current date and time information. Always include UTC timezone in your responses.',
                agentResourceRoleArn=bedrock_role_arn
            )
            agent_id = agent_response['agent']['agentId']
            print(f"✓ Bedrock agent created: {agent_id}")
        except ClientError as e:
            if 'ConflictException' in str(e):
                # Find existing agent
                agents = bedrock_client.list_agents()
                for agent in agents.get('agentSummaries', []):
                    if agent['agentName'] == agent_name:
                        agent_id = agent['agentId']
                        print(f"✓ Using existing Bedrock agent: {agent_id}")
                        break
                else:
                    raise
            else:
                raise
        
        # Step 5: Create action group
        print("Step 5: Creating action group...")
        api_schema = """
openapi: 3.0.0
info:
  title: Quick Time API
  version: 1.0.0
paths:
  /get-current-date-and-time:
    get:
      summary: Get current date and time
      operationId: getCurrentDateTime
      responses:
        '200':
          description: Current date and time
          content:
            application/json:
              schema:
                type: object
                properties:
                  date:
                    type: string
                  time:
                    type: string
"""
        
        try:
            bedrock_client.create_agent_action_group(
                agentId=agent_id,
                agentVersion='DRAFT',
                actionGroupName='QuickTimeActions',
                description='Quick setup time actions',
                actionGroupExecutor={'lambda': lambda_arn},
                apiSchema={'payload': api_schema},
                actionGroupState='ENABLED'
            )
            print("✓ Action group created")
        except ClientError as e:
            if 'ConflictException' in str(e):
                print("✓ Action group already exists")
            else:
                raise
        
        # Step 6: Prepare agent
        print("Step 6: Preparing agent...")
        bedrock_client.prepare_agent(agentId=agent_id)
        print("✓ Agent preparation initiated")
        
        # Cleanup
        if os.path.exists(zip_file):
            os.remove(zip_file)
        
        print("\n🎉 Quick setup complete!")
        print(f"Agent ID: {agent_id}")
        print(f"Lambda ARN: {lambda_arn}")
        print()
        print("Test your agent in the Bedrock console with prompts like:")
        print("- 'What time is it?'")
        print("- 'Tell me today's date'")
        print()
        print("Note: This is a basic setup. For production use, consider running the full setup scripts.")
        
        return True
        
    except Exception as e:
        logger.error(f"Quick setup failed: {e}")
        print(f"\n❌ Quick setup failed: {e}")
        return False

if __name__ == "__main__":
    success = quick_deploy()
    exit(0 if success else 1)