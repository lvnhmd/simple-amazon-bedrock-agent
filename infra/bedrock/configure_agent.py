#!/usr/bin/env python3
"""
Configure Bedrock agent with action groups and OpenAPI schema.
This script creates the Bedrock agent and configures it with the necessary action groups.
"""

import json
import boto3
import logging
import time
from botocore.exceptions import ClientError

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class BedrockAgentConfigurator:
    def __init__(self, deployment_info_file='deployment_info.json'):
        """Initialize the configurator with deployment information."""
        self.deployment_info = self.load_deployment_info(deployment_info_file)
        self.bedrock_client = boto3.client('bedrock-agent')
        self.config = self.load_agent_config()
        
    def load_deployment_info(self, info_file):
        """Load deployment information from previous step."""
        try:
            with open(info_file, 'r') as f:
                info = json.load(f)
            logger.info(f"Loaded deployment info from {info_file}")
            return info
        except FileNotFoundError:
            logger.error(f"Deployment info file {info_file} not found")
            logger.error("Please run setup_complete_deployment.py first")
            raise
        except json.JSONDecodeError as e:
            logger.error(f"Error parsing deployment info file: {e}")
            raise
    
    def load_agent_config(self):
        """Load agent configuration."""
        try:
            config_file = 'deployment/deployment_config.json'
            with open(config_file, 'r') as f:
                config = json.load(f)
            return config['deployment']['bedrock_agent']
        except Exception as e:
            logger.error(f"Error loading agent configuration: {e}")
            raise
    
    def load_api_schema(self, schema_file):
        """Load OpenAPI schema from file."""
        try:
            # Try deployment directory first
            schema_path = f"deployment/{schema_file}"
            if not os.path.exists(schema_path):
                schema_path = schema_file
            
            with open(schema_path, 'r') as f:
                schema_content = f.read()
            logger.info(f"Loaded API schema from {schema_path}")
            return schema_content
        except FileNotFoundError:
            logger.error(f"API schema file {schema_file} not found")
            raise
        except Exception as e:
            logger.error(f"Error loading API schema: {e}")
            raise
    
    def create_bedrock_agent(self):
        """Create the Bedrock agent."""
        try:
            agent_name = self.config['name']
            
            # Check if agent already exists
            try:
                agents = self.bedrock_client.list_agents()
                for agent in agents.get('agentSummaries', []):
                    if agent['agentName'] == agent_name:
                        agent_id = agent['agentId']
                        logger.info(f"Agent '{agent_name}' already exists with ID: {agent_id}")
                        return agent_id
            except Exception as e:
                logger.warning(f"Error checking existing agents: {e}")
            
            # Create new agent
            response = self.bedrock_client.create_agent(
                agentName=agent_name,
                description=self.config['description'],
                foundationModel=self.config['foundation_model'],
                instruction=self.config['instructions'],
                idleSessionTTLInSeconds=900,
                agentResourceRoleArn=self.deployment_info['bedrock_role_arn']
            )
            
            agent_id = response['agent']['agentId']
            logger.info(f"Created Bedrock agent '{agent_name}' with ID: {agent_id}")
            return agent_id
            
        except Exception as e:
            logger.error(f"Error creating Bedrock agent: {e}")
            raise
    
    def create_action_group(self, agent_id, action_group_config):
        """Create action group for the agent."""
        try:
            action_group_name = action_group_config['name']
            
            # Load API schema
            schema_content = self.load_api_schema(action_group_config['api_schema'])
            
            # Configure action group executor
            executor_config = {
                'lambda': self.deployment_info['lambda_arn']
            }
            
            try:
                response = self.bedrock_client.create_agent_action_group(
                    agentId=agent_id,
                    agentVersion='DRAFT',
                    actionGroupName=action_group_name,
                    description=action_group_config['description'],
                    actionGroupExecutor=executor_config,
                    apiSchema={'payload': schema_content},
                    actionGroupState='ENABLED'
                )
                
                action_group_id = response['agentActionGroup']['actionGroupId']
                logger.info(f"Created action group '{action_group_name}' with ID: {action_group_id}")
                return action_group_id
                
            except ClientError as e:
                if e.response['Error']['Code'] == 'ConflictException':
                    logger.info(f"Action group '{action_group_name}' already exists")
                    return "existing"
                else:
                    raise
                    
        except Exception as e:
            logger.error(f"Error creating action group: {e}")
            raise
    
    def prepare_agent(self, agent_id):
        """Prepare the agent for use."""
        try:
            logger.info("Preparing agent...")
            response = self.bedrock_client.prepare_agent(agentId=agent_id)
            
            preparation_state = response['agentStatus']
            logger.info(f"Agent preparation initiated. Status: {preparation_state}")
            
            # Wait for preparation to complete
            max_wait_time = 300  # 5 minutes
            wait_interval = 10   # 10 seconds
            elapsed_time = 0
            
            while elapsed_time < max_wait_time:
                try:
                    agent_response = self.bedrock_client.get_agent(agentId=agent_id)
                    status = agent_response['agent']['agentStatus']
                    
                    if status == 'PREPARED':
                        logger.info("✓ Agent preparation completed successfully")
                        return True
                    elif status == 'FAILED':
                        logger.error("✗ Agent preparation failed")
                        return False
                    else:
                        logger.info(f"Agent preparation in progress... Status: {status}")
                        time.sleep(wait_interval)
                        elapsed_time += wait_interval
                        
                except Exception as e:
                    logger.warning(f"Error checking agent status: {e}")
                    time.sleep(wait_interval)
                    elapsed_time += wait_interval
            
            logger.warning("Agent preparation timed out")
            return False
            
        except Exception as e:
            logger.error(f"Error preparing agent: {e}")
            raise
    
    def create_agent_alias(self, agent_id, alias_name='prod'):
        """Create an alias for the agent."""
        try:
            logger.info(f"Creating agent alias: {alias_name}")
            
            # Check if alias already exists
            try:
                aliases = self.bedrock_client.list_agent_aliases(agentId=agent_id)
                for alias in aliases.get('agentAliasSummaries', []):
                    if alias['agentAliasName'] == alias_name:
                        alias_id = alias['agentAliasId']
                        logger.info(f"Alias '{alias_name}' already exists with ID: {alias_id}")
                        return alias_id
            except Exception as e:
                logger.warning(f"Error checking existing aliases: {e}")
            
            # Create new alias
            response = self.bedrock_client.create_agent_alias(
                agentId=agent_id,
                agentAliasName=alias_name,
                description=f"Production alias for {self.config['name']}"
            )
            
            alias_id = response['agentAlias']['agentAliasId']
            logger.info(f"Created agent alias '{alias_name}' with ID: {alias_id}")
            return alias_id
            
        except Exception as e:
            logger.error(f"Error creating agent alias: {e}")
            raise
    
    def configure_agent(self):
        """Configure the complete Bedrock agent."""
        try:
            print("=== Bedrock Agent Configuration ===")
            print()
            
            # Step 1: Create Bedrock agent
            print("Step 1: Creating Bedrock agent...")
            agent_id = self.create_bedrock_agent()
            print(f"✓ Agent ID: {agent_id}")
            print()
            
            # Step 2: Create action groups
            print("Step 2: Creating action groups...")
            action_group_ids = []
            for action_group_config in self.config['action_groups']:
                action_group_id = self.create_action_group(agent_id, action_group_config)
                if action_group_id and action_group_id != "existing":
                    action_group_ids.append(action_group_id)
                    print(f"✓ Action group '{action_group_config['name']}' created")
                elif action_group_id == "existing":
                    print(f"✓ Action group '{action_group_config['name']}' already exists")
            print()
            
            # Step 3: Prepare agent
            print("Step 3: Preparing agent...")
            if self.prepare_agent(agent_id):
                print("✓ Agent prepared successfully")
            else:
                print("⚠ Agent preparation may have issues - check console")
            print()
            
            # Step 4: Create alias
            print("Step 4: Creating production alias...")
            alias_id = self.create_agent_alias(agent_id)
            print(f"✓ Alias ID: {alias_id}")
            print()
            
            print("=== Agent Configuration Complete ===")
            print(f"Agent Name: {self.config['name']}")
            print(f"Agent ID: {agent_id}")
            print(f"Alias ID: {alias_id}")
            print(f"Region: {self.deployment_info['region']}")
            print()
            print("Next steps:")
            print("1. Test the agent in the Bedrock console")
            print("2. Use the Python SDK to invoke the agent programmatically")
            print("3. Run validation scripts to verify configuration")
            
            # Save agent info for other scripts
            agent_info = {
                'agent_id': agent_id,
                'alias_id': alias_id,
                'agent_name': self.config['name'],
                'region': self.deployment_info['region']
            }
            
            with open('agent_info.json', 'w') as f:
                json.dump(agent_info, f, indent=2)
            
            logger.info("Agent information saved to agent_info.json")
            return agent_info
            
        except Exception as e:
            logger.error(f"Agent configuration failed: {e}")
            raise

def main():
    """Main configuration function."""
    try:
        configurator = BedrockAgentConfigurator()
        result = configurator.configure_agent()
        return True
        
    except Exception as e:
        logger.error(f"Configuration failed: {e}")
        return False

if __name__ == "__main__":
    import os
    success = main()
    exit(0 if success else 1)