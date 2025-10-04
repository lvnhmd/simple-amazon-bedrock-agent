#!/usr/bin/env python3
"""
Script to check if the current AWS user/role has the required permissions
for the Bedrock Agent tutorial.
"""

import boto3
import json
import logging
from botocore.exceptions import ClientError, NoCredentialsError

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def get_current_user_info():
    """Get information about the current AWS user/role."""
    try:
        sts_client = boto3.client('sts')
        response = sts_client.get_caller_identity()
        return {
            'user_id': response.get('UserId'),
            'account': response.get('Account'),
            'arn': response.get('Arn')
        }
    except (ClientError, NoCredentialsError) as e:
        logger.error(f"Failed to get caller identity: {e}")
        return None

def check_bedrock_access():
    """Check if user has Bedrock access."""
    try:
        bedrock_client = boto3.client('bedrock-agent')
        # Try to list agents (read operation)
        bedrock_client.list_agents()
        logger.info("✓ Bedrock access confirmed")
        return True
    except ClientError as e:
        error_code = e.response['Error']['Code']
        if error_code in ['AccessDenied', 'UnauthorizedOperation']:
            logger.error("✗ Bedrock access denied")
            return False
        elif error_code == 'OptInRequired':
            logger.warning("⚠ Bedrock model access not enabled in this region")
            logger.info("  Go to Bedrock console and request model access")
            return False
        else:
            logger.error(f"✗ Bedrock access check failed: {e}")
            return False
    except Exception as e:
        logger.error(f"✗ Unexpected error checking Bedrock: {e}")
        return False

def check_lambda_access():
    """Check if user has Lambda access."""
    try:
        lambda_client = boto3.client('lambda')
        # Try to list functions (read operation)
        lambda_client.list_functions(MaxItems=1)
        logger.info("✓ Lambda access confirmed")
        return True
    except ClientError as e:
        error_code = e.response['Error']['Code']
        if error_code in ['AccessDenied', 'UnauthorizedOperation']:
            logger.error("✗ Lambda access denied")
            return False
        else:
            logger.error(f"✗ Lambda access check failed: {e}")
            return False
    except Exception as e:
        logger.error(f"✗ Unexpected error checking Lambda: {e}")
        return False

def check_iam_access():
    """Check if user has IAM access."""
    try:
        iam_client = boto3.client('iam')
        # Try to list roles (read operation)
        iam_client.list_roles(MaxItems=1)
        logger.info("✓ IAM access confirmed")
        return True
    except ClientError as e:
        error_code = e.response['Error']['Code']
        if error_code in ['AccessDenied', 'UnauthorizedOperation']:
            logger.error("✗ IAM access denied")
            return False
        else:
            logger.error(f"✗ IAM access check failed: {e}")
            return False
    except Exception as e:
        logger.error(f"✗ Unexpected error checking IAM: {e}")
        return False

def main():
    """Main permission checking function."""
    print("=== AWS Permissions Check for Bedrock Agent Tutorial ===")
    print()
    
    # Get current user info
    user_info = get_current_user_info()
    if not user_info:
        print("❌ Failed to get AWS credentials. Please configure AWS CLI.")
        return
    
    print(f"AWS Account: {user_info['account']}")
    print(f"User/Role ARN: {user_info['arn']}")
    print()
    
    print("Required managed policies:")
    print("  - AmazonBedrockFullAccess")
    print("  - AWSLambda_FullAccess")
    print("  - IAMFullAccess")
    print()
    
    print("Checking service access...")
    
    # Check each service
    bedrock_ok = check_bedrock_access()
    lambda_ok = check_lambda_access()
    iam_ok = check_iam_access()
    
    print()
    
    if bedrock_ok and lambda_ok and iam_ok:
        print("✅ All required permissions confirmed!")
        print("You can proceed with the Bedrock Agent tutorial.")
    else:
        print("❌ Missing required permissions.")
        print()
        print("To fix this:")
        print("1. Contact your AWS administrator")
        print("2. Request the required managed policies be attached to your user/role")
        print("3. If using IAM user, ensure policies are directly attached or via groups")
        print("4. If using IAM role, ensure the role has the required policies")
        print()
        print("For Bedrock specifically:")
        print("- Ensure Bedrock is available in your region")
        print("- Request model access in the Bedrock console if needed")

if __name__ == "__main__":
    main()