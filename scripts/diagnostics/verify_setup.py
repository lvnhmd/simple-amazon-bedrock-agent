#!/usr/bin/env python3
"""
Verification script to check Bedrock agent setup.
"""

import boto3
import json
import logging
from botocore.exceptions import ClientError

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def check_iam_role():
    """Check if the IAM service role exists and has correct permissions."""
    try:
        iam_client = boto3.client('iam')
        role_name = 'AmazonBedrockExecutionRoleForAgents_DateTimeAgent'
        
        # Check if role exists
        response = iam_client.get_role(RoleName=role_name)
        role_arn = response['Role']['Arn']
        logger.info(f"✓ IAM role exists: {role_arn}")
        
        # Check inline policy
        try:
            policy_response = iam_client.get_role_policy(
                RoleName=role_name,
                PolicyName='BedrockAgentLambdaInvoke'
            )
            logger.info("✓ Inline policy exists: BedrockAgentLambdaInvoke")
            return True
        except ClientError as e:
            if e.response['Error']['Code'] == 'NoSuchEntity':
                logger.error("✗ Inline policy not found")
                return False
            raise
            
    except ClientError as e:
        if e.response['Error']['Code'] == 'NoSuchEntity':
            logger.error("✗ IAM role not found")
            return False
        logger.error(f"Error checking IAM role: {e}")
        return False

def check_bedrock_agent():
    """Check if the Bedrock agent exists."""
    try:
        bedrock_client = boto3.client('bedrock-agent')
        
        # List agents to find ours
        response = bedrock_client.list_agents()
        
        for agent in response.get('agentSummaries', []):
            if agent['agentName'] == 'DateTimeAgent':
                agent_id = agent['agentId']
                status = agent['agentStatus']
                logger.info(f"✓ Bedrock agent found: {agent_id}")
                logger.info(f"  Status: {status}")
                return agent_id
        
        logger.error("✗ Bedrock agent 'DateTimeAgent' not found")
        return None
        
    except ClientError as e:
        logger.error(f"Error checking Bedrock agent: {e}")
        return None

def check_lambda_function():
    """Check if the Lambda function exists."""
    try:
        lambda_client = boto3.client('lambda')
        
        response = lambda_client.get_function(FunctionName='DateTimeFunction')
        function_arn = response['Configuration']['FunctionArn']
        logger.info(f"✓ Lambda function exists: {function_arn}")
        return True
        
    except ClientError as e:
        if e.response['Error']['Code'] == 'ResourceNotFoundException':
            logger.error("✗ Lambda function 'DateTimeFunction' not found")
            return False
        logger.error(f"Error checking Lambda function: {e}")
        return False

def main():
    """Main verification function."""
    print("=== Bedrock Agent Setup Verification ===")
    print()
    
    all_good = True
    
    # Check Lambda function
    print("Checking Lambda function...")
    if not check_lambda_function():
        all_good = False
    print()
    
    # Check IAM role
    print("Checking IAM service role...")
    if not check_iam_role():
        all_good = False
    print()
    
    # Check Bedrock agent
    print("Checking Bedrock agent...")
    agent_id = check_bedrock_agent()
    if not agent_id:
        all_good = False
    print()
    
    if all_good:
        print("✓ All components verified successfully!")
        if agent_id:
            print(f"Agent ID: {agent_id}")
        print()
        print("Ready for next steps:")
        print("- Configure action groups")
        print("- Create OpenAPI schema")
        print("- Prepare and test agent")
    else:
        print("✗ Some components are missing or misconfigured")
        print("Please review the setup instructions and try again")

if __name__ == "__main__":
    main()