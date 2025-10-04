#!/usr/bin/env python3
"""
Create a new service role and update the agent to use it.
This often fixes the "access denied" issue.
"""

import boto3
import json
import time
from botocore.exceptions import ClientError


def create_new_bedrock_service_role():
    """Create a new service role specifically for this agent."""
    
    print("🔧 Creating New Bedrock Service Role")
    print("=" * 40)
    
    iam_client = boto3.client('iam')
    lambda_client = boto3.client('lambda', region_name='us-east-1')
    
    # Get Lambda function ARN
    try:
        lambda_response = lambda_client.get_function(FunctionName='DateTimeFunction')
        lambda_arn = lambda_response['Configuration']['FunctionArn']
        print(f"✓ Lambda ARN: {lambda_arn}")
    except Exception as e:
        print(f"❌ Error getting Lambda ARN: {e}")
        return None
    
    # Create new role name with timestamp to ensure uniqueness
    import datetime
    timestamp = datetime.datetime.now().strftime("%Y%m%d%H%M%S")
    role_name = f'BedrockAgentServiceRole-DateTimeAgent-{timestamp}'
    
    print(f"Creating role: {role_name}")
    
    # Trust policy for Bedrock service
    trust_policy = {
        "Version": "2012-10-17",
        "Statement": [
            {
                "Effect": "Allow",
                "Principal": {
                    "Service": "bedrock.amazonaws.com"
                },
                "Action": "sts:AssumeRole"
            }
        ]
    }
    
    try:
        # Create the role
        role_response = iam_client.create_role(
            RoleName=role_name,
            AssumeRolePolicyDocument=json.dumps(trust_policy),
            Description=f'Service role for Bedrock DateTimeAgent created {timestamp}'
        )
        
        role_arn = role_response['Role']['Arn']
        print(f"✅ Created role: {role_arn}")
        
        # Create inline policy for Lambda invocation
        policy_document = {
            "Version": "2012-10-17",
            "Statement": [
                {
                    "Effect": "Allow",
                    "Action": [
                        "lambda:InvokeFunction"
                    ],
                    "Resource": lambda_arn
                }
            ]
        }
        
        # Add the policy to the role
        iam_client.put_role_policy(
            RoleName=role_name,
            PolicyName='LambdaInvokePolicy',
            PolicyDocument=json.dumps(policy_document)
        )
        
        print(f"✅ Added Lambda invoke policy")
        
        return role_arn
        
    except ClientError as e:
        print(f"❌ Error creating role: {e}")
        return None


def update_agent_service_role(agent_id, new_role_arn):
    """Update the agent to use the new service role."""
    
    print(f"\n🔄 Updating Agent Service Role")
    print("=" * 35)
    
    bedrock_client = boto3.client('bedrock-agent', region_name='us-east-1')
    
    try:
        # First get the current agent configuration
        agent_response = bedrock_client.get_agent(agentId=agent_id)
        agent = agent_response['agent']
        
        print(f"Current agent: {agent['agentName']}")
        print(f"Current role: {agent.get('agentResourceRoleArn', 'Not set')}")
        print(f"New role: {new_role_arn}")
        
        # Update the agent with the new service role
        update_response = bedrock_client.update_agent(
            agentId=agent_id,
            agentName=agent['agentName'],
            foundationModel=agent['foundationModel'],
            instruction=agent['instruction'],
            agentResourceRoleArn=new_role_arn,
            description=agent.get('description', ''),
            idleSessionTTLInSeconds=agent.get('idleSessionTTLInSeconds', 900)
        )
        
        print(f"✅ Agent updated successfully")
        print(f"Status: {update_response['agent']['agentStatus']}")
        
        return True
        
    except ClientError as e:
        print(f"❌ Error updating agent: {e}")
        return False


def prepare_agent(agent_id):
    """Prepare the agent after updating the service role."""
    
    print(f"\n🔄 Preparing Agent")
    print("=" * 20)
    
    bedrock_client = boto3.client('bedrock-agent', region_name='us-east-1')
    
    try:
        response = bedrock_client.prepare_agent(agentId=agent_id)
        
        print(f"✅ Agent preparation initiated")
        print(f"Status: {response['agentStatus']}")
        print(f"Version: {response['agentVersion']}")
        
        return True
        
    except ClientError as e:
        print(f"❌ Error preparing agent: {e}")
        return False


