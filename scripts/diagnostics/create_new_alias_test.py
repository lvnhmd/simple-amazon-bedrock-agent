#!/usr/bin/env python3
"""
Create a new agent alias and test it.
Sometimes the issue is with the specific alias configuration.
"""

import boto3
import time
from botocore.exceptions import ClientError


def create_new_agent_alias(agent_id):
    """Create a new agent alias."""
    
    print("🔧 Creating New Agent Alias")
    print("=" * 30)
    
    bedrock_client = boto3.client('bedrock-agent', region_name='us-east-1')
    
    # Create unique alias name with timestamp
    import datetime
    timestamp = datetime.datetime.now().strftime("%Y%m%d%H%M%S")
    alias_name = f'WorkingAlias-{timestamp}'
    
    try:
        response = bedrock_client.create_agent_alias(
            agentId=agent_id,
            agentAliasName=alias_name,
            description=f'New alias created to fix access issues - {timestamp}'
        )
        
        alias_id = response['agentAlias']['agentAliasId']
        status = response['agentAlias']['agentAliasStatus']
        
        print(f"✅ Created new alias: {alias_name}")
        print(f"   Alias ID: {alias_id}")
        print(f"   Status: {status}")
        
        return alias_id, alias_name
        
    except ClientError as e:
        print(f"❌ Error creating alias: {e}")
        return None, None


def wait_for_alias_preparation(agent_id, alias_id, max_wait_time=300):
    """Wait for alias preparation to complete."""
    
    print(f"\n⏳ Waiting for Alias Preparation")
    print("=" * 35)
    
    bedrock_client = boto3.client('bedrock-agent', region_name='us-east-1')
    
    start_time = time.time()
    
    while time.time() - start_time < max_wait_time:
        try:
            response = bedrock_client.get_agent_alias(
                agentId=agent_id,
                agentAliasId=alias_id
            )
            
            status = response['agentAlias']['agentAliasStatus']
            
            print(f"Current status: {status}")
            
            if status == 'PREPARED':
                print(f"✅ Alias preparation completed!")
                return True
            elif status == 'FAILED':
                print(f"❌ Alias preparation failed!")
                return False
            
            print(f"Waiting... (elapsed: {int(time.time() - start_time)}s)")
            time.sleep(10)
            
        except Exception as e:
            print(f"Error checking status: {e}")
            time.sleep(10)
    
    print(f"❌ Timeout waiting for alias preparation")
    return False


def test_new_alias(agent_id, alias_id, alias_name):
    """Test the new alias."""
    
    print(f"\n🧪 Testing New Alias")
    print("=" * 20)
    
    runtime_client = boto3.client('bedrock-agent-runtime', region_name='us-east-1')
    
    test_queries = [
        "Hello",
        "What time is it?",
        "Current date please"
    ]
    
    print(f"Testing alias: {alias_name} ({alias_id})")
    print()
    
    success_count = 0
    
    for i, query in enumerate(test_queries, 1):
        print(f"{i}. Query: '{query}'")
        
        try:
            response = runtime_client.invoke_agent(
                agentId=agent_id,
                agentAliasId=alias_id,
                sessionId=f'new-alias-test-{i}',
                inputText=query,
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
            
            if full_response:
                print(f"   ✅ SUCCESS: {full_response}")
                success_count += 1
            else:
                print(f"   ⚠️  No content (traces: {trace_count})")
            
        except ClientError as e:
            error_code = e.response['Error']['Code']
            error_message = e.response['Error']['Message']
            print(f"   ❌ Error [{error_code}]: {error_message}")
        
        except Exception as e:
            print(f"   ❌ Unexpected error: {e}")
    
    print(f"\n📊 Results: {success_count}/{len(test_queries)} queries successful")
    return success_count > 0


def test_without_trace(agent_id, alias_id, alias_name):
    """Test the new alias without trace to see if that makes a difference."""
    
    print(f"\n🧪 Testing Without Trace")
    print("=" * 25)
    
    runtime_client = boto3.client('bedrock-agent-runtime', region_name='us-east-1')
    
    query = "What time is it?"
    
    print(f"Testing: '{query}' (enableTrace=False)")
    
    try:
        response = runtime_client.invoke_agent(
            agentId=agent_id,
            agentAliasId=alias_id,
            sessionId='no-trace-test',
            inputText=query,
            enableTrace=False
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
        
        if full_response:
            print(f"✅ SUCCESS without trace: {full_response}")
            return True
        else:
            print(f"⚠️  No content without trace")
            return False
        
    except ClientError as e:
        error_code = e.response['Error']['Code']
        print(f"❌ Failed without trace [{error_code}]: {e.response['Error']['Message']}")
        return False
    
    except Exception as e:
        print(f"❌ Unexpected error without trace: {e}")
        return False


def main():
    """Main function."""
    
    print("🔧 Create New Alias and Test")
    print("=" * 30)
    print("Sometimes the issue is with the specific alias configuration")
    print()
    
    agent_id = "ZJV0LDMR4Q"
    
    # Step 1: Create new alias
    alias_id, alias_name = create_new_agent_alias(agent_id)
    
    if not alias_id:
        print(f"\n❌ Failed to create new alias")
        return
    
    # Step 2: Wait for alias preparation
    preparation_success = wait_for_alias_preparation(agent_id, alias_id)
    
    if not preparation_success:
        print(f"\n❌ Alias preparation failed")
        return
    
    # Step 3: Test with trace
    trace_success = test_new_alias(agent_id, alias_id, alias_name)
    
    # Step 4: Test without trace
    no_trace_success = test_without_trace(agent_id, alias_id, alias_name)
    
    # Final summary
    print(f"\n" + "=" * 40)
    print(f"🎯 FINAL RESULT")
    print("=" * 40)
    
    if trace_success or no_trace_success:
        print("🎉 SUCCESS! The new alias is working!")
        print()
        print(f"✅ New alias created: {alias_name}")
        print(f"✅ Alias ID: {alias_id}")
        print(f"✅ With trace: {'✅ WORKS' if trace_success else '❌ FAILS'}")
        print(f"✅ Without trace: {'✅ WORKS' if no_trace_success else '❌ FAILS'}")
        print()
        print("🔧 Use this alias for your applications:")
        print(f"   Agent ID: {agent_id}")
        print(f"   Alias ID: {alias_id}")
        print(f"   Region: us-east-1")
        
        if no_trace_success:
            print(f"   enableTrace: False (recommended)")
        else:
            print(f"   enableTrace: True (required)")
        
    else:
        print("❌ The new alias is still not working")
        print()
        print(f"✅ New alias created: {alias_name}")
        print(f"✅ Alias ID: {alias_id}")
        print(f"❌ With trace: FAILS")
        print(f"❌ Without trace: FAILS")
        print()
        print("The issue appears to be deeper than alias configuration.")
        print("This may require AWS Support investigation.")


if __name__ == "__main__":
    main()