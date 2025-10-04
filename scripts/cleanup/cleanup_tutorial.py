#!/usr/bin/env python3
"""
Cleanup script for Bedrock Agent Tutorial.
This script removes all AWS resources created during the tutorial including:
- Bedrock agent and aliases
- Action groups
- Lambda function
- IAM roles and policies
"""

import json
import boto3
import logging
import time
import os
from botocore.exceptions import ClientError

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class BedrockTutorialCleanup:
    def __init__(self):
        """Initialize the cleanup utility."""
        self.bedrock_client = boto3.client('bedrock-agent')
        self.lambda_client = boto3.client('lambda')
        self.iam_client = boto3.client('iam')
        self.account_id = boto3.client('sts').get_caller_identity()['Account']
        self.region = boto3.Session().region_name or 'us-east-1'
        
        # Load configuration for resource names
        self.config = self.load_configuration()
        
    def load_configuration(self):
        """Load configuration to identify resources to clean up."""
        config = {
            'lambda_functions': [
                'DateTimeFunction',  # From deploy_lambda_function.py
                'bedrock-agent-datetime-function'  # From deployment_config.json
            ],
            'iam_roles': [
                'DateTimeFunction-execution-role',  # From deploy_lambda_function.py
                'LambdaExecutionRole',  # From deployment_config.json
                'BedrockAgentServiceRole',  # From deployment_config.json
                'AmazonBedrockExecutionRoleForAgents_DateTimeAgent'  # From bedrock_agent_config.json
            ],
            'agent_names': [
                'DateTimeAgent'  # From both config files
            ]
        }
        
        # Try to load from deployment info files if they exist
        try:
            if os.path.exists('deployment_info.json'):
                with open('deployment_info.json', 'r') as f:
                    deployment_info = json.load(f)
                    if 'function_name' in deployment_info:
                        config['lambda_functions'].append(deployment_info['function_name'])
                logger.info("Loaded additional resources from deployment_info.json")
        except Exception as e:
            logger.warning(f"Could not load deployment_info.json: {e}")
            
        try:
            if os.path.exists('agent_info.json'):
                with open('agent_info.json', 'r') as f:
                    agent_info = json.load(f)
                    if 'agent_name' in agent_info:
                        config['agent_names'].append(agent_info['agent_name'])
                logger.info("Loaded additional resources from agent_info.json")
        except Exception as e:
            logger.warning(f"Could not load agent_info.json: {e}")
            
        # Remove duplicates
        config['lambda_functions'] = list(set(config['lambda_functions']))
        config['iam_roles'] = list(set(config['iam_roles']))
        config['agent_names'] = list(set(config['agent_names']))
        
        return config
    
    def delete_bedrock_agents(self):
        """Delete Bedrock agents and their aliases."""
        try:
            logger.info("=== Cleaning up Bedrock agents ===")
            
            # List all agents to find tutorial-related ones
            agents_response = self.bedrock_client.list_agents()
            tutorial_agents = []
            
            for agent in agents_response.get('agentSummaries', []):
                agent_name = agent['agentName']
                if agent_name in self.config['agent_names']:
                    tutorial_agents.append({
                        'id': agent['agentId'],
                        'name': agent_name,
                        'status': agent['agentStatus']
                    })
            
            if not tutorial_agents:
                logger.info("No tutorial agents found to delete")
                return True
            
            for agent in tutorial_agents:
                agent_id = agent['id']
                agent_name = agent['name']
                
                try:
                    # Delete agent aliases first
                    logger.info(f"Deleting aliases for agent: {agent_name}")
                    aliases_response = self.bedrock_client.list_agent_aliases(agentId=agent_id)
                    
                    for alias in aliases_response.get('agentAliasSummaries', []):
                        alias_id = alias['agentAliasId']
                        alias_name = alias['agentAliasName']
                        
                        if alias_name != 'TSTALIASID':  # Don't delete the test alias
                            try:
                                self.bedrock_client.delete_agent_alias(
                                    agentId=agent_id,
                                    agentAliasId=alias_id
                                )
                                logger.info(f"✓ Deleted agent alias: {alias_name}")
                            except ClientError as e:
                                logger.warning(f"Could not delete alias {alias_name}: {e}")
                    
                    # Delete action groups
                    logger.info(f"Deleting action groups for agent: {agent_name}")
                    try:
                        action_groups_response = self.bedrock_client.list_agent_action_groups(
                            agentId=agent_id,
                            agentVersion='DRAFT'
                        )
                        
                        for action_group in action_groups_response.get('actionGroupSummaries', []):
                            action_group_id = action_group['actionGroupId']
                            action_group_name = action_group['actionGroupName']
                            
                            try:
                                self.bedrock_client.delete_agent_action_group(
                                    agentId=agent_id,
                                    agentVersion='DRAFT',
                                    actionGroupId=action_group_id
                                )
                                logger.info(f"✓ Deleted action group: {action_group_name}")
                            except ClientError as e:
                                logger.warning(f"Could not delete action group {action_group_name}: {e}")
                    except ClientError as e:
                        logger.warning(f"Could not list action groups for agent {agent_name}: {e}")
                    
                    # Delete the agent itself
                    logger.info(f"Deleting agent: {agent_name}")
                    self.bedrock_client.delete_agent(agentId=agent_id)
                    logger.info(f"✓ Deleted Bedrock agent: {agent_name}")
                    
                except ClientError as e:
                    logger.error(f"Error deleting agent {agent_name}: {e}")
                    continue
            
            return True
            
        except Exception as e:
            logger.error(f"Error during Bedrock agent cleanup: {e}")
            return False
    
    def delete_lambda_functions(self):
        """Delete Lambda functions created for the tutorial."""
        try:
            logger.info("=== Cleaning up Lambda functions ===")
            
            deleted_functions = []
            
            for function_name in self.config['lambda_functions']:
                try:
                    # Check if function exists
                    self.lambda_client.get_function(FunctionName=function_name)
                    
                    # Delete the function
                    self.lambda_client.delete_function(FunctionName=function_name)
                    logger.info(f"✓ Deleted Lambda function: {function_name}")
                    deleted_functions.append(function_name)
                    
                except ClientError as e:
                    if e.response['Error']['Code'] == 'ResourceNotFoundException':
                        logger.info(f"Lambda function {function_name} not found (already deleted)")
                    else:
                        logger.warning(f"Could not delete Lambda function {function_name}: {e}")
            
            if deleted_functions:
                logger.info(f"Successfully deleted {len(deleted_functions)} Lambda functions")
            else:
                logger.info("No Lambda functions found to delete")
            
            return True
            
        except Exception as e:
            logger.error(f"Error during Lambda function cleanup: {e}")
            return False
    
    def delete_iam_roles(self):
        """Delete IAM roles and their attached policies."""
        try:
            logger.info("=== Cleaning up IAM roles ===")
            
            deleted_roles = []
            
            for role_name in self.config['iam_roles']:
                try:
                    # Check if role exists
                    self.iam_client.get_role(RoleName=role_name)
                    
                    # Detach managed policies
                    try:
                        attached_policies = self.iam_client.list_attached_role_policies(RoleName=role_name)
                        for policy in attached_policies['AttachedPolicies']:
                            policy_arn = policy['PolicyArn']
                            self.iam_client.detach_role_policy(
                                RoleName=role_name,
                                PolicyArn=policy_arn
                            )
                            logger.info(f"✓ Detached managed policy {policy_arn} from role {role_name}")
                    except ClientError as e:
                        logger.warning(f"Could not detach managed policies from role {role_name}: {e}")
                    
                    # Delete inline policies
                    try:
                        inline_policies = self.iam_client.list_role_policies(RoleName=role_name)
                        for policy_name in inline_policies['PolicyNames']:
                            self.iam_client.delete_role_policy(
                                RoleName=role_name,
                                PolicyName=policy_name
                            )
                            logger.info(f"✓ Deleted inline policy {policy_name} from role {role_name}")
                    except ClientError as e:
                        logger.warning(f"Could not delete inline policies from role {role_name}: {e}")
                    
                    # Delete the role
                    self.iam_client.delete_role(RoleName=role_name)
                    logger.info(f"✓ Deleted IAM role: {role_name}")
                    deleted_roles.append(role_name)
                    
                except ClientError as e:
                    if e.response['Error']['Code'] == 'NoSuchEntity':
                        logger.info(f"IAM role {role_name} not found (already deleted)")
                    else:
                        logger.warning(f"Could not delete IAM role {role_name}: {e}")
            
            if deleted_roles:
                logger.info(f"Successfully deleted {len(deleted_roles)} IAM roles")
            else:
                logger.info("No IAM roles found to delete")
            
            return True
            
        except Exception as e:
            logger.error(f"Error during IAM role cleanup: {e}")
            return False
    
    def cleanup_local_files(self):
        """Clean up local configuration and info files."""
        try:
            logger.info("=== Cleaning up local files ===")
            
            files_to_remove = [
                'deployment_info.json',
                'agent_info.json',
                'lambda_function.zip',
                'lambda_deployment.zip'
            ]
            
            removed_files = []
            for file_path in files_to_remove:
                if os.path.exists(file_path):
                    os.remove(file_path)
                    logger.info(f"✓ Removed local file: {file_path}")
                    removed_files.append(file_path)
            
            if removed_files:
                logger.info(f"Successfully removed {len(removed_files)} local files")
            else:
                logger.info("No local files found to remove")
            
            return True
            
        except Exception as e:
            logger.error(f"Error during local file cleanup: {e}")
            return False
    
    def run_cleanup(self, confirm=True):
        """Run the complete cleanup process."""
        try:
            print("=== Bedrock Agent Tutorial Cleanup ===")
            print()
            
            if confirm:
                print("This will delete the following resources:")
                print(f"- Bedrock agents: {', '.join(self.config['agent_names'])}")
                print(f"- Lambda functions: {', '.join(self.config['lambda_functions'])}")
                print(f"- IAM roles: {', '.join(self.config['iam_roles'])}")
                print("- Local configuration files")
                print()
                
                response = input("Are you sure you want to proceed? (yes/no): ").lower().strip()
                if response not in ['yes', 'y']:
                    print("Cleanup cancelled.")
                    return False
                print()
            
            success = True
            
            # Step 1: Delete Bedrock agents (includes aliases and action groups)
            print("Step 1: Deleting Bedrock agents...")
            if not self.delete_bedrock_agents():
                success = False
            print()
            
            # Step 2: Delete Lambda functions
            print("Step 2: Deleting Lambda functions...")
            if not self.delete_lambda_functions():
                success = False
            print()
            
            # Step 3: Delete IAM roles
            print("Step 3: Deleting IAM roles...")
            if not self.delete_iam_roles():
                success = False
            print()
            
            # Step 4: Clean up local files
            print("Step 4: Cleaning up local files...")
            if not self.cleanup_local_files():
                success = False
            print()
            
            if success:
                print("=== Cleanup Complete ===")
                print("✓ All tutorial resources have been successfully removed")
                print("✓ No ongoing AWS charges should occur from this tutorial")
            else:
                print("=== Cleanup Completed with Warnings ===")
                print("⚠ Some resources may not have been deleted")
                print("⚠ Please check the AWS console to verify cleanup")
            
            return success
            
        except Exception as e:
            logger.error(f"Cleanup process failed: {e}")
            print(f"Cleanup failed: {e}")
            return False

def main():
    """Main cleanup function."""
    import sys
    
    try:
        # Check for no-confirm flag
        confirm = True
        if len(sys.argv) > 1 and sys.argv[1] in ['--no-confirm', '-y']:
            confirm = False
            
        cleanup = BedrockTutorialCleanup()
        return cleanup.run_cleanup(confirm=confirm)
        
    except Exception as e:
        logger.error(f"Cleanup initialization failed: {e}")
        print(f"Cleanup failed: {e}")
        return False

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)