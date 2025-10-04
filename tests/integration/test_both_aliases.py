#!/usr/bin/env python3
"""
Test both agent aliases to see if one works.
"""

import boto3
from botocore.exceptions import ClientError


def test_agent_alias(agent_id, alias_id, alias_name):
    """Test a specific agent alias."""
    
    print(f"\n🧪 Testing Alias: {alias_name} ({alias_id})")
    print("=" * 50)
    
    runtime_client = boto3.client('bedrock-agent-runtime', region_name='us-east-1')
    
    test_query = "What time is it?"
    
    try:
        response = runtime_client.invoke_agent(
            agentId=agent_id,
            agentAliasId=alias_id,
            sessionId=f'test-{alias_id}',
            inputText=test_query,
            enableTrace=True
        )
        
        # Process response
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
        
        print(f"✅ SUCCESS!")
        print(f"Query: {test_query}")
        print(f"Response: {full_response}")
        print(f"Trace entries: {trace_count}")
        
        return True
        
    except ClientError as e:
        error_code = e.response['Error']['Code']
        error_message = e.response['Error']['Message']
        
        print(f"❌ FAILED [{error_code}]: {error_message}")
        
        return False
    
    except Exception as e:
        print(f"❌ UNEXPECTED ERROR: {e}")
        return False


def get_agent_aliases(agent_id):
    """Get all aliases for the agent."""
    
    bedrock_client = boto3.client('bedrock-agent', region_name='us-east-1')
    
    try:
        response = bedrock_client.list_agent_aliases(agentId=agent_id)
        return response.get('agentAliasSummaries', [])
    except Exception as e:
        print(f"Error getting aliases: {e}")
        return []


def main():
    """Test all available aliases."""
    
    print("🔍 Testing All Agent Aliases")
    print("=" * 30)
    
    agent_id = "ZJV0LDMR4Q"
    
    # Get all aliases
    aliases = get_agent_aliases(agent_id)
    
    if not aliases:
        print("❌ No aliases found")
        return
    
    print(f"Found {len(aliases)} aliases:")
    for alias in aliases:
        print(f"  • {alias['agentAliasName']} ({alias['agentAliasId']}) - {alias['agentAliasStatus']}")
    
    # Test each alias
    success_count = 0
    
    for alias in aliases:
        if alias['agentAliasStatus'] == 'PREPARED':
            success = test_agent_alias(
                agent_id, 
                alias['agentAliasId'], 
                alias['agentAliasName']
            )
            if success:
                success_count += 1
        else:
            print(f"\n⏭️  Skipping {alias['agentAliasName']} - Status: {alias['agentAliasStatus']}")
    
    # Summary
    print(f"\n📊 Test Results")
    print("=" * 15)
    print(f"Aliases tested: {len([a for a in aliases if a['agentAliasStatus'] == 'PREPARED'])}")
    print(f"Successful: {success_count}")
    
    if success_count > 0:
        print(f"\n🎉 At least one alias is working!")
        print("Use the successful alias for your applications.")
    else:
        print(f"\n❌ No aliases are working.")
        print("There may be a deeper configuration issue.")


if __name__ == "__main__":
    main()