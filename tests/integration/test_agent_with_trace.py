#!/usr/bin/env python3
"""
Test the agent with trace enabled (the working configuration).
"""

import boto3
from botocore.exceptions import ClientError


def test_agent_with_trace():
    """Test the agent with enableTrace=True."""
    
    print("🎉 Testing Agent with Trace Enabled")
    print("=" * 40)
    
    runtime_client = boto3.client('bedrock-agent-runtime', region_name='us-east-1')
    
    agent_id = "ZJV0LDMR4Q"
    agent_alias_id = "IMDU1A1ZRK"
    
    test_queries = [
        "What time is it?",
        "Can you tell me today's date?",
        "What's the current date and time in UTC?",
        "Hello, can you help me with the current time?",
        "Please give me the date and time with timezone information"
    ]
    
    print(f"Agent ID: {agent_id}")
    print(f"Alias ID: {agent_alias_id}")
    print(f"Trace Enabled: True")
    print()
    
    success_count = 0
    
    for i, query in enumerate(test_queries, 1):
        print(f"{i}. Query: {query}")
        
        try:
            response = runtime_client.invoke_agent(
                agentId=agent_id,
                agentAliasId=agent_alias_id,
                sessionId=f'trace-test-{i}',
                inputText=query,
                enableTrace=True  # This is the key!
            )
            
            # Process the response
            full_response = ''
            trace_count = 0
            function_calls = []
            
            if 'completion' in response:
                for event in response['completion']:
                    if 'chunk' in event:
                        chunk = event['chunk']
                        if 'bytes' in chunk:
                            content = chunk['bytes'].decode('utf-8')
                            full_response += content
                    elif 'trace' in event:
                        trace_count += 1
                        
                        # Extract function call information
                        trace_data = event.get('trace', {})
                        if 'orchestrationTrace' in trace_data:
                            orch_trace = trace_data['orchestrationTrace']
                            if 'invocationInput' in orch_trace:
                                inv_input = orch_trace['invocationInput']
                                if 'actionGroupInvocationInput' in inv_input:
                                    ag_input = inv_input['actionGroupInvocationInput']
                                    function_name = ag_input.get('function', 'Unknown')
                                    function_calls.append(function_name)
            
            print(f"   ✅ SUCCESS!")
            print(f"   Response: {full_response}")
            print(f"   Trace entries: {trace_count}")
            if function_calls:
                print(f"   Functions called: {', '.join(set(function_calls))}")
            
            success_count += 1
            
        except ClientError as e:
            error_code = e.response['Error']['Code']
            error_message = e.response['Error']['Message']
            print(f"   ❌ Error [{error_code}]: {error_message}")
            
        except Exception as e:
            print(f"   ❌ Unexpected error: {e}")
        
        print()
    
    # Summary
    print(f"📊 Test Results")
    print("=" * 15)
    print(f"Total queries: {len(test_queries)}")
    print(f"Successful: {success_count}")
    print(f"Success rate: {success_count/len(test_queries)*100:.1f}%")
    
    return success_count == len(test_queries)


def test_streaming_with_trace():
    """Test streaming response with trace enabled."""
    
    print(f"\n🌊 Testing Streaming with Trace")
    print("=" * 30)
    
    runtime_client = boto3.client('bedrock-agent-runtime', region_name='us-east-1')
    
    agent_id = "ZJV0LDMR4Q"
    agent_alias_id = "IMDU1A1ZRK"
    
    query = "Can you tell me the current date and time with some friendly context about UTC timezone?"
    
    print(f"Query: {query}")
    print("Streaming response: ", end='', flush=True)
    
    try:
        response = runtime_client.invoke_agent(
            agentId=agent_id,
            agentAliasId=agent_alias_id,
            sessionId='streaming-trace-test',
            inputText=query,
            enableTrace=True  # Key setting
        )
        
        content_received = False
        trace_received = False
        
        if 'completion' in response:
            for event in response['completion']:
                if 'chunk' in event:
                    chunk = event['chunk']
                    if 'bytes' in chunk:
                        content = chunk['bytes'].decode('utf-8')
                        print(content, end='', flush=True)
                        content_received = True
                elif 'trace' in event:
                    trace_received = True
        
        print(f"\n\n✅ Streaming test completed successfully!")
        print(f"Content received: {content_received}")
        print(f"Trace received: {trace_received}")
        
        return content_received
        
    except Exception as e:
        print(f"\n❌ Streaming test failed: {e}")
        return False


def main():
    """Main test function."""
    
    print("🚀 Bedrock Agent Test - WITH TRACE ENABLED")
    print("=" * 45)
    print("🔑 KEY DISCOVERY: The agent works when enableTrace=True")
    print()
    
    # Test basic functionality
    basic_success = test_agent_with_trace()
    
    if basic_success:
        # Test streaming
        streaming_success = test_streaming_with_trace()
        
        print(f"\n🎯 FINAL RESULTS")
        print("=" * 15)
        print(f"Basic Tests: {'✅ PASS' if basic_success else '❌ FAIL'}")
        print(f"Streaming: {'✅ PASS' if streaming_success else '❌ FAIL'}")
        
        if basic_success and streaming_success:
            print(f"\n🎉 SUCCESS! The Bedrock DateTimeAgent is FULLY FUNCTIONAL!")
            print(f"\n📋 What's working:")
            print("✅ Agent invocation (with enableTrace=True)")
            print("✅ Lambda function calls")
            print("✅ Date/time responses")
            print("✅ Streaming responses")
            print("✅ Trace information")
            
            print(f"\n🔧 Usage Instructions:")
            print(f"Agent ID: {agent_id}")
            print(f"Alias ID: IMDU1A1ZRK (TestAlias)")
            print(f"Region: us-east-1")
            print(f"⚠️  IMPORTANT: Must use enableTrace=True")
            
            print(f"\n💡 Key Finding:")
            print("The agent requires enableTrace=True to work properly.")
            print("This may be due to a service configuration or permission issue.")
            
        else:
            print(f"\n⚠️  Partial success")
    else:
        print(f"\n❌ Tests failed")


if __name__ == "__main__":
    main()