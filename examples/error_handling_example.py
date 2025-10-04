#!/usr/bin/env python3
"""
Error Handling and Logging Example for Bedrock Agent Client

This script demonstrates the comprehensive error handling and logging
capabilities of the enhanced Bedrock Agent Client, including:
- Graceful error handling for various AWS service errors
- Automatic retry logic for transient errors
- Agent configuration validation
- Detailed logging and debugging information
"""

import logging
import sys
from bedrock_agent_client import BedrockAgentClient
from botocore.exceptions import ClientError


def setup_logging():
    """Configure detailed logging for demonstration."""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.StreamHandler(sys.stdout),
            logging.FileHandler('bedrock_agent_test.log')
        ]
    )


def demonstrate_error_handling():
    """
    Demonstrate various error handling scenarios.
    """
    print("=== Error Handling Demonstration ===\n")
    
    # Initialize client
    client = BedrockAgentClient(region_name='us-east-1')
    
    # Example 1: Invalid agent ID (ResourceNotFoundException)
    print("1. Testing with invalid agent ID...")
    try:
        response = client.invoke_agent(
            agent_id="INVALID_AGENT_ID",
            agent_alias_id="TSTALIASID",
            input_text="Hello"
        )
    except ClientError as e:
        print(f"   Expected error caught: {e.response['Error']['Code']}")
    
    # Example 2: Empty input text (ValidationException)
    print("\n2. Testing with empty input text...")
    try:
        response = client.invoke_agent(
            agent_id="VALID_AGENT_ID",
            agent_alias_id="TSTALIASID",
            input_text=""
        )
    except (ClientError, ValueError) as e:
        if isinstance(e, ClientError):
            print(f"   Expected ClientError caught: {e.response['Error']['Code']}")
        else:
            print(f"   Expected ValueError caught: {str(e)}")
    
    print("\n3. Testing agent configuration validation...")
    validation_result = client.validate_agent_configuration(
        agent_id="INVALID_AGENT_ID",
        agent_alias_id="TSTALIASID"
    )
    
    print(f"   Validation result: {'Valid' if validation_result['valid'] else 'Invalid'}")
    if validation_result['errors']:
        print("   Errors found:")
        for error in validation_result['errors']:
            print(f"     - {error['code']}: {error['message']}")


def demonstrate_retry_logic():
    """
    Demonstrate automatic retry logic for transient errors.
    """
    print("\n=== Retry Logic Demonstration ===\n")
    
    client = BedrockAgentClient(region_name='us-east-1')
    
    print("Testing retry logic with invalid agent (will fail after retries)...")
    try:
        response = client.invoke_agent_with_retry(
            agent_id="INVALID_AGENT_ID",
            agent_alias_id="TSTALIASID",
            input_text="Test retry logic",
            max_retries=2,
            base_delay=0.5
        )
    except ClientError as e:
        error_code = e.response['Error']['Code']
        print(f"   Final error after retries: {error_code}")
        
        # Non-retryable errors should fail immediately
        if error_code in ['ResourceNotFoundException', 'ValidationException']:
            print("   ✓ Non-retryable error correctly failed without retries")


def demonstrate_successful_interaction():
    """
    Demonstrate successful interaction with proper error handling.
    
    Note: This requires valid agent credentials to work.
    """
    print("\n=== Successful Interaction Example ===\n")
    
    # Replace with your actual agent details
    AGENT_ID = "YOUR_AGENT_ID_HERE"
    AGENT_ALIAS_ID = "YOUR_AGENT_ALIAS_ID_HERE"
    
    if AGENT_ID == "YOUR_AGENT_ID_HERE":
        print("Skipping successful interaction demo - please update with real agent credentials")
        return
    
    client = BedrockAgentClient(region_name='us-east-1')
    
    try:
        print("1. Validating agent configuration...")
        validation_result = client.validate_agent_configuration(AGENT_ID, AGENT_ALIAS_ID)
        
        if validation_result['valid']:
            print("   ✓ Agent configuration is valid")
            
            print("\n2. Testing normal invocation...")
            response = client.invoke_agent(
                agent_id=AGENT_ID,
                agent_alias_id=AGENT_ALIAS_ID,
                input_text="What time is it?",
                enable_trace=True
            )
            
            print(f"   ✓ Response received: {response['completion'][:100]}...")
            
            print("\n3. Testing retry functionality...")
            response = client.invoke_agent_with_retry(
                agent_id=AGENT_ID,
                agent_alias_id=AGENT_ALIAS_ID,
                input_text="Can you tell me today's date?",
                max_retries=3
            )
            
            print(f"   ✓ Retry response received: {response['completion'][:100]}...")
            
        else:
            print("   ✗ Agent configuration validation failed")
            for error in validation_result['errors']:
                print(f"     - {error['code']}: {error['message']}")
    
    except ClientError as e:
        print(f"   Error during successful interaction demo: {e.response['Error']['Code']}")
    except Exception as e:
        print(f"   Unexpected error: {str(e)}")


def main():
    """
    Main demonstration function.
    """
    print("Bedrock Agent Client - Error Handling and Logging Demo")
    print("=" * 60)
    
    # Setup logging
    setup_logging()
    
    # Run demonstrations
    demonstrate_error_handling()
    demonstrate_retry_logic()
    demonstrate_successful_interaction()
    
    print("\n" + "=" * 60)
    print("Demo completed. Check 'bedrock_agent_test.log' for detailed logs.")


if __name__ == "__main__":
    main()