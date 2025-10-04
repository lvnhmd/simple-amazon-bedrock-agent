#!/usr/bin/env python3
"""
Configure Lambda Resource-Based Policy for Bedrock Agent

This script implements the exact manual steps for configuring Lambda function
resource-based policy as described in the AWS Bedrock documentation:

1. Choose the Configuration tab
2. Choose Permissions  
3. Under Resource-based policy statements, choose Add permissions
4. Configure the policy statement with:
   - AWS service: Other
   - Statement ID: AllowBedrockInvocation
   - Principal: bedrock.amazonaws.com
   - Source ARN: arn:aws:bedrock:region:account-id:agent/*
   - Action: lambda:InvokeFunction

This script automates these manual console steps programmatically.
"""

import boto3
import json
import argparse
import sys
from botocore.exceptions import ClientError


class LambdaResourcePolicyConfigurator:
    """
    Configures Lambda function resource-based policy for Bedrock agent access.
    """
    
    def __init__(self, region_name='us-east-1'):
        """
        Initialize the configurator.
        
        Args:
            region_name: AWS region name
        """
        self.region_name = region_name
        self.lambda_client = boto3.client('lambda', region_name=region_name)
        self.sts_client = boto3.client('sts')
        
        # Get account information
        try:
            identity = self.sts_client.get_caller_identity()
            self.account_id = identity['Account']
            print(f"✓ AWS Account ID: {self.account_id}")
            print(f"✓ Region: {self.region_name}")
        except Exception as e:
            print(f"❌ Error getting AWS account information: {e}")
            sys.exit(1)
    
    def check_function_exists(self, function_name):
        """
        Check if Lambda function exists.
        
        Args:
            function_name: Name of the Lambda function
            
        Returns:
            bool: True if function exists, False otherwise
        """
        try:
            self.lambda_client.get_function(FunctionName=function_name)
            return True
        except ClientError as e:
            if e.response['Error']['Code'] == 'ResourceNotFoundException':
                return False
            raise
    
    def get_current_policy(self, function_name):
        """
        Get current resource-based policy for the function.
        
        Args:
            function_name: Name of the Lambda function
            
        Returns:
            dict: Current policy document or None if no policy exists
        """
        try:
            response = self.lambda_client.get_policy(FunctionName=function_name)
            return json.loads(response['Policy'])
        except ClientError as e:
            if e.response['Error']['Code'] == 'ResourceNotFoundException':
                return None
            raise
    
    def add_bedrock_permission(self, function_name, statement_id='AllowBedrockInvocation', 
                              agent_id=None):
        """
        Add resource-based policy permission for Bedrock to invoke Lambda function.
        
        This implements the manual console steps:
        1. Configuration tab → Permissions → Add permissions
        2. AWS service → Other
        3. Statement ID: AllowBedrockInvocation  
        4. Principal: bedrock.amazonaws.com
        5. Source ARN: arn:aws:bedrock:region:account-id:agent/*
        6. Action: lambda:InvokeFunction
        
        Args:
            function_name: Name of the Lambda function
            statement_id: Unique identifier for the policy statement
            agent_id: Specific agent ID (optional, uses wildcard if not provided)
        """
        print(f"\n🔧 Configuring resource-based policy for function: {function_name}")
        print("=" * 60)
        
        # Step 1: Check if function exists (equivalent to navigating to function)
        print("Step 1: Verifying Lambda function exists...")
        if not self.check_function_exists(function_name):
            print(f"❌ Lambda function '{function_name}' not found")
            return False
        print(f"✓ Lambda function '{function_name}' found")
        
        # Step 2: Check current permissions (equivalent to viewing Configuration → Permissions)
        print("\nStep 2: Checking current resource-based policy...")
        current_policy = self.get_current_policy(function_name)
        if current_policy:
            print("✓ Existing resource-based policy found")
            print(f"   Current statements: {len(current_policy.get('Statement', []))}")
        else:
            print("ℹ️  No existing resource-based policy")
        
        # Step 3: Configure Source ARN (equivalent to setting Source ARN field)
        if agent_id:
            source_arn = f"arn:aws:bedrock:{self.region_name}:{self.account_id}:agent/{agent_id}"
            print(f"\nStep 3: Configuring for specific agent: {agent_id}")
        else:
            source_arn = f"arn:aws:bedrock:{self.region_name}:{self.account_id}:agent/*"
            print(f"\nStep 3: Configuring for all agents (wildcard)")
        
        print(f"   Source ARN: {source_arn}")
        
        # Step 4: Remove existing permission if it exists (equivalent to editing existing statement)
        print(f"\nStep 4: Removing existing permission (if any)...")
        try:
            self.lambda_client.remove_permission(
                FunctionName=function_name,
                StatementId=statement_id
            )
            print(f"✓ Removed existing permission with Statement ID: {statement_id}")
        except ClientError as e:
            if e.response['Error']['Code'] == 'ResourceNotFoundException':
                print(f"ℹ️  No existing permission with Statement ID: {statement_id}")
            else:
                print(f"⚠️  Could not remove existing permission: {e}")
        
        # Step 5: Add new permission (equivalent to Add permissions → Save)
        print(f"\nStep 5: Adding new resource-based policy permission...")
        print("   Configuration:")
        print(f"   • AWS Service: Other")
        print(f"   • Statement ID: {statement_id}")
        print(f"   • Principal: bedrock.amazonaws.com")
        print(f"   • Source ARN: {source_arn}")
        print(f"   • Action: lambda:InvokeFunction")
        
        try:
            self.lambda_client.add_permission(
                FunctionName=function_name,
                StatementId=statement_id,
                Action='lambda:InvokeFunction',
                Principal='bedrock.amazonaws.com',
                SourceArn=source_arn
            )
            print(f"✅ Successfully added Bedrock permission to Lambda function")
            return True
            
        except ClientError as e:
            print(f"❌ Error adding permission: {e}")
            return False
    
    def verify_permission(self, function_name, statement_id='AllowBedrockInvocation'):
        """
        Verify that the Bedrock permission was added correctly.
        
        Args:
            function_name: Name of the Lambda function
            statement_id: Statement ID to verify
            
        Returns:
            bool: True if permission is correctly configured
        """
        print(f"\n🔍 Verifying resource-based policy configuration...")
        
        try:
            policy = self.get_current_policy(function_name)
            if not policy:
                print("❌ No resource-based policy found")
                return False
            
            # Find the Bedrock permission statement
            bedrock_statement = None
            for statement in policy.get('Statement', []):
                if statement.get('Sid') == statement_id:
                    bedrock_statement = statement
                    break
            
            if not bedrock_statement:
                print(f"❌ Statement with ID '{statement_id}' not found")
                return False
            
            # Verify statement components
            print("✓ Resource-based policy statement found")
            
            # Check Principal
            principal = bedrock_statement.get('Principal', {})
            if isinstance(principal, dict) and principal.get('Service') == 'bedrock.amazonaws.com':
                print("✓ Principal: bedrock.amazonaws.com")
            else:
                print(f"❌ Incorrect principal: {principal}")
                return False
            
            # Check Action
            action = bedrock_statement.get('Action')
            if action == 'lambda:InvokeFunction':
                print("✓ Action: lambda:InvokeFunction")
            else:
                print(f"❌ Incorrect action: {action}")
                return False
            
            # Check Condition (Source ARN)
            condition = bedrock_statement.get('Condition', {})
            if 'ArnLike' in condition and 'AWS:SourceArn' in condition['ArnLike']:
                source_arn = condition['ArnLike']['AWS:SourceArn']
                print(f"✓ Source ARN condition: {source_arn}")
            elif 'StringEquals' in condition and 'AWS:SourceAccount' in condition['StringEquals']:
                source_account = condition['StringEquals']['AWS:SourceAccount']
                print(f"✓ Source Account condition: {source_account}")
            else:
                print("⚠️  No source condition found (this may be okay)")
            
            print("✅ Resource-based policy verification successful")
            return True
            
        except Exception as e:
            print(f"❌ Error verifying permission: {e}")
            return False
    
    def display_policy(self, function_name):
        """
        Display the current resource-based policy in a readable format.
        
        Args:
            function_name: Name of the Lambda function
        """
        print(f"\n📋 Current resource-based policy for {function_name}:")
        print("=" * 50)
        
        policy = self.get_current_policy(function_name)
        if policy:
            print(json.dumps(policy, indent=2))
        else:
            print("No resource-based policy configured")


