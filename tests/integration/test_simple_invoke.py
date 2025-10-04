#!/usr/bin/env python3
"""
Simple test to isolate the invoke agent issue.
"""

import boto3
import time
from botocore.exceptions import ClientError


def test_simple_invoke():
    """Test the simplest possible agent invocation."""
    
    print("🧪 Simple Agent Invoke Test")
    print("=" * 30)
    
    runtime_client = boto3.client('bedrock-agent-runtime', region_name='us-east-1')
    
    agent_id = "ZJV0LDMR4Q"
    agent_alias_id = "IMDU1A1ZRK"  # TestAlias
    
    print(f"Agent ID: {agent_id}")
    print(f"Alias ID: {agent_alias_id}")
    print()
    
    try:
        print("Making invoke_agent call...")
        
        response = runtime_client.invoke_agent(
            agentId=agent_id,
            agentAliasId=agent_alias_id,
            sessionId='simple-test',
            inputText='Hello'
        )
        
        print("✅ invoke_agent call succeeded!")
        print(f"Response type: {type(response)}")
        print(f"Response keys: {list(response.keys())}")
        
        # Try to access the completion without iterating
        if 'completion' in response:
            completion = response['completion']
            print(f"Completion type: {type(completion)}")
            
            # Try to get the first event without full iteration
            try:
                first_event = next(iter(completion))
                print(f"✅ Got first event: {type(first_event)}")
                print(f"Event keys: {list(first_event.keys()) if isinstance(first_event, dict) else 'Not a dict'}")
                
                return True
                
            except Exception as iter_error:
                print(f"❌ Error getting first event: {iter_error}")
                print(f"Error type: {type(iter_error)}")
                
                # Check if it's the same access denied error
                if 'accessDeniedException' in str(iter_error):
                    print("💡 The access denied error occurs when accessing the stream, not the initial call")
                
                return False
        else:
            print("❌ No completion in response")
            return False
            
    except ClientError as e:
        error_code = e.response['Error']['Code']
        error_message = e.response['Error']['Message']
        
        print(f"❌ invoke_agent call failed:")
        print(f"   Error Code: {error_code}")
        print(f"   Message: {error_message}")
        
        return False
    
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        print(f"Error type: {type(e)}")
        return False


def wait_and_retry():
    """Wait for permissions to propagate and retry."""
    
    print(f"\n⏳ Waiting for IAM permissions to propagate...")
    
    for i in range(3):
        print(f"Attempt {i+1}/3 (waiting 30 seconds between attempts)")
        
        if i > 0:
            time.sleep(30)
        
        success = test_simple_invoke()
        
        if success:
            print(f"\n🎉 SUCCESS on attempt {i+1}!")
            return True
        else:
            print(f"❌ Failed attempt {i+1}")
    
    print(f"\n❌ All attempts failed")
    return False


def main():
    """Main test function."""
    
    print("🔍 Simple Agent Invocation Test")
    print("=" * 35)
    print("Testing after adding AmazonBedrockFullAccess policy")
    print()
    
    # Try immediate test
    immediate_success = test_simple_invoke()
    
    if immediate_success:
        print(f"\n🎉 Agent is working immediately!")
    else:
        print(f"\n⏳ Immediate test failed, trying with delays for permission propagation...")
        delayed_success = wait_and_retry()
        
        if delayed_success:
            print(f"\n🎉 Agent is working after permission propagation!")
        else:
            print(f"\n❌ Agent still not working after multiple attempts")
            print(f"\n💡 This suggests the issue is not just IAM permission propagation")
            print(f"   The problem may be:")
            print(f"   1. A specific permission missing from AmazonBedrockFullAccess")
            print(f"   2. A service-side issue with the agent configuration")
            print(f"   3. A regional or account-specific limitation")


if __name__ == "__main__":
    main()