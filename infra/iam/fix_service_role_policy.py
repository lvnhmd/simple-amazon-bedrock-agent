#!/usr/bin/env python3
"""
Fix the service role policy to point to the correct Lambda function.
"""

import boto3
import json
from botocore.exceptions import ClientError


def fix_service_role_policy():
    """Fix the BedrockAgentServiceRole policy to point to the correct Lambda function."""
    
    print("🔧 Fixing Service Role Policy")
    print("=" * 30)
    
    iam_client = boto3.client('iam')
    lambda_client = boto3.client('lambda', region_name='us-east-1')
    
    # Get the correct Lambda function ARN
    try:
        lambda_response = lambda_client.get_function(FunctionName='DateTimeFunction')
        correct_lambda_arn = lambda_response['Configuration']['FunctionArn']
        print(f"✓ Correct Lambda ARN: {correct_lambda_arn}")
    except Exception as e:
        print(f"❌ Error getting Lambda function: {e}")
        return False
    
    # Update the service role policy
    role_name = 'BedrockAgentServiceRole'
    policy_name = 'BedrockAgentLambdaInvoke'
    
    # Create the correct policy document
    policy_document = {
        "Version": "2012-10-17",
        "Statement": [
            {
                "Effect": "Allow",
                "Action": [
                    "lambda:InvokeFunction"
                ],
                "Resource": correct_lambda_arn
            }
        ]
    }
    
    try:
        # Update the inline policy
        iam_client.put_role_policy(
            RoleName=role_name,
            PolicyName=policy_name,
            PolicyDocument=json.dumps(policy_document)
        )
        
        print(f"✅ Updated policy '{policy_name}' in role '{role_name}'")
        print(f"   Now points to: {correct_lambda_arn}")
        
        # Verify the update
        policy_response = iam_client.get_role_policy(
            RoleName=role_name,
            PolicyName=policy_name
        )
        
        updated_policy = policy_response['PolicyDocument']
        resource = updated_policy['Statement'][0]['Resource']
        
        if resource == correct_lambda_arn:
            print(f"✅ Policy update verified successfully")
            return True
        else:
            print(f"❌ Policy update verification failed")
            print(f"   Expected: {correct_lambda_arn}")
            print(f"   Got: {resource}")
            return False
        
    except ClientError as e:
        print(f"❌ Error updating policy: {e}")
        return False


def test_agent_after_fix():
    """Test the agent after fixing the policy."""
    
    print(f"\n🧪 Testing Agent After Fix")
    print("=" * 25)
    
    runtime_client = boto3.client('bedrock-agent-runtime', region_name='us-east-1')
    
    agent_id = "ZJV0LDMR4Q"
    agent_alias_id = "TSTALIASID"
    
    try:
        response = runtime_client.invoke_agent(
            agentId=agent_id,
            agentAliasId=agent_alias_id,
            sessionId='test-after-fix',
            inputText='What time is it?',
            enableTrace=False
        )
        
        # Process response
        full_response = ''
        if 'completion' in response:
            for event in response['completion']:
                if 'chunk' in event:
                    chunk = event['chunk']
                    if 'bytes' in chunk:
                        content = chunk['bytes'].decode('utf-8')
                        full_response += content
        
        print(f"✅ Agent test successful!")
        print(f"Response: {full_response}")
        return True
        
    except ClientError as e:
        error_code = e.response['Error']['Code']
        error_message = e.response['Error']['Message']
        print(f"❌ Agent test failed [{error_code}]: {error_message}")
        return False
    
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False


def main():
    """Main function."""
    print("🔧 Service Role Policy Fix")
    print("=" * 25)
    
    # Fix the policy
    policy_fixed = fix_service_role_policy()
    
    if policy_fixed:
        print(f"\n⏳ Waiting 10 seconds for policy to propagate...")
        import time
        time.sleep(10)
        
        # Test the agent
        test_success = test_agent_after_fix()
        
        if test_success:
            print(f"\n🎉 Success! The agent is now working correctly.")
            print(f"The service role policy has been fixed to point to the correct Lambda function.")
        else:
            print(f"\n⚠️  Policy was fixed but agent test still failed.")
            print(f"There may be other issues to investigate.")
    else:
        print(f"\n❌ Failed to fix the service role policy.")


if __name__ == "__main__":
    main()