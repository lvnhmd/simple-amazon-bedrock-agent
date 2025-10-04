#!/usr/bin/env python3
"""
Final test using the exact approach that worked.
"""

import boto3
from botocore.exceptions import ClientError


def test_exact_working_approach():
    """Test using the exact approach that worked in the previous test."""
    
    print("🎯 Final Working Test")
    print("=" * 20)
    
    runtime_client = boto3.client('bedrock-agent-runtime', region_name='us-east-1')
    
    agent_id = "ZJV0LDMR4Q"
    agent_alias_id = "IMDU1A1ZRK"
    
    # Use the exact parameters that worked
    params = {
        "agentId": agent_id,
        "agentAliasId": agent_alias_id,
        "sessionId": "test-3",
        "inputText": "Hello",
        "enableTrace": True
    }
    
    print(f"Parameters: {params}")
    print()
    
    try:
        response = runtime_client.invoke_agent(**params)
        
        print(f"✅ Call succeeded")
        print(f"Response keys: {list(response.keys())}")
        
        if 'completion' in response:
            completion = response['completion']
            print(f"Completion type: {type(completion)}")
            
            # Use the exact same approach as the working test
            print(f"Attempting to read first event...")
            
            try:
                event_iter = iter(completion)
                first_event = next(event_iter)
                
                print(f"✅ SUCCESS! Got first event: {type(first_event)}")
                
                if isinstance(first_event, dict):
                    print(f"Event keys: {list(first_event.keys())}")
                    
                    # Now try to get more events to see the actual response
                    print(f"\nProcessing all events...")
                    
                    event_count = 1
                    content_parts = []
                    
                    # Process the first event
                    if 'chunk' in first_event:
                        chunk = first_event['chunk']
                        if 'bytes' in chunk:
                            content = chunk['bytes'].decode('utf-8')
                            content_parts.append(content)
                    elif 'trace' in first_event:
                        print(f"   Event 1: Trace event")
                    
                    # Process remaining events
                    try:
                        for event in event_iter:
                            event_count += 1
                            
                            if 'chunk' in event:
                                chunk = event['chunk']
                                if 'bytes' in chunk:
                                    content = chunk['bytes'].decode('utf-8')
                                    content_parts.append(content)
                                    print(f"   Event {event_count}: Content chunk")
                            elif 'trace' in event:
                                print(f"   Event {event_count}: Trace event")
                            else:
                                print(f"   Event {event_count}: Other event type")
                    
                    except Exception as iter_error:
                        print(f"   ❌ Error processing remaining events: {iter_error}")
                    
                    # Show results
                    full_content = ''.join(content_parts)
                    
                    print(f"\n📊 Results:")
                    print(f"   Total events: {event_count}")
                    print(f"   Content received: {len(full_content) > 0}")
                    
                    if full_content:
                        print(f"   Response: {full_content}")
                        return True
                    else:
                        print(f"   No content received (only trace events)")
                        return False
                
            except Exception as stream_error:
                print(f"❌ Stream error: {stream_error}")
                return False
        
    except ClientError as e:
        error_code = e.response['Error']['Code']
        error_message = e.response['Error']['Message']
        print(f"❌ Call failed [{error_code}]: {error_message}")
        return False
    
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False


def test_different_queries_with_trace():
    """Test different queries using the working trace approach."""
    
    print(f"\n🧪 Testing Different Queries with Trace")
    print("=" * 40)
    
    runtime_client = boto3.client('bedrock-agent-runtime', region_name='us-east-1')
    
    agent_id = "ZJV0LDMR4Q"
    agent_alias_id = "IMDU1A1ZRK"
    
    queries = [
        "Hello",
        "What time is it?",
        "Current date please",
        "Help me with the time"
    ]
    
    success_count = 0
    
    for i, query in enumerate(queries):
        print(f"\n{i+1}. Testing: '{query}'")
        
        try:
            response = runtime_client.invoke_agent(
                agentId=agent_id,
                agentAliasId=agent_alias_id,
                sessionId=f'final-test-{i}',
                inputText=query,
                enableTrace=True
            )
            
            if 'completion' in response:
                completion = response['completion']
                
                # Process events
                content_parts = []
                trace_count = 0
                
                try:
                    for event in completion:
                        if 'chunk' in event:
                            chunk = event['chunk']
                            if 'bytes' in chunk:
                                content = chunk['bytes'].decode('utf-8')
                                content_parts.append(content)
                        elif 'trace' in event:
                            trace_count += 1
                    
                    full_content = ''.join(content_parts)
                    
                    if full_content:
                        print(f"   ✅ SUCCESS: {full_content}")
                        success_count += 1
                    else:
                        print(f"   ⚠️  No content (traces: {trace_count})")
                
                except Exception as process_error:
                    print(f"   ❌ Processing error: {process_error}")
            
        except Exception as e:
            print(f"   ❌ Call error: {e}")
    
    print(f"\n📊 Summary: {success_count}/{len(queries)} queries successful")
    return success_count > 0


def main():
    """Main test function."""
    
    print("🚀 FINAL WORKING TEST")
    print("=" * 20)
    print("Testing the exact approach that showed success")
    print()
    
    # Test the exact working approach
    basic_works = test_exact_working_approach()
    
    if basic_works:
        print(f"\n🎉 Basic approach works! Testing with different queries...")
        
        # Test with different queries
        queries_work = test_different_queries_with_trace()
        
        if queries_work:
            print(f"\n🎉 COMPLETE SUCCESS!")
            print(f"The Bedrock DateTimeAgent is working with enableTrace=True")
        else:
            print(f"\n⚠️  Only basic 'Hello' query works")
    else:
        print(f"\n❌ Even the previously working approach failed")
        print(f"There may be intermittent issues or state changes")


if __name__ == "__main__":
    main()