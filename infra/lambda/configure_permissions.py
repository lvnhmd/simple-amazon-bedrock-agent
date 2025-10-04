#!/usr/bin/env python3
"""
Lambda Permissions Configuration Script.
This script configures the necessary permissions for Bedrock to invoke Lambda functions.
"""

import json
import boto3
import logging
from botocore.exceptions import ClientError

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def add_lambda_permission(lambda_client, function_name, agent_id):
    """Add permission for Bedrock agent to invoke Lambda function."""
    try:
        # Create a unique statement ID
        statement_id = f"bedrock-agent-{agent_id}-invoke"
        
        response = lambda_client.add_permission(
            FunctionName=function_name,
            StatementId=statement_id,
            Action='lambda:InvokeFunction',
            Principal='bedrock.amazonaws.com',
            SourceArn=f'arn:aws:bedrock:*:*:agent/{agent_id}'
        )
        
        logger.info(f"Added permission for Bedrock agent {agent_id} to invoke {function_name}")
        return True
        
    except ClientError as e:
        if e.response['Error']['Code'] == 'ResourceConflictException':
            logger.info(f"Permission already exists for agent {agent_id}")
            return True
        else:
            logger.error(f"Error adding Lambda permission: {e}")
            return False

def get_lambda_policy(lambda_client, function_name):
    """Get current Lambda function policy."""
    try:
        response = lambda_client.get_policy(FunctionName=function_name)
        policy = json.loads(response['Policy'])
        return policy
    except ClientError as e:
        if e.response['Error']['Code'] == 'ResourceNotFoundException':
            logger.info(f"No policy found for function {function_name}")
            return None
        else:
            logger.error(f"Error getting Lambda policy: {e}")
            return None

def main():
    """Main function for Lambda permissions configuration."""
    print("=== Lambda Permissions Configuration ===")
    print()
    
    # Get inputs from user
    function_name = input("Enter Lambda function name (default: DateTimeFunction): ").strip()
    if not function_name:
        function_name = "DateTimeFunction"
    
    agent_id = input("Enter Bedrock Agent ID: ").strip()
    if not agent_id:
        print("Agent ID is required. Exiting.")
        return
    
    try:
        # Initialize Lambda client
        lambda_client = boto3.client('lambda')
        
        # Check if function exists
        try:
            lambda_client.get_function(FunctionName=function_name)
            print(f"✓ Lambda function '{function_name}' found")
        except ClientError:
            print(f"✗ Lambda function '{function_name}' not found")
            return
        
        # Show current policy
        print("\nCurrent Lambda function policy:")
        current_policy = get_lambda_policy(lambda_client, function_name)
        if current_policy:
            print(json.dumps(current_policy, indent=2))
        else:
            print("No policy currently attached")
        
        # Add permission
        print(f"\nAdding permission for Bedrock agent {agent_id}...")
        success = add_lambda_permission(lambda_client, function_name, agent_id)
        
        if success:
            print("✓ Permission added successfully")
            
            # Show updated policy
            print("\nUpdated Lambda function policy:")
            updated_policy = get_lambda_policy(lambda_client, function_name)
            if updated_policy:
                print(json.dumps(updated_policy, indent=2))
        else:
            print("✗ Failed to add permission")
        
        print("\n=== Configuration Complete ===")
        
    except Exception as e:
        logger.error(f"Configuration failed: {e}")
        print(f"Configuration failed: {e}")

if __name__ == "__main__":
    main()