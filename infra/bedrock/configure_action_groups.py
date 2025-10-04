#!/usr/bin/env python3
"""
Configure Action Groups for Bedrock Agent

This script implements the exact manual steps for adding Action Groups to a Bedrock agent:

1. Choose the Action groups tab
2. In Action groups, choose Add
3. For Enter Action group name, enter TimeActions
4. (Optional) For Description Enter a description
5. In Action group type, select Define with API schemas
6. In Action group invocation, choose Select an existing Lambda function
7. In Select Lambda function, select DateTimeFunction
8. In Action group schema, select Define via in-line schema editor
9. In In-line OpenAPI schema text box, replace with the schema
10. Review and choose Create
11. Choose Save
12. Choose Prepare
13. Choose Save and exit
"""

import boto3
import json
import sys
from botocore.exceptions import ClientError


class BedrockActionGroupConfigurator:
    """
    Configures Action Groups for Bedrock agents following the exact manual steps.
    """
    
    def __init__(self, region_name='us-east-1'):
        """
        Initialize the configurator.
        
        Args:
            region_name: AWS region name
        """
        self.region_name = region_name
        self.bedrock_client = boto3.client('bedrock-agent', region_name=region_name)
        self.lambda_client = boto3.client('lambda', region_name=region_name)
        
        # Get account information
        sts_client = boto3.client('sts')
        identity = sts_client.get_caller_identity()
        self.account_id = identity['Account']
        
        print(f"✓ AWS Account ID: {self.account_id}")
        print(f"✓ Region: {self.region_name}")
    
    def get_lambda_function_arn(self, function_name):
        """
        Get Lambda function ARN (equivalent to selecting Lambda function in console).
        
        Args:
            function_name: Name of the Lambda function
            
        Returns:
            str: Lambda function ARN or None if not found
        """
        try:
            response = self.lambda_client.get_function(FunctionName=function_name)
            return response['Configuration']['FunctionArn']
        except ClientError as e:
            if e.response['Error']['Code'] == 'ResourceNotFoundException':
                print(f"❌ Lambda function '{function_name}' not found")
                return None
            raise
    
    def load_openapi_schema(self, schema_file='action_group_schema.yaml'):
        """
        Load OpenAPI schema (equivalent to pasting schema in console).
        
        Args:
            schema_file: Path to the OpenAPI schema file
            
        Returns:
            str: Schema content or None if file not found
        """
        try:
            with open(schema_file, 'r') as f:
                return f.read()
        except FileNotFoundError:
            print(f"❌ Schema file '{schema_file}' not found")
            return None
    
    def check_agent_exists(self, agent_id):
        """
        Check if Bedrock agent exists (equivalent to navigating to agent).
        
        Args:
            agent_id: Bedrock agent ID
            
        Returns:
            bool: True if agent exists, False otherwise
        """
        try:
            response = self.bedrock_client.get_agent(agentId=agent_id)
            agent_name = response['agent']['agentName']
            agent_status = response['agent']['agentStatus']
            print(f"✓ Agent found: {agent_name} (Status: {agent_status})")
            return True
        except ClientError as e:
            if e.response['Error']['Code'] == 'ResourceNotFoundException':
                print(f"❌ Agent '{agent_id}' not found")
                return False
            raise
    
    def list_existing_action_groups(self, agent_id):
        """
        List existing action groups (equivalent to viewing Action groups tab).
        
        Args:
            agent_id: Bedrock agent ID
            
        Returns:
            list: List of existing action groups
        """
        try:
            response = self.bedrock_client.list_agent_action_groups(
                agentId=agent_id,
                agentVersion='DRAFT'
            )
            
            action_groups = response.get('actionGroupSummaries', [])
            print(f"ℹ️  Found {len(action_groups)} existing action groups:")
            
            for ag in action_groups:
                print(f"   • {ag['actionGroupName']} (ID: {ag['actionGroupId']}, State: {ag['actionGroupState']})")
            
            return action_groups
            
        except ClientError as e:
            print(f"⚠️  Could not list action groups: {e}")
            return []
    
    def create_action_group(self, agent_id, action_group_name='TimeActions', 
                           description='Action group for date and time operations',
                           lambda_function_name='DateTimeFunction'):
        """
        Create action group following the exact manual console steps.
        
        This implements:
        1. Action groups tab → Add
        2. Enter Action group name: TimeActions
        3. Description: Action group for date and time operations  
        4. Action group type: Define with API schemas
        5. Action group invocation: Select an existing Lambda function
        6. Select Lambda function: DateTimeFunction
        7. Action group schema: Define via in-line schema editor
        8. In-line OpenAPI schema: [paste schema]
        9. Create
        
        Args:
            agent_id: Bedrock agent ID
            action_group_name: Name for the action group
            description: Description for the action group
            lambda_function_name: Name of the Lambda function to link
            
        Returns:
            bool: True if successful, False otherwise
        """
        print(f"\n🔧 Creating Action Group: {action_group_name}")
        print("=" * 50)
        
        # Step 1: Navigate to Action groups tab (equivalent to checking agent exists)
        print("Step 1: Navigating to Action groups tab...")
        if not self.check_agent_exists(agent_id):
            return False
        
        # Step 2: Check existing action groups (equivalent to viewing current groups)
        print("\nStep 2: Checking existing action groups...")
        existing_groups = self.list_existing_action_groups(agent_id)
        
        # Check if action group already exists
        for group in existing_groups:
            if group['actionGroupName'] == action_group_name:
                print(f"⚠️  Action group '{action_group_name}' already exists")
                return True
        
        # Step 3: Get Lambda function ARN (equivalent to selecting Lambda function)
        print(f"\nStep 3: Selecting Lambda function: {lambda_function_name}")
        lambda_arn = self.get_lambda_function_arn(lambda_function_name)
        if not lambda_arn:
            return False
        print(f"✓ Lambda function ARN: {lambda_arn}")
        
        # Step 4: Load OpenAPI schema (equivalent to pasting schema in editor)
        print(f"\nStep 4: Loading OpenAPI schema...")
        schema_content = self.load_openapi_schema()
        if not schema_content:
            return False
        print("✓ OpenAPI schema loaded successfully")
        
        # Step 5: Create action group (equivalent to clicking Create button)
        print(f"\nStep 5: Creating action group with configuration:")
        print(f"   • Action group name: {action_group_name}")
        print(f"   • Description: {description}")
        print(f"   • Action group type: Define with API schemas")
        print(f"   • Action group invocation: Select an existing Lambda function")
        print(f"   • Lambda function: {lambda_function_name}")
        print(f"   • Action group schema: Define via in-line schema editor")
        
        try:
            response = self.bedrock_client.create_agent_action_group(
                agentId=agent_id,
                agentVersion='DRAFT',
                actionGroupName=action_group_name,
                description=description,
                actionGroupExecutor={
                    'lambda': lambda_arn
                },
                apiSchema={
                    'payload': schema_content
                },
                actionGroupState='ENABLED'
            )
            
            action_group_id = response['agentActionGroup']['actionGroupId']
            print(f"✅ Action group created successfully!")
            print(f"   Action Group ID: {action_group_id}")
            return True
            
        except ClientError as e:
            if e.response['Error']['Code'] == 'ConflictException':
                print(f"✅ Action group '{action_group_name}' already exists")
                return True
            else:
                print(f"❌ Error creating action group: {e}")
                return False
    
    def prepare_agent(self, agent_id):
        """
        Prepare the agent (equivalent to clicking Prepare button).
        
        Args:
            agent_id: Bedrock agent ID
            
        Returns:
            bool: True if successful, False otherwise
        """
        print(f"\n🔄 Preparing agent...")
        
        try:
            response = self.bedrock_client.prepare_agent(agentId=agent_id)
            agent_status = response['agentStatus']
            preparation_state = response['preparedAt']
            
            print(f"✅ Agent preparation initiated")
            print(f"   Agent Status: {agent_status}")
            print(f"   Prepared At: {preparation_state}")
            return True
            
        except ClientError as e:
            print(f"❌ Error preparing agent: {e}")
            return False
    
    def configure_complete_action_group(self, agent_id):
        """
        Complete action group configuration following all manual steps.
        
        Args:
            agent_id: Bedrock agent ID
            
        Returns:
            bool: True if successful, False otherwise
        """
        print("🚀 Bedrock Agent Action Group Configuration")
        print("=" * 50)
        print("This script implements the manual AWS Console steps for")
        print("adding Action Groups to your Bedrock agent.")
        print()
        
        # Step 1-9: Create action group
        success = self.create_action_group(agent_id)
        if not success:
            print("\n❌ Action group configuration failed!")
            return False
        
        # Step 10-12: Prepare agent (equivalent to Save → Prepare → Save and exit)
        print(f"\nStep 6: Saving and preparing agent...")
        prepare_success = self.prepare_agent(agent_id)
        
        if prepare_success:
            print(f"\n🎉 Action Group configuration complete!")
            print(f"Your Bedrock agent now has the TimeActions action group")
            print(f"configured and is ready to handle date/time queries.")
            print()
            print("Next steps:")
            print("1. Test the agent in the Bedrock console")
            print("2. Create an alias for production use")
            print("3. Use the SDK client to interact with the agent")
            return True
        else:
            print(f"\n⚠️  Action group created but agent preparation failed")
            print(f"You may need to prepare the agent manually in the console")
            return False


