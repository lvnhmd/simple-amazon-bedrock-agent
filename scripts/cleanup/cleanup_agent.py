#!/usr/bin/env python3
"""
Bedrock agent cleanup utility for Bedrock Agent Tutorial.
This script handles deletion of Bedrock agents, aliases, and action groups.
"""

import json
import boto3
import logging
import os
import time
from botocore.exceptions import ClientError

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class BedrockAgentCleanup:
    def __init__(self):
        """Initialize the Bedrock agent cleanup utility."""
        self.bedrock_client = boto3.client('bedrock-agent')
        self.region = boto3.Session().region_name or 'us-east-1'
        
    def get_tutorial_agent_names(self):
        """Get list of agent names created for the tutorial."""
        agent_names = [
            'DateTimeAgent'  # From both config files
        ]
        
        # Try to load from agent info if available
        try:
            if os.path.exists('agent_info.json'):
                with open('agent_info.json', 'r') as f:
                    agent_info = json.load(f)
                    if 'agent_name' in agent_info:
                        agent_names.append(agent_info['agent_name'])
                logger.info("Loaded agent names from agent_info.json")
        except Exception as e:
            logger.warning(f"Could not load agent_info.json: {e}")
        
        # Remove duplicates
        return list(set(agent_names))
    
    def find_tutorial_agents(self):
        """Find all tutorial-related agents."""
        try:
            logger.info("Searching for tutorial agents...")
            
            response = self.bedrock_client.list_agents()
            agents = response.get('agentSummaries', [])
            
            tutorial_agents = []
            target_names = self.get_tutorial_agent_names()
            
            for agent in agents:
                agent_name = agent['agentName']
                agent_id = agent['agentId']
                
                # Check if this is a tutorial agent
                is_tutorial = (
                    agent_name in target_names or
                    'datetime' in agent_name.lower() or
                    'time' in agent_name.lower()
                )
                
                if is_tutorial:
                    tutorial_agents.append({
                        'id': agent_id,
                        'name': agent_name,
                        'status': agent['agentStatus'],
                        'created': agent.get('createdAt'),
                        'updated': agent.get('updatedAt')
                    })
            
            if tutorial_agents:
                logger.info(f"Found {len(tutorial_agents)} tutorial agents:")
                for agent in tutorial_agents:
                    logger.info(f"  - {agent['name']} (ID: {agent['id']}, Status: {agent['status']})")
            else:
                logger.info("No tutorial agents found")
            
            return tutorial_agents
            
        except Exception as e:
            logger.error(f"Error finding tutorial agents: {e}")
            return []
    
    def delete_agent_aliases(self, agent_id, agent_name):
        """Delete all aliases for an agent."""
        try:
            logger.info(f"Deleting aliases for agent: {agent_name}")
            
            response = self.bedrock_client.list_agent_aliases(agentId=agent_id)
            aliases = response.get('agentAliasSummaries', [])
            
            if not aliases:
                logger.info("No aliases found")
                return True
            
            deleted_count = 0
            for alias in aliases:
                alias_id = alias['agentAliasId']
                alias_name = alias['agentAliasName']
                
                # Skip the test alias as it cannot be deleted
                if alias_name == 'TSTALIASID':
                    logger.info(f"Skipping test alias: {alias_name}")
                    continue
                
                try:
                    self.bedrock_client.delete_agent_alias(
                        agentId=agent_id,
                        agentAliasId=alias_id
                    )
                    logger.info(f"✓ Deleted alias: {alias_name}")
                    deleted_count += 1
                    
                    # Wait a bit between deletions
                    time.sleep(1)
                    
                except ClientError as e:
                    logger.warning(f"Could not delete alias {alias_name}: {e}")
            
            logger.info(f"Successfully deleted {deleted_count} aliases")
            return True
            
        except Exception as e:
            logger.error(f"Error deleting aliases for agent {agent_name}: {e}")
            return False
    
    def delete_action_groups(self, agent_id, agent_name):
        """Delete all action groups for an agent."""
        try:
            logger.info(f"Deleting action groups for agent: {agent_name}")
            
            response = self.bedrock_client.list_agent_action_groups(
                agentId=agent_id,
                agentVersion='DRAFT'
            )
            action_groups = response.get('actionGroupSummaries', [])
            
            if not action_groups:
                logger.info("No action groups found")
                return True
            
            deleted_count = 0
            for action_group in action_groups:
                action_group_id = action_group['actionGroupId']
                action_group_name = action_group['actionGroupName']
                
                try:
                    self.bedrock_client.delete_agent_action_group(
                        agentId=agent_id,
                        agentVersion='DRAFT',
                        actionGroupId=action_group_id
                    )
                    logger.info(f"✓ Deleted action group: {action_group_name}")
                    deleted_count += 1
                    
                    # Wait a bit between deletions
                    time.sleep(1)
                    
                except ClientError as e:
                    logger.warning(f"Could not delete action group {action_group_name}: {e}")
            
            logger.info(f"Successfully deleted {deleted_count} action groups")
            return True
            
        except Exception as e:
            logger.error(f"Error deleting action groups for agent {agent_name}: {e}")
            return False
    
    def delete_agent_versions(self, agent_id, agent_name):
        """Delete all versions of an agent (except DRAFT)."""
        try:
            logger.info(f"Checking for agent versions: {agent_name}")
            
            response = self.bedrock_client.list_agent_versions(agentId=agent_id)
            versions = response.get('agentVersionSummaries', [])
            
            # Filter out DRAFT version
            versions_to_delete = [v for v in versions if v['agentVersion'] != 'DRAFT']
            
            if not versions_to_delete:
                logger.info("No versions to delete (only DRAFT exists)")
                return True
            
            deleted_count = 0
            for version in versions_to_delete:
                version_number = version['agentVersion']
                
                try:
                    self.bedrock_client.delete_agent_version(
                        agentId=agent_id,
                        agentVersion=version_number
                    )
                    logger.info(f"✓ Deleted agent version: {version_number}")
                    deleted_count += 1
                    
                    # Wait a bit between deletions
                    time.sleep(1)
                    
                except ClientError as e:
                    logger.warning(f"Could not delete version {version_number}: {e}")
            
            logger.info(f"Successfully deleted {deleted_count} agent versions")
            return True
            
        except Exception as e:
            logger.error(f"Error deleting versions for agent {agent_name}: {e}")
            return False
    
    def delete_bedrock_agent(self, agent_info):
        """Delete a Bedrock agent and all its components."""
        try:
            agent_id = agent_info['id']
            agent_name = agent_info['name']
            
            logger.info(f"Starting deletion of agent: {agent_name}")
            
            # Step 1: Delete aliases
            if not self.delete_agent_aliases(agent_id, agent_name):
                logger.warning("Failed to delete some aliases, continuing...")
            
            # Step 2: Delete action groups
            if not self.delete_action_groups(agent_id, agent_name):
                logger.warning("Failed to delete some action groups, continuing...")
            
            # Step 3: Delete agent versions
            if not self.delete_agent_versions(agent_id, agent_name):
                logger.warning("Failed to delete some versions, continuing...")
            
            # Step 4: Delete the agent itself
            logger.info(f"Deleting agent: {agent_name}")
            self.bedrock_client.delete_agent(agentId=agent_id)
            logger.info(f"✓ Successfully deleted agent: {agent_name}")
            
            return True
            
        except ClientError as e:
            logger.error(f"Error deleting agent {agent_info['name']}: {e}")
            return False
        except Exception as e:
            logger.error(f"Unexpected error deleting agent {agent_info['name']}: {e}")
            return False
    
    def cleanup_bedrock_agents(self, confirm=True):
        """Clean up Bedrock agents with optional confirmation."""
        try:
            print("=== Bedrock Agent Cleanup ===")
            print()
            
            # Find tutorial agents
            tutorial_agents = self.find_tutorial_agents()
            
            if not tutorial_agents:
                print("No tutorial Bedrock agents found")
                return True
            
            if confirm:
                print("The following Bedrock agents will be deleted:")
                for agent in tutorial_agents:
                    print(f"  - {agent['name']} (ID: {agent['id']}, Status: {agent['status']})")
                print()
                
                print("This will also delete:")
                print("  - All agent aliases (except test alias)")
                print("  - All action groups")
                print("  - All agent versions")
                print()
                
                print("WARNING: This action cannot be undone!")
                response = input("Proceed with deletion? (yes/no): ").lower().strip()
                if response not in ['yes', 'y']:
                    print("Cleanup cancelled.")
                    return False
                print()
            
            # Delete agents
            success_count = 0
            for agent in tutorial_agents:
                print(f"Deleting Bedrock agent: {agent['name']}")
                if self.delete_bedrock_agent(agent):
                    success_count += 1
                print()
            
            print(f"=== Cleanup Complete ===")
            print(f"Successfully deleted {success_count} out of {len(tutorial_agents)} Bedrock agents")
            
            if success_count < len(tutorial_agents):
                print("⚠ Some agents could not be deleted - check the logs above")
                return False
            else:
                print("✓ All tutorial Bedrock agents have been removed")
                return True
            
        except Exception as e:
            logger.error(f"Bedrock agent cleanup failed: {e}")
            print(f"Cleanup failed: {e}")
            return False

def main():
    """Main function for Bedrock agent cleanup."""
    try:
        cleanup = BedrockAgentCleanup()
        return cleanup.cleanup_bedrock_agents()
        
    except Exception as e:
        logger.error(f"Bedrock agent cleanup initialization failed: {e}")
        print(f"Cleanup failed: {e}")
        return False

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)