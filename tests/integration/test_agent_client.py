#!/usr/bin/env python3
"""
Simple test script for the Bedrock Agent Client.

This script provides a quick way to test agent functionality with
minimal setup. It can be used for:
- Quick agent testing
- Debugging agent responses
- Validating agent configuration
"""

import argparse
import sys
from bedrock_agent_client import BedrockAgentClient
from botocore.exceptions import ClientError


def test_agent(agent_id: str, agent_alias_id: str, query: str, 
               region: str = 'us-east-1', stream: bool = False, 
               trace: bool = False, profile: str = None):
    """
    Test the Bedrock agent with a single query.
    
    Args:
        agent_id (str): The agent ID to test.
        agent_alias_id (str): The agent alias ID to test.
        query (str): The query to send to the agent.
        region (str): AWS region. Defaults to 'us-east-1'.
        stream (bool): Whether to use streaming response.
        trace (bool): Whether to enable trace logging.
        profile (str): AWS profile to use.
    """
    try:
        # Initialize client
        client = BedrockAgentClient(region_name=region, profile_name=profile)
        print(f"✓ Client initialized for region: {region}")
        
        # Create session
        session_id = client.create_session()
        print(f"✓ Session created: {session_id}")
        
        print(f"\nSending query: '{query}'")
        print("Response:", end=" " if not stream else "\n")
        
        if stream:
            # Streaming response
            content_parts = []
            trace_count = 0
            
            for event in client.invoke_agent(
                agent_id=agent_id,
                agent_alias_id=agent_alias_id,
                input_text=query,
                session_id=session_id,
                enable_trace=trace,
                stream_response=True
            ):
                if event['type'] == 'chunk' and event['content']:
                    print(event['content'], end='', flush=True)
                    content_parts.append(event['content'])
                elif event['type'] == 'trace':
                    trace_count += 1
            
            print(f"\n\n✓ Streaming completed")
            if trace:
                print(f"✓ Trace entries: {trace_count}")
        else:
            # Non-streaming response
            response = client.invoke_agent(
                agent_id=agent_id,
                agent_alias_id=agent_alias_id,
                input_text=query,
                session_id=session_id,
                enable_trace=trace,
                stream_response=False
            )
            
            print(response['completion'])
            print(f"\n✓ Response received")
            
            if trace and response['trace']:
                print(f"✓ Trace entries: {len(response['trace'])}")
                
                # Show some trace details
                for i, trace_entry in enumerate(response['trace'][:3]):
                    print(f"  Trace {i+1}: {type(trace_entry)}")
        
        print("✓ Test completed successfully")
        
    except ClientError as e:
        error_code = e.response.get('Error', {}).get('Code', 'Unknown')
        error_message = e.response.get('Error', {}).get('Message', 'Unknown error')
        request_id = e.response.get('ResponseMetadata', {}).get('RequestId', 'Unknown')
        
        print(f"✗ AWS Error [{error_code}]: {error_message}")
        print(f"  Request ID: {request_id}")
        
        # Provide helpful suggestions based on error type
        if error_code == 'ResourceNotFoundException':
            print("  → Check that the agent ID and alias ID are correct")
            print("  → Verify the agent exists in the specified region")
            print("  → Ensure the agent is in 'PREPARED' state")
        elif error_code == 'AccessDeniedException':
            print("  → Check AWS credentials and IAM permissions")
            print("  → Ensure bedrock:InvokeAgent permission is granted")
            print("  → Verify credentials are not expired")
        elif error_code == 'ValidationException':
            print("  → Verify agent ID and alias ID format")
            print("  → Check that the query is not empty")
            print("  → Ensure input parameters are within allowed limits")
        elif error_code == 'ThrottlingException':
            print("  → Request rate exceeded, try again later")
            print("  → Consider using the retry functionality")
        elif error_code == 'InternalServerException':
            print("  → Temporary service issue, try again later")
            print("  → Check AWS Service Health Dashboard")
        else:
            print(f"  → Unhandled error code: {error_code}")
            print("  → Check AWS documentation or contact support")
        
        sys.exit(1)
        
    except Exception as e:
        print(f"✗ Unexpected error: {e}")
        sys.exit(1)