def main():
    """
    Main function with command-line interface.
    """
    import argparse
    
    parser = argparse.ArgumentParser(
        description='Configure Action Groups for Bedrock Agent',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Configure action group for specific agent
  python configure_agent_action_groups.py O5XN2GFZIA
  
  # Configure with custom settings
  python configure_agent_action_groups.py O5XN2GFZIA --action-group-name MyTimeActions
        """
    )
    
    parser.add_argument('agent_id', help='Bedrock agent ID')
    parser.add_argument('--action-group-name', default='TimeActions', 
                       help='Name for the action group (default: TimeActions)')
    parser.add_argument('--description', 
                       default='Action group for date and time operations',
                       help='Description for the action group')
    parser.add_argument('--lambda-function', default='DateTimeFunction',
                       help='Lambda function name (default: DateTimeFunction)')
    parser.add_argument('--region', default='us-east-1', 
                       help='AWS region (default: us-east-1)')
    
    args = parser.parse_args()
    
    try:
        # Initialize configurator
        configurator = BedrockActionGroupConfigurator(region_name=args.region)
        
        # Configure action group
        success = configurator.configure_complete_action_group(args.agent_id)
        
        sys.exit(0 if success else 1)
        
    except Exception as e:
        print(f"❌ Configuration failed: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()