#!/usr/bin/env python3
"""
Master setup script for Bedrock Agent Tutorial.
This script orchestrates the complete deployment process.
"""

import subprocess
import sys
import logging
import time

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def run_script(script_name, description):
    """Run a Python script and return success status."""
    print(f"\n{'='*60}")
    print(f"Running: {description}")
    print(f"Script: {script_name}")
    print('='*60)
    
    try:
        result = subprocess.run([sys.executable, script_name], 
                              capture_output=False, 
                              text=True, 
                              check=True)
        
        print(f"\n✓ {description} completed successfully")
        return True
        
    except subprocess.CalledProcessError as e:
        print(f"\n✗ {description} failed with exit code {e.returncode}")
        logger.error(f"Script {script_name} failed: {e}")
        return False
    except FileNotFoundError:
        print(f"\n✗ Script {script_name} not found")
        logger.error(f"Script {script_name} not found")
        return False
    except Exception as e:
        print(f"\n✗ Unexpected error running {script_name}: {e}")
        logger.error(f"Unexpected error: {e}")
        return False

def check_prerequisites():
    """Check if all required files exist."""
    required_files = [
        'lambda_function.py',
        'deployment/deployment_config.json',
        'action_group_schema.yaml'
    ]
    
    missing_files = []
    for file_path in required_files:
        try:
            with open(file_path, 'r'):
                pass
        except FileNotFoundError:
            missing_files.append(file_path)
    
    if missing_files:
        print("✗ Missing required files:")
        for file_path in missing_files:
            print(f"  - {file_path}")
        return False
    
    print("✓ All required files found")
    return True

def main():
    """Main setup orchestration function."""
    print("🚀 Bedrock Agent Tutorial - Complete Setup")
    print("This script will deploy and configure your Bedrock agent end-to-end")
    print()
    
    # Check prerequisites
    print("Checking prerequisites...")
    if not check_prerequisites():
        print("\nPlease ensure all required files are present before running setup.")
        return False
    
    # Confirm with user
    response = input("\nProceed with complete setup? (y/N): ").strip().lower()
    if response != 'y':
        print("Setup cancelled by user.")
        return False
    
    print("\nStarting complete setup process...")
    
    # Step 1: Deploy infrastructure (Lambda + IAM)
    if not run_script('setup_complete_deployment.py', 'Infrastructure Deployment'):
        print("\n❌ Infrastructure deployment failed. Cannot continue.")
        return False
    
    # Wait a moment for AWS resources to propagate
    print("\nWaiting for AWS resources to propagate...")
    time.sleep(15)
    
    # Step 2: Configure Bedrock agent
    if not run_script('configure_bedrock_agent.py', 'Bedrock Agent Configuration'):
        print("\n❌ Bedrock agent configuration failed.")
        print("Infrastructure has been deployed. You can try running configure_bedrock_agent.py manually.")
        return False
    
    # Wait for agent preparation
    print("\nWaiting for agent preparation to complete...")
    time.sleep(10)
    
    # Step 3: Validate complete setup
    if not run_script('validate_complete_setup.py', 'Complete Setup Validation'):
        print("\n⚠️ Validation found some issues.")
        print("The setup may still be functional. Check the validation output above.")
    else:
        print("\n🎉 Complete setup validation passed!")
    
    print("\n" + "="*60)
    print("SETUP COMPLETE")
    print("="*60)
    print()
    print("Your Bedrock agent has been deployed and configured!")
    print()
    print("Next steps:")
    print("1. 🧪 Test your agent in the AWS Bedrock console")
    print("2. 🐍 Use the Python SDK examples to invoke your agent")
    print("3. 📚 Check the generated files:")
    print("   - deployment_info.json (infrastructure details)")
    print("   - agent_info.json (agent configuration)")
    print()
    print("Example test prompts:")
    print("- 'What time is it?'")
    print("- 'Can you tell me today's date?'")
    print("- 'What's the current date and time in UTC?'")
    print()
    print("For cleanup, run the cleanup scripts when you're done testing.")
    
    return True

if __name__ == "__main__":
    success = main()
    if success:
        print("\n✅ Master setup completed successfully!")
    else:
        print("\n❌ Master setup failed. Check the output above for details.")
    
    exit(0 if success else 1)