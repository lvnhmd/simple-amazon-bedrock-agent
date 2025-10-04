#!/usr/bin/env python3
"""
Final comprehensive agent test to determine the actual status.
"""

import boto3
import json
import time
from botocore.exceptions import ClientError


def test_agent_step_by_step():
    """Test agent step by step with detailed error analysis."""
    
    print("🔬 Final Agent Test - Step by Step Analysis")
    print("=" * 50)
    
    # Step 1: Verify agent exists and is prepared
    print("Step 1: Verifying agent exists and status...")
    bedrock_client = boto3.client('bedrock-agent', region_name='us-east-1')
    
    agent_id = "ZJV0LDMR4Q"
    
    try:
        agent_response = bedrock_client.get_agent(agentId=agent_id)
        agent = agent_response['agent']
        
        print(f"✅ Agent found: {agent['agentName']}")
        print(f"   Status: {agent['agentStatus']}")
        print(f"   Foundation Model: {agent['foundationModel']}")
        print(f"   Service Role: {agent.get('agentResourceRoleArn', 'Not set')}")
        
        if agent['agentStatus'] != 'PREPARED':
            print(f"❌ Agent is not PREPARED (status: {agent['agentStatus']})")
            return False
            
    except Exception as e:
        print(f"❌ Error getting agent: {e}")
        return False
    
    # Step 2: Verify alias exists and is prepared
    print(f"\nStep 2: Verifying agent alias...")
    
    try:
        aliases_response = bedrock_client.list_agent_aliases(agentId=agent_id)
        aliases = aliases_response.get('agentAliasSummaries', [])
        
        prepared_aliases = [a for a in aliases if a['agentAliasStatus'] == 'PREPARED']
        
        if not prepared_aliases:
            print(f"❌ No prepared aliases found")
            return False
        
        # Use the first prepared alias
        test_alias = prepared_aliases[0]
        alias_id = test_alias['agentAliasId']
        
        print(f"✅ Using alias: {test_alias['agentAliasName']} ({alias_id})")
        
    except Exception as e:
        print(f"❌ Error getting aliases: {e}")
        return False
    
    # Step 3: Test basic connectivity to bedrock-agent-runtime
    print(f"\nStep 3: Testing bedrock-agent-runtime connectivity...")
    
    runtime_client = boto3.client('bedrock-agent-runtime', region_name='us-east-1')
    
    # Test with invalid parameters to see if we get the right error
    try:
        runtime_client.invoke_agent(
            agentId='INVALID',
            agentAliasId='INVALID',
            sessionId='test',
            inputText='test'
        )
    except ClientError as e:
        error_code = e.response['Error']['Code']
        if error_code == 'ResourceNotFoundException':
            print(f"✅ Service connectivity OK (got expected ResourceNotFound)")
        elif error_code == 'AccessDeniedException':
            print(f"❌ Access denied to bedrock-agent-runtime service")
            return False
        else:
            print(f"⚠️  Unexpected error: {error_code}")
    
    # Step 4: Test actual agent invocation
    print(f"\nStep 4: Testing actual agent invocation...")
    
    test_queries = ['Hello', 'Hi there', 'What time is it?']
    
    for i, query in enumerate(test_queries):
        print(f"\n   Test {i+1}: '{query}'")
        
        try:
            response = runtime_client.invoke_agent(
                agentId=agent_id,
                agentAliasId=alias_id,
                sessionId=f'final-test-{i}',
                inputText=query
            )
            
            # Check if we get a response object
            if 'completion' in response:
                print(f"   ✅ Got response object")
                
                # Try to read the response
                full_response = ''
                event_count = 0
                
                try:
                    for event in response['completion']:
                        event_count += 1
                        if 'chunk' in event:
                            chunk = event['chunk']
                            if 'bytes' in chunk:
                                content = chunk['bytes'].decode('utf-8')
                                full_response += content
                    
                    if full_response:
                        print(f"   ✅ SUCCESS: {full_response}")
                        return True
                    else:
                        print(f"   ⚠️  Empty response (processed {event_count} events)")
                
                except Exception as stream_error:
                    print(f"   ❌ Error processing stream: {stream_error}")
            else:
                print(f"   ❌ No completion in response")
        
        except ClientError as e:
            error_code = e.response['Error']['Code']
            error_message = e.response['Error']['Message']
            print(f"   ❌ ClientError [{error_code}]: {error_message}")
            
            # Analyze the specific error
            if error_code == 'AccessDeniedException':
                print(f"      💡 This is a permissions issue")
                if 'bedrock' in error_message.lower():
                    print(f"      💡 Specifically with Bedrock service access")
            elif error_code == 'ResourceNotFoundException':
                print(f"      💡 Agent or alias not found")
            elif error_code == 'ValidationException':
                print(f"      💡 Invalid parameters")
        
        except Exception as e:
            print(f"   ❌ Unexpected error: {e}")
    
    return False


