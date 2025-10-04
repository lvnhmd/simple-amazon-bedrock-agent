#!/usr/bin/env python3
"""
Basic Bedrock Agent Usage Example

This script demonstrates the simplest way to use the Bedrock Agent Client
to interact with your DateTimeAgent. Perfect for getting started quickly.

Requirements:
- Deployed Bedrock agent with alias
- AWS credentials configured
- bedrock_agent_client.py in the same directory or Python path
"""

import sys
import os

# Add parent directory to path to import bedrock_agent_client
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from bedrock_agent_client import BedrockAgentClient
from botocore.exceptions import ClientError


def main():
    """
    Basic example showing simple agent invocation.
    """
    print("🤖 Basic Bedrock Agent Usage Example")
    print("=" * 40)
    
    # Configuration - Replace with your actual values
    AGENT_ID = "YOUR_AGENT_ID_HERE"  # e.g., "ABCD1234EF"
    AGENT_ALIAS_ID = "YOUR_ALIAS_ID_HERE"  # e.g., "TSTALIASID"
    REGION = "us-east-1"
    
    # Check if configuration is set
    if AGENT_ID == "YOUR_AGENT_ID_HERE" or AGENT_ALIAS_ID == "YOUR_ALIAS_ID_HERE":
        print("❌ Please update the AGENT_ID and AGENT_ALIAS_ID variables with your actual values")
        print("\nTo find your agent ID and alias ID:")
        print("1. Go to AWS Bedrock Console")
        print("2. Navigate to 'Agents' section")
        print("3. Click on your DateTimeAgent")
        print("4. Copy the Agent ID from the agent details")
        print("5. Copy the Alias ID from the aliases section")
        return
    
    try:
        # Initialize the client
        print(f"🔧 Initializing client for region: {REGION}")
        client = BedrockAgentClient(region_name=REGION)
        print("✅ Client initialized successfully")
        
        # Create a session for this conversation
        session_id = client.create_session()
        print(f"📝 Created session: {session_id[:8]}...")
        
        # Example queries to test the agent
        queries = [
            "Hello! What time is it?",
            "Can you tell me today's date?",
            "What's the current date and time in UTC?"
        ]
        
        print("\n🗣️  Testing agent with sample queries:")
        print("-" * 40)
        
        for i, query in enumerate(queries, 1):
            print(f"\n{i}. 👤 User: {query}")
            
            try:
                # Invoke the agent
                response = client.invoke_agent(
                    agent_id=AGENT_ID,
                    agent_alias_id=AGENT_ALIAS_ID,
                    input_text=query,
                    session_id=session_id,
                    enable_trace=False,  # Set to True for debugging
                    stream_response=False
                )
                
                # Display the response
                print(f"   🤖 Agent: {response['completion']}")
                
            except ClientError as e:
                error_code = e.response.get('Error', {}).get('Code', 'Unknown')
                error_message = e.response.get('Error', {}).get('Message', 'Unknown error')
                print(f"   ❌ Error [{error_code}]: {error_message}")
                
                # Provide helpful suggestions
                if error_code == 'ResourceNotFoundException':
                    print("   💡 Tip: Check that your agent ID and alias ID are correct")
                elif error_code == 'AccessDeniedException':
                    print("   💡 Tip: Check your AWS credentials and IAM permissions")
                
                break  # Stop on first error
        
        print("\n✅ Basic usage example completed!")
        print("\n📚 Next steps:")
        print("- Try the streaming example: python examples/streaming_example.py")
        print("- Explore session management: python examples/session_example.py")
        print("- Test error handling: python examples/error_handling_example.py")
        
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        print("\n🔧 Troubleshooting:")
        print("1. Ensure AWS credentials are configured")
        print("2. Verify the agent exists and is deployed")
        print("3. Check that you're using the correct region")


if __name__ == "__main__":
    main()