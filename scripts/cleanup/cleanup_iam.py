#!/usr/bin/env python3
"""
IAM role cleanup utility for Bedrock Agent Tutorial.
This script handles deletion of IAM roles and their associated policies.
"""

import json
import boto3
import logging
import os
from botocore.exceptions import ClientError

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class IAMRoleCleanup:
    def __init__(self):
        """Initialize the IAM role cleanup utility."""
        self.iam_client = boto3.client('iam')
        
    def get_tutorial_iam_roles(self):
        """Get list of IAM roles created for the tutorial."""
        role_names = [
            'DateTimeFunction-execution-role',  # From deploy_lambda_function.py
            'LambdaExecutionRole',  # From deployment_config.json
            'BedrockAgentServiceRole',  # From deployment_config.json
            'AmazonBedrockExecutionRoleForAgents_DateTimeAgent'  # From bedrock_agent_config.json
        ]
        
        # Try to load from deployment info if available
        try:
            if os.path.exists('deployment_info.json'):
                with open('deployment_info.json', 'r') as f:
                    deployment_info = json.load(f)
                    # Extract role name from ARN if present
                    if 'bedrock_role_arn' in deployment_info:
                        role_arn = deployment_info['bedrock_role_arn']
                        role_name = role_arn.split('/')[-1]
                        role_names.append(role_name)
                logger.info("Loaded role names from deployment_info.json")
        except Exception as e:
            logger.warning(f"Could not load deployment_info.json: {e}")
        
        # Remove duplicates
        return list(set(role_names))
    
    def delete_iam_role(self, role_name):
        """Delete a specific IAM role and its policies."""
        try:
            # Check if role exists
            try:
                role_info = self.iam_client.get_role(RoleName=role_name)
                logger.info(f"Found IAM role: {role_name}")
                
                role_arn = role_info['Role']['Arn']
                created_date = role_info['Role']['CreateDate']
                logger.info(f"Role ARN: {role_arn}")
                logger.info(f"Created: {created_date}")
                
            except ClientError as e:
                if e.response['Error']['Code'] == 'NoSuchEntity':
                    logger.info(f"IAM role {role_name} not found (already deleted or never created)")
                    return True
                else:
                    logger.error(f"Error checking role {role_name}: {e}")
                    return False
            
            # Step 1: Detach managed policies
            try:
                attached_policies = self.iam_client.list_attached_role_policies(RoleName=role_name)
                managed_policies = attached_policies.get('AttachedPolicies', [])
                
                if managed_policies:
                    logger.info(f"Detaching {len(managed_policies)} managed policies...")
                    for policy in managed_policies:
                        policy_arn = policy['PolicyArn']
                        policy_name = policy['PolicyName']
                        
                        self.iam_client.detach_role_policy(
                            RoleName=role_name,
                            PolicyArn=policy_arn
                        )
                        logger.info(f"✓ Detached managed policy: {policy_name}")
                else:
                    logger.info("No managed policies attached")
                    
            except ClientError as e:
                logger.warning(f"Error detaching managed policies from {role_name}: {e}")
            
            # Step 2: Delete inline policies
            try:
                inline_policies = self.iam_client.list_role_policies(RoleName=role_name)
                policy_names = inline_policies.get('PolicyNames', [])
                
                if policy_names:
                    logger.info(f"Deleting {len(policy_names)} inline policies...")
                    for policy_name in policy_names:
                        self.iam_client.delete_role_policy(
                            RoleName=role_name,
                            PolicyName=policy_name
                        )
                        logger.info(f"✓ Deleted inline policy: {policy_name}")
                else:
                    logger.info("No inline policies found")
                    
            except ClientError as e:
                logger.warning(f"Error deleting inline policies from {role_name}: {e}")
            
            # Step 3: Remove role from instance profiles (if any)
            try:
                instance_profiles = self.iam_client.list_instance_profiles_for_role(RoleName=role_name)
                profiles = instance_profiles.get('InstanceProfiles', [])
                
                if profiles:
                    logger.info(f"Removing role from {len(profiles)} instance profiles...")
                    for profile in profiles:
                        profile_name = profile['InstanceProfileName']
                        self.iam_client.remove_role_from_instance_profile(
                            InstanceProfileName=profile_name,
                            RoleName=role_name
                        )
                        logger.info(f"✓ Removed role from instance profile: {profile_name}")
                        
            except ClientError as e:
                logger.warning(f"Error removing role from instance profiles: {e}")
            
            # Step 4: Delete the role
            self.iam_client.delete_role(RoleName=role_name)
            logger.info(f"✓ Successfully deleted IAM role: {role_name}")
            return True
            
        except ClientError as e:
            logger.error(f"Error deleting IAM role {role_name}: {e}")
            return False
        except Exception as e:
            logger.error(f"Unexpected error deleting IAM role {role_name}: {e}")
            return False
    
    def list_tutorial_related_roles(self):
        """List IAM roles that appear to be tutorial-related."""
        try:
            logger.info("Scanning for tutorial-related IAM roles...")
            
            # Get all roles (paginated)
            paginator = self.iam_client.get_paginator('list_roles')
            tutorial_roles = []
            
            for page in paginator.paginate():
                for role in page['Roles']:
                    role_name = role['RoleName']
                    description = role.get('Description', '')
                    
                    # Check if this looks like a tutorial role
                    is_tutorial = (
                        'datetime' in role_name.lower() or
                        'bedrock' in role_name.lower() or
                        'bedrock' in description.lower() or
                        'lambda' in role_name.lower() and 'execution' in role_name.lower()
                    )
                    
                    if is_tutorial:
                        # Get additional details
                        try:
                            assume_role_doc = role['AssumeRolePolicyDocument']
                            # Check if it's for Lambda or Bedrock
                            service_principals = []
                            if isinstance(assume_role_doc, str):
                                assume_role_doc = json.loads(assume_role_doc)
                            
                            for statement in assume_role_doc.get('Statement', []):
                                principal = statement.get('Principal', {})
                                if isinstance(principal, dict) and 'Service' in principal:
                                    service = principal['Service']
                                    if isinstance(service, list):
                                        service_principals.extend(service)
                                    else:
                                        service_principals.append(service)
                            
                            tutorial_roles.append({
                                'name': role_name,
                                'arn': role['Arn'],
                                'created': role['CreateDate'],
                                'description': description,
                                'services': service_principals
                            })
                            
                        except Exception as e:
                            logger.warning(f"Could not parse assume role policy for {role_name}: {e}")
                            tutorial_roles.append({
                                'name': role_name,
                                'arn': role['Arn'],
                                'created': role['CreateDate'],
                                'description': description,
                                'services': []
                            })
            
            if tutorial_roles:
                logger.info(f"Found {len(tutorial_roles)} potential tutorial roles:")
                for role in tutorial_roles:
                    logger.info(f"  - {role['name']}")
                    if role['description']:
                        logger.info(f"    Description: {role['description']}")
                    if role['services']:
                        logger.info(f"    Services: {', '.join(role['services'])}")
            else:
                logger.info("No tutorial-related roles found")
            
            return tutorial_roles
            
        except Exception as e:
            logger.error(f"Error listing IAM roles: {e}")
            return []
    
    def cleanup_iam_roles(self, confirm=True):
        """Clean up IAM roles with optional confirmation."""
        try:
            print("=== IAM Role Cleanup ===")
            print()
            
            # Get roles to delete
            role_names = self.get_tutorial_iam_roles()
            
            if not role_names:
                print("No tutorial IAM roles configured for cleanup")
                return True
            
            if confirm:
                print("The following IAM roles will be deleted:")
                for name in role_names:
                    print(f"  - {name}")
                print()
                
                # Also show discovered roles
                discovered = self.list_tutorial_related_roles()
                if discovered:
                    print("Additional roles that appear tutorial-related:")
                    for role in discovered:
                        if role['name'] not in role_names:
                            services = ', '.join(role['services']) if role['services'] else 'Unknown'
                            print(f"  - {role['name']} (Services: {services})")
                    print()
                
                print("WARNING: Deleting IAM roles will remove all associated permissions!")
                response = input("Proceed with deletion? (yes/no): ").lower().strip()
                if response not in ['yes', 'y']:
                    print("Cleanup cancelled.")
                    return False
                print()
            
            # Delete roles
            success_count = 0
            for role_name in role_names:
                print(f"Deleting IAM role: {role_name}")
                if self.delete_iam_role(role_name):
                    success_count += 1
                print()
            
            print(f"=== Cleanup Complete ===")
            print(f"Successfully deleted {success_count} out of {len(role_names)} IAM roles")
            
            if success_count < len(role_names):
                print("⚠ Some roles could not be deleted - check the logs above")
                return False
            else:
                print("✓ All tutorial IAM roles have been removed")
                return True
            
        except Exception as e:
            logger.error(f"IAM role cleanup failed: {e}")
            print(f"Cleanup failed: {e}")
            return False

def main():
    """Main function for IAM role cleanup."""
    try:
        cleanup = IAMRoleCleanup()
        return cleanup.cleanup_iam_roles()
        
    except Exception as e:
        logger.error(f"IAM role cleanup initialization failed: {e}")
        print(f"Cleanup failed: {e}")
        return False

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)