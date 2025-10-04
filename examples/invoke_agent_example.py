#!/usr/bin/env python3
"""
Example script demonstrating how to use the BedrockAgentClient
to interact with the DateTimeAgent.

This script shows practical usage patterns including:
- Loading agent configuration from JSON
- Session management across multiple interactions
- Both streaming and non-streaming responses
- Error handling and trace logging
"""

import json
import sys
from bedrock_agent_client import BedrockAgentClient
from botocore.exceptions import ClientError


def load_agent_config(config_file: str = 'bedrock_agent_config.json') -> dict:
    """
    Load agent configuration from JSON file.
    
    Args:
        config_file (str): Path to the configuration file.
    
    Returns:
        dict: Agent configuration data.
    """
    try:
        with open(config_file, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"Configuration file {config_file} not found.")
        print("Please ensure you have created the agent and saved its configuration.")
        sys.exit(1)
    except json.JSONDecodeError as e:
        print(f"Error parsing configuration file: {e}")
        sys.exit(1)


def demonstrate_non_streaming(client: BedrockAgentClient, agent_id: str, agent_alias_id: str, session_id: str):
    """
    Demonstrate non-streaming agent invocation.
    
    Args:
        client (BedrockAgentClient): The Bedrock agent client.
        agent_id (str): Agent ID.
        agent_alias_id (str): Agent alias ID.
        session_id (str): Session ID for conversation continuity.
    """
    print("=== Non-Streaming Response Demo ===")
    
    queries = [
        "What time is it?",
        "Can you tell me today's date?",
        "What's the current date and time?"
    ]
    
    for i, query in enumerate(queries, 1):
        print(f"\n{i}. Query: {query}")
        try:
            response = client.invoke_agent(
                agent_id=agent_id,
                agent_alias_id=agent_alias_id,
                input_text=query,
                session_id=session_id,
                enable_trace=True,
                stream_response=False
            )
            
            print(f"   Response: {response['completion']}")
            
            # Show trace information if available
            if response['trace']:
                print(f"   Trace entries: {len(response['trace'])}")
                for trace_entry in response['trace'][:2]:  # Show first 2 trace entries
                    if 'trace' in trace_entry:
                        trace_data = trace_entry['trace']
                        if 'orchestrationTrace' in trace_data:
                            orch_trace = trace_data['orchestrationTrace']
                            if 'invocationInput' in orch_trace:
                                print(f"   - Invocation: {orch_trace['invocationInput'].get('actionGroupInvocationInput', {}).get('function', 'N/A')}")
            
        except ClientError as e:
            print(f"   Error: {e}")
        except Exception as e:
            print(f"   Unexpected error: {e}")


def demonstrate_streaming(client: BedrockAgentClient, agent_id: str, agent_alias_id: str, session_id: str):
    """
    Demonstrate streaming agent invocation.
    
    Args:
        client (BedrockAgentClient): The Bedrock agent client.
        agent_id (str): Agent ID.
        agent_alias_id (str): Agent alias ID.
        session_id (str): Session ID for conversation continuity.
    """
    print("\n=== Streaming Response Demo ===")
    
    query = "Please tell me the current date and time with some friendly context."
    print(f"\nQuery: {query}")
    print("Streaming response: ", end='', flush=True)
    
    try:
        trace_count = 0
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
            elif event['type'] == 'trace':
                trace_count += 1
        
        print(f"\n\nStreaming completed. Trace entries received: {trace_count}")
        
    except ClientError as e:
        print(f"\nStreaming error: {e}")
    except Exception as e:
        print(f"\nUnexpected streaming error: {e}")


def demonstrate_session_continuity(client: BedrockAgentClient, agent_id: str, agent_alias_id: str):
    """
    Demonstrate session state management across multiple interactions.
    
    Args:
        client (BedrockAgentClient): The Bedrock agent client.
        agent_id (str): Agent ID.
        agent_alias_id (str): Agent alias ID.
    """
    print("\n=== Session Continuity Demo ===")
    
    # Create a new session
    session_id = client.create_session()
    print(f"Created session: {session_id}")
    
    # Conversation flow
    conversation = [
        "Hello, can you tell me what time it is?",
        "Thank you! Can you also tell me the date?",
        "Perfect! Can you format that information differently?"
    ]
    
    for i, message in enumerate(conversation, 1):
        print(f"\n{i}. User: {message}")
        try:
            response = client.invoke_agent(
                agent_id=agent_id,
                agent_alias_id=agent_alias_id,
                input_text=message,
                session_id=session_id,  # Same session for continuity
                enable_trace=False,  # Disable trace for cleaner output
                stream_response=False
            )
            
            print(f"   Agent: {response['completion']}")
            
        except ClientError as e:
            print(f"   Error: {e}")


def main():
    """
    Main function demonstrating various usage patterns of the BedrockAgentClient.
    """
    print("Bedrock Agent Client Example")
    print("=" * 40)
    
    # Load configuration
    try:
        config = load_agent_config()
        print(f"Loaded configuration for agent: {config['agentName']}")
    except Exception as e:
        print(f"Failed to load configuration: {e}")
        return
    
    # Initialize client
    try:
        client = BedrockAgentClient(region_name='us-east-1')
        print("Bedrock agent client initialized successfully")
    except Exception as e:
        print(f"Failed to initialize client: {e}")
        print("Please check your AWS credentials and region configuration.")
        return
    
    # Note: In a real implementation, you would get these from the actual agent creation
    # For this example, we'll show how to use them when available
    print("\n" + "=" * 50)
    print("IMPORTANT: To run this example, you need:")
    print("1. A created Bedrock agent (agent_id)")
    print("2. A deployed agent alias (agent_alias_id)")
    print("3. Proper AWS credentials configured")
    print("=" * 50)
    
    # Placeholder values - replace with actual agent ID and alias ID
    agent_id = "REPLACE_WITH_YOUR_AGENT_ID"
    agent_alias_id = "REPLACE_WITH_YOUR_AGENT_ALIAS_ID"
    
    if agent_id == "REPLACE_WITH_YOUR_AGENT_ID":
        print("\nTo use this example:")
        print("1. Create your Bedrock agent using the setup scripts")
        print("2. Replace the agent_id and agent_alias_id variables with actual values")
        print("3. Run this script again")
        return
    
    # Create a session for the demonstrations
    session_id = client.create_session()
    
    try:
        # Demonstrate different usage patterns
        demonstrate_non_streaming(client, agent_id, agent_alias_id, session_id)
        demonstrate_streaming(client, agent_id, agent_alias_id, session_id)
        demonstrate_session_continuity(client, agent_id, agent_alias_id)
        
        print("\n" + "=" * 40)
        print("All demonstrations completed successfully!")
        
    except KeyboardInterrupt:
        print("\nDemo interrupted by user")
    except Exception as e:
        print(f"\nDemo failed with error: {e}")


if __name__ == "__main__":
    main()