def wait_for_agent_preparation(agent_id, max_wait_time=300):
    """Wait for agent preparation to complete."""
    
    print(f"\n⏳ Waiting for Agent Preparation")
    print("=" * 35)
    
    bedrock_client = boto3.client('bedrock-agent', region_name='us-east-1')
    
    start_time = time.time()
    
    while time.time() - start_time < max_wait_time:
        try:
            response = bedrock_client.get_agent(agentId=agent_id)
            status = response['agent']['agentStatus']
            
            print(f"Current status: {status}")
            
            if status == 'PREPARED':
                print(f"✅ Agent preparation completed!")
                return True
            elif status == 'FAILED':
                print(f"❌ Agent preparation failed!")
                return False
            
            print(f"Waiting... (elapsed: {int(time.time() - start_time)}s)")
            time.sleep(10)
            
        except Exception as e:
            print(f"Error checking status: {e}")
            time.sleep(10)
    
    print(f"❌ Timeout waiting for agent preparation")
    return False


def test_agent_after_update(agent_id):
    """Test the agent after updating the service role."""
    
    print(f"\n🧪 Testing Agent After Update")
    print("=" * 30)
    
    runtime_client = boto3.client('bedrock-agent-runtime', region_name='us-east-1')
    
    # Get a prepared alias
    bedrock_client = boto3.client('bedrock-agent', region_name='us-east-1')
    
    try:
        aliases_response = bedrock_client.list_agent_aliases(agentId=agent_id)
        aliases = aliases_response.get('agentAliasSummaries', [])
        
        prepared_aliases = [a for a in aliases if a['agentAliasStatus'] == 'PREPARED']
        
        if not prepared_aliases:
            print(f"❌ No prepared aliases found")
            return False
        
        alias_id = prepared_aliases[0]['agentAliasId']
        alias_name = prepared_aliases[0]['agentAliasName']
        
        print(f"Testing with alias: {alias_name} ({alias_id})")
        
        # Test with a simple query
        test_query = "What time is it?"
        
        response = runtime_client.invoke_agent(
            agentId=agent_id,
            agentAliasId=alias_id,
            sessionId='test-new-role',
            inputText=test_query,
            enableTrace=True
        )
        
        # Process response
        full_response = ''
        trace_count = 0
        
        if 'completion' in response:
            for event in response['completion']:
                if 'chunk' in event:
                    chunk = event['chunk']
                    if 'bytes' in chunk:
                        content = chunk['bytes'].decode('utf-8')
                        full_response += content
                elif 'trace' in event:
                    trace_count += 1
        
        if full_response:
            print(f"✅ SUCCESS!")
            print(f"Query: {test_query}")
            print(f"Response: {full_response}")
            print(f"Trace entries: {trace_count}")
            return True
        else:
            print(f"⚠️  Got response but no content (traces: {trace_count})")
            return False
        
    except ClientError as e:
        error_code = e.response['Error']['Code']
        error_message = e.response['Error']['Message']
        print(f"❌ Test failed [{error_code}]: {error_message}")
        return False
    
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False


def main():
    """Main function to create new service role and update agent."""
    
    print("🔧 Create New Service Role and Update Agent")
    print("=" * 50)
    print("This often fixes the 'access denied' issue with Bedrock agents")
    print()
    
    agent_id = "ZJV0LDMR4Q"
    
    # Step 1: Create new service role
    new_role_arn = create_new_bedrock_service_role()
    
    if not new_role_arn:
        print(f"\n❌ Failed to create new service role")
        return
    
    # Step 2: Wait for role to propagate
    print(f"\n⏳ Waiting 30 seconds for IAM role to propagate...")
    time.sleep(30)
    
    # Step 3: Update agent to use new role
    update_success = update_agent_service_role(agent_id, new_role_arn)
    
    if not update_success:
        print(f"\n❌ Failed to update agent")
        return
    
    # Step 4: Prepare agent
    prepare_success = prepare_agent(agent_id)
    
    if not prepare_success:
        print(f"\n❌ Failed to prepare agent")
        return
    
    # Step 5: Wait for preparation
    preparation_success = wait_for_agent_preparation(agent_id)
    
    if not preparation_success:
        print(f"\n❌ Agent preparation did not complete successfully")
        return
    
    # Step 6: Test the agent
    test_success = test_agent_after_update(agent_id)
    
    # Final summary
    print(f"\n" + "=" * 50)
    print(f"🎯 FINAL RESULT")
    print("=" * 50)
    
    if test_success:
        print("🎉 SUCCESS! The agent is now working with the new service role!")
        print()
        print("✅ New service role created and configured")
        print("✅ Agent updated and prepared")
        print("✅ Agent test passed")
        print()
        print(f"🔧 New Service Role ARN:")
        print(f"   {new_role_arn}")
        print()
        print("The 'access denied' issue has been resolved!")
        
    else:
        print("❌ The agent is still not working after creating a new service role")
        print()
        print("✅ New service role created")
        print("✅ Agent updated and prepared")
        print("❌ Agent test failed")
        print()
        print("There may be additional issues beyond the service role configuration.")


if __name__ == "__main__":
    main()