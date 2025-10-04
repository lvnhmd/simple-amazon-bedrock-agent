#!/usr/bin/env python3
"""
Action Group Management Script for Bedrock Agent.
This script provides functionality to create, update, and manage action groups.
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
        
        # Update Lambda ARN in config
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

def list_action_groups(bedrock_client, agent_id):
    """List all action groups for an agent."""
    try:
        response = bedrock_client.list_agent_action_groups(
            agentId=agent_id,
            agentVersion='DRAFT'
        )
        
        action_groups = response.get('actionGroupSummaries', [])
        logger.info(f"Found {len(action_groups)} action groups")
        
        for ag in action_groups:
            print(f"- {ag['actionGroupName']} (ID: {ag['actionGroupId']}, State: {ag['actionGroupState']})")
        
        return action_groups
        
    except ClientError as e:
        logger.error(f"Error listing action groups: {e}")
        return []

def main():
    """Main function for action group management."""
    print("=== Bedrock Agent Action Group Management ===")
    print()
    
    # Load configuration
    config = load_agent_config()
    if not config:
        print("Failed to load configuration. Exiting.")
        return
    
    # Get agent ID from user
    agent_id = input("Enter the Bedrock Agent ID: ").strip()
    if not agent_id:
        print("Agent ID is required. Exiting.")
        return
    
    try:
        # Initialize AWS clients
        bedrock_client = boto3.client('bedrock-agent')
        lambda_client = boto3.client('lambda')
        
        # Get Lambda function ARN
        lambda_function_name = "DateTimeFunction"
        print(f"Getting Lambda function ARN for: {lambda_function_name}")
        lambda_arn = get_lambda_function_arn(lambda_client, lambda_function_name)
        if not lambda_arn:
            print(f"Failed to get Lambda function ARN for {lambda_function_name}")
            return
        
        print(f"Lambda ARN: {lambda_arn}")
        print()
        
        # List existing action groups
        print("Current action groups:")
        existing_groups = list_action_groups(bedrock_client, agent_id)
        print()
        
        # Create action groups from config
        if 'actionGroups' in config:
            print("Creating/updating action groups from configuration...")
            for action_group_config in config['actionGroups']:
                print(f"Processing action group: {action_group_config['actionGroupName']}")
                action_group_id = create_action_group(bedrock_client, agent_id, action_group_config, lambda_arn)
                if action_group_id and action_group_id != "existing":
                    print(f"✓ Action group created with ID: {action_group_id}")
                elif action_group_id == "existing":
                    print(f"✓ Action group already exists")
                else:
                    print(f"✗ Failed to create action group")
                print()
        
        print("=== Action Group Management Complete ===")
        print()
        print("Next steps:")
        print("1. Go to the Amazon Bedrock console")
        print("2. Navigate to Agents section")
        print(f"3. Find your agent (ID: {agent_id})")
        print("4. Verify the action groups are properly configured")
        print("5. Test the agent functionality")
        
    except Exception as e:
        logger.error(f"Action group management failed: {e}")
        print(f"Action group management failed: {e}")

if __name__ == "__main__":
    main()