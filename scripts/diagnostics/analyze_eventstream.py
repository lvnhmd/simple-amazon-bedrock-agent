#!/usr/bin/env python3
"""
Detailed analysis of the EventStream processing issue.
"""

import boto3
import json
from botocore.exceptions import ClientError, EventStreamError


def analyze_eventstream_behavior():
    """Analyze exactly what happens with EventStream processing."""
    
    print("🔬 EventStream Processing Analysis")
    print("=" * 40)
    
    runtime_client = boto3.client('bedrock-agent-runtime', region_name='us-east-1')
    
    agent_id = "ZJV0LDMR4Q"
    agent_alias_id = "QLMH9ROPTD"  # Latest alias
    
    print(f"Agent ID: {agent_id}")
    print(f"Alias ID: {agent_alias_id}")
    print()
    
    try:
        print("Step 1: Making invoke_agent API call...")
        
        response = runtime_client.invoke_agent(
            agentId=agent_id,
            agentAliasId=agent_alias_id,
            sessionId='eventstream-analysis',
            inputText='Hello',
            enableTrace=True
        )
        
        print("✅ invoke_agent call SUCCEEDED")
        print(f"Response type: {type(response)}")
        print(f"Response keys: {list(response.keys())}")
        print(f"HTTP Status: {response.get('ResponseMetadata', {}).get('HTTPStatusCode', 'Unknown')}")
        print()
        
        # Analyze the completion object
        if 'completion' in response:
            completion = response['completion']
            print(f"Step 2: Analyzing completion object...")
            print(f"Completion type: {type(completion)}")
            print(f"Completion class: {completion.__class__.__name__}")
            
            # Check EventStream attributes
            if hasattr(completion, '_raw_stream'):
                print(f"Has _raw_stream: {completion._raw_stream is not None}")
            if hasattr(completion, '_event_generator'):
                print(f"Has _event_generator: {completion._event_generator is not None}")
            if hasattr(completion, '_parser'):
                print(f"Has _parser: {completion._parser is not None}")
            
            print()
            
            # Try to understand the EventStream structure
            print(f"Step 3: Attempting to iterate EventStream...")
            
            try:
                # Get iterator
                event_iterator = iter(completion)
                print(f"✅ Got event iterator: {type(event_iterator)}")
                
                # Try to get first event
                print(f"Attempting to get first event...")
                
                try:
                    first_event = next(event_iterator)
                    print(f"✅ Got first event successfully!")
                    print(f"Event type: {type(first_event)}")
                    print(f"Event content: {first_event}")
                    
                    # Try to get second event
                    print(f"\nAttempting to get second event...")
                    
                    try:
                        second_event = next(event_iterator)
                        print(f"✅ Got second event successfully!")
                        print(f"Event type: {type(second_event)}")
                        print(f"Event content: {second_event}")
                        
                        # Try to continue iteration
                        print(f"\nAttempting to continue iteration...")
                        
                        event_count = 2
                        for event in event_iterator:
                            event_count += 1
                            print(f"Event {event_count}: {type(event)} - {list(event.keys()) if isinstance(event, dict) else 'Not dict'}")
                            
                            if event_count > 10:  # Limit to prevent infinite loop
                                print("Stopping after 10 events...")
                                break
                        
                        print(f"✅ Successfully processed {event_count} events!")
                        return True
                        
                    except Exception as second_error:
                        print(f"❌ Error getting second event:")
                        print(f"   Error type: {type(second_error)}")
                        print(f"   Error message: {second_error}")
                        
                        # Analyze the specific error
                        if isinstance(second_error, EventStreamError):
                            print(f"   This is an EventStreamError")
                            if hasattr(second_error, 'response'):
                                print(f"   Response: {second_error.response}")
                        elif isinstance(second_error, ClientError):
                            print(f"   This is a ClientError")
                            print(f"   Error code: {second_error.response.get('Error', {}).get('Code')}")
                        
                        return False
                
                except Exception as first_error:
                    print(f"❌ Error getting first event:")
                    print(f"   Error type: {type(first_error)}")
                    print(f"   Error message: {first_error}")
                    return False
            
            except Exception as iter_error:
                print(f"❌ Error creating iterator:")
                print(f"   Error type: {type(iter_error)}")
                print(f"   Error message: {iter_error}")
                return False
        
        else:
            print("❌ No 'completion' key in response")
            return False
    
    except ClientError as e:
        print(f"❌ invoke_agent call FAILED:")
        print(f"   Error code: {e.response['Error']['Code']}")
        print(f"   Error message: {e.response['Error']['Message']}")
        return False
    
    except Exception as e:
        print(f"❌ Unexpected error in invoke_agent call:")
        print(f"   Error type: {type(e)}")
        print(f"   Error message: {e}")
        return False


