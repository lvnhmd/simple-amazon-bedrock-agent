#!/usr/bin/env python3
"""
Comprehensive test of the Bedrock agent using the client library.
"""

import sys
import time
from bedrock_agent_client import BedrockAgentClient
from botocore.exceptions import ClientError


def test_agent_with_client():
    """Test the agent using the BedrockAgentClient."""
    
    print("🧪 Comprehensive Agent Test")
    print("=" * 30)
    
    # Known agent details
    agent_id = "ZJV0LDMR4Q"
    agent_alias_id = "TSTALIASID"  # Try the test alias
    
    print(f"Agent ID: {agent_id}")
    print(f"Alias ID: {agent_alias_id}")
    print()
    
    try:
        # Initialize client
        client = BedrockAgentClient(region_name='us-east-1')
        print("✅ Bedrock agent client initialized")
        
        # Validate configuration first
        print("\n🔍 Validating agent configuration...")
        validation = client.validate_agent_configuration(agent_id, agent_alias_id)
        
        if validation['valid']:
            print("✅ Agent configuration is valid")
            
            if validation['warnings']:
                print("⚠️  Warnings:")
                for warning in validation['warnings']:
                    print(f"   • {warning}")
        else:
            print("❌ Agent configuration validation failed")
            for error in validation['errors']:
                print(f"   • [{error['code']}] {error['message']}")
            return False
        
        # Test queries
        test_queries = [
            "What time is it?",
            "Can you tell me today's date?", 
            "What's the current date and time in UTC?",
            "Hello, can you help me with the current time?"
        ]
        
        print(f"\n🧪 Testing agent with {len(test_queries)} queries...")
        
        # Create session
        session_id = client.create_session()
        print(f"✅ Session created: {session_id}")
        
        for i, query in enumerate(test_queries, 1):
            print(f"\n{i}. Query: {query}")
            
            try:
                # Test non-streaming first
                response = client.invoke_agent(
                    agent_id=agent_id,
                    agent_alias_id=agent_alias_id,
                    input_text=query,
                    session_id=session_id,
                    enable_trace=True,
                    stream_response=False
                )
                
                print(f"   ✅ Response: {response['completion']}")
                
                if response['trace']:
                    print(f"   📊 Trace entries: {len(response['trace'])}")
                    
                    # Show some trace details
                    for j, trace_entry in enumerate(response['trace'][:2]):
                        if 'trace' in trace_entry:
                            trace_data = trace_entry['trace']
                            if 'orchestrationTrace' in trace_data:
                                orch = trace_data['orchestrationTrace']
                                if 'invocationInput' in orch:
                                    inv_input = orch['invocationInput']
                                    if 'actionGroupInvocationInput' in inv_input:
                                        ag_input = inv_input['actionGroupInvocationInput']
                                        function_name = ag_input.get('function', 'Unknown')
                                        print(f"   🔧 Invoked function: {function_name}")
                
            except ClientError as e:
                error_code = e.response['Error']['Code']
                error_message = e.response['Error']['Message']
                print(f"   ❌ Error [{error_code}]: {error_message}")
                
                # Provide specific guidance
                if error_code == 'AccessDeniedException':
                    print("   💡 This could be:")
                    print("      - IAM permissions issue")
                    print("      - Agent not properly prepared")
                    print("      - Lambda resource policy issue")
                elif error_code == 'ResourceNotFoundException':
                    print("   💡 Check agent ID and alias ID are correct")
                elif error_code == 'ValidationException':
                    print("   💡 Check input parameters and agent state")
                
                return False
            
            except Exception as e:
                print(f"   ❌ Unexpected error: {e}")
                return False
        
        print(f"\n🎉 All tests passed successfully!")
        return True
        
    except Exception as e:
        print(f"❌ Test setup failed: {e}")
        return False


def test_streaming_response():
    """Test streaming response functionality."""
    
    print(f"\n🌊 Testing Streaming Response")
    print("=" * 30)
    
    agent_id = "ZJV0LDMR4Q"
    agent_alias_id = "TSTALIASID"
    
    try:
        client = BedrockAgentClient(region_name='us-east-1')
        session_id = client.create_session()
        
        query = "Can you tell me the current date and time with some friendly context?"
        print(f"Query: {query}")
        print("Streaming response: ", end='', flush=True)
        
        trace_count = 0
        content_received = False
        
        for event in client.invoke_agent(
            agent_id=agent_id,
            agent_alias_id=agent_alias_id,
            input_text=query,
            session_id=session_id,
            enable_trace=True,
            stream_response=True
        ):
            if event['type'] == 'chunk' and event['content']:
                print(event['content'], end='', flush=True)
                content_received = True
            elif event['type'] == 'trace':
                trace_count += 1
        
        print(f"\n\n✅ Streaming test completed")
        print(f"📊 Content received: {content_received}")
        print(f"📊 Trace entries: {trace_count}")
        
        return content_received
        
    except Exception as e:
        print(f"\n❌ Streaming test failed: {e}")
        return False


def main():
    """Main test function."""
    print("🚀 Bedrock Agent Comprehensive Testing")
    print("=" * 45)
    
    # Test basic functionality
    basic_success = test_agent_with_client()
    
    if basic_success:
        # Test streaming if basic tests pass
        streaming_success = test_streaming_response()
        
        print(f"\n📊 Test Results Summary")
        print("=" * 25)
        print(f"Basic Tests: {'✅ PASS' if basic_success else '❌ FAIL'}")
        print(f"Streaming Tests: {'✅ PASS' if streaming_success else '❌ FAIL'}")
        
        if basic_success and streaming_success:
            print(f"\n🎉 All tests passed! The DateTimeAgent is working correctly.")
        else:
            print(f"\n⚠️  Some tests failed. Check the output above for details.")
    else:
        print(f"\n❌ Basic tests failed. Agent is not working properly.")
        print(f"\n💡 Troubleshooting steps:")
        print("1. Check agent is in PREPARED state")
        print("2. Verify action groups are configured")
        print("3. Confirm Lambda permissions are set")
        print("4. Check IAM service role permissions")


if __name__ == "__main__":
    main()