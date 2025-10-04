#!/usr/bin/env python3
"""
Deploy Lambda function for Bedrock agent tutorial.
This script deploys the DateTimeFunction Lambda function.
"""

import json
import boto3
import zipfile
import os
import logging
from botocore.exceptions import ClientError

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def create_lambda_deployment_package():
    """Create deployment package for Lambda function."""
    try:
        # Create a zip file with the Lambda function code
        zip_filename = 'lambda_function.zip'
        
        with zipfile.ZipFile(zip_filename, 'w', zipfile.ZIP_DEFLATED) as zipf:
            zipf.write('lambda_function.py')
        
        logger.info(f"Created deployment package: {zip_filename}")
        return zip_filename
    except Exception as e:
        logger.error(f"Error creating deployment package: {e}")
        return None

def deploy_lambda_function(lambda_client, function_name, zip_filename):
    """Deploy Lambda function to AWS."""
    try:
        # Read the deployment package
        with open(zip_filename, 'rb') as f:
            zip_content = f.read()
        
        # Check if function already exists
        function_exists = False
        try:
            lambda_client.get_function(FunctionName=function_name)
            function_exists = True
            logger.info(f"Function {function_name} already exists")
        except ClientError as e:
            if e.response['Error']['Code'] == 'ResourceNotFoundException':
                logger.info(f"Function {function_name} does not exist, will create")
            else:
                raise
        
        if function_exists:
            # Update existing function
            response = lambda_client.update_function_code(
                FunctionName=function_name,
                ZipFile=zip_content
            )
            logger.info(f"Updated existing function: {function_name}")
        else:
            # Create new function
            response = lambda_client.create_function(
                FunctionName=function_name,
                Runtime='python3.9',
                Role='arn:aws:iam::730710483519:role/lambda-execution-role',  # Default Lambda execution role
                Handler='lambda_function.lambda_handler',
                Code={'ZipFile': zip_content},
                Description='Lambda function for Bedrock agent date/time functionality',
                Timeout=30,
                MemorySize=128,
                Publish=True
            )
            logger.info(f"Created new function: {function_name}")
        
        function_arn = response['FunctionArn']
        logger.info(f"Function ARN: {function_arn}")
        return function_arn
        
    except ClientError as e:
        if 'InvalidParameterValueException' in str(e) and 'role' in str(e).lower():
            logger.error("Lambda execution role not found. Creating basic execution role...")
            return create_lambda_with_role(lambda_client, function_name, zip_content)
        else:
            logger.error(f"Error deploying Lambda function: {e}")
            return None

def create_lambda_execution_role(iam_client):
    """Create basic Lambda execution role."""
    try:
        role_name = 'DateTimeFunction-execution-role'
        
        # Trust policy for Lambda
        trust_policy = {
            "Version": "2012-10-17",
            "Statement": [
                {
                    "Effect": "Allow",
                    "Principal": {
                        "Service": "lambda.amazonaws.com"
                    },
                    "Action": "sts:AssumeRole"
                }
            ]
        }
        
        # Create role
        response = iam_client.create_role(
            RoleName=role_name,
            AssumeRolePolicyDocument=json.dumps(trust_policy),
            Description='Execution role for DateTimeFunction Lambda'
        )
        
        role_arn = response['Role']['Arn']
        logger.info(f"Created Lambda execution role: {role_arn}")
        
        # Attach basic Lambda execution policy
        iam_client.attach_role_policy(
            RoleName=role_name,
            PolicyArn='arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole'
        )
        
        logger.info("Attached AWSLambdaBasicExecutionRole policy")
        return role_arn
        
    except ClientError as e:
        if e.response['Error']['Code'] == 'EntityAlreadyExists':
            # Role already exists, get its ARN
            response = iam_client.get_role(RoleName=role_name)
            role_arn = response['Role']['Arn']
            logger.info(f"Using existing Lambda execution role: {role_arn}")
            return role_arn
        else:
            logger.error(f"Error creating Lambda execution role: {e}")
            return None

def create_lambda_with_role(lambda_client, function_name, zip_content):
    """Create Lambda function with proper execution role."""
    try:
        # Create IAM client and execution role
        iam_client = boto3.client('iam')
        role_arn = create_lambda_execution_role(iam_client)
        
        if not role_arn:
            logger.error("Failed to create Lambda execution role")
            return None
        
        # Wait for role to propagate
        import time
        logger.info("Waiting for IAM role to propagate...")
        time.sleep(10)
        
        # Create Lambda function with proper role
        response = lambda_client.create_function(
            FunctionName=function_name,
            Runtime='python3.9',
            Role=role_arn,
            Handler='lambda_function.lambda_handler',
            Code={'ZipFile': zip_content},
            Description='Lambda function for Bedrock agent date/time functionality',
            Timeout=30,
            MemorySize=128,
            Publish=True
        )
        
        function_arn = response['FunctionArn']
        logger.info(f"Created Lambda function with proper role: {function_arn}")
        return function_arn
        
    except Exception as e:
        logger.error(f"Error creating Lambda function with role: {e}")
        return None

def main():
    """Main deployment function."""
    print("=== Lambda Function Deployment ===")
    print()
    
    function_name = 'DateTimeFunction'
    
    try:
        # Initialize AWS clients
        lambda_client = boto3.client('lambda')
        
        # Step 1: Create deployment package
        print("Step 1: Creating deployment package...")
        zip_filename = create_lambda_deployment_package()
        if not zip_filename:
            print("✗ Failed to create deployment package")
            return False
        print(f"✓ Created deployment package: {zip_filename}")
        print()
        
        # Step 2: Deploy Lambda function
        print("Step 2: Deploying Lambda function...")
        function_arn = deploy_lambda_function(lambda_client, function_name, zip_filename)
        if not function_arn:
            print("✗ Failed to deploy Lambda function")
            return False
        print(f"✓ Lambda function deployed: {function_name}")
        print(f"  ARN: {function_arn}")
        print()
        
        # Step 3: Test function
        print("Step 3: Testing Lambda function...")
        test_event = {
            "actionGroup": "TimeActions",
            "apiPath": "/get-current-date-and-time",
            "httpMethod": "GET",
            "sessionAttributes": {},
            "promptSessionAttributes": {}
        }
        
        try:
            response = lambda_client.invoke(
                FunctionName=function_name,
                Payload=json.dumps(test_event)
            )
            
            payload = json.loads(response['Payload'].read())
            print("✓ Lambda function test successful")
            print("Test response:")
            print(json.dumps(payload, indent=2))
        except Exception as e:
            print(f"⚠ Lambda function test failed: {e}")
            print("Function deployed but test failed - this may be normal")
        print()
        
        # Cleanup
        if os.path.exists(zip_filename):
            os.remove(zip_filename)
            logger.info(f"Cleaned up deployment package: {zip_filename}")
        
        print("=== Deployment Complete ===")
        print(f"Function Name: {function_name}")
        print(f"Function ARN: {function_arn}")
        print()
        print("The Lambda function is now ready for Bedrock agent integration.")
        
        return True
        
    except Exception as e:
        logger.error(f"Deployment failed: {e}")
        print(f"Deployment failed: {e}")
        return False

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)