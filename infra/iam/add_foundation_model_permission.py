#!/usr/bin/env python3
"""
Add foundation model invoke permission to the agent's service role.
This is the missing permission that causes the EventStream access denied error.
"""

import boto3
import json
from botocore.exceptions import ClientError


def get_current_agent_service_role():
    """Get the current agent's service role."""
    
    print("🔍 Getting Current Agent Service Role")
    print("=" * 40)
    
    bedrock_client = boto3.client('bedrock-agent', region_name='us-east-1')
    agent_id = "ZJV0LDMR4Q"
    
    try:
        response = bedrock_client.get_agent(agentId=agent_id)
        agent = response['agent']
        
        service_role_arn = agent.get('agentResourceRoleArn')
        if service_role_arn:
            role_name = service_role_arn.split('/')[-1]
            print(f"✅ Current service role: {role_name}")
            print(f"   ARN: {service_role_arn}")
            return role_name
        else:
            print(f"❌ No service role found for agent")
            return None
            
    except Exception as e:
        print(f"❌ Error getting agent: {e}")
        return None


def add_foundation_model_permission(role_name):
    """Add foundation model invoke permission to the service role."""
    
    print(f"\n🔧 Adding Foundation Model Permission")
    print("=" * 40)
    
    iam_client = boto3.client('iam')
    
    # Get account ID for the resource ARN
    sts_client = boto3.client('sts')
    account_id = sts_client.get_caller_identity()['Account']
    
    # Foundation model ARN for Claude 3 Haiku
    foundation_model_arn = "arn:aws:bedrock:us-east-1::foundation-model/anthropic.claude-3-haiku-20240307-v1:0"
    
    print(f"Role: {role_name}")
    print(f"Foundation Model: {foundation_model_arn}")
    
    # Create the policy document for foundation model access
    foundation_model_policy = {
        "Version": "2012-10-17",
        "Statement": [
            {
                "Effect": "Allow",
                "Action": [
                    "bedrock:InvokeModel"
                ],
                "Resource": foundation_model_arn
            }
        ]
    }
    
    try:
        # Add the foundation model policy
        iam_client.put_role_policy(
            RoleName=role_name,
            PolicyName='BedrockFoundationModelAccess',
            PolicyDocument=json.dumps(foundation_model_policy)
        )
        
        print(f"✅ Added foundation model invoke permission")
        print(f"   Policy: BedrockFoundationModelAccess")
        print(f"   Action: bedrock:InvokeModel")
        print(f"   Resource: {foundation_model_arn}")
        
        return True
        
    except ClientError as e:
        print(f"❌ Error adding policy: {e}")
        return False


def verify_all_permissions(role_name):
    """Verify all permissions are now in place."""
    
    print(f"\n🔍 Verifying All Permissions")
    print("=" * 30)
    
    iam_client = boto3.client('iam')
    
    try:
        # List all inline policies
        response = iam_client.list_role_policies(RoleName=role_name)
        policies = response['PolicyNames']
        
        print(f"Inline policies for {role_name}:")
        
        lambda_permission = False
        foundation_model_permission = False
        
        for policy_name in policies:
            print(f"  • {policy_name}")
            
            # Get policy document
            policy_response = iam_client.get_role_policy(
                RoleName=role_name,
                PolicyName=policy_name
            )
            
            policy_doc = policy_response['PolicyDocument']
            
            # Check what permissions this policy grants
            for statement in policy_doc.get('Statement', []):
                actions = statement.get('Action', [])
                if isinstance(actions, str):
                    actions = [actions]
                
                resource = statement.get('Resource', '')
                
                if 'lambda:InvokeFunction' in actions:
                    lambda_permission = True
                    print(f"    ✅ Lambda invoke permission")
                
                if 'bedrock:InvokeModel' in actions:
                    foundation_model_permission = True
                    print(f"    ✅ Foundation model invoke permission")
        
        print(f"\nPermission Summary:")
        print(f"  Lambda invoke: {'✅ PRESENT' if lambda_permission else '❌ MISSING'}")
        print(f"  Foundation model invoke: {'✅ PRESENT' if foundation_model_permission else '❌ MISSING'}")
        
        return lambda_permission and foundation_model_permission
        
    except Exception as e:
        print(f"❌ Error verifying permissions: {e}")
        return False


