#!/usr/bin/env python3
"""
Test the existing Bedrock agent to verify it's working properly.
"""

import boto3
import json
import time
from botocore.exceptions import ClientError


def get_agent_aliases(agent_id):
    """Get all aliases for the agent."""
    bedrock_client = boto3.client('bedrock-agent', region_name='us-east-1')
    
    try:
        response = bedrock_client.list_agent_aliases(agentId=agent_id)
        return response.get('agentAliasSummaries', [])
    except ClientError as e:
        print(f"Error getting aliases: {e}")
        return []


def test_agent_invocation(agent_id, agent_alias_id):
    """Test invoking the agent with a simple query."""
    runtime_client = boto3.client('bedrock-agent-runtime', region_name='us-east-1')
    
    test_queries = [
        "What time is it?",
        "Can you tell me today's date?",
        "What's the current date and time in UTC?"
    ]
    
    print(f"🧪 Testing Agent Invocation")
    print(f"Agent ID: {agent_id}")
    print(f"Alias ID: {agent_alias_id}")
    print("=" * 50)
    
    for i, query in enumerate(test_queries, 1):
        print(f"\n{i}. Query: {query}")
        
        try:
            response = runtime_client.invoke_agent(
                agentId=agent_id,
                agentAliasId=agent_alias_id,
                sessionId=f'test-session-{i}',
                inputText=query,
                enableTrace=True
            )
            
            # Process streaming response
            full_response = ''
            trace_count = 0
            
            if 'completion' in response:
                for event in response['completion']:
                    if 'chunk' in event:
                        chunk = event['chunk']
                        if 'bytes' in chunk:
                            content = chunk['bytes'].decode('utf-8')
                            full_response += content
                    elif 'trace' in event:
                        trace_count += 1
            
            print(f"   ✅ Response: {full_response}")
            print(f"   📊 Trace entries: {trace_count}")
            
        except ClientError as e:
            error_code = e.response['Error']['Code']
            error_message = e.response['Error']['Message']
            print(f"   ❌ Error [{error_code}]: {error_message}")
            
            if error_code == 'ResourceNotFoundException':
                print("   💡 The agent or alias might not exist or be prepared")
            elif error_code == 'AccessDeniedException':
                print("   💡 Check IAM permissions for bedrock:InvokeAgent")
            
            return False
        
        except Exception as e:
            print(f"   ❌ Unexpected error: {e}")
            return False
    
    return True


def main():
    """Main test function."""
    print("🔍 Testing Existing Bedrock Agent")
    print("=" * 40)
    
    # Known agent ID from verification
    agent_id = "ZJV0LDMR4Q"
    
    # Get agent aliases
    print("📋 Getting agent aliases...")
    aliases = get_agent_aliases(agent_id)
    
    if not aliases:
        print("❌ No aliases found for the agent")
        print("💡 You may need to create an agent alias first")
        return
    
    print(f"✅ Found {len(aliases)} alias(es):")
    for alias in aliases:
        alias_id = alias['agentAliasId']
        alias_name = alias['agentAliasName']
        status = alias['agentAliasStatus']
        print(f"   - {alias_name} ({alias_id}): {status}")
    
    # Use the first prepared alias for testing
    test_alias = None
    for alias in aliases:
        if alias['agentAliasStatus'] == 'PREPARED':
            test_alias = alias
            break
    
    if not test_alias:
        print("❌ No prepared aliases found")
        print("💡 Wait for alias preparation to complete or create a new alias")
        return
    
    # Test the agent
    success = test_agent_invocation(agent_id, test_alias['agentAliasId'])
    
    if success:
        print("\n🎉 Agent testing completed successfully!")
        print("✅ The DateTimeAgent is working properly")
    else:
        print("\n❌ Agent testing failed")
        print("💡 Check the error messages above for troubleshooting")


if __name__ == "__main__":
    main()