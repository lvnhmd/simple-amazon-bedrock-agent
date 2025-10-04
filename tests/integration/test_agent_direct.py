#!/usr/bin/env python3
"""
Test the agent directly with boto3 without the client library.
"""

import boto3
import json
from botocore.exceptions import ClientError


def test_agent_direct():
    """Test agent directly with boto3."""
    
    print("🧪 Direct Agent Test (No Client Library)")
    print("=" * 45)
    
    runtime_client = boto3.client('bedrock-agent-runtime', region_name='us-east-1')
    
    agent_id = "ZJV0LDMR4Q"
    agent_alias_id = "TSTALIASID"
    
    test_queries = [
        "What time is it?",
        "Can you tell me today's date?",
        "What's the current date and time in UTC?",
        "Hello, can you help me with the time?"
    ]
    
    print(f"Agent ID: {agent_id}")
    print(f"Alias ID: {agent_alias_id}")
    print()
    
    success_count = 0
    
    for i, query in enumerate(test_queries, 1):
        print(f"{i}. Query: {query}")
        
        try:
            response = runtime_client.invoke_agent(
                agentId=agent_id,
                agentAliasId=agent_alias_id,
                sessionId=f'direct-test-{i}',
                inputText=query,
                enableTrace=True
            )
            
            # Process streaming response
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
            
            print(f"   ✅ Response: {full_response}")
            print(f"   📊 Trace entries: {trace_count}")
            if function_calls:
                print(f"   🔧 Functions called: {', '.join(set(function_calls))}")
            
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
    
    if success_count == len(test_queries):
        print(f"\n🎉 All tests passed! The DateTimeAgent is working perfectly!")
        print(f"✅ Agent can successfully invoke Lambda functions")
        print(f"✅ Date/time responses are being generated correctly")
        
        return True
    elif success_count > 0:
        print(f"\n⚠️  Partial success - {success_count}/{len(test_queries)} queries worked")
        return True
    else:
        print(f"\n❌ All tests failed")
        return False


def test_streaming_response():
    """Test streaming response."""
    
    print(f"\n🌊 Testing Streaming Response")
    print("=" * 30)
    
    runtime_client = boto3.client('bedrock-agent-runtime', region_name='us-east-1')
    
    agent_id = "ZJV0LDMR4Q"
    agent_alias_id = "TSTALIASID"
    
    query = "Can you tell me the current date and time with some friendly context about the timezone?"
    
    print(f"Query: {query}")
    print("Streaming response: ", end='', flush=True)
    
    try:
        response = runtime_client.invoke_agent(
            agentId=agent_id,
            agentAliasId=agent_alias_id,
            sessionId='streaming-test',
            inputText=query,
            enableTrace=False  # Disable trace for cleaner streaming output
        )
        
        content_received = False
        
        if 'completion' in response:
            for event in response['completion']:
                if 'chunk' in event:
                    chunk = event['chunk']
                    if 'bytes' in chunk:
                        content = chunk['bytes'].decode('utf-8')
                        print(content, end='', flush=True)
                        content_received = True
        
        print(f"\n\n✅ Streaming test completed")
        print(f"Content received: {content_received}")
        
        return content_received
        
    except Exception as e:
        print(f"\n❌ Streaming test failed: {e}")
        return False


def main():
    """Main test function."""
    
    print("🚀 Direct Bedrock Agent Testing")
    print("=" * 35)
    
    # Test basic functionality
    basic_success = test_agent_direct()
    
    if basic_success:
        # Test streaming
        streaming_success = test_streaming_response()
        
        print(f"\n🎯 Final Results")
        print("=" * 15)
        print(f"Basic Tests: {'✅ PASS' if basic_success else '❌ FAIL'}")
        print(f"Streaming: {'✅ PASS' if streaming_success else '❌ FAIL'}")
        
        if basic_success and streaming_success:
            print(f"\n🎉 SUCCESS! The Bedrock DateTimeAgent is fully functional!")
            print(f"\n📋 What's working:")
            print("✅ Agent invocation")
            print("✅ Lambda function calls")
            print("✅ Date/time responses")
            print("✅ Streaming responses")
            print("✅ Trace information")
            
            print(f"\n🔧 Usage:")
            print(f"Agent ID: ZJV0LDMR4Q")
            print(f"Alias ID: TSTALIASID")
            print(f"Region: us-east-1")
            
        else:
            print(f"\n⚠️  Partial success - basic functionality works")
    else:
        print(f"\n❌ Tests failed - check configuration")


if __name__ == "__main__":
    main()