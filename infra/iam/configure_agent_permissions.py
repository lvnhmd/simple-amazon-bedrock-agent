#!/usr/bin/env python3
"""
Bedrock Agent IAM Permissions Configuration Script.
This script configures the IAM permissions for the Bedrock agent service role
to invoke Lambda functions.
"""

import json
import boto3
import logging
from botocore.exceptions import ClientError

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def load_agent_config():
    """Load agent configuration from JSON file."""
    try:
        with open('bedrock_agent_config.json', 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        logger.error("bedrock_agent_config.json not found")
        return None
    except json.JSONDecodeError as e:
        logger.error(f"Error parsing config file: {e}")
        return None

def get_lambda_function_arn(lambda_client, function_name):
    """Get the ARN of the Lambda function."""
    try:
        response = lambda_client.get_function(FunctionName=function_name)
        return response['Configuration']['FunctionArn']
    except ClientError as e:
        logger.error(f"Error getting Lambda function ARN: {e}")
        return None

def create_iam_policy_document(lambda_function_arn):
    """Create the IAM policy document for Lambda invocation."""
    return {
        "Version": "2012-10-17",
        "Statement": [
            {
                "Effect": "Allow",
                "Action": [
                    "lambda:InvokeFunction"
                ],
                "Resource": lambda_function_arn
            }
        ]
    }

def attach_inline_policy_to_role(iam_client, role_name, policy_name, policy_document):
    """Attach inline policy to IAM role."""
    try:
        iam_client.put_role_policy(
            RoleName=role_name,
            PolicyName=policy_name,
            PolicyDocument=json.dumps(policy_document)
        )
        logger.info(f"Successfully attached policy '{policy_name}' to role '{role_name}'")
        return True
    except ClientError as e:
        logger.error(f"Error attaching policy to role: {e}")
        return False

def verify_role_exists(iam_client, role_name):
    """Verify that the IAM role exists."""
    try:
        response = iam_client.get_role(RoleName=role_name)
        logger.info(f"IAM role '{role_name}' exists")
        return response['Role']['Arn']
    except ClientError as e:
        if e.response['Error']['Code'] == 'NoSuchEntity':
            logger.error(f"IAM role '{role_name}' does not exist")
            return None
        logger.error(f"Error checking IAM role: {e}")
        return None

def get_existing_role_policies(iam_client, role_name):
    """Get list of existing inline policies for the role."""
    try:
        response = iam_client.list_role_policies(RoleName=role_name)
        return response['PolicyNames']
    except ClientError as e:
        logger.error(f"Error listing role policies: {e}")
        return []

def update_agent_config_with_lambda_arn(config, lambda_arn):
    """Update the agent configuration with the actual Lambda ARN."""
    # Update the inline policy resource with the actual Lambda ARN
    if 'serviceRole' in config and 'inlinePolicy' in config['serviceRole']:
        policy_doc = config['serviceRole']['inlinePolicy']['policyDocument']
        if 'Statement' in policy_doc and len(policy_doc['Statement']) > 0:
            policy_doc['Statement'][0]['Resource'] = lambda_arn
    
    # Update action group executor with actual Lambda ARN
    if 'actionGroups' in config:
        for action_group in config['actionGroups']:
            if 'actionGroupExecutor' in action_group:
                action_group['actionGroupExecutor']['lambda'] = lambda_arn
    
    return config

def save_updated_config(config):
    """Save the updated configuration back to the JSON file."""
    try:
        with open('bedrock_agent_config.json', 'w') as f:
            json.dump(config, f, indent=2)
        logger.info("Updated configuration saved to bedrock_agent_config.json")
        return True
    except Exception as e:
        logger.error(f"Error saving configuration: {e}")
        return False

def main():
    """Main function for configuring agent IAM permissions."""
    print("=== Bedrock Agent IAM Permissions Configuration ===")
    print()
    
    # Load configuration
    config = load_agent_config()
    if not config:
        print("Failed to load agent configuration. Exiting.")
        return
    
    # Extract configuration values
    role_name = config['serviceRole']['roleName']
    policy_name = config['serviceRole']['inlinePolicy']['policyName']
    lambda_function_name = "DateTimeFunction"  # From the configuration
    
    print(f"Configuring permissions for:")
    print(f"  IAM Role: {role_name}")
    print(f"  Policy Name: {policy_name}")
    print(f"  Lambda Function: {lambda_function_name}")
    print()
    
    try:
        # Initialize AWS clients
        iam_client = boto3.client('iam')
        lambda_client = boto3.client('lambda')
        
        # Step 1: Verify IAM role exists
        print("Step 1: Verifying IAM role exists...")
        role_arn = verify_role_exists(iam_client, role_name)
        if not role_arn:
            print(f"✗ IAM role '{role_name}' does not exist")
            print("Please create the IAM role first using setup_bedrock_agent.py")
            return
        print(f"✓ IAM role exists: {role_arn}")
        print()
        
        # Step 2: Get Lambda function ARN
        print("Step 2: Getting Lambda function ARN...")
        lambda_arn = get_lambda_function_arn(lambda_client, lambda_function_name)
        if not lambda_arn:
            print(f"✗ Lambda function '{lambda_function_name}' not found")
            print("Please create the Lambda function first")
            return
        print(f"✓ Lambda function ARN: {lambda_arn}")
        print()
        
        # Step 3: Create IAM policy document
        print("Step 3: Creating IAM policy document...")
        policy_document = create_iam_policy_document(lambda_arn)
        print("✓ Policy document created:")
        print(json.dumps(policy_document, indent=2))
        print()
        
        # Step 4: Check existing policies
        print("Step 4: Checking existing policies...")
        existing_policies = get_existing_role_policies(iam_client, role_name)
        if policy_name in existing_policies:
            print(f"⚠ Policy '{policy_name}' already exists on role")
            response = input("Do you want to update it? (y/n): ").strip().lower()
            if response != 'y':
                print("Skipping policy update")
                return
        
        # Step 5: Attach inline policy to role
        print("Step 5: Attaching inline policy to IAM role...")
        success = attach_inline_policy_to_role(iam_client, role_name, policy_name, policy_document)
        if not success:
            print("✗ Failed to attach policy to role")
            return
        print(f"✓ Policy '{policy_name}' attached to role '{role_name}'")
        print()
        
        # Step 6: Update agent configuration with actual Lambda ARN
        print("Step 6: Updating agent configuration...")
        updated_config = update_agent_config_with_lambda_arn(config, lambda_arn)
        
        # Step 7: Save updated configuration
        print("Step 7: Saving updated configuration...")
        if save_updated_config(updated_config):
            print("✓ Configuration updated and saved")
        else:
            print("✗ Failed to save updated configuration")
            return
        print()
        
        print("=== Configuration Complete ===")
        print()
        print("Summary:")
        print(f"✓ IAM Role: {role_name}")
        print(f"✓ Inline Policy: {policy_name}")
        print(f"✓ Lambda Permission: lambda:InvokeFunction")
        print(f"✓ Lambda ARN: {lambda_arn}")
        print(f"✓ Configuration saved to: bedrock_agent_config.json")
        print()
        print("Next steps:")
        print("1. Verify the configuration using verify_bedrock_setup.py")
        print("2. Test the agent in the Bedrock console")
        print("3. Create action groups if not already done")
        
    except Exception as e:
        logger.error(f"Configuration failed: {e}")
        print(f"Configuration failed: {e}")

if __name__ == "__main__":
    main()