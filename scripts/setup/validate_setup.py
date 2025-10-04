#!/usr/bin/env python3
"""
Complete validation script for Bedrock Agent Tutorial setup.
This script validates all components of the deployment including Lambda function,
IAM roles, Bedrock agent, action groups, and end-to-end functionality.
"""

import json
import boto3
import logging
import yaml
from botocore.exceptions import ClientError

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class SetupValidator:
    def __init__(self):
        """Initialize the validator with AWS clients."""
        self.lambda_client = boto3.client('lambda')
        self.iam_client = boto3.client('iam')
        self.bedrock_client = boto3.client('bedrock-agent')
        self.bedrock_runtime_client = boto3.client('bedrock-agent-runtime')
        self.account_id = boto3.client('sts').get_caller_identity()['Account']
        self.region = boto3.Session().region_name or 'us-east-1'
        
        # Load configuration files
        self.deployment_info = self.load_json_file('deployment_info.json')
        self.agent_info = self.load_json_file('agent_info.json')
        self.config = self.load_deployment_config()
    
    def load_json_file(self, filename):
        """Load JSON file with error handling."""
        try:
            with open(filename, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            logger.warning(f"{filename} not found - some validations may be skipped")
            return {}
        except json.JSONDecodeError as e:
            logger.error(f"Error parsing {filename}: {e}")
            return {}
    
    def load_deployment_config(self):
        """Load deployment configuration."""
        try:
            with open('deployment/deployment_config.json', 'r') as f:
                config = json.load(f)
            return config['deployment']
        except Exception as e:
            logger.warning(f"Could not load deployment config: {e}")
            return {}
    
    def validate_lambda_function(self):
        """Validate Lambda function deployment and configuration."""
        print("=== Lambda Function Validation ===")
        
        if not self.deployment_info:
            print("⚠ No deployment info available - skipping Lambda validation")
            return False
        
        function_name = self.deployment_info.get('function_name')
        if not function_name:
            print("✗ Function name not found in deployment info")
            return False
        
        try:
            # Check function exists
            response = self.lambda_client.get_function(FunctionName=function_name)
            function_arn = response['Configuration']['FunctionArn']
            runtime = response['Configuration']['Runtime']
            handler = response['Configuration']['Handler']
            
            print(f"✓ Lambda function exists: {function_name}")
            print(f"  ARN: {function_arn}")
            print(f"  Runtime: {runtime}")
            print(f"  Handler: {handler}")
            
            # Test function invocation
            test_event = {
                "actionGroup": "TimeActions",
                "apiPath": "/get-current-date-and-time",
                "httpMethod": "GET",
                "sessionAttributes": {},
                "promptSessionAttributes": {}
            }
            
            invoke_response = self.lambda_client.invoke(
                FunctionName=function_name,
                Payload=json.dumps(test_event)
            )
            
            if invoke_response['StatusCode'] == 200:
                payload = json.loads(invoke_response['Payload'].read())
                print("✓ Lambda function test invocation successful")
                
                # Validate response structure
                if 'messageVersion' in payload and 'response' in payload:
                    print("✓ Response structure is correct")
                    
                    response_body = payload.get('response', {}).get('responseBody', {})
                    if 'application/json' in response_body:
                        body_content = json.loads(response_body['application/json']['body'])
                        if 'date' in body_content and 'time' in body_content:
                            print("✓ Date and time data present in response")
                        else:
                            print("✗ Date/time data missing from response")
                            return False
                    else:
                        print("✗ JSON response body not found")
                        return False
                else:
                    print("✗ Invalid response structure")
                    return False
            else:
                print(f"✗ Lambda function test failed with status: {invoke_response['StatusCode']}")
                return False
            
            # Check resource-based policy
            try:
                policy_response = self.lambda_client.get_policy(FunctionName=function_name)
                policy = json.loads(policy_response['Policy'])
                
                bedrock_allowed = False
                for statement in policy.get('Statement', []):
                    principal = statement.get('Principal', {})
                    if isinstance(principal, dict) and principal.get('Service') == 'bedrock.amazonaws.com':
                        bedrock_allowed = True
                        break
                
                if bedrock_allowed:
                    print("✓ Resource-based policy allows Bedrock invocation")
                else:
                    print("✗ Resource-based policy does not allow Bedrock")
                    return False
                    
            except ClientError as e:
                if e.response['Error']['Code'] == 'ResourceNotFoundException':
                    print("⚠ No resource-based policy found")
                else:
                    print(f"✗ Error checking resource policy: {e}")
                    return False
            
            return True
            
        except ClientError as e:
            if e.response['Error']['Code'] == 'ResourceNotFoundException':
                print(f"✗ Lambda function '{function_name}' not found")
            else:
                print(f"✗ Error validating Lambda function: {e}")
            return False
        except Exception as e:
            print(f"✗ Unexpected error validating Lambda function: {e}")
            return False
    
    def validate_iam_roles(self):
        """Validate IAM roles and policies."""
        print("\n=== IAM Roles Validation ===")
        
        if not self.deployment_info:
            print("⚠ No deployment info available - skipping IAM validation")
            return False
        
        success = True
        
        # Validate Lambda execution role
        if 'lambda_execution_role' in self.config.get('iam_roles', {}):
            role_name = self.config['iam_roles']['lambda_execution_role']['name']
            if self.validate_iam_role(role_name, 'lambda.amazonaws.com'):
                print(f"✓ Lambda execution role validated: {role_name}")
            else:
                print(f"✗ Lambda execution role validation failed: {role_name}")
                success = False
        
        # Validate Bedrock service role
        if 'bedrock_agent_role' in self.config.get('iam_roles', {}):
            role_name = self.config['iam_roles']['bedrock_agent_role']['name']
            if self.validate_iam_role(role_name, 'bedrock.amazonaws.com'):
                print(f"✓ Bedrock service role validated: {role_name}")
                
                # Check inline policy
                policy_name = self.config['iam_roles']['bedrock_agent_role']['inline_policies'][0]['name']
                if self.validate_inline_policy(role_name, policy_name):
                    print(f"✓ Inline policy validated: {policy_name}")
                else:
                    print(f"✗ Inline policy validation failed: {policy_name}")
                    success = False
            else:
                print(f"✗ Bedrock service role validation failed: {role_name}")
                success = False
        
        return success
    
    def validate_iam_role(self, role_name, expected_service):
        """Validate individual IAM role."""
        try:
            response = self.iam_client.get_role(RoleName=role_name)
            assume_role_policy = response['Role']['AssumeRolePolicyDocument']
            
            # Check trust policy
            if expected_service in json.dumps(assume_role_policy):
                return True
            else:
                print(f"  ✗ Trust policy does not allow {expected_service}")
                return False
                
        except ClientError as e:
            if e.response['Error']['Code'] == 'NoSuchEntity':
                print(f"  ✗ Role '{role_name}' does not exist")
            else:
                print(f"  ✗ Error checking role: {e}")
            return False
    
    def validate_inline_policy(self, role_name, policy_name):
        """Validate inline policy for Lambda invocation."""
        try:
            response = self.iam_client.get_role_policy(
                RoleName=role_name,
                PolicyName=policy_name
            )
            
            policy_document = response['PolicyDocument']
            lambda_arn = self.deployment_info.get('lambda_arn', '')
            
            # Check for lambda:InvokeFunction permission
            for statement in policy_document.get('Statement', []):
                actions = statement.get('Action', [])
                if isinstance(actions, str):
                    actions = [actions]
                
                if 'lambda:InvokeFunction' in actions:
                    resource = statement.get('Resource', '')
                    if resource == lambda_arn:
                        return True
            
            print(f"  ✗ Policy does not grant lambda:InvokeFunction for correct ARN")
            return False
            
        except ClientError as e:
            print(f"  ✗ Error checking inline policy: {e}")
            return False
    
    def validate_bedrock_agent(self):
        """Validate Bedrock agent configuration."""
        print("\n=== Bedrock Agent Validation ===")
        
        if not self.agent_info:
            print("⚠ No agent info available - skipping agent validation")
            return False
        
        agent_id = self.agent_info.get('agent_id')
        if not agent_id:
            print("✗ Agent ID not found in agent info")
            return False
        
        try:
            # Check agent exists and is prepared
            response = self.bedrock_client.get_agent(agentId=agent_id)
            agent = response['agent']
            
            print(f"✓ Bedrock agent exists: {agent['agentName']}")
            print(f"  Agent ID: {agent_id}")
            print(f"  Status: {agent['agentStatus']}")
            print(f"  Foundation Model: {agent['foundationModel']}")
            
            if agent['agentStatus'] != 'PREPARED':
                print("⚠ Agent is not in PREPARED status")
                return False
            
            # Check action groups
            action_groups = self.bedrock_client.list_agent_action_groups(
                agentId=agent_id,
                agentVersion='DRAFT'
            )
            
            if action_groups.get('actionGroupSummaries'):
                print("✓ Action groups found:")
                for ag in action_groups['actionGroupSummaries']:
                    print(f"  - {ag['actionGroupName']} ({ag['actionGroupState']})")
            else:
                print("✗ No action groups found")
                return False
            
            # Check alias
            alias_id = self.agent_info.get('alias_id')
            if alias_id:
                try:
                    alias_response = self.bedrock_client.get_agent_alias(
                        agentId=agent_id,
                        agentAliasId=alias_id
                    )
                    print(f"✓ Agent alias exists: {alias_response['agentAlias']['agentAliasName']}")
                except ClientError:
                    print("⚠ Agent alias not found or not accessible")
            
            return True
            
        except ClientError as e:
            print(f"✗ Error validating Bedrock agent: {e}")
            return False
    
    def validate_api_schema(self):
        """Validate OpenAPI schema file."""
        print("\n=== API Schema Validation ===")
        
        schema_files = ['action_group_schema.yaml', 'deployment/api_schema/time_api_schema.yaml']
        
        for schema_file in schema_files:
            try:
                with open(schema_file, 'r') as f:
                    schema = yaml.safe_load(f)
                
                print(f"✓ Schema file found and valid: {schema_file}")
                
                # Check required fields
                required_fields = ['openapi', 'info', 'paths']
                for field in required_fields:
                    if field in schema:
                        print(f"  ✓ Required field present: {field}")
                    else:
                        print(f"  ✗ Missing required field: {field}")
                        return False
                
                # Check paths
                if '/get-current-date-and-time' in schema.get('paths', {}):
                    print("  ✓ Expected endpoint found: /get-current-date-and-time")
                else:
                    print("  ✗ Expected endpoint not found")
                    return False
                
                return True
                
            except FileNotFoundError:
                continue
            except yaml.YAMLError as e:
                print(f"✗ YAML parsing error in {schema_file}: {e}")
                return False
        
        print("✗ No valid API schema file found")
        return False
    
    def test_end_to_end(self):
        """Test end-to-end agent functionality."""
        print("\n=== End-to-End Testing ===")
        
        if not self.agent_info:
            print("⚠ No agent info available - skipping end-to-end test")
            return False
        
        agent_id = self.agent_info.get('agent_id')
        alias_id = self.agent_info.get('alias_id', 'TSTALIASID')
        
        if not agent_id:
            print("✗ Agent ID not available for testing")
            return False
        
        try:
            # Test agent invocation
            test_prompts = [
                "What time is it?",
                "Can you tell me today's date?",
                "What's the current date and time?"
            ]
            
            for prompt in test_prompts:
                print(f"Testing prompt: '{prompt}'")
                
                try:
                    response = self.bedrock_runtime_client.invoke_agent(
                        agentId=agent_id,
                        agentAliasId=alias_id,
                        sessionId='test-session-123',
                        inputText=prompt
                    )
                    
                    # Process streaming response
                    response_text = ""
                    for event in response['completion']:
                        if 'chunk' in event:
                            chunk = event['chunk']
                            if 'bytes' in chunk:
                                response_text += chunk['bytes'].decode('utf-8')
                    
                    if response_text:
                        print(f"  ✓ Response received: {response_text[:100]}...")
                    else:
                        print("  ⚠ Empty response received")
                        
                except ClientError as e:
                    print(f"  ✗ Error invoking agent: {e}")
                    return False
            
            print("✓ End-to-end testing completed successfully")
            return True
            
        except Exception as e:
            print(f"✗ End-to-end testing failed: {e}")
            return False
    
    def run_complete_validation(self):
        """Run complete validation of the setup."""
        print("=== Complete Bedrock Agent Setup Validation ===")
        print()
        
        validation_results = {
            'lambda_function': self.validate_lambda_function(),
            'iam_roles': self.validate_iam_roles(),
            'bedrock_agent': self.validate_bedrock_agent(),
            'api_schema': self.validate_api_schema(),
            'end_to_end': self.test_end_to_end()
        }
        
        print("\n=== Validation Summary ===")
        all_passed = True
        
        for component, passed in validation_results.items():
            status = "✓ PASS" if passed else "✗ FAIL"
            print(f"{component.replace('_', ' ').title()}: {status}")
            if not passed:
                all_passed = False
        
        print()
        if all_passed:
            print("🎉 All validations passed! Your Bedrock agent is ready to use.")
            print()
            print("You can now:")
            print("- Test the agent in the AWS Bedrock console")
            print("- Use the Python SDK to invoke the agent programmatically")
            print("- Deploy to production with confidence")
        else:
            print("⚠ Some validations failed. Please review the issues above.")
            print()
            print("Common fixes:")
            print("- Ensure all deployment scripts have been run successfully")
            print("- Check IAM permissions and role trust policies")
            print("- Verify the agent is in PREPARED status")
            print("- Confirm action groups are properly configured")
        
        return all_passed

def main():
    """Main validation function."""
    try:
        validator = SetupValidator()
        success = validator.run_complete_validation()
        return success
        
    except Exception as e:
        logger.error(f"Validation failed: {e}")
        return False

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)