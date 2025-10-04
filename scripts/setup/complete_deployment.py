#!/usr/bin/env python3
"""
Complete setup and deployment script for Bedrock Agent Tutorial.
This script handles the full deployment process including Lambda function,
IAM roles, and Bedrock agent configuration.
"""

import json
import boto3
import zipfile
import os
import time
import logging
from botocore.exceptions import ClientError

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class BedrockAgentDeployer:
    def __init__(self, config_file='deployment/deployment_config.json'):
        """Initialize the deployer with configuration."""
        self.config = self.load_config(config_file)
        self.lambda_client = boto3.client('lambda')
        self.iam_client = boto3.client('iam')
        self.bedrock_client = boto3.client('bedrock-agent')
        self.account_id = boto3.client('sts').get_caller_identity()['Account']
        self.region = boto3.Session().region_name or 'us-east-1'
        
    def load_config(self, config_file):
        """Load deployment configuration."""
        try:
            with open(config_file, 'r') as f:
                config = json.load(f)
            logger.info(f"Loaded configuration from {config_file}")
            return config
        except FileNotFoundError:
            logger.error(f"Configuration file {config_file} not found")
            raise
        except json.JSONDecodeError as e:
            logger.error(f"Error parsing configuration file: {e}")
            raise
    
    def create_lambda_deployment_package(self):
        """Create deployment package for Lambda function."""
        try:
            package_path = self.config['deployment']['lambda_function']['package_path']
            zip_filename = 'lambda_deployment.zip'
            
            with zipfile.ZipFile(zip_filename, 'w', zipfile.ZIP_DEFLATED) as zipf:
                # Add Lambda function code
                lambda_file = os.path.join(package_path, 'lambda_function.py')
                if os.path.exists(lambda_file):
                    zipf.write(lambda_file, 'lambda_function.py')
                elif os.path.exists('lambda_function.py'):
                    zipf.write('lambda_function.py')
                else:
                    raise FileNotFoundError("Lambda function code not found")
                
                # Add requirements if exists
                req_file = os.path.join(package_path, 'requirements.txt')
                if os.path.exists(req_file):
                    zipf.write(req_file, 'requirements.txt')
            
            logger.info(f"Created deployment package: {zip_filename}")
            return zip_filename
        except Exception as e:
            logger.error(f"Error creating deployment package: {e}")
            raise
    
    def create_lambda_execution_role(self):
        """Create IAM execution role for Lambda function."""
        try:
            role_config = self.config['deployment']['iam_roles']['lambda_execution_role']
            role_name = role_config['name']
            
            # Trust policy for Lambda
            trust_policy = {
                "Version": "2012-10-17",
                "Statement": [
                    {
                        "Effect": "Allow",
                        "Principal": {"Service": "lambda.amazonaws.com"},
                        "Action": "sts:AssumeRole"
                    }
                ]
            }
            
            try:
                response = self.iam_client.create_role(
                    RoleName=role_name,
                    AssumeRolePolicyDocument=json.dumps(trust_policy),
                    Description='Execution role for Bedrock agent Lambda function'
                )
                role_arn = response['Role']['Arn']
                logger.info(f"Created Lambda execution role: {role_arn}")
            except ClientError as e:
                if e.response['Error']['Code'] == 'EntityAlreadyExists':
                    response = self.iam_client.get_role(RoleName=role_name)
                    role_arn = response['Role']['Arn']
                    logger.info(f"Using existing Lambda execution role: {role_arn}")
                else:
                    raise
            
            # Attach managed policy
            for policy_arn in role_config.get('managed_policies', []):
                try:
                    self.iam_client.attach_role_policy(
                        RoleName=role_name,
                        PolicyArn=policy_arn
                    )
                    logger.info(f"Attached managed policy: {policy_arn}")
                except ClientError as e:
                    if e.response['Error']['Code'] != 'EntityAlreadyExists':
                        logger.warning(f"Could not attach policy {policy_arn}: {e}")
            
            return role_arn
        except Exception as e:
            logger.error(f"Error creating Lambda execution role: {e}")
            raise
    
    def deploy_lambda_function(self, execution_role_arn):
        """Deploy Lambda function with proper configuration."""
        try:
            func_config = self.config['deployment']['lambda_function']
            function_name = func_config['name']
            
            # Create deployment package
            zip_filename = self.create_lambda_deployment_package()
            
            with open(zip_filename, 'rb') as f:
                zip_content = f.read()
            
            # Check if function exists
            function_exists = False
            try:
                self.lambda_client.get_function(FunctionName=function_name)
                function_exists = True
            except ClientError as e:
                if e.response['Error']['Code'] != 'ResourceNotFoundException':
                    raise
            
            if function_exists:
                # Update existing function
                response = self.lambda_client.update_function_code(
                    FunctionName=function_name,
                    ZipFile=zip_content
                )
                logger.info(f"Updated existing Lambda function: {function_name}")
            else:
                # Create new function
                response = self.lambda_client.create_function(
                    FunctionName=function_name,
                    Runtime=func_config['runtime'],
                    Role=execution_role_arn,
                    Handler=func_config['handler'],
                    Code={'ZipFile': zip_content},
                    Description=func_config['description'],
                    Timeout=func_config['timeout'],
                    MemorySize=func_config['memory_size'],
                    Publish=True
                )
                logger.info(f"Created new Lambda function: {function_name}")
            
            function_arn = response['FunctionArn']
            
            # Add resource-based policy for Bedrock
            self.add_lambda_resource_policy(function_name)
            
            # Cleanup deployment package
            if os.path.exists(zip_filename):
                os.remove(zip_filename)
            
            return function_arn
        except Exception as e:
            logger.error(f"Error deploying Lambda function: {e}")
            raise
    
    def add_lambda_resource_policy(self, function_name):
        """Add resource-based policy to allow Bedrock invocation."""
        try:
            statement_id = 'bedrock-agent-invoke'
            
            # Remove existing policy if it exists
            try:
                self.lambda_client.remove_permission(
                    FunctionName=function_name,
                    StatementId=statement_id
                )
                logger.info("Removed existing resource-based policy")
            except ClientError:
                pass  # Policy doesn't exist, which is fine
            
            # Add new policy
            self.lambda_client.add_permission(
                FunctionName=function_name,
                StatementId=statement_id,
                Action='lambda:InvokeFunction',
                Principal='bedrock.amazonaws.com',
                SourceAccount=self.account_id
            )
            logger.info("Added resource-based policy for Bedrock invocation")
        except Exception as e:
            logger.error(f"Error adding Lambda resource policy: {e}")
            raise
    
    def create_bedrock_service_role(self, lambda_arn):
        """Create IAM service role for Bedrock agent."""
        try:
            role_config = self.config['deployment']['iam_roles']['bedrock_agent_role']
            role_name = role_config['name']
            
            # Trust policy for Bedrock
            trust_policy = {
                "Version": "2012-10-17",
                "Statement": [
                    {
                        "Effect": "Allow",
                        "Principal": {"Service": "bedrock.amazonaws.com"},
                        "Action": "sts:AssumeRole"
                    }
                ]
            }
            
            try:
                response = self.iam_client.create_role(
                    RoleName=role_name,
                    AssumeRolePolicyDocument=json.dumps(trust_policy),
                    Description='Service role for Bedrock agent'
                )
                role_arn = response['Role']['Arn']
                logger.info(f"Created Bedrock service role: {role_arn}")
            except ClientError as e:
                if e.response['Error']['Code'] == 'EntityAlreadyExists':
                    response = self.iam_client.get_role(RoleName=role_name)
                    role_arn = response['Role']['Arn']
                    logger.info(f"Using existing Bedrock service role: {role_arn}")
                else:
                    raise
            
            # Create inline policy for Lambda invocation
            inline_policy = {
                "Version": "2012-10-17",
                "Statement": [
                    {
                        "Effect": "Allow",
                        "Action": ["lambda:InvokeFunction"],
                        "Resource": lambda_arn
                    }
                ]
            }
            
            policy_name = role_config['inline_policies'][0]['name']
            self.iam_client.put_role_policy(
                RoleName=role_name,
                PolicyName=policy_name,
                PolicyDocument=json.dumps(inline_policy)
            )
            logger.info(f"Added inline policy: {policy_name}")
            
            return role_arn
        except Exception as e:
            logger.error(f"Error creating Bedrock service role: {e}")
            raise
    
    def test_lambda_function(self, function_name):
        """Test the deployed Lambda function."""
        try:
            test_event = {
                "actionGroup": "TimeActions",
                "apiPath": "/get-current-date-and-time",
                "httpMethod": "GET",
                "sessionAttributes": {},
                "promptSessionAttributes": {}
            }
            
            response = self.lambda_client.invoke(
                FunctionName=function_name,
                Payload=json.dumps(test_event)
            )
            
            payload = json.loads(response['Payload'].read())
            
            if response['StatusCode'] == 200:
                logger.info("✓ Lambda function test successful")
                logger.info(f"Response: {json.dumps(payload, indent=2)}")
                return True
            else:
                logger.error(f"Lambda function test failed with status: {response['StatusCode']}")
                return False
        except Exception as e:
            logger.error(f"Error testing Lambda function: {e}")
            return False
    
    def deploy_infrastructure(self):
        """Deploy all infrastructure components."""
        try:
            print("=== Bedrock Agent Infrastructure Deployment ===")
            print()
            
            # Step 1: Create Lambda execution role
            print("Step 1: Creating Lambda execution role...")
            lambda_role_arn = self.create_lambda_execution_role()
            print(f"✓ Lambda execution role: {lambda_role_arn}")
            print()
            
            # Wait for role propagation
            print("Waiting for IAM role propagation...")
            time.sleep(10)
            
            # Step 2: Deploy Lambda function
            print("Step 2: Deploying Lambda function...")
            function_name = self.config['deployment']['lambda_function']['name']
            lambda_arn = self.deploy_lambda_function(lambda_role_arn)
            print(f"✓ Lambda function deployed: {lambda_arn}")
            print()
            
            # Step 3: Test Lambda function
            print("Step 3: Testing Lambda function...")
            if self.test_lambda_function(function_name):
                print("✓ Lambda function test passed")
            else:
                print("⚠ Lambda function test failed - continuing anyway")
            print()
            
            # Step 4: Create Bedrock service role
            print("Step 4: Creating Bedrock service role...")
            bedrock_role_arn = self.create_bedrock_service_role(lambda_arn)
            print(f"✓ Bedrock service role: {bedrock_role_arn}")
            print()
            
            print("=== Infrastructure Deployment Complete ===")
            print(f"Lambda Function ARN: {lambda_arn}")
            print(f"Bedrock Service Role ARN: {bedrock_role_arn}")
            print()
            print("Next steps:")
            print("1. Run: python configure_bedrock_agent.py")
            print("2. Test the agent in the Bedrock console")
            print("3. Create an alias for production deployment")
            
            return {
                'lambda_arn': lambda_arn,
                'bedrock_role_arn': bedrock_role_arn,
                'function_name': function_name
            }
            
        except Exception as e:
            logger.error(f"Infrastructure deployment failed: {e}")
            raise

def main():
    """Main deployment function."""
    try:
        deployer = BedrockAgentDeployer()
        result = deployer.deploy_infrastructure()
        
        # Save deployment info for other scripts
        deployment_info = {
            'lambda_arn': result['lambda_arn'],
            'bedrock_role_arn': result['bedrock_role_arn'],
            'function_name': result['function_name'],
            'account_id': deployer.account_id,
            'region': deployer.region
        }
        
        with open('deployment_info.json', 'w') as f:
            json.dump(deployment_info, f, indent=2)
        
        logger.info("Deployment information saved to deployment_info.json")
        return True
        
    except Exception as e:
        logger.error(f"Deployment failed: {e}")
        return False

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)