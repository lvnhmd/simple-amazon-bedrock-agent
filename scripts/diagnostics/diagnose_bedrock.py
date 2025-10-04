#!/usr/bin/env python3
"""
Comprehensive Bedrock Access Diagnostic Tool

This script diagnoses all possible causes of "Access denied when calling Bedrock" errors.
"""

import boto3
import json
import sys
from botocore.exceptions import ClientError


class BedrockAccessDiagnostic:
    """
    Comprehensive diagnostic tool for Bedrock access issues.
    """
    
    def __init__(self, region_name='us-east-1'):
        """Initialize the diagnostic tool."""
        self.region_name = region_name
        
        try:
            # Initialize clients
            self.bedrock_client = boto3.client('bedrock-agent', region_name=region_name)
            self.bedrock_runtime_client = boto3.client('bedrock-agent-runtime', region_name=region_name)
            self.iam_client = boto3.client('iam')
            self.sts_client = boto3.client('sts')
            
            # Get account information
            identity = self.sts_client.get_caller_identity()
            self.account_id = identity['Account']
            self.user_arn = identity['Arn']
            
            print(f"✓ AWS Account ID: {self.account_id}")
            print(f"✓ Region: {self.region_name}")
            print(f"✓ User/Role ARN: {self.user_arn}")
            
        except Exception as e:
            print(f"❌ Failed to initialize AWS clients: {e}")
            sys.exit(1)
    
    def check_user_permissions(self):
        """Check if the current user has permission to invoke Bedrock agents."""
        print("\n🔍 Checking User Permissions...")
        print("-" * 40)
        
        # Check if user can list agents
        try:
            response = self.bedrock_client.list_agents()
            agents = response.get('agentSummaries', [])
            print(f"✓ Can list agents: Found {len(agents)} agents")
            
            for agent in agents[:3]:  # Show first 3 agents
                print(f"  • {agent['agentName']} (ID: {agent['agentId']}, Status: {agent['agentStatus']})")
            
        except ClientError as e:
            error_code = e.response['Error']['Code']
            print(f"❌ Cannot list agents: {error_code}")
            if error_code == 'AccessDeniedException':
                print("  → Your user/role lacks bedrock:ListAgents permission")
                return False
        
        # Check if user can invoke agents (this is the key permission)
        print("\n🔍 Checking bedrock:InvokeAgent permission...")
        try:
            # We'll test this with a dummy call that should fail for other reasons
            # but not due to lack of bedrock:InvokeAgent permission
            self.bedrock_runtime_client.invoke_agent(
                agentId='DUMMY_AGENT_ID',
                agentAliasId='DUMMY_ALIAS_ID',
                sessionId='test-session',
                inputText='test'
            )
        except ClientError as e:
            error_code = e.response['Error']['Code']
            if error_code == 'AccessDeniedException':
                print("❌ No bedrock:InvokeAgent permission")
                print("  → Your user/role lacks permission to invoke Bedrock agents")
                return False
            elif error_code in ['ResourceNotFoundException', 'ValidationException']:
                print("✓ Has bedrock:InvokeAgent permission (dummy call failed as expected)")
            else:
                print(f"⚠️  Unexpected error testing invoke permission: {error_code}")
        
        return True
    
    def check_foundation_model_access(self):
        """Check if foundation models are accessible."""
        print("\n🔍 Checking Foundation Model Access...")
        print("-" * 40)
        
        try:
            bedrock_models_client = boto3.client('bedrock', region_name=self.region_name)
            response = bedrock_models_client.list_foundation_models()
            models = response.get('modelSummaries', [])
            
            claude_models = [m for m in models if 'claude' in m['modelId'].lower()]
            print(f"✓ Can access foundation models: {len(models)} total, {len(claude_models)} Claude models")
            
            # Check for the specific model used by the agent
            target_model = "anthropic.claude-3-haiku-20240307-v1:0"
            model_found = any(m['modelId'] == target_model for m in models)
            
            if model_found:
                print(f"✓ Target model available: {target_model}")
            else:
                print(f"❌ Target model not available: {target_model}")
                print("  → This could cause agent invocation failures")
                return False
            
        except ClientError as e:
            error_code = e.response['Error']['Code']
            print(f"❌ Cannot access foundation models: {error_code}")
            if error_code == 'AccessDeniedException':
                print("  → Your user/role lacks bedrock:ListFoundationModels permission")
            return False
        
        return True
    
    def check_agent_configuration(self, agent_id):
        """Check agent configuration and status."""
        print(f"\n🔍 Checking Agent Configuration: {agent_id}")
        print("-" * 50)
        
        try:
            # Get agent details
            response = self.bedrock_client.get_agent(agentId=agent_id)
            agent = response['agent']
            
            print(f"✓ Agent found: {agent['agentName']}")
            print(f"  Status: {agent['agentStatus']}")
            print(f"  Foundation Model: {agent.get('foundationModel', 'Not specified')}")
            print(f"  Service Role: {agent.get('agentResourceRoleArn', 'Not specified')}")
            
            # Check if agent is in correct state
            if agent['agentStatus'] != 'PREPARED':
                print(f"⚠️  Agent status is '{agent['agentStatus']}', should be 'PREPARED'")
                print("  → Try preparing the agent in the Bedrock console")
                return False
            
            # Check service role
            service_role_arn = agent.get('agentResourceRoleArn')
            if not service_role_arn:
                print("❌ No service role configured for agent")
                return False
            
            print(f"✓ Service role configured: {service_role_arn}")
            
        except ClientError as e:
            error_code = e.response['Error']['Code']
            print(f"❌ Cannot get agent details: {error_code}")
            if error_code == 'ResourceNotFoundException':
                print(f"  → Agent {agent_id} does not exist")
            elif error_code == 'AccessDeniedException':
                print("  → No permission to access agent details")
            return False
        
        return True
    
    def check_agent_aliases(self, agent_id):
        """Check agent aliases."""
        print(f"\n🔍 Checking Agent Aliases: {agent_id}")
        print("-" * 40)
        
        try:
            response = self.bedrock_client.list_agent_aliases(agentId=agent_id)
            aliases = response.get('agentAliasSummaries', [])
            
            print(f"Found {len(aliases)} aliases:")
            
            if not aliases:
                print("❌ No aliases found")
                print("  → You need to create an alias to invoke the agent")
                print("  → Go to Bedrock console → Agents → Your Agent → Aliases → Create Alias")
                return False
            
            for alias in aliases:
                alias_id = alias['agentAliasId']
                alias_name = alias['agentAliasName']
                alias_status = alias['agentAliasStatus']
                
                print(f"  • {alias_name} (ID: {alias_id}, Status: {alias_status})")
                
                if alias_status != 'PREPARED':
                    print(f"    ⚠️  Alias status is '{alias_status}', should be 'PREPARED'")
            
            # Check if there's at least one prepared alias
            prepared_aliases = [a for a in aliases if a['agentAliasStatus'] == 'PREPARED']
            if not prepared_aliases:
                print("❌ No prepared aliases found")
                print("  → All aliases must be in 'PREPARED' status to be invokable")
                return False
            
            print(f"✓ Found {len(prepared_aliases)} prepared aliases")
            return True
            
        except ClientError as e:
            error_code = e.response['Error']['Code']
            print(f"❌ Cannot list agent aliases: {error_code}")
            return False
    
    def check_action_groups(self, agent_id):
        """Check agent action groups."""
        print(f"\n🔍 Checking Action Groups: {agent_id}")
        print("-" * 35)
        
        try:
            response = self.bedrock_client.list_agent_action_groups(
                agentId=agent_id,
                agentVersion='DRAFT'
            )
            action_groups = response.get('actionGroupSummaries', [])
            
            print(f"Found {len(action_groups)} action groups:")
            
            if not action_groups:
                print("❌ No action groups found")
                print("  → Agent needs action groups to perform functions")
                return False
            
            for ag in action_groups:
                ag_name = ag['actionGroupName']
                ag_id = ag['actionGroupId']
                ag_state = ag['actionGroupState']
                
                print(f"  • {ag_name} (ID: {ag_id}, State: {ag_state})")
                
                if ag_state != 'ENABLED':
                    print(f"    ⚠️  Action group state is '{ag_state}', should be 'ENABLED'")
            
            enabled_groups = [ag for ag in action_groups if ag['actionGroupState'] == 'ENABLED']
            if not enabled_groups:
                print("❌ No enabled action groups found")
                return False
            
            print(f"✓ Found {len(enabled_groups)} enabled action groups")
            return True
            
        except ClientError as e:
            error_code = e.response['Error']['Code']
            print(f"❌ Cannot list action groups: {error_code}")
            return False
    
    def test_agent_invocation(self, agent_id, agent_alias_id='TSTALIASID'):
        """Test actual agent invocation."""
        print(f"\n🔍 Testing Agent Invocation: {agent_id}/{agent_alias_id}")
        print("-" * 55)
        
        try:
            response = self.bedrock_runtime_client.invoke_agent(
                agentId=agent_id,
                agentAliasId=agent_alias_id,
                sessionId='diagnostic-test-session',
                inputText='Hello, what time is it?'
            )
            
            print("✅ Agent invocation successful!")
            
            # Try to get some response content
            if 'completion' in response:
                completion_text = ""
                for event in response['completion']:
                    if 'chunk' in event:
                        chunk = event['chunk']
                        if 'bytes' in chunk:
                            completion_text += chunk['bytes'].decode('utf-8')
                
                if completion_text:
                    print(f"✓ Response received: {completion_text[:100]}...")
                else:
                    print("✓ Response structure received (no text content)")
            
            return True
            
        except ClientError as e:
            error_code = e.response['Error']['Code']
            error_message = e.response['Error']['Message']
            
            print(f"❌ Agent invocation failed: {error_code}")
            print(f"  Message: {error_message}")
            
            # Provide specific guidance based on error
            if error_code == 'AccessDeniedException':
                print("  → This is the error you're experiencing")
                print("  → Check user permissions and agent configuration above")
            elif error_code == 'ResourceNotFoundException':
                print("  → Agent or alias not found")
                print("  → Verify agent ID and alias ID are correct")
            elif error_code == 'ValidationException':
                print("  → Invalid parameters in request")
                print("  → Check agent ID and alias ID format")
            elif error_code == 'ThrottlingException':
                print("  → Request rate exceeded")
                print("  → Try again after a brief delay")
            
            return False
    
    def run_comprehensive_diagnostic(self, agent_id):
        """Run complete diagnostic."""
        print("🔧 Comprehensive Bedrock Access Diagnostic")
        print("=" * 50)
        
        results = {
            'user_permissions': False,
            'foundation_models': False,
            'agent_config': False,
            'agent_aliases': False,
            'action_groups': False,
            'invocation_test': False
        }
        
        # Run all checks
        results['user_permissions'] = self.check_user_permissions()
        results['foundation_models'] = self.check_foundation_model_access()
        results['agent_config'] = self.check_agent_configuration(agent_id)
        results['agent_aliases'] = self.check_agent_aliases(agent_id)
        results['action_groups'] = self.check_action_groups(agent_id)
        
        # Only test invocation if other checks pass
        if all(results.values()):
            results['invocation_test'] = self.test_agent_invocation(agent_id)
        
        # Summary
        print("\n📊 Diagnostic Summary")
        print("=" * 25)
        
        for check, passed in results.items():
            status = "✅ PASS" if passed else "❌ FAIL"
            check_name = check.replace('_', ' ').title()
            print(f"{check_name:20} {status}")
        
        # Recommendations
        print(f"\n💡 Recommendations")
        print("-" * 20)
        
        if not results['user_permissions']:
            print("1. Add these IAM permissions to your user/role:")
            print("   - bedrock:InvokeAgent")
            print("   - bedrock:ListAgents")
            print("   - bedrock:GetAgent")
            print("   - bedrock:ListAgentAliases")
        
        if not results['foundation_models']:
            print("2. Request access to Claude models in Bedrock console")
            print("   - Go to Bedrock console → Model access")
            print("   - Request access to Anthropic Claude models")
        
        if not results['agent_config']:
            print("3. Fix agent configuration:")
            print("   - Ensure agent is in PREPARED status")
            print("   - Verify service role is properly configured")
        
        if not results['agent_aliases']:
            print("4. Create and prepare agent alias:")
            print("   - Go to Bedrock console → Agents → Your Agent → Aliases")
            print("   - Create alias and ensure it's PREPARED")
        
        if not results['action_groups']:
            print("5. Configure action groups:")
            print("   - Run: python configure_agent_action_groups.py")
        
        failed_checks = sum(1 for passed in results.values() if not passed)
        if failed_checks == 0:
            print("🎉 All checks passed! Your agent should work correctly.")
        else:
            print(f"⚠️  {failed_checks} checks failed. Fix the issues above and try again.")
        
        return failed_checks == 0


def main():
    """Main function."""
    import argparse
    
    parser = argparse.ArgumentParser(
        description='Comprehensive Bedrock Access Diagnostic',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
This script performs a comprehensive diagnosis of Bedrock access issues.

Examples:
  # Diagnose specific agent
  python diagnose_bedrock_access.py O5XN2GFZIA
  
  # Diagnose with different region
  python diagnose_bedrock_access.py O5XN2GFZIA --region us-west-2
        """
    )
    
    parser.add_argument('agent_id', help='Bedrock agent ID to diagnose')
    parser.add_argument('--region', default='us-east-1',
                       help='AWS region (default: us-east-1)')
    
    args = parser.parse_args()
    
    try:
        diagnostic = BedrockAccessDiagnostic(region_name=args.region)
        success = diagnostic.run_comprehensive_diagnostic(args.agent_id)
        sys.exit(0 if success else 1)
        
    except Exception as e:
        print(f"❌ Diagnostic failed: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()