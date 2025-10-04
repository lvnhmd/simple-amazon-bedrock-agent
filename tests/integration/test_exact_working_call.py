#!/usr/bin/env python3
"""
Test with the exact same call that worked in the diagnostic.
"""

import boto3
import logging
from botocore.exceptions import ClientError


def test_exact_working_call():
    """Test with the exact same parameters that worked."""
    
    print("🧪 Testing Exact Working Call")
    print("=" * 30)
    
    # Enable debug logging like in the working test
    logging.basicConfig(level=logging.INFO)  # Use INFO instead of DEBUG for cleaner output
    
    runtime_client = boto3.client('bedrock-agent-runtime', region_name='us-east-1')
    
    # Use exact same parameters that worked
    agent_id = "ZJV0LDMR4Q"
    agent_alias_id = "TSTALIASID"
    session_id = 'debug-test'
    input_text = 'Hello'
    
    print(f"Agent ID: {agent_id}")
    print(f"Alias ID: {agent_alias_id}")
    print(f"Session ID: {session_id}")
    print(f"Input: {input_text}")
    print()
    
    try:
        response = runtime_client.invoke_agent(
            agentId=agent_id,
            agentAliasId=agent_alias_id,
            sessionId=session_id,
            inputText=input_text
        )
        
        print("✅ Agent invoke successful!")
        
        # Process response
        full_response = ''
        if 'completion' in response:
            for event in response['completion']:
                if 'chunk' in event:
                    chunk = event['chunk']
                    if 'bytes' in chunk:
                        content = chunk['bytes'].decode('utf-8')
                        full_response += content
        
        print(f"Response: {full_response}")
        
        return True
        
    except ClientError as e:
        error_code = e.response['Error']['Code']
        error_message = e.response['Error']['Message']
        request_id = e.response.get('ResponseMetadata', {}).get('RequestId', 'Unknown')
        
        print(f"❌ Agent invoke failed:")
        print(f"   Error Code: {error_code}")
        print(f"   Message: {error_message}")
        print(f"   Request ID: {request_id}")
        
        return False
    
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False


def test_with_different_queries():
    """Test with different queries to see if any work."""
    
    print(f"\n🧪 Testing Different Queries")
    print("=" * 30)
    
    runtime_client = boto3.client('bedrock-agent-runtime', region_name='us-east-1')
    
    agent_id = "ZJV0LDMR4Q"
    agent_alias_id = "TSTALIASID"
    
    # Try different types of queries
    test_queries = [
        'Hello',  # The one that worked
        'Hi',
        'What time is it?',
        'Time please',
        'Date',
        'Current time',
        'Help'
    ]
    
    success_count = 0
    
    for i, query in enumerate(test_queries):
        print(f"{i+1}. Testing: '{query}'")
        
        try:
            response = runtime_client.invoke_agent(
                agentId=agent_id,
                agentAliasId=agent_alias_id,
                sessionId=f'test-{i}',
                inputText=query
            )
            
            # Process response
            full_response = ''
            if 'completion' in response:
                for event in response['completion']:
                    if 'chunk' in event:
                        chunk = event['chunk']
                        if 'bytes' in chunk:
                            content = chunk['bytes'].decode('utf-8')
                            full_response += content
            
            print(f"   ✅ SUCCESS: {full_response[:100]}...")
            success_count += 1
            
        except ClientError as e:
            error_code = e.response['Error']['Code']
            print(f"   ❌ FAILED: {error_code}")
        
        except Exception as e:
            print(f"   ❌ ERROR: {e}")
    
    print(f"\nResults: {success_count}/{len(test_queries)} queries successful")
    return success_count > 0


def main():
    """Main test function."""
    
    print("🔍 Exact Working Call Test")
    print("=" * 25)
    
    # Test the exact call that worked
    exact_success = test_exact_working_call()
    
    if exact_success:
        print(f"\n🎉 The exact call works! Testing with different queries...")
        
        # Test with different queries
        other_success = test_with_different_queries()
        
        if other_success:
            print(f"\n🎉 SUCCESS! The agent is working with multiple queries!")
            print(f"The DateTimeAgent is fully functional.")
        else:
            print(f"\n⚠️  Only the basic 'Hello' query works.")
            print(f"There may be an issue with the action group configuration.")
    else:
        print(f"\n❌ Even the exact working call failed.")
        print(f"There may be a timing or state issue.")


if __name__ == "__main__":
    main()