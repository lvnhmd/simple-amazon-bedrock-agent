#!/usr/bin/env python3
"""
Streaming Response Example

This script demonstrates how to use streaming responses with the Bedrock Agent Client.
Streaming allows you to see the agent's response as it's being generated, providing
a more interactive experience.

Requirements:
- Deployed Bedrock agent with alias
- AWS credentials configured
- bedrock_agent_client.py in the same directory or Python path
"""

import sys
import os
import time

# Add parent directory to path to import bedrock_agent_client
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from bedrock_agent_client import BedrockAgentClient
from botocore.exceptions import ClientError


def demonstrate_streaming_response(client, agent_id, agent_alias_id):
    """
    Demonstrate streaming response functionality.
    
    Args:
        client: BedrockAgentClient instance
        agent_id: Agent ID
        agent_alias_id: Agent alias ID
    """
    print("🌊 Streaming Response Demo")
    print("-" * 30)
    
    # Create a session
    session_id = client.create_session()
    
    # Query that should generate a longer response
    query = "Can you tell me about the current date and time, and explain why knowing the time is important?"
    
    print(f"👤 User: {query}")
    print("🤖 Agent: ", end="", flush=True)
    
    try:
        # Track streaming metrics
        start_time = time.time()
        chunk_count = 0
        total_content = ""
        trace_events = 0
        
        # Stream the response
        for event in client.invoke_agent(
            agent_id=agent_id,
            agent_alias_id=agent_alias_id,
            input_text=query,
            session_id=session_id,
            enable_trace=True,
            stream_response=True
        ):
            if event['type'] == 'chunk' and event['content']:
                # Print content as it arrives
                print(event['content'], end="", flush=True)
                chunk_count += 1
                total_content += event['content']
                
                # Add a small delay to make streaming visible
                time.sleep(0.05)
                
            elif event['type'] == 'trace':
                trace_events += 1
        
        end_time = time.time()
        
        print("\n")
        print(f"📊 Streaming Statistics:")
        print(f"   • Total time: {end_time - start_time:.2f} seconds")
        print(f"   • Chunks received: {chunk_count}")
        print(f"   • Total characters: {len(total_content)}")
        print(f"   • Trace events: {trace_events}")
        print(f"   • Average chunk size: {len(total_content) / chunk_count if chunk_count > 0 else 0:.1f} characters")
        
    except ClientError as e:
        print(f"\n❌ Streaming error: {e}")
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")


def compare_streaming_vs_non_streaming(client, agent_id, agent_alias_id):
    """
    Compare streaming vs non-streaming response times.
    
    Args:
        client: BedrockAgentClient instance
        agent_id: Agent ID
        agent_alias_id: Agent alias ID
    """
    print("\n⚡ Streaming vs Non-Streaming Comparison")
    print("-" * 40)
    
    query = "What's the current date and time?"
    
    try:
        # Test non-streaming
        print("🔄 Testing non-streaming response...")
        start_time = time.time()
        
        response = client.invoke_agent(
            agent_id=agent_id,
            agent_alias_id=agent_alias_id,
            input_text=query,
            enable_trace=False,
            stream_response=False
        )
        
        non_streaming_time = time.time() - start_time
        non_streaming_length = len(response['completion'])
        
        print(f"   ✅ Non-streaming: {non_streaming_time:.2f}s, {non_streaming_length} chars")
        
        # Test streaming
        print("🌊 Testing streaming response...")
        start_time = time.time()
        
        streaming_content = ""
        for event in client.invoke_agent(
            agent_id=agent_id,
            agent_alias_id=agent_alias_id,
            input_text=query,
            enable_trace=False,
            stream_response=True
        ):
            if event['type'] == 'chunk':
                streaming_content += event['content']
        
        streaming_time = time.time() - start_time
        streaming_length = len(streaming_content)
        
        print(f"   ✅ Streaming: {streaming_time:.2f}s, {streaming_length} chars")
        
        # Analysis
        print(f"\n📈 Analysis:")
        if streaming_time < non_streaming_time:
            print(f"   • Streaming was {non_streaming_time - streaming_time:.2f}s faster")
        else:
            print(f"   • Non-streaming was {streaming_time - non_streaming_time:.2f}s faster")
        
        print(f"   • Content length difference: {abs(streaming_length - non_streaming_length)} chars")
        
    except Exception as e:
        print(f"❌ Comparison failed: {e}")


def main():
    """
    Main function demonstrating streaming functionality.
    """
    print("🌊 Bedrock Agent Streaming Example")
    print("=" * 40)
    
    # Configuration - Replace with your actual values
    AGENT_ID = "YOUR_AGENT_ID_HERE"
    AGENT_ALIAS_ID = "YOUR_ALIAS_ID_HERE"
    REGION = "us-east-1"
    
    # Check configuration
    if AGENT_ID == "YOUR_AGENT_ID_HERE" or AGENT_ALIAS_ID == "YOUR_ALIAS_ID_HERE":
        print("❌ Please update the AGENT_ID and AGENT_ALIAS_ID variables")
        print("\n📝 To get your agent configuration:")
        print("1. Run: python validate_complete_setup.py")
        print("2. Or check your agent_info.json file")
        print("3. Or use AWS Bedrock Console")
        return
    
    try:
        # Initialize client
        print(f"🔧 Initializing client for region: {REGION}")
        client = BedrockAgentClient(region_name=REGION)
        print("✅ Client initialized successfully")
        
        # Run streaming demonstrations
        demonstrate_streaming_response(client, AGENT_ID, AGENT_ALIAS_ID)
        compare_streaming_vs_non_streaming(client, AGENT_ID, AGENT_ALIAS_ID)
        
        print("\n🎯 Key Benefits of Streaming:")
        print("• Real-time response display")
        print("• Better user experience for long responses")
        print("• Ability to process responses as they arrive")
        print("• Lower perceived latency")
        
        print("\n📚 When to Use Streaming:")
        print("• Interactive chat applications")
        print("• Long-form content generation")
        print("• Real-time user interfaces")
        print("• When you need to show progress to users")
        
    except Exception as e:
        print(f"❌ Example failed: {e}")


if __name__ == "__main__":
    main()