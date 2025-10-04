#!/usr/bin/env python3
"""
Task 6: Configure agent IAM permissions
This script implements the specific requirements for task 6:
- Create inline IAM policy for Bedrock agent service role
- Add lambda:InvokeFunction permission for specific Lambda function ARN
- Name policy "BedrockAgentLambdaInvoke" and attach to agent role
- Prepare and save agent configuration
"""

import json
import boto3
import logging
from botocore.exceptions import ClientError

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def main():
    """Main function implementing Task 6 requirements."""
    print("=== Task 6: Configure Agent IAM Permissions ===")
    print()
    
    # Task 6 specific configuration
    ROLE_NAME = "AmazonBedrockExecutionRoleForAgents_DateTimeAgent"
    POLICY_NAME = "BedrockAgentLambdaInvoke"
    LAMBDA_FUNCTION_NAME = "DateTimeFunction"
    
    print("Task 6 Requirements:")
    print("✓ Create inline IAM policy for Bedrock agent service role")
    print("✓ Add lambda:InvokeFunction permission for specific Lambda function ARN")
    print("✓ Name policy 'BedrockAgentLambdaInvoke' and attach to agent role")
    print("✓ Prepare and save agent configuration")
    print()
    
    try:
        # Initialize AWS clients
        iam_client = boto3.client('iam')
        lambda_client = boto3.client('lambda')
        
        # Step 1: Verify IAM role exists
        print("Step 1: Verifying IAM service role exists...")
        try:
            role_response = iam_client.get_role(RoleName=ROLE_NAME)
            role_arn = role_response['Role']['Arn']
            print(f"✓ IAM role found: {ROLE_NAME}")
            print(f"  ARN: {role_arn}")
        except ClientError as e:
            if e.response['Error']['Code'] == 'NoSuchEntity':
                print(f"✗ IAM role '{ROLE_NAME}' does not exist")
                print("Please run setup_bedrock_agent.py first to create the role")
                return False
            else:
                raise
        print()
        
        # Step 2: Get specific Lambda function ARN
        print("Step 2: Getting specific Lambda function ARN...")
        try:
            lambda_response = lambda_client.get_function(FunctionName=LAMBDA_FUNCTION_NAME)
            lambda_arn = lambda_response['Configuration']['FunctionArn']
            print(f"✓ Lambda function found: {LAMBDA_FUNCTION_NAME}")
            print(f"  ARN: {lambda_arn}")
        except ClientError as e:
            if e.response['Error']['Code'] == 'ResourceNotFoundException':
                print(f"✗ Lambda function '{LAMBDA_FUNCTION_NAME}' does not exist")
                print("Please create the Lambda function first")
                return False
            else:
                raise
        print()
        
        # Step 3: Create inline IAM policy with lambda:InvokeFunction permission
        print("Step 3: Creating inline IAM policy...")
        policy_document = {
            "Version": "2012-10-17",
            "Statement": [
                {
                    "Effect": "Allow",
                    "Action": [
                        "lambda:InvokeFunction"
                    ],
                    "Resource": lambda_arn
                }
            ]
        }
        
        print(f"Policy Name: {POLICY_NAME}")
        print("Policy Document:")
        print(json.dumps(policy_document, indent=2))
        print()
        
        # Step 4: Attach policy to agent role
        print("Step 4: Attaching policy to agent role...")
        try:
            iam_client.put_role_policy(
                RoleName=ROLE_NAME,
                PolicyName=POLICY_NAME,
                PolicyDocument=json.dumps(policy_document)
            )
            print(f"✓ Policy '{POLICY_NAME}' attached to role '{ROLE_NAME}'")
        except ClientError as e:
            print(f"✗ Error attaching policy: {e}")
            return False
        print()
        
        # Step 5: Prepare and save agent configuration
        print("Step 5: Preparing and saving agent configuration...")
        
        # Load existing configuration
        try:
            with open('bedrock_agent_config.json', 'r') as f:
                config = json.load(f)
            print("✓ Loaded existing agent configuration")
        except FileNotFoundError:
            print("✗ bedrock_agent_config.json not found")
            return False
        
        # Update configuration with actual Lambda ARN
        config['serviceRole']['inlinePolicy']['policyDocument']['Statement'][0]['Resource'] = lambda_arn
        
        # Update action groups with actual Lambda ARN
        if 'actionGroups' in config:
            for action_group in config['actionGroups']:
                if 'actionGroupExecutor' in action_group:
                    action_group['actionGroupExecutor']['lambda'] = lambda_arn
        
        # Save updated configuration
        try:
            with open('bedrock_agent_config.json', 'w') as f:
                json.dump(config, f, indent=2)
            print("✓ Agent configuration updated and saved")
        except Exception as e:
            print(f"✗ Error saving configuration: {e}")
            return False
        print()
        
        # Step 6: Verify configuration
        print("Step 6: Verifying configuration...")
        try:
            # Verify policy exists
            policy_response = iam_client.get_role_policy(
                RoleName=ROLE_NAME,
                PolicyName=POLICY_NAME
            )
            print(f"✓ Policy '{POLICY_NAME}' verified on role")
            
            # Verify policy content
            retrieved_policy = policy_response['PolicyDocument']
            if retrieved_policy['Statement'][0]['Resource'] == lambda_arn:
                print("✓ Policy contains correct Lambda ARN")
            else:
                print("✗ Policy contains incorrect Lambda ARN")
                return False
                
        except ClientError as e:
            print(f"✗ Error verifying policy: {e}")
            return False
        print()
        
        print("=== Task 6 Complete ===")
        print()
        print("Summary of completed requirements:")
        print(f"✓ Created inline IAM policy for Bedrock agent service role")
        print(f"✓ Added lambda:InvokeFunction permission for Lambda ARN: {lambda_arn}")
        print(f"✓ Named policy 'BedrockAgentLambdaInvoke' and attached to agent role")
        print(f"✓ Prepared and saved agent configuration")
        print()
        print("Configuration Details:")
        print(f"  IAM Role: {ROLE_NAME}")
        print(f"  Policy Name: {POLICY_NAME}")
        print(f"  Lambda Function: {LAMBDA_FUNCTION_NAME}")
        print(f"  Lambda ARN: {lambda_arn}")
        print(f"  Configuration File: bedrock_agent_config.json")
        print()
        print("Next Steps:")
        print("1. Run verify_bedrock_setup.py to verify the complete setup")
        print("2. Test the agent in the Bedrock console")
        print("3. Proceed to task 7: Create deployment configuration files")
        
        return True
        
    except Exception as e:
        logger.error(f"Task 6 failed: {e}")
        print(f"Task 6 failed: {e}")
        return False

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)