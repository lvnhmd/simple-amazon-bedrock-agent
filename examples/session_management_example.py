#!/usr/bin/env python3
"""
Session Management Example

This script demonstrates how to manage sessions with the Bedrock Agent Client.
Sessions allow you to maintain conversation context across multiple interactions,
enabling more natural and contextual conversations.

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


def demonstrate_session_continuity(client, agent_id, agent_alias_id):
    """
    Demonstrate how sessions maintain conversation context.
    
    Args:
        client: BedrockAgentClient instance
        agent_id: Agent ID
        agent_alias_id: Agent alias ID
    """
    print("🔗 Session Continuity Demo")
    print("-" * 30)
    
    # Create a session for this conversation
    session_id = client.create_session()
    print(f"📝 Created session: {session_id[:8]}...")
    
    # Conversation flow that builds context
    conversation = [
        "Hello! What time is it right now?",
        "Thank you! Can you also tell me the date?",
        "Perfect! Can you format that information in a different way?",
        "Great! Now can you tell me what day of the week it is?"
    ]
    
    print("\n💬 Conversation with session continuity:")
    
    for i, message in enumerate(conversation, 1):
        print(f"\n{i}. 👤 User: {message}")
        
        try:
            response = client.invoke_agent(
                agent_id=agent_id,
                agent_alias_id=agent_alias_id,
                input_text=message,
                session_id=session_id,  # Same session maintains context
                enable_trace=False,
                stream_response=False
            )
            
            print(f"   🤖 Agent: {response['completion']}")
            
            # Small delay to make conversation feel natural
            time.sleep(1)
            
        except ClientError as e:
            print(f"   ❌ Error: {e}")
            break


def demonstrate_multiple_sessions(client, agent_id, agent_alias_id):
    """
    Demonstrate how different sessions are independent.
    
    Args:
        client: BedrockAgentClient instance
        agent_id: Agent ID
        agent_alias_id: Agent alias ID
    """
    print("\n🔀 Multiple Independent Sessions Demo")
    print("-" * 40)
    
    # Create two different sessions
    session_1 = client.create_session()
    session_2 = client.create_session()
    
    print(f"📝 Session 1: {session_1[:8]}...")
    print(f"📝 Session 2: {session_2[:8]}...")
    
    try:
        # Session 1 conversation
        print(f"\n💬 Session 1 Conversation:")
        response_1a = client.invoke_agent(
            agent_id=agent_id,
            agent_alias_id=agent_alias_id,
            input_text="Hi! What time is it?",
            session_id=session_1,
            stream_response=False
        )
        print(f"👤 User: Hi! What time is it?")
        print(f"🤖 Agent: {response_1a['completion']}")
        
        # Session 2 conversation (independent)
        print(f"\n💬 Session 2 Conversation:")
        response_2a = client.invoke_agent(
            agent_id=agent_id,
            agent_alias_id=agent_alias_id,
            input_text="Hello! Can you tell me the date?",
            session_id=session_2,
            stream_response=False
        )
        print(f"👤 User: Hello! Can you tell me the date?")
        print(f"🤖 Agent: {response_2a['completion']}")
        
        # Continue Session 1
        print(f"\n💬 Back to Session 1:")
        response_1b = client.invoke_agent(
            agent_id=agent_id,
            agent_alias_id=agent_alias_id,
            input_text="Thanks! Can you also tell me the date?",
            session_id=session_1,  # Same session as first interaction
            stream_response=False
        )
        print(f"👤 User: Thanks! Can you also tell me the date?")
        print(f"🤖 Agent: {response_1b['completion']}")
        
        # Continue Session 2
        print(f"\n💬 Back to Session 2:")
        response_2b = client.invoke_agent(
            agent_id=agent_id,
            agent_alias_id=agent_alias_id,
            input_text="Great! What about the time?",
            session_id=session_2,  # Same session as second interaction
            stream_response=False
        )
        print(f"👤 User: Great! What about the time?")
        print(f"🤖 Agent: {response_2b['completion']}")
        
        print(f"\n✅ Both sessions maintained independent context!")
        
    except Exception as e:
        print(f"❌ Multiple sessions demo failed: {e}")


def demonstrate_session_attributes(client, agent_id, agent_alias_id):
    """
    Demonstrate using session attributes to pass additional context.
    
    Args:
        client: BedrockAgentClient instance
        agent_id: Agent ID
        agent_alias_id: Agent alias ID
    """
    print("\n🏷️  Session Attributes Demo")
    print("-" * 30)
    
    session_id = client.create_session()
    
    # Session attributes can carry additional context
    session_attributes = {
        "user_preference": "detailed_responses",
        "timezone_preference": "UTC",
        "format_preference": "friendly"
    }
    
    prompt_attributes = {
        "request_type": "datetime_query",
        "urgency": "normal"
    }
    
    try:
        print("📋 Using session attributes for enhanced context...")
        print(f"   Session attributes: {session_attributes}")
        print(f"   Prompt attributes: {prompt_attributes}")
        
        response = client.invoke_agent(
            agent_id=agent_id,
            agent_alias_id=agent_alias_id,
            input_text="What's the current date and time?",
            session_id=session_id,
            session_attributes=session_attributes,
            prompt_session_attributes=prompt_attributes,
            stream_response=False
        )
        
        print(f"\n👤 User: What's the current date and time?")
        print(f"🤖 Agent: {response['completion']}")
        
        # Check if attributes were preserved
        if response.get('sessionAttributes'):
            print(f"\n📋 Session attributes preserved: {response['sessionAttributes']}")
        else:
            print(f"\n📋 No session attributes returned (this is normal)")
        
    except Exception as e:
        print(f"❌ Session attributes demo failed: {e}")


def main():
    """
    Main function demonstrating session management.
    """
    print("🔗 Bedrock Agent Session Management Example")
    print("=" * 45)
    
    # Configuration - Replace with your actual values
    AGENT_ID = "YOUR_AGENT_ID_HERE"
    AGENT_ALIAS_ID = "YOUR_ALIAS_ID_HERE"
    REGION = "us-east-1"
    
    # Check configuration
    if AGENT_ID == "YOUR_AGENT_ID_HERE" or AGENT_ALIAS_ID == "YOUR_ALIAS_ID_HERE":
        print("❌ Please update the AGENT_ID and AGENT_ALIAS_ID variables")
        print("\n📝 Configuration help:")
        print("1. Check your agent_info.json file")
        print("2. Or run: python validate_complete_setup.py")
        print("3. Or use AWS Bedrock Console")
        return
    
    try:
        # Initialize client
        print(f"🔧 Initializing client for region: {REGION}")
        client = BedrockAgentClient(region_name=REGION)
        print("✅ Client initialized successfully")
        
        # Run session management demonstrations
        demonstrate_session_continuity(client, AGENT_ID, AGENT_ALIAS_ID)
        demonstrate_multiple_sessions(client, AGENT_ID, AGENT_ALIAS_ID)
        demonstrate_session_attributes(client, AGENT_ID, AGENT_ALIAS_ID)
        
        print("\n🎯 Key Session Management Benefits:")
        print("• Maintain conversation context")
        print("• Enable natural follow-up questions")
        print("• Support multi-turn conversations")
        print("• Pass additional context via attributes")
        
        print("\n📚 Best Practices:")
        print("• Create new sessions for new conversations")
        print("• Reuse sessions for related interactions")
        print("• Use session attributes for user preferences")
        print("• Monitor session duration and cleanup as needed")
        
    except Exception as e:
        print(f"❌ Session management example failed: {e}")


if __name__ == "__main__":
    main()