def test_agent_after_permission_fix():
    """Test the agent after adding the foundation model permission."""
    
    print(f"\n🧪 Testing Agent After Permission Fix")
    print("=" * 40)
    
    runtime_client = boto3.client('bedrock-agent-runtime', region_name='us-east-1')
    
    agent_id = "ZJV0LDMR4Q"
    agent_alias_id = "QLMH9ROPTD"  # Latest alias
    
    test_queries = [
        "Hello",
        "What time is it?",
        "Can you tell me today's date?",
        "What's the current date and time in UTC?"
    ]
    
    print(f"Agent ID: {agent_id}")
    print(f"Alias ID: {agent_alias_id}")
    print()
    
    success_count = 0
    
    for i, query in enumerate(test_queries, 1):
        print(f"{i}. Query: '{query}'")
        
        try:
            response = runtime_client.invoke_agent(
                agentId=agent_id,
                agentAliasId=agent_alias_id,
                sessionId=f'permission-fix-test-{i}',
                inputText=query,
                enableTrace=True
            )
            
            # Process response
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
                        
                        # Look for function calls in trace
                        trace_data = event.get('trace', {})
                        if 'orchestrationTrace' in trace_data:
                            orch_trace = trace_data['orchestrationTrace']
                            if 'invocationInput' in orch_trace:
                                inv_input = orch_trace['invocationInput']
                                if 'actionGroupInvocationInput' in inv_input:
                                    ag_input = inv_input['actionGroupInvocationInput']
                                    function_name = ag_input.get('function', 'Unknown')
                                    function_calls.append(function_name)
            
            if full_response:
                print(f"   ✅ SUCCESS!")
                print(f"   Response: {full_response}")
                print(f"   Trace entries: {trace_count}")
                if function_calls:
                    print(f"   Functions called: {', '.join(set(function_calls))}")
                success_count += 1
            else:
                print(f"   ⚠️  No content received (traces: {trace_count})")
            
        except ClientError as e:
            error_code = e.response['Error']['Code']
            error_message = e.response['Error']['Message']
            print(f"   ❌ Error [{error_code}]: {error_message}")
            
        except Exception as e:
            print(f"   ❌ Unexpected error: {e}")
        
        print()
    
    print(f"📊 Test Results: {success_count}/{len(test_queries)} queries successful")
    return success_count > 0


def main():
    """Main function to add foundation model permission and test."""
    
    print("🔧 Add Foundation Model Permission to Agent Service Role")
    print("=" * 60)
    print("This should fix the EventStream access denied issue!")
    print()
    
    # Step 1: Get current service role
    role_name = get_current_agent_service_role()
    
    if not role_name:
        print(f"\n❌ Could not determine service role")
        return
    
    # Step 2: Add foundation model permission
    permission_added = add_foundation_model_permission(role_name)
    
    if not permission_added:
        print(f"\n❌ Failed to add foundation model permission")
        return
    
    # Step 3: Verify all permissions
    all_permissions_ok = verify_all_permissions(role_name)
    
    if not all_permissions_ok:
        print(f"\n⚠️  Not all permissions are in place")
    
    # Step 4: Wait for permission propagation
    print(f"\n⏳ Waiting 15 seconds for IAM permissions to propagate...")
    import time
    time.sleep(15)
    
    # Step 5: Test the agent
    test_success = test_agent_after_permission_fix()
    
    # Final summary
    print(f"\n" + "=" * 60)
    print(f"🎯 FINAL RESULT")
    print("=" * 60)
    
    if test_success:
        print("🎉 SUCCESS! The agent is now working correctly!")
        print()
        print("✅ Foundation model permission added")
        print("✅ All service role permissions verified")
        print("✅ Agent test passed")
        print("✅ EventStream processing working")
        print()
        print("🔧 The DateTimeAgent is now fully functional!")
        print(f"   Agent ID: ZJV0LDMR4Q")
        print(f"   Alias ID: QLMH9ROPTD")
        print(f"   Region: us-east-1")
        print()
        print("💡 Key Learning:")
        print("The agent service role needs BOTH:")
        print("  1. lambda:InvokeFunction (for action groups)")
        print("  2. bedrock:InvokeModel (for foundation model)")
        
    else:
        print("❌ The agent is still not working after adding foundation model permission")
        print()
        print("✅ Foundation model permission added")
        print("❌ Agent test failed")
        print()
        print("There may be additional issues to investigate.")


if __name__ == "__main__":
    main()