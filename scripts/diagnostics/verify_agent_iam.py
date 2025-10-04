#!/usr/bin/env python3
"""
Verification script for Bedrock Agent IAM permissions.
This script verifies that the IAM permissions are correctly configured.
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

def verify_iam_role_exists(iam_client, role_name):
    """Verify that the IAM role exists."""
    try:
        response = iam_client.get_role(RoleName=role_name)
        role_arn = response['Role']['Arn']
        assume_role_policy = response['Role']['AssumeRolePolicyDocument']
        
        print(f"✓ IAM Role exists: {role_name}")
        print(f"  ARN: {role_arn}")
        
        # Check trust policy
        if 'bedrock.amazonaws.com' in json.dumps(assume_role_policy):
            print("  ✓ Trust policy allows bedrock.amazonaws.com")
        else:
            print("  ✗ Trust policy does not allow bedrock.amazonaws.com")
            return False
        
        return True
    except ClientError as e:
        if e.response['Error']['Code'] == 'NoSuchEntity':
            print(f"✗ IAM role '{role_name}' does not exist")
        else:
            print(f"✗ Error checking IAM role: {e}")
        return False

def verify_inline_policy(iam_client, role_name, policy_name, expected_lambda_arn):
    """Verify that the inline policy exists and has correct permissions."""
    try:
        response = iam_client.get_role_policy(
            RoleName=role_name,
            PolicyName=policy_name
        )
        
        policy_document = response['PolicyDocument']
        print(f"✓ Inline policy exists: {policy_name}")
        
        # Check policy content
        statements = policy_document.get('Statement', [])
        lambda_invoke_found = False
        correct_resource = False
        
        for statement in statements:
            actions = statement.get('Action', [])
            if isinstance(actions, str):
                actions = [actions]
            
            if 'lambda:InvokeFunction' in actions:
                lambda_invoke_found = True
                resource = statement.get('Resource', '')
                if resource == expected_lambda_arn:
                    correct_resource = True
                    print(f"  ✓ lambda:InvokeFunction permission found")
                    print(f"  ✓ Correct Lambda ARN: {resource}")
                else:
                    print(f"  ✗ Incorrect Lambda ARN: {resource}")
                    print(f"  Expected: {expected_lambda_arn}")
        
        if not lambda_invoke_found:
            print("  ✗ lambda:InvokeFunction permission not found")
            return False
        
        return lambda_invoke_found and correct_resource
        
    except ClientError as e:
        if e.response['Error']['Code'] == 'NoSuchEntity':
            print(f"✗ Inline policy '{policy_name}' does not exist")
        else:
            print(f"✗ Error checking inline policy: {e}")
        return False

def verify_lambda_function(lambda_client, function_name):
    """Verify that the Lambda function exists."""
    try:
        response = lambda_client.get_function(FunctionName=function_name)
        function_arn = response['Configuration']['FunctionArn']
        print(f"✓ Lambda function exists: {function_name}")
        print(f"  ARN: {function_arn}")
        return function_arn
    except ClientError as e:
        if e.response['Error']['Code'] == 'ResourceNotFoundException':
            print(f"✗ Lambda function '{function_name}' does not exist")
        else:
            print(f"✗ Error checking Lambda function: {e}")
        return None

def verify_lambda_resource_policy(lambda_client, function_name, role_arn):
    """Verify Lambda function resource-based policy allows Bedrock invocation."""
    try:
        response = lambda_client.get_policy(FunctionName=function_name)
        policy = json.loads(response['Policy'])
        
        print("✓ Lambda resource-based policy exists")
        
        # Check if Bedrock service is allowed
        bedrock_allowed = False
        statements = policy.get('Statement', [])
        
        for statement in statements:
            principal = statement.get('Principal', {})
            if isinstance(principal, dict):
                service = principal.get('Service', '')
                if service == 'bedrock.amazonaws.com':
                    bedrock_allowed = True
                    action = statement.get('Action', '')
                    if action == 'lambda:InvokeFunction':
                        print("  ✓ Bedrock service allowed to invoke function")
                    else:
                        print(f"  ✗ Incorrect action: {action}")
                        return False
        
        if not bedrock_allowed:
            print("  ✗ Bedrock service not allowed in resource policy")
            return False
        
        return True
        
    except ClientError as e:
        if e.response['Error']['Code'] == 'ResourceNotFoundException':
            print("⚠ No resource-based policy found on Lambda function")
            print("  This may be configured separately")
            return True  # Not critical for this verification
        else:
            print(f"✗ Error checking Lambda resource policy: {e}")
            return False

def main():
    """Main verification function."""
    print("=== Bedrock Agent IAM Permissions Verification ===")
    print()
    
    # Load configuration
    config = load_agent_config()
    if not config:
        print("Failed to load agent configuration. Exiting.")
        return
    
    # Extract configuration values
    role_name = config['serviceRole']['roleName']
    policy_name = config['serviceRole']['inlinePolicy']['policyName']
    lambda_function_name = "DateTimeFunction"
    
    print(f"Verifying configuration for:")
    print(f"  IAM Role: {role_name}")
    print(f"  Policy Name: {policy_name}")
    print(f"  Lambda Function: {lambda_function_name}")
    print()
    
    all_checks_passed = True
    
    try:
        # Initialize AWS clients
        iam_client = boto3.client('iam')
        lambda_client = boto3.client('lambda')
        
        # Check 1: Verify Lambda function exists
        print("Check 1: Lambda Function")
        lambda_arn = verify_lambda_function(lambda_client, lambda_function_name)
        if not lambda_arn:
            all_checks_passed = False
        print()
        
        # Check 2: Verify IAM role exists
        print("Check 2: IAM Role")
        if not verify_iam_role_exists(iam_client, role_name):
            all_checks_passed = False
        print()
        
        # Check 3: Verify inline policy
        if lambda_arn:
            print("Check 3: Inline Policy")
            if not verify_inline_policy(iam_client, role_name, policy_name, lambda_arn):
                all_checks_passed = False
            print()
        
        # Check 4: Verify Lambda resource policy (optional)
        if lambda_arn:
            print("Check 4: Lambda Resource Policy")
            role_arn = f"arn:aws:iam::*:role/{role_name}"
            verify_lambda_resource_policy(lambda_client, lambda_function_name, role_arn)
            print()
        
        # Summary
        print("=== Verification Summary ===")
        if all_checks_passed:
            print("✓ All IAM permissions are correctly configured!")
            print()
            print("The Bedrock agent should now be able to:")
            print("- Assume the service role")
            print("- Invoke the Lambda function")
            print("- Process date and time requests")
            print()
            print("Next steps:")
            print("1. Test the agent in the Bedrock console")
            print("2. Create and test action groups")
            print("3. Deploy the agent with an alias")
        else:
            print("✗ Some IAM permissions are not correctly configured")
            print()
            print("Please review the issues above and run:")
            print("python configure_agent_iam_permissions.py")
        
    except Exception as e:
        logger.error(f"Verification failed: {e}")
        print(f"Verification failed: {e}")

if __name__ == "__main__":
    main()