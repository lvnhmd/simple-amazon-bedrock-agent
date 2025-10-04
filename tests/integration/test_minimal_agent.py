#!/usr/bin/env python3
"""
Test creating a minimal agent to isolate the issue.
"""

import boto3
import json
import time
from botocore.exceptions import ClientError


def test_minimal_agent():
    """Create and test a minimal agent to isolate the issue."""
    
    bedrock_client = boto3.client('bedrock-agent', region_name='us-east-1')
    
    # Get account info
    sts_client = boto3.client('sts')
    account_id = sts_client.get_caller_identity()['Account']
    
    print("🧪 Testing Minimal Agent Creation")
    print("=" * 35)
    
    # Check if we can create a simple agent without action groups
    agent_name = "TestMinimalAgent"
    
    try:
        # Try to create a minimal agent
        response = bedrock_client.create_agent(
            agentName=agent_name,
            description="Minimal test agent",
            foundationModel="anthropic.claude-3-haiku-20240307-v1:0",
            instruction="You are a helpful assistant. Just respond to user queries directly without using any functions.",
            agentResourceRoleArn=f"arn:aws:iam::{account_id}:role/AmazonBedrockExecutionRoleForAgents_DateTimeAgent"
        )
        
        test_agent_id = response['agent']['agentId']
        print(f"✅ Created minimal agent: {test_agent_id}")
        
        # Prepare the agent
        print("🔄 Preparing agent...")
        bedrock_client.prepare_agent(agentId=test_agent_id)
        
        # Wait for preparation
        time.sleep(10)
        
        # Create alias
        print("🔄 Creating alias...")
        alias_response = bedrock_client.create_agent_alias(
            agentId=test_agent_id,
            agentAliasName="TestAlias",
            description="Test alias"
        )
        
        test_alias_id = alias_response['agentAlias']['agentAliasId']
        print(f"✅ Created alias: {test_alias_id}")
        
        # Wait for alias preparation
        time.sleep(10)
        
        # Test invocation
        print("🧪 Testing minimal agent invocation...")
        runtime_client = boto3.client('bedrock-agent-runtime', region_name='us-east-1')
        
        response = runtime_client.invoke_agent(
            agentId=test_agent_id,
            agentAliasId=test_alias_id,
            sessionId='minimal-test',
            inputText='Hello, can you help me?'
        )
        
        print("✅ Minimal agent works!")
        
        # Process response
        if 'completion' in response:
            full_response = ''
            for event in response['completion']:
                if 'chunk' in event:
                    chunk = event['chunk']
                    if 'bytes' in chunk:
                        content = chunk['bytes'].decode('utf-8')
                        full_response += content
            
            print(f"📝 Response: {full_response[:100]}...")
        
        # Cleanup
        print("🧹 Cleaning up test agent...")
        try:
            bedrock_client.delete_agent_alias(agentId=test_agent_id, agentAliasId=test_alias_id)
            bedrock_client.delete_agent(agentId=test_agent_id)
            print("✅ Cleanup complete")
        except:
            print("⚠️  Manual cleanup may be needed")
        
        return True
        
    except ClientError as e:
        error_code = e.response['Error']['Code']
        error_message = e.response['Error']['Message']
        print(f"❌ Minimal agent test failed: {error_code}")
        print(f"   Message: {error_message}")
        
        if error_code == 'AccessDeniedException':
            print("   → This suggests a fundamental permission issue with your AWS user/role")
            print("   → Check if you have bedrock:CreateAgent, bedrock:InvokeAgent permissions")
        
        return False
    
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False


if __name__ == "__main__":
    success = test_minimal_agent()
    if not success:
        print("\n💡 The issue appears to be with basic Bedrock permissions.")
        print("   Contact your AWS administrator to ensure you have:")
        print("   - bedrock:CreateAgent")
        print("   - bedrock:InvokeAgent") 
        print("   - bedrock:PrepareAgent")
        print("   - bedrock:CreateAgentAlias")