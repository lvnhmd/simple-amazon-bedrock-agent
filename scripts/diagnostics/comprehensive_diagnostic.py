#!/usr/bin/env python3
"""
Comprehensive Bedrock diagnostic to identify all possible issues.
"""

import boto3
import json
from botocore.exceptions import ClientError


def check_bedrock_model_access():
    """Check if Claude 3 Haiku model access is enabled."""
    
    print("🔍 Checking Bedrock Model Access")
    print("=" * 35)
    
    bedrock_client = boto3.client('bedrock', region_name='us-east-1')
    
    try:
        # List foundation models
        response = bedrock_client.list_foundation_models()
        models = response.get('modelSummaries', [])
        
        claude_haiku_found = False
        claude_haiku_available = False
        
        for model in models:
            if 'claude-3-haiku' in model['modelId']:
                claude_haiku_found = True
                print(f"✓ Found model: {model['modelId']}")
                print(f"  Status: {model.get('modelLifecycle', {}).get('status', 'Unknown')}")
                
                # Check if model is available for inference
                if model.get('inferenceTypesSupported'):
                    print(f"  Inference types: {model['inferenceTypesSupported']}")
                    if 'ON_DEMAND' in model['inferenceTypesSupported']:
                        claude_haiku_available = True
        
        if not claude_haiku_found:
            print("❌ Claude 3 Haiku model not found")
            print("💡 You may need to request model access in the Bedrock console")
            return False
        
        if not claude_haiku_available:
            print("❌ Claude 3 Haiku model not available for inference")
            print("💡 Request model access in the Bedrock console")
            return False
        
        print("✅ Claude 3 Haiku model access confirmed")
        return True
        
    except ClientError as e:
        error_code = e.response['Error']['Code']
        if error_code == 'AccessDeniedException':
            print("❌ Access denied to Bedrock service")
            print("💡 Check your IAM permissions for Bedrock")
        else:
            print(f"❌ Error checking models: {e}")
        return False


def check_user_permissions():
    """Check the current user's Bedrock permissions."""
    
    print("\n🔍 Checking User Permissions")
    print("=" * 30)
    
    sts_client = boto3.client('sts')
    
    try:
        # Get current user identity
        identity = sts_client.get_caller_identity()
        user_arn = identity['Arn']
        print(f"Current user: {user_arn}")
        
        # Test basic Bedrock operations
        bedrock_client = boto3.client('bedrock-agent', region_name='us-east-1')
        
        # Test list agents
        try:
            bedrock_client.list_agents()
            print("✓ bedrock-agent:ListAgents - OK")
        except ClientError as e:
            print(f"❌ bedrock-agent:ListAgents - {e.response['Error']['Code']}")
        
        # Test bedrock-agent-runtime
        runtime_client = boto3.client('bedrock-agent-runtime', region_name='us-east-1')
        
        # We can't test InvokeAgent without valid parameters, but we can check if the service is accessible
        print("✓ bedrock-agent-runtime client initialized")
        
        return True
        
    except Exception as e:
        print(f"❌ Error checking permissions: {e}")
        return False


def test_lambda_function_directly():
    """Test the Lambda function directly to ensure it works."""
    
    print("\n🔍 Testing Lambda Function Directly")
    print("=" * 40)
    
    lambda_client = boto3.client('lambda', region_name='us-east-1')
    
    # Test payload that mimics Bedrock agent invocation
    test_payload = {
        "actionGroup": "TimeActions",
        "apiPath": "/get-current-date-and-time",
        "httpMethod": "GET",
        "sessionAttributes": {},
        "promptSessionAttributes": {}
    }
    
    try:
        response = lambda_client.invoke(
            FunctionName='DateTimeFunction',
            Payload=json.dumps(test_payload)
        )
        
        # Read response
        payload = response['Payload'].read()
        result = json.loads(payload)
        
        print(f"✅ Lambda function test successful")
        print(f"Response: {json.dumps(result, indent=2)}")
        
        return True
        
    except Exception as e:
        print(f"❌ Lambda function test failed: {e}")
        return False


