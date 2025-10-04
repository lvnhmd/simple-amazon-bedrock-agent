#!/usr/bin/env python3
"""
Setup script for creating Bedrock agent configuration.
This script provides guidance and automation for setting up the Bedrock agent.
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

def create_service_role(iam_client, role_config):
    """Create IAM service role for Bedrock agent."""
    try:
        role_name = role_config['roleName']
        
        # Create the role
        response = iam_client.create_role(
            RoleName=role_name,
            AssumeRolePolicyDocument=json.dumps(role_config['trustPolicy']),
            Description=role_config['description']
        )
        
        role_arn = response['Role']['Arn']
        logger.info(f"Created IAM role: {role_arn}")
        
        # Add inline policy
        policy_config = role_config['inlinePolicy']
        iam_client.put_role_policy(
            RoleName=role_name,
            PolicyName=policy_config['policyName'],
            PolicyDocument=json.dumps(policy_config['policyDocument'])
        )
        
        logger.info(f"Added inline policy: {policy_config['policyName']}")
        return role_arn
        
    except ClientError as e:
        if e.response['Error']['Code'] == 'EntityAlreadyExists':
            logger.info(f"Role {role_name} already exists")
            # Get existing role ARN
            response = iam_client.get_role(RoleName=role_name)
            return response['Role']['Arn']
        else:
            logger.error(f"Error creating role: {e}")
            return None

def create_bedrock_agent(bedrock_client, config, service_role_arn):
    """Create Bedrock agent with specified configuration."""
    try:
        response = bedrock_client.create_agent(
            agentName=config['agentName'],
            description=config['description'],
            foundationModel=config['foundationModel'],
            instruction=config['instructions'],
            idleSessionTTLInSeconds=config['idleSessionTTLInSeconds'],
            agentResourceRoleArn=service_role_arn
        )
        
        agent_id = response['agent']['agentId']
        logger.info(f"Created Bedrock agent with ID: {agent_id}")
        return agent_id
        
    except ClientError as e:
        logger.error(f"Error creating Bedrock agent: {e}")
        return None

def load_api_schema(schema_file):
    """Load OpenAPI schema from YAML file."""
    try:
        with open(schema_file, 'r') as f:
            return f.read()
    except FileNotFoundError:
        logger.error(f"Schema file {schema_file} not found")
        return None
    except Exception as e:
        logger.error(f"Error reading schema file: {e}")
        return None

def get_lambda_function_arn(lambda_client, function_name):
    """Get Lambda function ARN."""
    try:
        response = lambda_client.get_function(FunctionName=function_name)
        return response['Configuration']['FunctionArn']
    except ClientError as e:
        logger.error(f"Error getting Lambda function ARN: {e}")
        return None

def create_action_group(bedrock_client, agent_id, action_group_config, lambda_arn):
    """Create action group for the Bedrock agent."""
    try:
        # Load API schema
        schema_content = load_api_schema(action_group_config['apiSchema']['payload'])
        if not schema_content:
            logger.error("Failed to load API schema")
            return None
        
        # Update executor config with actual Lambda ARN
        executor_config = {
            'lambda': lambda_arn
        }
        
        response = bedrock_client.create_agent_action_group(
            agentId=agent_id,
            agentVersion='DRAFT',
            actionGroupName=action_group_config['actionGroupName'],
            description=action_group_config['description'],
            actionGroupExecutor=executor_config,
            apiSchema={
                'payload': schema_content
            },
            actionGroupState=action_group_config['actionGroupState']
        )
        
        action_group_id = response['agentActionGroup']['actionGroupId']
        logger.info(f"Created action group '{action_group_config['actionGroupName']}' with ID: {action_group_id}")
        return action_group_id
        
    except ClientError as e:
        if e.response['Error']['Code'] == 'ConflictException':
            logger.info(f"Action group '{action_group_config['actionGroupName']}' already exists")
            return "existing"
        else:
            logger.error(f"Error creating action group: {e}")
            return None

def check_permissions():
    """Check if the user has the required AWS permissions."""
    print("Checking AWS permissions...")
    
    required_policies = [
        "AmazonBedrockFullAccess",
        "AWSLambda_FullAccess", 
        "IAMFullAccess"
    ]
    
    print("Required managed policies:")
    for policy in required_policies:
        print(f"  - {policy}")
    
    print()
    print("Note: This script assumes you have the required permissions.")
    print("If you encounter permission errors, please ensure your AWS account")
    print("has the managed policies listed above attached to your user/role.")
    print()

def main():
    """Main setup function."""
    print("=== Bedrock Agent Setup Script ===")
    print()
    
    # Check permissions
    check_permissions()
    
    # Load configuration
    config = load_agent_config()
    if not config:
        print("Failed to load configuration. Exiting.")
        return
    
    print(f"Setting up agent: {config['agentName']}")
    print(f"Description: {config['description']}")
    print(f"Foundation Model: {config['foundationModel']}")
    print()
    
    try:
        # Initialize AWS clients
        iam_client = boto3.client('iam')
        bedrock_client = boto3.client('bedrock-agent')
        lambda_client = boto3.client('lambda')
        
        # Create service role
        print("Creating IAM service role...")
        service_role_arn = create_service_role(iam_client, config['serviceRole'])
        if not service_role_arn:
            print("Failed to create service role. Exiting.")
            return
        
        print(f"Service role ARN: {service_role_arn}")
        print()
        
        # Wait a moment for role to propagate
        import time
        print("Waiting for IAM role to propagate...")
        time.sleep(10)
        
        # Create Bedrock agent
        print("Creating Bedrock agent...")
        agent_id = create_bedrock_agent(bedrock_client, config, service_role_arn)
        if not agent_id:
            print("Failed to create Bedrock agent. Exiting.")
            return
        
        # Create action groups if configured
        if 'actionGroups' in config:
            print("Creating action groups...")
            
            # Get Lambda function ARN
            lambda_function_name = "DateTimeFunction"
            print(f"Getting Lambda function ARN for: {lambda_function_name}")
            lambda_arn = get_lambda_function_arn(lambda_client, lambda_function_name)
            if not lambda_arn:
                print(f"Warning: Could not get Lambda function ARN for {lambda_function_name}")
                print("Action groups will not be created. Please ensure the Lambda function exists.")
            else:
                print(f"Lambda ARN: {lambda_arn}")
                
                for action_group_config in config['actionGroups']:
                    print(f"Creating action group: {action_group_config['actionGroupName']}")
                    action_group_id = create_action_group(bedrock_client, agent_id, action_group_config, lambda_arn)
                    if action_group_id and action_group_id != "existing":
                        print(f"✓ Action group created with ID: {action_group_id}")
                    elif action_group_id == "existing":
                        print(f"✓ Action group already exists")
                    else:
                        print(f"✗ Failed to create action group: {action_group_config['actionGroupName']}")
        
        print()
        print("=== Setup Complete ===")
        print(f"Agent ID: {agent_id}")
        print(f"Service Role ARN: {service_role_arn}")
        print()
        print("Next steps:")
        print("1. Go to the Amazon Bedrock console")
        print("2. Navigate to Agents section")
        print(f"3. Find your agent: {config['agentName']}")
        print("4. Test the agent with queries like 'What time is it?' or 'What's today's date?'")
        print("5. Create an alias for production deployment")
        
    except Exception as e:
        logger.error(f"Setup failed: {e}")
        print(f"Setup failed: {e}")

if __name__ == "__main__":
    main()