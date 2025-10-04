#!/usr/bin/env python3
"""
Check and fix the agent's service role configuration.
"""

import boto3
import json
from botocore.exceptions import ClientError


def check_agent_service_role(agent_id):
    """Check the agent's current service role."""
    bedrock_client = boto3.client('bedrock-agent', region_name='us-east-1')
    
    print(f"🔍 Checking Agent Service Role")
    print(f"Agent ID: {agent_id}")
    print("=" * 35)
    
    try:
        response = bedrock_client.get_agent(agentId=agent_id)
        agent = response['agent']
        
        current_role = agent.get('agentResourceRoleArn', 'Not set')
        print(f"Current service role: {current_role}")
        
        # Check if this role exists and has proper permissions
        if current_role != 'Not set':
            role_name = current_role.split('/')[-1]
            print(f"Role name: {role_name}")
            
            # Check role permissions
            iam_client = boto3.client('iam')
            
            try:
                # Get role details
                role_response = iam_client.get_role(RoleName=role_name)
                print(f"✓ Role exists")
                
                # Check trust policy
                trust_policy = role_response['Role']['AssumeRolePolicyDocument']
                print(f"Trust policy: {json.dumps(trust_policy, indent=2)}")
                
                # Check inline policies
                policies_response = iam_client.list_role_policies(RoleName=role_name)
                policies = policies_response['PolicyNames']
                print(f"Inline policies: {policies}")
                
                # Check each policy
                for policy_name in policies:
                    policy_response = iam_client.get_role_policy(
                        RoleName=role_name,
                        PolicyName=policy_name
                    )
                    policy_doc = policy_response['PolicyDocument']
                    print(f"\nPolicy '{policy_name}':")
                    print(json.dumps(policy_doc, indent=2))
                
                return role_name
                
            except ClientError as e:
                print(f"❌ Error checking role: {e}")
                return None
        
        return None
        
    except ClientError as e:
        print(f"❌ Error getting agent: {e}")
        return None


def update_agent_service_role(agent_id, new_role_arn):
    """Update the agent's service role."""
    bedrock_client = boto3.client('bedrock-agent', region_name='us-east-1')
    
    print(f"\n🔧 Updating Agent Service Role")
    print(f"New role: {new_role_arn}")
    print("=" * 35)
    
    try:
        response = bedrock_client.update_agent(
            agentId=agent_id,
            agentResourceRoleArn=new_role_arn
        )
        
        print(f"✅ Agent service role updated")
        print(f"Status: {response['agent']['agentStatus']}")
        
        # Prepare the agent
        print(f"\n🔄 Preparing agent...")
        prepare_response = bedrock_client.prepare_agent(agentId=agent_id)
        print(f"✅ Agent preparation initiated")
        print(f"Status: {prepare_response['agentStatus']}")
        
        return True
        
    except ClientError as e:
        print(f"❌ Error updating agent: {e}")
        return False


def main():
    """Main function."""
    agent_id = "ZJV0LDMR4Q"
    expected_role_arn = "arn:aws:iam::730710483519:role/AmazonBedrockExecutionRoleForAgents_DateTimeAgent"
    
    print("🔧 Agent Service Role Configuration Check")
    print("=" * 45)
    
    # Check current role
    current_role = check_agent_service_role(agent_id)
    
    if current_role:
        if current_role != "AmazonBedrockExecutionRoleForAgents_DateTimeAgent":
            print(f"\n⚠️  Agent is using role: {current_role}")
            print(f"Expected role: AmazonBedrockExecutionRoleForAgents_DateTimeAgent")
            
            response = input("\nUpdate to the correct role? (y/n): ")
            if response.lower() == 'y':
                success = update_agent_service_role(agent_id, expected_role_arn)
                if success:
                    print(f"\n🎉 Agent service role updated successfully!")
                    print(f"Wait 30-60 seconds for preparation to complete, then test again.")
                else:
                    print(f"\n❌ Failed to update agent service role")
            else:
                print(f"\nSkipping role update.")
        else:
            print(f"\n✅ Agent is using the correct service role")
    else:
        print(f"\n❌ Could not determine current service role")


if __name__ == "__main__":
    main()