def check_region_availability():
    """Check if Bedrock agents are available in the current region."""
    
    print("\n🔍 Checking Region Availability")
    print("=" * 35)
    
    region = 'us-east-1'
    
    # Bedrock agents are available in specific regions
    supported_regions = [
        'us-east-1',
        'us-west-2', 
        'eu-west-1',
        'ap-southeast-1',
        'ap-northeast-1'
    ]
    
    if region in supported_regions:
        print(f"✅ Region {region} supports Bedrock agents")
        return True
    else:
        print(f"❌ Region {region} may not support Bedrock agents")
        print(f"Supported regions: {supported_regions}")
        return False


def test_minimal_bedrock_invocation():
    """Test a minimal Bedrock model invocation to check basic access."""
    
    print("\n🔍 Testing Basic Bedrock Model Access")
    print("=" * 40)
    
    bedrock_runtime = boto3.client('bedrock-runtime', region_name='us-east-1')
    
    # Test with Claude 3 Haiku
    model_id = 'anthropic.claude-3-haiku-20240307-v1:0'
    
    test_prompt = {
        "anthropic_version": "bedrock-2023-05-31",
        "max_tokens": 100,
        "messages": [
            {
                "role": "user",
                "content": "Hello, can you respond with just 'Hello back!'?"
            }
        ]
    }
    
    try:
        response = bedrock_runtime.invoke_model(
            modelId=model_id,
            body=json.dumps(test_prompt)
        )
        
        response_body = json.loads(response['body'].read())
        print(f"✅ Basic Bedrock model invocation successful")
        print(f"Model response: {response_body.get('content', [{}])[0].get('text', 'No text')}")
        
        return True
        
    except ClientError as e:
        error_code = e.response['Error']['Code']
        error_message = e.response['Error']['Message']
        
        print(f"❌ Basic Bedrock invocation failed [{error_code}]: {error_message}")
        
        if error_code == 'AccessDeniedException':
            print("💡 Model access not granted - go to Bedrock console and request model access")
        elif error_code == 'ValidationException':
            print("💡 Model ID or request format issue")
        
        return False
    
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False


def main():
    """Run comprehensive diagnostic."""
    
    print("🏥 Comprehensive Bedrock Diagnostic")
    print("=" * 40)
    
    results = {}
    
    # Run all checks
    results['model_access'] = check_bedrock_model_access()
    results['user_permissions'] = check_user_permissions()
    results['lambda_function'] = test_lambda_function_directly()
    results['region_availability'] = check_region_availability()
    results['basic_bedrock'] = test_minimal_bedrock_invocation()
    
    # Summary
    print(f"\n📊 Diagnostic Summary")
    print("=" * 20)
    
    for check, result in results.items():
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{check.replace('_', ' ').title()}: {status}")
    
    # Recommendations
    print(f"\n💡 Recommendations")
    print("=" * 15)
    
    if not results['model_access']:
        print("1. Go to Amazon Bedrock console → Model access")
        print("   Request access to Claude 3 Haiku model")
    
    if not results['basic_bedrock']:
        print("2. Ensure you have bedrock:InvokeModel permission")
        print("   This is required for basic Bedrock functionality")
    
    if not results['user_permissions']:
        print("3. Check your IAM user/role has AmazonBedrockFullAccess policy")
    
    if results['lambda_function'] and results['model_access'] and results['user_permissions']:
        print("4. All components look good - the issue may be with agent configuration")
        print("   Try recreating the agent or checking action group configuration")
    
    # Overall status
    all_passed = all(results.values())
    
    if all_passed:
        print(f"\n🎉 All diagnostic checks passed!")
        print("The issue may be with specific agent configuration.")
    else:
        print(f"\n⚠️  Some diagnostic checks failed.")
        print("Address the failed items above before testing the agent.")


if __name__ == "__main__":
    main()