def main():
    """
    Main function with command-line interface.
    """
    parser = argparse.ArgumentParser(
        description='Configure Lambda resource-based policy for Bedrock agent access',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Configure for any Bedrock agent (wildcard)
  python configure_lambda_resource_policy.py DateTimeFunction
  
  # Configure for specific agent
  python configure_lambda_resource_policy.py DateTimeFunction --agent-id ABCD1234EF
  
  # Verify existing configuration
  python configure_lambda_resource_policy.py DateTimeFunction --verify-only
  
  # Display current policy
  python configure_lambda_resource_policy.py DateTimeFunction --show-policy
        """
    )
    
    parser.add_argument('function_name', help='Name of the Lambda function')
    parser.add_argument('--agent-id', help='Specific Bedrock agent ID (optional)')
    parser.add_argument('--statement-id', default='AllowBedrockInvocation', 
                       help='Statement ID for the policy (default: AllowBedrockInvocation)')
    parser.add_argument('--region', default='us-east-1', help='AWS region (default: us-east-1)')
    parser.add_argument('--verify-only', action='store_true', 
                       help='Only verify existing configuration')
    parser.add_argument('--show-policy', action='store_true', 
                       help='Display current resource-based policy')
    
    args = parser.parse_args()
    
    print("🔧 Lambda Resource-Based Policy Configurator")
    print("=" * 50)
    print("This script implements the manual AWS Console steps for configuring")
    print("Lambda resource-based policy to allow Bedrock agent invocation.")
    print()
    
    # Initialize configurator
    try:
        configurator = LambdaResourcePolicyConfigurator(region_name=args.region)
    except Exception as e:
        print(f"❌ Failed to initialize: {e}")
        sys.exit(1)
    
    # Handle different modes
    if args.show_policy:
        configurator.display_policy(args.function_name)
        
    elif args.verify_only:
        success = configurator.verify_permission(args.function_name, args.statement_id)
        sys.exit(0 if success else 1)
        
    else:
        # Configure the permission
        success = configurator.add_bedrock_permission(
            function_name=args.function_name,
            statement_id=args.statement_id,
            agent_id=args.agent_id
        )
        
        if success:
            # Verify the configuration
            configurator.verify_permission(args.function_name, args.statement_id)
            
            print(f"\n🎉 Configuration complete!")
            print(f"Your Lambda function '{args.function_name}' is now configured to")
            print(f"allow Bedrock agents to invoke it.")
            print()
            print("Next steps:")
            print("1. Create or configure your Bedrock agent")
            print("2. Add action groups that reference this Lambda function")
            print("3. Test the agent invocation")
        else:
            print(f"\n❌ Configuration failed!")
            sys.exit(1)


if __name__ == "__main__":
    main()