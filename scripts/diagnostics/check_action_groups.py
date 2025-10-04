#!/usr/bin/env python3
"""
Check and configure action groups for the Bedrock agent.
"""

import boto3
import json
from botocore.exceptions import ClientError


def check_action_groups(agent_id, agent_version='DRAFT'):
    """Check action groups for the agent."""
    bedrock_client = boto3.client('bedrock-agent', region_name='us-east-1')
    
    print(f"🔍 Checking Action Groups")
    print(f"Agent ID: {agent_id}")
    print(f"Agent Version: {agent_version}")
    print("=" * 40)
    
    try:
        response = bedrock_client.list_agent_action_groups(
            agentId=agent_id,
            agentVersion=agent_version
        )
        
        action_groups = response.get('actionGroupSummaries', [])
        
        if action_groups:
            print(f"✅ Found {len(action_groups)} action group(s):")
            
            for ag in action_groups:
                print(f"   • {ag['actionGroupName']} ({ag['actionGroupId']})")
                print(f"     Status: {ag['actionGroupState']}")
                
                # Get detailed info
                try:
                    detail_response = bedrock_client.get_agent_action_group(
                        agentId=agent_id,
                        agentVersion=agent_version,
                        actionGroupId=ag['actionGroupId']
                    )
                    
                    ag_detail = detail_response['agentActionGroup']
                    
                    if 'actionGroupExecutor' in ag_detail:
                        executor = ag_detail['actionGroupExecutor']
                        if 'lambda' in executor:
                            print(f"     Lambda: {executor['lambda']}")
                        else:
                            print(f"     Executor: {executor}")
                    
                    if 'apiSchema' in ag_detail:
                        schema = ag_detail['apiSchema']
                        if 'payload' in schema:
                            print(f"     Schema: {len(schema['payload'])} bytes")
                        elif 's3' in schema:
                            print(f"     Schema S3: {schema['s3']}")
                    
                except Exception as e:
                    print(f"     ❌ Error getting details: {e}")
            
            return True
        else:
            print("❌ No action groups found!")
            print("💡 The agent needs action groups to invoke Lambda functions")
            return False
            
    except ClientError as e:
        print(f"❌ Error checking action groups: {e}")
        return False


def create_datetime_action_group(agent_id, agent_version='DRAFT'):
    """Create the DateTime action group for the agent."""
    bedrock_client = boto3.client('bedrock-agent', region_name='us-east-1')
    lambda_client = boto3.client('lambda', region_name='us-east-1')
    
    print(f"\n🔧 Creating DateTime Action Group")
    print("=" * 35)
    
    # Get Lambda function ARN
    try:
        lambda_response = lambda_client.get_function(FunctionName='DateTimeFunction')
        lambda_arn = lambda_response['Configuration']['FunctionArn']
        print(f"✓ Lambda ARN: {lambda_arn}")
    except Exception as e:
        print(f"❌ Error getting Lambda ARN: {e}")
        return False
    
    # Define the OpenAPI schema for the action group
    openapi_schema = {
        "openapi": "3.0.0",
        "info": {
            "title": "DateTime API",
            "version": "1.0.0",
            "description": "API for getting current date and time information"
        },
        "paths": {
            "/get-current-date-and-time": {
                "get": {
                    "summary": "Get current date and time",
                    "description": "Returns the current date and time in UTC timezone",
                    "operationId": "getCurrentDateTime",
                    "responses": {
                        "200": {
                            "description": "Current date and time",
                            "content": {
                                "application/json": {
                                    "schema": {
                                        "type": "object",
                                        "properties": {
                                            "date": {
                                                "type": "string",
                                                "description": "Current date in YYYY-MM-DD format"
                                            },
                                            "time": {
                                                "type": "string", 
                                                "description": "Current time in HH:MM:SS format"
                                            }
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
            }
        }
    }
    
    try:
        response = bedrock_client.create_agent_action_group(
            agentId=agent_id,
            agentVersion=agent_version,
            actionGroupName='DateTimeActions',
            description='Action group for getting current date and time',
            actionGroupExecutor={
                'lambda': lambda_arn
            },
            apiSchema={
                'payload': json.dumps(openapi_schema)
            },
            actionGroupState='ENABLED'
        )
        
        action_group_id = response['agentActionGroup']['actionGroupId']
        print(f"✅ Created action group: {action_group_id}")
        
        return action_group_id
        
    except ClientError as e:
        error_code = e.response['Error']['Code']
        error_message = e.response['Error']['Message']
        print(f"❌ Error creating action group [{error_code}]: {error_message}")
        
        if 'already exists' in error_message.lower():
            print("💡 Action group already exists, this is okay")
            return True
        
        return False


def prepare_agent(agent_id):
    """Prepare the agent after adding action groups."""
    bedrock_client = boto3.client('bedrock-agent', region_name='us-east-1')
    
    print(f"\n🔄 Preparing Agent")
    print("=" * 20)
    
    try:
        response = bedrock_client.prepare_agent(agentId=agent_id)
        
        print(f"✅ Agent preparation initiated")
        print(f"   Status: {response['agentStatus']}")
        print(f"   Version: {response['agentVersion']}")
        
        return True
        
    except ClientError as e:
        print(f"❌ Error preparing agent: {e}")
        return False


def main():
    """Main function."""
    agent_id = "ZJV0LDMR4Q"
    
    print("🔧 Action Groups Configuration")
    print("=" * 35)
    
    # Check current action groups
    has_action_groups = check_action_groups(agent_id)
    
    if not has_action_groups:
        print("\n💡 Creating DateTime action group...")
        
        # Create the action group
        success = create_datetime_action_group(agent_id)
        
        if success:
            # Prepare the agent
            prepare_success = prepare_agent(agent_id)
            
            if prepare_success:
                print(f"\n🎉 Action group configuration complete!")
                print(f"✅ DateTime action group created and agent prepared")
                print(f"\n⏳ Wait 30-60 seconds for preparation to complete, then test the agent")
            else:
                print(f"\n❌ Failed to prepare agent")
        else:
            print(f"\n❌ Failed to create action group")
    else:
        print(f"\n✅ Action groups already configured")


if __name__ == "__main__":
    main()