def compare_with_working_bedrock_call():
    """Compare with a working Bedrock model invocation to see the difference."""
    
    print(f"\n🔍 Comparison with Working Bedrock Call")
    print("=" * 45)
    
    bedrock_runtime = boto3.client('bedrock-runtime', region_name='us-east-1')
    
    model_id = 'anthropic.claude-3-haiku-20240307-v1:0'
    
    test_prompt = {
        "anthropic_version": "bedrock-2023-05-31",
        "max_tokens": 50,
        "messages": [
            {
                "role": "user",
                "content": "Hello"
            }
        ]
    }
    
    try:
        print("Making direct bedrock-runtime invoke_model call...")
        
        response = bedrock_runtime.invoke_model(
            modelId=model_id,
            body=json.dumps(test_prompt)
        )
        
        print("✅ invoke_model call SUCCEEDED")
        print(f"Response type: {type(response)}")
        print(f"Response keys: {list(response.keys())}")
        
        # Read the response body
        if 'body' in response:
            body = response['body']
            print(f"Body type: {type(body)}")
            
            # Read the streaming body
            body_content = body.read()
            print(f"✅ Successfully read body content: {len(body_content)} bytes")
            
            # Parse JSON response
            response_data = json.loads(body_content)
            print(f"Response content: {response_data}")
            
            return True
    
    except Exception as e:
        print(f"❌ invoke_model call failed: {e}")
        return False


def analyze_permissions_difference():
    """Analyze what permissions might be different between the calls."""
    
    print(f"\n🔐 Permissions Analysis")
    print("=" * 25)
    
    print("Successful operations:")
    print("✅ bedrock-agent:ListAgents")
    print("✅ bedrock-agent:GetAgent") 
    print("✅ bedrock-agent:CreateAgentAlias")
    print("✅ bedrock-agent-runtime:InvokeAgent (initial call)")
    print("✅ bedrock:InvokeModel")
    print("✅ lambda:InvokeFunction")
    print()
    
    print("Failed operations:")
    print("❌ EventStream iteration in bedrock-agent-runtime")
    print("❌ Reading response chunks from agent")
    print()
    
    print("Hypothesis:")
    print("The issue may be related to:")
    print("1. A specific permission for EventStream processing")
    print("2. A different authentication context for streaming responses")
    print("3. A service-side configuration issue with the agent")
    print("4. A regional or account-specific limitation")
    print()
    
    # Check if there are any specific EventStream permissions
    print("Potential missing permissions:")
    print("- bedrock-agent-runtime:InvokeAgentStreaming (if such exists)")
    print("- bedrock-agent-runtime:GetAgentResponse")
    print("- bedrock-agent-runtime:ProcessEventStream")
    print("- Some internal AWS permission for streaming responses")


def main():
    """Main analysis function."""
    
    print("🔬 DETAILED EVENTSTREAM ISSUE ANALYSIS")
    print("=" * 50)
    print("This will analyze exactly what happens during EventStream processing")
    print()
    
    # Analyze the EventStream behavior
    eventstream_works = analyze_eventstream_behavior()
    
    # Compare with working Bedrock call
    bedrock_works = compare_with_working_bedrock_call()
    
    # Analyze permissions
    analyze_permissions_difference()
    
    # Summary
    print(f"\n" + "=" * 50)
    print(f"🎯 ANALYSIS SUMMARY")
    print("=" * 50)
    
    print(f"EventStream Processing: {'✅ WORKS' if eventstream_works else '❌ FAILS'}")
    print(f"Direct Bedrock Call: {'✅ WORKS' if bedrock_works else '❌ FAILS'}")
    print()
    
    if not eventstream_works and bedrock_works:
        print("🔍 KEY FINDING:")
        print("The issue is specifically with bedrock-agent-runtime EventStream processing,")
        print("not with general Bedrock permissions or streaming capabilities.")
        print()
        print("💡 TECHNICAL DETAILS:")
        print("- The invoke_agent API call succeeds (returns 200 OK)")
        print("- The EventStream object is created successfully")
        print("- The error occurs when trying to iterate/read from the EventStream")
        print("- This suggests a permission issue at the EventStream level")
        print()
        print("🔧 LIKELY CAUSES:")
        print("1. Missing granular permission for EventStream processing")
        print("2. Service-side authentication issue with streaming responses")
        print("3. Agent configuration issue affecting response streaming")
        print("4. AWS account or region-specific limitation")
    
    elif eventstream_works:
        print("🎉 EventStream processing is working!")
        print("The agent should be fully functional.")
    
    else:
        print("❌ Both EventStream and direct Bedrock calls are failing.")
        print("This suggests a broader permission or configuration issue.")


if __name__ == "__main__":
    main()