def validate_agent_config(agent_id: str, agent_alias_id: str, 
                         region: str = 'us-east-1', profile: str = None):
    """
    Validate agent configuration before running tests.
    
    Args:
        agent_id (str): The agent ID to validate.
        agent_alias_id (str): The agent alias ID to validate.
        region (str): AWS region. Defaults to 'us-east-1'.
        profile (str): AWS profile to use.
    """
    try:
        # Initialize client
        client = BedrockAgentClient(region_name=region, profile_name=profile)
        print(f"✓ Client initialized for region: {region}")
        
        # Validate configuration
        print("\nValidating agent configuration...")
        validation_result = client.validate_agent_configuration(agent_id, agent_alias_id)
        
        if validation_result['valid']:
            print("✓ Agent configuration is valid")
            
            # Show warnings if any
            if validation_result['warnings']:
                print("\n⚠️  Warnings:")
                for warning in validation_result['warnings']:
                    print(f"  • {warning}")
            
            # Show test response details
            test_response = validation_result['test_response']
            if test_response:
                print(f"\n✓ Test response received: {len(test_response.get('completion', ''))} characters")
                if test_response.get('trace'):
                    print(f"✓ Trace information available: {len(test_response['trace'])} entries")
        else:
            print("✗ Agent configuration validation failed")
            
            # Show errors
            if validation_result['errors']:
                print("\nErrors:")
                for error in validation_result['errors']:
                    print(f"  • [{error['code']}] {error['message']}")
            
            sys.exit(1)
        
    except Exception as e:
        print(f"✗ Validation failed: {e}")
        sys.exit(1)


def main():
    """
    Main function with command-line argument parsing.
    """
    parser = argparse.ArgumentParser(
        description='Test Bedrock Agent Client',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python test_agent_client.py AGENT123 ALIAS456 "What time is it?"
  python test_agent_client.py AGENT123 ALIAS456 "Today's date?" --stream
  python test_agent_client.py AGENT123 ALIAS456 "Hello" --trace --region us-west-2
  python test_agent_client.py AGENT123 ALIAS456 --validate-only
        """
    )
    
    parser.add_argument('agent_id', help='Bedrock agent ID')
    parser.add_argument('agent_alias_id', help='Bedrock agent alias ID')
    parser.add_argument('query', nargs='?', help='Query to send to the agent')
    parser.add_argument('--region', default='us-east-1', help='AWS region (default: us-east-1)')
    parser.add_argument('--stream', action='store_true', help='Use streaming response')
    parser.add_argument('--trace', action='store_true', help='Enable trace logging')
    parser.add_argument('--profile', help='AWS profile to use')
    parser.add_argument('--validate-only', action='store_true', help='Only validate configuration, do not send query')
    
    args = parser.parse_args()
    
    # Validate required arguments
    if not args.validate_only and not args.query:
        parser.error("query is required unless --validate-only is specified")
    
    print("Bedrock Agent Client Test")
    print("=" * 30)
    print(f"Agent ID: {args.agent_id}")
    print(f"Alias ID: {args.agent_alias_id}")
    print(f"Region: {args.region}")
    if not args.validate_only:
        print(f"Streaming: {args.stream}")
        print(f"Trace: {args.trace}")
    if args.profile:
        print(f"Profile: {args.profile}")
    print("=" * 30)
    
    if args.validate_only:
        validate_agent_config(
            agent_id=args.agent_id,
            agent_alias_id=args.agent_alias_id,
            region=args.region,
            profile=args.profile
        )
    else:
        test_agent(
            agent_id=args.agent_id,
            agent_alias_id=args.agent_alias_id,
            query=args.query,
            region=args.region,
            stream=args.stream,
            trace=args.trace,
            profile=args.profile
        )


if __name__ == "__main__":
    main()