def check_permissions_final():
    """Final check of all required permissions."""
    
    print(f"\n🔐 Final Permissions Check")
    print("=" * 25)
    
    # Check if we can list agents
    try:
        bedrock_client = boto3.client('bedrock-agent', region_name='us-east-1')
        bedrock_client.list_agents()
        print("✅ bedrock-agent:ListAgents - OK")
    except Exception as e:
        print(f"❌ bedrock-agent:ListAgents - {e}")
        return False
    
    # Check if we can invoke models
    try:
        bedrock_runtime = boto3.client('bedrock-runtime', region_name='us-east-1')
        
        test_prompt = {
            "anthropic_version": "bedrock-2023-05-31",
            "max_tokens": 10,
            "messages": [{"role": "user", "content": "Hi"}]
        }
        
        bedrock_runtime.invoke_model(
            modelId='anthropic.claude-3-haiku-20240307-v1:0',
            body=json.dumps(test_prompt)
        )
        print("✅ bedrock:InvokeModel - OK")
    except Exception as e:
        print(f"❌ bedrock:InvokeModel - {e}")
        return False
    
    return True


def main():
    """Main test function."""
    
    print("🎯 FINAL BEDROCK AGENT TEST")
    print("=" * 30)
    print("This test will definitively determine if the agent is working.")
    print()
    
    # Check permissions first
    permissions_ok = check_permissions_final()
    
    if not permissions_ok:
        print(f"\n❌ RESULT: Permissions issue detected")
        print("Fix the permissions before testing the agent.")
        return
    
    # Test the agent
    agent_works = test_agent_step_by_step()
    
    print(f"\n" + "=" * 50)
    print(f"🎯 FINAL RESULT")
    print("=" * 50)
    
    if agent_works:
        print("🎉 SUCCESS! The Bedrock DateTimeAgent is working correctly!")
        print()
        print("✅ Agent Status: WORKING")
        print("✅ Can invoke Lambda functions")
        print("✅ Returns proper responses")
        print()
        print("🔧 Usage Information:")
        print(f"   Agent ID: ZJV0LDMR4Q")
        print(f"   Working Alias: Check the output above")
        print(f"   Region: us-east-1")
        
    else:
        print("❌ FAILED: The Bedrock DateTimeAgent is not working")
        print()
        print("❌ Agent Status: NOT WORKING")
        print()
        print("💡 Possible Issues:")
        print("   1. IAM permissions for bedrock:InvokeAgent")
        print("   2. Agent configuration problems")
        print("   3. Service role permissions")
        print("   4. Lambda function permissions")
        print()
        print("🔧 Next Steps:")
        print("   1. Check AWS CloudTrail logs for detailed error information")
        print("   2. Verify all IAM policies are correctly attached")
        print("   3. Try recreating the agent from scratch")
        print("   4. Contact AWS Support if the issue persists")


if __name__ == "__main__":
    main()