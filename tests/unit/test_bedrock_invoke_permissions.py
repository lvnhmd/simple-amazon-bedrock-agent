#!/usr/bin/env python3
"""
Test specific Bedrock invoke permissions.
"""

import boto3
import json
from botocore.exceptions import ClientError


def test_bedrock_runtime_permissions():
    """Test bedrock-runtime permissions."""
    
    print("🔍 Testing Bedrock Runtime Permissions")
    print("=" * 40)
    
    # Test basic bedrock-runtime access
    bedrock_runtime = boto3.client('bedrock-runtime', region_name='us-east-1')
    
    model_id = 'anthropic.claude-3-haiku-20240307-v1:0'
    
    test_prompt = {
        "anthropic_version": "bedrock-2023-05-31",
        "max_tokens": 50,
        "messages": [
            {
                "role": "user",
                "content": "Say hello"
            }
        ]
    }
    
    try:
        response = bedrock_runtime.invoke_model(
            modelId=model_id,
            body=json.dumps(test_prompt)
        )
        
        print("✅ bedrock:InvokeModel - OK")
        return True
        
    except ClientError as e:
        print(f"❌ bedrock:InvokeModel - {e.response['Error']['Code']}")
        return False


def test_agent_runtime_permissions():
    """Test bedrock-agent-runtime permissions with a simple call."""
    
    print("\n🔍 Testing Agent Runtime Permissions")
    print("=" * 40)
    
    # Test if we can at least make a call to bedrock-agent-runtime
    # Even if it fails, we can see what type of error we get
    
    runtime_client = boto3.client('bedrock-agent-runtime', region_name='us-east-1')
    
    # Try with obviously invalid parameters to see what error we get
    try:
        runtime_client.invoke_agent(
            agentId='INVALID',
            agentAliasId='INVALID',
            sessionId='test',
            inputText='test'
        )
        
    except ClientError as e:
        error_code = e.response['Error']['Code']
        error_message = e.response['Error']['Message']
        
        print(f"Error with invalid parameters: [{error_code}] {error_message}")
        
        if error_code == 'AccessDeniedException':
            print("❌ Access denied - missing bedrock:InvokeAgent permission")
            return False
        elif error_code == 'ResourceNotFoundException':
            print("✅ Service accessible - got expected ResourceNotFound error")
            return True
        elif error_code == 'ValidationException':
            print("✅ Service accessible - got expected Validation error")
            return True
        else:
            print(f"⚠️  Unexpected error: {error_code}")
            return False
    
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False


def check_iam_policies():
    """Check the current user's IAM policies."""
    
    print("\n🔍 Checking IAM Policies")
    print("=" * 25)
    
    sts_client = boto3.client('sts')
    iam_client = boto3.client('iam')
    
    try:
        # Get current user
        identity = sts_client.get_caller_identity()
        user_arn = identity['Arn']
        
        if ':user/' in user_arn:
            user_name = user_arn.split('/')[-1]
            print(f"Current user: {user_name}")
            
            # Get attached policies
            try:
                policies_response = iam_client.list_attached_user_policies(UserName=user_name)
                attached_policies = policies_response['AttachedPolicies']
                
                print(f"Attached managed policies:")
                for policy in attached_policies:
                    print(f"  • {policy['PolicyName']} ({policy['PolicyArn']})")
                    
                    # Check if it's a Bedrock policy
                    if 'Bedrock' in policy['PolicyName']:
                        print(f"    ✅ Bedrock policy found")
                
                # Check for AmazonBedrockFullAccess specifically
                bedrock_full_access = any(
                    'AmazonBedrockFullAccess' in policy['PolicyName'] 
                    for policy in attached_policies
                )
                
                if bedrock_full_access:
                    print("✅ AmazonBedrockFullAccess policy attached")
                else:
                    print("❌ AmazonBedrockFullAccess policy NOT attached")
                    print("💡 This may be the issue - attach AmazonBedrockFullAccess policy")
                
                return bedrock_full_access
                
            except Exception as e:
                print(f"Error checking user policies: {e}")
                return False
        
        elif ':role/' in user_arn:
            print("Current identity is a role - policy checking not implemented")
            return True
        
        else:
            print(f"Unknown identity type: {user_arn}")
            return False
    
    except Exception as e:
        print(f"Error checking IAM: {e}")
        return False


def simulate_agent_invoke():
    """Simulate the exact agent invoke call to see detailed error."""
    
    print("\n🔍 Simulating Agent Invoke")
    print("=" * 30)
    
    runtime_client = boto3.client('bedrock-agent-runtime', region_name='us-east-1')
    
    # Use real agent parameters
    agent_id = "ZJV0LDMR4Q"
    agent_alias_id = "TSTALIASID"
    
    try:
        # Enable detailed error logging
        import logging
        logging.basicConfig(level=logging.DEBUG)
        
        response = runtime_client.invoke_agent(
            agentId=agent_id,
            agentAliasId=agent_alias_id,
            sessionId='debug-test',
            inputText='Hello'
        )
        
        print("✅ Agent invoke successful!")
        return True
        
    except ClientError as e:
        error_code = e.response['Error']['Code']
        error_message = e.response['Error']['Message']
        request_id = e.response.get('ResponseMetadata', {}).get('RequestId', 'Unknown')
        
        print(f"❌ Agent invoke failed:")
        print(f"   Error Code: {error_code}")
        print(f"   Message: {error_message}")
        print(f"   Request ID: {request_id}")
        
        # Check for specific error patterns
        if 'Access denied' in error_message:
            print("💡 This is definitely a permissions issue")
            print("   Check that your user has bedrock:InvokeAgent permission")
        
        return False
    
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False


def main():
    """Run all permission tests."""
    
    print("🔐 Bedrock Permissions Diagnostic")
    print("=" * 35)
    
    results = {}
    
    # Test different permission levels
    results['bedrock_runtime'] = test_bedrock_runtime_permissions()
    results['agent_runtime'] = test_agent_runtime_permissions()
    results['iam_policies'] = check_iam_policies()
    results['agent_invoke'] = simulate_agent_invoke()
    
    # Summary
    print(f"\n📊 Permission Test Results")
    print("=" * 25)
    
    for test, result in results.items():
        status = "✅ OK" if result else "❌ FAIL"
        print(f"{test.replace('_', ' ').title()}: {status}")
    
    # Recommendations
    print(f"\n💡 Recommendations")
    print("=" * 15)
    
    if not results['iam_policies']:
        print("1. Attach AmazonBedrockFullAccess managed policy to your user")
        print("   aws iam attach-user-policy --user-name YOUR_USER --policy-arn arn:aws:iam::aws:policy/AmazonBedrockFullAccess")
    
    if results['bedrock_runtime'] and not results['agent_invoke']:
        print("2. The issue is specifically with bedrock:InvokeAgent permission")
        print("   Ensure your policy includes this action")
    
    if not results['agent_runtime']:
        print("3. Basic bedrock-agent-runtime access is blocked")
        print("   Check your IAM policies for bedrock-agent-runtime permissions")


if __name__ == "__main__":
    main()