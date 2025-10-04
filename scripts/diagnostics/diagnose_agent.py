#!/usr/bin/env python3
"""
Comprehensive diagnosis of Bedrock agent configuration.
"""

import boto3
import json
from botocore.exceptions import ClientError


def diagnose_agent_configuration(agent_id):
    """Diagnose the complete agent configuration."""
    bedrock_client = boto3.client('bedrock-agent', region_name='us-east-1')
    
    print(f"🔍 Diagnosing Agent Configuration")
    print(f"Agent ID: {agent_id}")
    print("=" * 50)
    
    try:
        # Get agent details
        print("1. Getting agent details...")
        agent_response = bedrock_client.get_agent(agentId=agent_id)
        agent = agent_response['agent']
        
        print(f"   ✓ Agent Name: {agent['agentName']}")
        print(f"   ✓ Status: {agent['agentStatus']}")
        print(f"   ✓ Foundation Model: {agent['foundationModel']}")
        print(f"   ✓ Service Role: {agent.get('agentResourceRoleArn', 'Not set')}")
        
        # Get agent aliases
        print("\n2. Getting agent aliases...")
        aliases_response = bedrock_client.list_agent_aliases(agentId=agent_id)
        aliases = aliases_response.get('agentAliasSummaries', [])
        
        for alias in aliases:
            print(f"   ✓ Alias: {alias['agentAliasName']} ({alias['agentAliasId']}) - {alias['agentAliasStatus']}")
        
        # Get action groups
        print("\n3. Getting action groups...")
        try:
            action_groups_response = bedrock_client.list_agent_action_groups(agentId=agent_id)
            action_groups = action_groups_response.get('actionGroupSummaries', [])
            
            if action_groups:
                for ag in action_groups:
                    print(f"   ✓ Action Group: {ag['actionGroupName']} ({ag['actionGroupId']}) - {ag['actionGroupState']}")
                    
                    # Get detailed action group info
                    try:
                        ag_detail = bedrock_client.get_agent_action_group(
                            agentId=agent_id,
                            actionGroupId=ag['actionGroupId']
                        )
                        ag_info = ag_detail['agentActionGroup']
                        
                        print(f"      • Description: {ag_info.get('description', 'N/A')}")
                        
                        # Check Lambda configuration
                        if 'actionGroupExecutor' in ag_info:
                            executor = ag_info['actionGroupExecutor']
                            if 'lambda' in executor:
                                lambda_arn = executor['lambda']
                                print(f"      • Lambda Function: {lambda_arn}")
                            else:
                                print(f"      • Executor: {executor}")
                        
                        # Check API schema
                        if 'apiSchema' in ag_info:
                            schema = ag_info['apiSchema']
                            if 'payload' in schema:
                                print(f"      • API Schema: {len(schema['payload'])} bytes")
                            elif 's3' in schema:
                                print(f"      • API Schema S3: {schema['s3']}")
                        
                    except Exception as e:
                        print(f"      ❌ Error getting action group details: {e}")
            else:
                print("   ❌ No action groups found!")
                print("   💡 This is likely the issue - agent needs action groups to function")
                
        except Exception as e:
            print(f"   ❌ Error getting action groups: {e}")
        
        # Get agent versions
        print("\n4. Getting agent versions...")
        try:
            versions_response = bedrock_client.list_agent_versions(agentId=agent_id)
            versions = versions_response.get('agentVersionSummaries', [])
            
            for version in versions:
                print(f"   ✓ Version: {version['agentVersion']} - {version['agentStatus']}")
                
        except Exception as e:
            print(f"   ❌ Error getting versions: {e}")
        
        return True
        
    except ClientError as e:
        print(f"❌ Error diagnosing agent: {e}")
        return False


def check_lambda_function():
    """Check the Lambda function configuration."""
    lambda_client = boto3.client('lambda', region_name='us-east-1')
    
    print(f"\n🔍 Checking Lambda Function")
    print("=" * 30)
    
    function_name = 'DateTimeFunction'
    
    try:
        # Get function details
        response = lambda_client.get_function(FunctionName=function_name)
        config = response['Configuration']
        
        print(f"✓ Function Name: {config['FunctionName']}")
        print(f"✓ Runtime: {config['Runtime']}")
        print(f"✓ Status: {config['State']}")
        print(f"✓ ARN: {config['FunctionArn']}")
        
        # Check resource policy
        try:
            policy_response = lambda_client.get_policy(FunctionName=function_name)
            policy = json.loads(policy_response['Policy'])
            
            print(f"✓ Resource Policy: {len(policy.get('Statement', []))} statements")
            
            # Check for Bedrock permission
            bedrock_permission = False
            for statement in policy.get('Statement', []):
                principal = statement.get('Principal', {})
                if (isinstance(principal, dict) and 
                    principal.get('Service') == 'bedrock.amazonaws.com'):
                    bedrock_permission = True
                    print(f"✓ Bedrock Permission: Found")
                    break
            
            if not bedrock_permission:
                print(f"❌ Bedrock Permission: Not found")
                
        except ClientError as e:
            if e.response['Error']['Code'] == 'ResourceNotFoundException':
                print(f"❌ Resource Policy: Not found")
            else:
                print(f"❌ Resource Policy Error: {e}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error checking Lambda function: {e}")
        return False


def main():
    """Main diagnosis function."""
    print("🏥 Bedrock Agent Comprehensive Diagnosis")
    print("=" * 50)
    
    agent_id = "ZJV0LDMR4Q"
    
    # Diagnose agent
    agent_ok = diagnose_agent_configuration(agent_id)
    
    # Check Lambda function
    lambda_ok = check_lambda_function()
    
    print(f"\n📊 Diagnosis Summary")
    print("=" * 20)
    print(f"Agent Configuration: {'✅ OK' if agent_ok else '❌ Issues'}")
    print(f"Lambda Function: {'✅ OK' if lambda_ok else '❌ Issues'}")
    
    print(f"\n💡 Recommendations:")
    print("1. Ensure agent has action groups configured")
    print("2. Verify action groups reference the correct Lambda function")
    print("3. Check that agent is in PREPARED state")
    print("4. Confirm Lambda resource policy allows Bedrock access")


if __name__ == "__main__":
    main()