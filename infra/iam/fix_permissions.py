#!/usr/bin/env python3
"""
Fix Bedrock Agent Permissions

This script diagnoses and fixes the "Access denied when calling Bedrock" error
by ensuring the Bedrock agent service role has proper permissions.
"""

import boto3
import json
import sys
from botocore.exceptions import ClientError


class BedrockPermissionsFixer:
    """
    Diagnoses and fixes Bedrock agent permission issues.
    """
    
    def __init__(self, region_name='us-east-1'):
        """Initialize the fixer."""
        self.region_name = region_name
        self.iam_client = boto3.client('iam')
        self.lambda_client = boto3.client('lambda', region_name=region_name)
        
        # Get account information
        sts_client = boto3.client('sts')
        identity = sts_client.get_caller_identity()
        self.account_id = identity['Account']
        
        print(f"✓ AWS Account ID: {self.account_id}")
        print(f"✓ Region: {self.region_name}")
    
    def check_lambda_function(self, function_name='DateTimeFunction'):
        """Check if Lambda function exists and get its ARN."""
        try:
            response = self.lambda_client.get_function(FunctionName=function_name)
            lambda_arn = response['Configuration']['FunctionArn']
            print(f"✓ Lambda function found: {lambda_arn}")
            return lambda_arn
        except ClientError as e:
            if e.response['Error']['Code'] == 'ResourceNotFoundException':
                print(f"❌ Lambda function '{function_name}' not found")
                return None
            raise
    
    def check_bedrock_service_role(self, role_name='AmazonBedrockExecutionRoleForAgents_DateTimeAgent'):
        """Check if Bedrock service role exists."""
        try:
            response = self.iam_client.get_role(RoleName=role_name)
            role_arn = response['Role']['Arn']
            print(f"✓ Bedrock service role found: {role_arn}")
            return role_arn
        except ClientError as e:
            if e.response['Error']['Code'] == 'NoSuchEntity':
                print(f"❌ Bedrock service role '{role_name}' not found")
                return None
            raise
    
    def create_bedrock_service_role(self, role_name='AmazonBedrockExecutionRoleForAgents_DateTimeAgent'):
        """Create Bedrock service role with proper trust policy."""
        trust_policy = {
            "Version": "2012-10-17",
            "Statement": [
                {
                    "Effect": "Allow",
                    "Principal": {
                        "Service": "bedrock.amazonaws.com"
                    },
                    "Action": "sts:AssumeRole"
                }
            ]
        }
        
        try:
            response = self.iam_client.create_role(
                RoleName=role_name,
                AssumeRolePolicyDocument=json.dumps(trust_policy),
                Description='Service role for Bedrock agent to invoke Lambda functions'
            )
            role_arn = response['Role']['Arn']
            print(f"✅ Created Bedrock service role: {role_arn}")
            return role_arn
        except ClientError as e:
            if e.response['Error']['Code'] == 'EntityAlreadyExists':
                print(f"✓ Bedrock service role already exists")
                return self.check_bedrock_service_role(role_name)
            else:
                print(f"❌ Error creating service role: {e}")
                return None
    
    def check_lambda_invoke_policy(self, role_name, lambda_arn):
        """Check if the role has lambda:InvokeFunction permission."""
        try:
            # List all inline policies
            response = self.iam_client.list_role_policies(RoleName=role_name)
            policies = response['PolicyNames']
            
            print(f"ℹ️  Found {len(policies)} inline policies: {policies}")
            
            # Check each policy for lambda:InvokeFunction permission
            for policy_name in policies:
                policy_response = self.iam_client.get_role_policy(
                    RoleName=role_name,
                    PolicyName=policy_name
                )
                
                policy_document = policy_response['PolicyDocument']
                
                # Check if this policy grants lambda:InvokeFunction for our Lambda
                for statement in policy_document.get('Statement', []):
                    actions = statement.get('Action', [])
                    if isinstance(actions, str):
                        actions = [actions]
                    
                    if 'lambda:InvokeFunction' in actions:
                        resource = statement.get('Resource', '')
                        if resource == lambda_arn or resource == '*':
                            print(f"✓ Found lambda:InvokeFunction permission in policy '{policy_name}'")
                            print(f"  Resource: {resource}")
                            return True
            
            print(f"❌ No lambda:InvokeFunction permission found for {lambda_arn}")
            return False
            
        except ClientError as e:
            print(f"❌ Error checking policies: {e}")
            return False
    
    def create_lambda_invoke_policy(self, role_name, lambda_arn, policy_name='BedrockAgentLambdaInvoke'):
        """Create inline policy to allow Lambda invocation."""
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
        
        try:
            self.iam_client.put_role_policy(
                RoleName=role_name,
                PolicyName=policy_name,
                PolicyDocument=json.dumps(policy_document)
            )
            print(f"✅ Created inline policy '{policy_name}' with lambda:InvokeFunction permission")
            print(f"  Resource: {lambda_arn}")
            return True
        except ClientError as e:
            print(f"❌ Error creating inline policy: {e}")
            return False
    
    def check_lambda_resource_policy(self, function_name='DateTimeFunction'):
        """Check if Lambda has resource-based policy allowing Bedrock."""
        try:
            response = self.lambda_client.get_policy(FunctionName=function_name)
            policy = json.loads(response['Policy'])
            
            print("✓ Lambda resource-based policy exists")
            
            # Check if Bedrock service is allowed
            for statement in policy.get('Statement', []):
                principal = statement.get('Principal', {})
                action = statement.get('Action', '')
                
                if (isinstance(principal, dict) and 
                    principal.get('Service') == 'bedrock.amazonaws.com' and
                    action == 'lambda:InvokeFunction'):
                    print("✓ Bedrock service allowed to invoke Lambda function")
                    return True
            
            print("❌ Bedrock service not allowed in Lambda resource-based policy")
            return False
            
        except ClientError as e:
            if e.response['Error']['Code'] == 'ResourceNotFoundException':
                print("❌ No resource-based policy found on Lambda function")
                return False
            else:
                print(f"❌ Error checking Lambda policy: {e}")
                return False
    
    def fix_all_permissions(self, agent_id='O5XN2GFZIA'):
        """Fix all permission issues for Bedrock agent."""
        print("🔧 Bedrock Agent Permissions Diagnostic and Fix")
        print("=" * 55)
        print()
        
        # Step 1: Check Lambda function
        print("Step 1: Checking Lambda function...")
        lambda_arn = self.check_lambda_function()
        if not lambda_arn:
            print("❌ Cannot proceed without Lambda function")
            return False
        print()
        
        # Step 2: Check/Create Bedrock service role
        print("Step 2: Checking Bedrock service role...")
        role_name = 'AmazonBedrockExecutionRoleForAgents_DateTimeAgent'
        role_arn = self.check_bedrock_service_role(role_name)
        
        if not role_arn:
            print("Creating Bedrock service role...")
            role_arn = self.create_bedrock_service_role(role_name)
            if not role_arn:
                print("❌ Cannot proceed without service role")
                return False
        print()
        
        # Step 3: Check/Create Lambda invoke policy
        print("Step 3: Checking lambda:InvokeFunction permission...")
        has_lambda_permission = self.check_lambda_invoke_policy(role_name, lambda_arn)
        
        if not has_lambda_permission:
            print("Creating lambda:InvokeFunction policy...")
            policy_created = self.create_lambda_invoke_policy(role_name, lambda_arn)
            if not policy_created:
                print("❌ Failed to create Lambda invoke policy")
                return False
        print()
        
        # Step 4: Check Lambda resource-based policy
        print("Step 4: Checking Lambda resource-based policy...")
        has_resource_policy = self.check_lambda_resource_policy()
        
        if not has_resource_policy:
            print("Adding Bedrock permission to Lambda function...")
            try:
                self.lambda_client.add_permission(
                    FunctionName='DateTimeFunction',
                    StatementId='AllowBedrockInvocation',
                    Action='lambda:InvokeFunction',
                    Principal='bedrock.amazonaws.com',
                    SourceArn=f'arn:aws:bedrock:{self.region_name}:{self.account_id}:agent/{agent_id}'
                )
                print("✅ Added Bedrock permission to Lambda function")
            except ClientError as e:
                if e.response['Error']['Code'] == 'ResourceConflictException':
                    print("✓ Bedrock permission already exists on Lambda function")
                else:
                    print(f"❌ Error adding Lambda permission: {e}")
                    return False
        print()
        
        print("🎉 All permissions configured successfully!")
        print()
        print("Summary of fixes applied:")
        print(f"✓ Bedrock service role: {role_name}")
        print(f"✓ Lambda invoke permission for: {lambda_arn}")
        print(f"✓ Lambda resource-based policy allows Bedrock")
        print()
        print("Your Bedrock agent should now work properly!")
        print("Try testing it again in the Bedrock console or with the SDK client.")
        
        return True


def main():
    """Main function."""
    import argparse
    
    parser = argparse.ArgumentParser(
        description='Fix Bedrock Agent Permissions',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
This script diagnoses and fixes the "Access denied when calling Bedrock" error
by ensuring proper IAM permissions are configured.

Examples:
  # Fix permissions for default agent
  python fix_bedrock_agent_permissions.py
  
  # Fix permissions for specific agent
  python fix_bedrock_agent_permissions.py --agent-id O5XN2GFZIA
        """
    )
    
    parser.add_argument('--agent-id', default='O5XN2GFZIA',
                       help='Bedrock agent ID (default: O5XN2GFZIA)')
    parser.add_argument('--region', default='us-east-1',
                       help='AWS region (default: us-east-1)')
    
    args = parser.parse_args()
    
    try:
        fixer = BedrockPermissionsFixer(region_name=args.region)
        success = fixer.fix_all_permissions(agent_id=args.agent_id)
        sys.exit(0 if success else 1)
        
    except Exception as e:
        print(f"❌ Permission fix failed: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()