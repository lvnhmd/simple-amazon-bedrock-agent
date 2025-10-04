#!/usr/bin/env python3
"""
Test if we can work around the streaming issue by using a different approach.
"""

import boto3
import json
from botocore.exceptions import ClientError


def test_with_different_parameters():
    """Test with different parameters to see if we can avoid the streaming issue."""
    
    print("🧪 Testing Different Parameter Combinations")
    print("=" * 45)
    
    runtime_client = boto3.client('bedrock-agent-runtime', region_name='us-east-1')
    
    agent_id = "ZJV0LDMR4Q"
    agent_alias_id = "IMDU1A1ZRK"
    
    # Try different parameter combinations
    test_cases = [
        {
            "name": "Basic call",
            "params": {
                "agentId": agent_id,
                "agentAliasId": agent_alias_id,
                "sessionId": "test-1",
                "inputText": "Hello"
            }
        },
        {
            "name": "With enableTrace=False",
            "params": {
                "agentId": agent_id,
                "agentAliasId": agent_alias_id,
                "sessionId": "test-2",
                "inputText": "Hello",
                "enableTrace": False
            }
        },
        {
            "name": "With enableTrace=True",
            "params": {
                "agentId": agent_id,
                "agentAliasId": agent_alias_id,
                "sessionId": "test-3",
                "inputText": "Hello",
                "enableTrace": True
            }
        },
        {
            "name": "Different query",
            "params": {
                "agentId": agent_id,
                "agentAliasId": agent_alias_id,
                "sessionId": "test-4",
                "inputText": "What time is it?"
            }
        }
    ]
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"\n{i}. {test_case['name']}")
        print(f"   Parameters: {test_case['params']}")
        
        try:
            response = runtime_client.invoke_agent(**test_case['params'])
            
            print(f"   ✅ Call succeeded")
            print(f"   Response keys: {list(response.keys())}")
            
            # Try to access completion metadata without iterating
            if 'completion' in response:
                completion = response['completion']
                print(f"   Completion type: {type(completion)}")
                
                # Check if we can get any metadata about the stream
                try:
                    # Try to access stream metadata without reading events
                    if hasattr(completion, '_raw_stream'):
                        print(f"   Has raw stream: True")
                    if hasattr(completion, '_event_generator'):
                        print(f"   Has event generator: True")
                    
                    # Try a very careful approach to reading just one event
                    print(f"   Attempting to read first event...")
                    
                    # Use a try-catch specifically for the event reading
                    try:
                        event_iter = iter(completion)
                        first_event = next(event_iter)
                        
                        print(f"   ✅ SUCCESS! Got first event: {type(first_event)}")
                        
                        if isinstance(first_event, dict):
                            print(f"   Event keys: {list(first_event.keys())}")
                            
                            # Try to extract content
                            if 'chunk' in first_event:
                                chunk = first_event['chunk']
                                if 'bytes' in chunk:
                                    content = chunk['bytes'].decode('utf-8')
                                    print(f"   Content: {content}")
                        
                        return True
                        
                    except Exception as stream_error:
                        print(f"   ❌ Stream error: {stream_error}")
                        print(f"   Error type: {type(stream_error)}")
                
                except Exception as access_error:
                    print(f"   ❌ Access error: {access_error}")
            
        except ClientError as e:
            error_code = e.response['Error']['Code']
            print(f"   ❌ Call failed: {error_code}")
        
        except Exception as e:
            print(f"   ❌ Unexpected error: {e}")
    
    return False


def check_bedrock_agent_runtime_permissions():
    """Check specific bedrock-agent-runtime permissions."""
    
    print(f"\n🔍 Checking Specific Permissions")
    print("=" * 35)
    
    # Check what permissions we actually have
    iam_client = boto3.client('iam')
    
    try:
        # Get the AmazonBedrockFullAccess policy document
        policy_response = iam_client.get_policy(
            PolicyArn='arn:aws:iam::aws:policy/AmazonBedrockFullAccess'
        )
        
        policy_version = policy_response['Policy']['DefaultVersionId']
        
        policy_version_response = iam_client.get_policy_version(
            PolicyArn='arn:aws:iam::aws:policy/AmazonBedrockFullAccess',
            VersionId=policy_version
        )
        
        policy_document = policy_version_response['PolicyVersion']['Document']
        
        print("AmazonBedrockFullAccess policy statements:")
        for i, statement in enumerate(policy_document.get('Statement', []), 1):
            print(f"  {i}. Effect: {statement.get('Effect')}")
            print(f"     Actions: {statement.get('Action', [])}")
            print(f"     Resources: {statement.get('Resource', [])}")
            print()
        
    except Exception as e:
        print(f"Error checking policy: {e}")


def main():
    """Main test function."""
    
    print("🔧 Non-Streaming Approach Test")
    print("=" * 30)
    print("Investigating the EventStream access denied issue")
    print()
    
    # Check permissions first
    check_bedrock_agent_runtime_permissions()
    
    # Test different approaches
    success = test_with_different_parameters()
    
    if success:
        print(f"\n🎉 Found a working approach!")
    else:
        print(f"\n❌ All approaches failed")
        print(f"\n💡 The issue appears to be specifically with EventStream processing")
        print(f"   This could be:")
        print(f"   1. A bug in the AWS SDK or service")
        print(f"   2. A missing permission not covered by AmazonBedrockFullAccess")
        print(f"   3. A regional or account-specific issue")
        print(f"   4. An issue with the agent's service role configuration")


if __name__ == "__main__":
    main()