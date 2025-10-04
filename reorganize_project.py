#!/usr/bin/env python3
"""
Reorganize the project into a proper folder structure.
"""

import os
import shutil
from pathlib import Path


def create_folder_structure():
    """Create the new folder structure."""
    
    print("📁 Creating Folder Structure")
    print("=" * 30)
    
    folders = [
        'src',
        'tests',
        'infra',
        'config',
        'docs',
        'examples',
        'scripts',
        'deployment'
    ]
    
    for folder in folders:
        os.makedirs(folder, exist_ok=True)
        print(f"✅ Created: {folder}/")
    
    # Create subfolders
    subfolders = [
        'src/bedrock_agent',
        'tests/unit',
        'tests/integration',
        'infra/iam',
        'infra/lambda',
        'infra/bedrock',
        'scripts/setup',
        'scripts/cleanup',
        'scripts/diagnostics'
    ]
    
    for subfolder in subfolders:
        os.makedirs(subfolder, exist_ok=True)
        print(f"✅ Created: {subfolder}/")


def move_files():
    """Move files to their appropriate folders."""
    
    print(f"\n📦 Moving Files to New Structure")
    print("=" * 35)
    
    # File mappings: source -> destination
    file_moves = {
        # Source code
        'bedrock_agent_client.py': 'src/bedrock_agent/client.py',
        'lambda_function.py': 'src/bedrock_agent/lambda_function.py',
        
        # Tests
        'test_agent_client.py': 'tests/integration/test_agent_client.py',
        'test_agent_comprehensive.py': 'tests/integration/test_agent_comprehensive.py',
        'test_agent_direct.py': 'tests/integration/test_agent_direct.py',
        'test_agent_with_trace.py': 'tests/integration/test_agent_with_trace.py',
        'test_both_aliases.py': 'tests/integration/test_both_aliases.py',
        'test_existing_agent.py': 'tests/integration/test_existing_agent.py',
        'test_exact_working_call.py': 'tests/integration/test_exact_working_call.py',
        'test_minimal_agent.py': 'tests/integration/test_minimal_agent.py',
        'test_non_streaming_approach.py': 'tests/integration/test_non_streaming_approach.py',
        'test_simple_invoke.py': 'tests/integration/test_simple_invoke.py',
        'final_agent_test.py': 'tests/integration/final_agent_test.py',
        'final_working_test.py': 'tests/integration/final_working_test.py',
        'test_lambda_error_handling.py': 'tests/unit/test_lambda_error_handling.py',
        'test_bedrock_invoke_permissions.py': 'tests/unit/test_bedrock_invoke_permissions.py',
        
        # Infrastructure
        'setup_bedrock_agent.py': 'infra/bedrock/setup_agent.py',
        'configure_bedrock_agent.py': 'infra/bedrock/configure_agent.py',
        'create_new_service_role_and_update_agent.py': 'infra/iam/create_service_role.py',
        'fix_bedrock_agent_permissions.py': 'infra/iam/fix_permissions.py',
        'add_foundation_model_permission.py': 'infra/iam/add_foundation_model_permission.py',
        'configure_lambda_resource_policy.py': 'infra/lambda/configure_resource_policy.py',
        'bedrock_agent_config.json': 'config/agent_config.json',
        
        # Setup scripts
        'setup_master.py': 'scripts/setup/master_setup.py',
        'quick_setup.py': 'scripts/setup/quick_setup.py',
        'setup_complete_deployment.py': 'scripts/setup/complete_deployment.py',
        'validate_complete_setup.py': 'scripts/setup/validate_setup.py',
        
        # Cleanup scripts
        'cleanup_bedrock_agent.py': 'scripts/cleanup/cleanup_agent.py',
        'cleanup_bedrock_tutorial.py': 'scripts/cleanup/cleanup_tutorial.py',
        'cleanup_iam_roles.py': 'scripts/cleanup/cleanup_iam.py',
        'cleanup_lambda_function.py': 'scripts/cleanup/cleanup_lambda.py',
        
        # Diagnostic scripts
        'check_aws_permissions.py': 'scripts/diagnostics/check_permissions.py',
        'check_action_groups.py': 'scripts/diagnostics/check_action_groups.py',
        'check_agent_service_role.py': 'scripts/diagnostics/check_service_role.py',
        'diagnose_agent_configuration.py': 'scripts/diagnostics/diagnose_agent.py',
        'diagnose_bedrock_access.py': 'scripts/diagnostics/diagnose_bedrock.py',
        'comprehensive_bedrock_diagnostic.py': 'scripts/diagnostics/comprehensive_diagnostic.py',
        'analyze_eventstream_issue.py': 'scripts/diagnostics/analyze_eventstream.py',
        'verify_bedrock_setup.py': 'scripts/diagnostics/verify_setup.py',
        
        # Configuration
        'region_selector.py': 'config/region_selector.py',
        
        # Examples
        'invoke_agent_example.py': 'examples/invoke_agent_example.py',
        'error_handling_example.py': 'examples/error_handling_example.py',
        
        # Deployment
        'deployment/lambda_package/lambda_function.py': 'deployment/lambda_package/lambda_function.py',
        
        # Documentation
        'README.md': 'docs/README.md',
        'USAGE_GUIDE.md': 'docs/USAGE_GUIDE.md',
        'TROUBLESHOOTING.md': 'docs/TROUBLESHOOTING.md',
        'LAMBDA_PERMISSIONS_SETUP.md': 'docs/LAMBDA_PERMISSIONS_SETUP.md',
        'SETUP_README.md': 'docs/SETUP_README.md',
        'CLEANUP_README.md': 'docs/CLEANUP_README.md',
        'SDK_CLIENT_README.md': 'docs/SDK_CLIENT_README.md',
        'FINAL_STATUS_REPORT.md': 'docs/FINAL_STATUS_REPORT.md'
    }
    
    moved_count = 0
    
    for source, destination in file_moves.items():
        if os.path.exists(source):
            # Create destination directory if it doesn't exist
            dest_dir = os.path.dirname(destination)
            os.makedirs(dest_dir, exist_ok=True)
            
            # Move the file
            shutil.move(source, destination)
            print(f"✅ Moved: {source} → {destination}")
            moved_count += 1
        else:
            print(f"⚠️  Not found: {source}")
    
    print(f"\n📊 Moved {moved_count} files")


def create_init_files():
    """Create __init__.py files for Python packages."""
    
    print(f"\n🐍 Creating Python Package Files")
    print("=" * 35)
    
    init_files = [
        'src/__init__.py',
        'src/bedrock_agent/__init__.py',
        'tests/__init__.py',
        'tests/unit/__init__.py',
        'tests/integration/__init__.py'
    ]
    
    for init_file in init_files:
        with open(init_file, 'w') as f:
            f.write('"""Package initialization."""\n')
        print(f"✅ Created: {init_file}")


def create_new_main_readme():
    """Create a new main README.md for the project root."""
    
    readme_content = '''# Bedrock Agent Tutorial - Date/Time Agent

A comprehensive tutorial for building Amazon Bedrock agents with Lambda function integration.

## 🎯 Project Overview

This project demonstrates how to create a fully functional Amazon Bedrock agent that can respond to natural language queries about the current date and time by invoking AWS Lambda functions.

## 📁 Project Structure

```
├── src/                          # Source code
│   └── bedrock_agent/           # Main package
│       ├── client.py            # Bedrock agent client library
│       └── lambda_function.py   # Lambda function implementation
├── tests/                       # Test files
│   ├── unit/                    # Unit tests
│   └── integration/             # Integration tests
├── infra/                       # Infrastructure code
│   ├── bedrock/                 # Bedrock agent setup
│   ├── iam/                     # IAM roles and permissions
│   └── lambda/                  # Lambda configuration
├── scripts/                     # Utility scripts
│   ├── setup/                   # Setup scripts
│   ├── cleanup/                 # Cleanup scripts
│   └── diagnostics/             # Diagnostic tools
├── config/                      # Configuration files
├── docs/                        # Documentation
├── examples/                    # Usage examples
├── deployment/                  # Deployment artifacts
└── requirements.txt             # Python dependencies
```

## 🚀 Quick Start

1. **Check Prerequisites**:
   ```bash
   python scripts/diagnostics/check_permissions.py
   ```

2. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Run Complete Setup**:
   ```bash
   python scripts/setup/master_setup.py
   ```

4. **Verify Installation**:
   ```bash
   python scripts/diagnostics/verify_setup.py
   ```

5. **Test the Agent**:
   ```bash
   python tests/integration/final_agent_test.py
   ```

## 📚 Documentation

- [Setup Guide](docs/SETUP_README.md) - Detailed setup instructions
- [Usage Guide](docs/USAGE_GUIDE.md) - How to use the agent
- [Troubleshooting](docs/TROUBLESHOOTING.md) - Common issues and solutions
- [Lambda Permissions](docs/LAMBDA_PERMISSIONS_SETUP.md) - Lambda configuration guide
- [SDK Client](docs/SDK_CLIENT_README.md) - Client library documentation

## 🧪 Testing

Run all tests:
```bash
# Integration tests
python -m pytest tests/integration/

# Unit tests  
python -m pytest tests/unit/

# Specific test
python tests/integration/final_agent_test.py
```

## 🔧 Configuration

The agent can be configured through files in the `config/` directory:
- `agent_config.json` - Agent configuration parameters
- `region_selector.py` - AWS region configuration

## 📋 Features

✅ **Complete Bedrock Agent Setup**
- Agent creation and configuration
- Foundation model integration (Claude 3 Haiku)
- Action groups with Lambda functions
- Proper IAM roles and permissions

✅ **Lambda Function Integration**
- Date/time functionality
- Proper Bedrock agent response format
- Error handling and logging

✅ **Comprehensive Testing**
- Unit tests for Lambda functions
- Integration tests for agent functionality
- Diagnostic tools for troubleshooting

✅ **Production Ready**
- Proper error handling
- Security best practices
- Comprehensive documentation

## 🛠️ Development

### Setup Development Environment
```bash
# Clone and setup
git clone <repository>
cd bedrock-agent-tutorial
pip install -r requirements.txt

# Run diagnostics
python scripts/diagnostics/comprehensive_diagnostic.py
```

### Common Tasks
```bash
# Setup new agent
python scripts/setup/master_setup.py

# Test agent functionality
python tests/integration/final_agent_test.py

# Clean up resources
python scripts/cleanup/cleanup_tutorial.py
```

## 🔍 Troubleshooting

If you encounter issues:

1. **Check Permissions**: `python scripts/diagnostics/check_permissions.py`
2. **Verify Setup**: `python scripts/diagnostics/verify_setup.py`
3. **Run Diagnostics**: `python scripts/diagnostics/comprehensive_diagnostic.py`
4. **Check Documentation**: See [Troubleshooting Guide](docs/TROUBLESHOOTING.md)

## 📄 License

This project is provided as an educational tutorial for Amazon Bedrock agents.

## 🤝 Contributing

This is a tutorial project. Feel free to use it as a starting point for your own Bedrock agent implementations.
'''
    
    with open('README.md', 'w') as f:
        f.write(readme_content)
    
    print(f"\n📄 Created new main README.md")


def create_gitignore():
    """Create a .gitignore file."""
    
    gitignore_content = '''# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
build/
develop-eggs/
dist/
downloads/
eggs/
.eggs/
lib/
lib64/
parts/
sdist/
var/
wheels/
*.egg-info/
.installed.cfg
*.egg

# Virtual environments
venv/
env/
ENV/

# IDE
.vscode/
.idea/
*.swp
*.swo

# OS
.DS_Store
Thumbs.db

# AWS
.aws/
*.pem

# Logs
*.log
logs/

# Temporary files
*.tmp
*.temp
temp/

# Configuration (if sensitive)
config/secrets.json
config/local_config.json

# Test outputs
test_results/
coverage/
.coverage
.pytest_cache/

# Deployment artifacts
deployment/build/
deployment/dist/
'''
    
    with open('.gitignore', 'w') as f:
        f.write(gitignore_content)
    
    print(f"✅ Created .gitignore")


def main():
    """Main reorganization function."""
    
    print("🔄 REORGANIZING PROJECT STRUCTURE")
    print("=" * 40)
    print("This will organize files into a professional folder structure")
    print()
    
    # Create folder structure
    create_folder_structure()
    
    # Move files
    move_files()
    
    # Create Python package files
    create_init_files()
    
    # Create new documentation
    create_new_main_readme()
    create_gitignore()
    
    print(f"\n" + "=" * 50)
    print(f"🎉 PROJECT REORGANIZATION COMPLETE!")
    print("=" * 50)
    
    print(f"\n📁 New Project Structure:")
    print("├── src/bedrock_agent/          # Source code")
    print("├── tests/unit/                 # Unit tests") 
    print("├── tests/integration/          # Integration tests")
    print("├── infra/                      # Infrastructure code")
    print("├── scripts/                    # Utility scripts")
    print("├── config/                     # Configuration")
    print("├── docs/                       # Documentation")
    print("├── examples/                   # Usage examples")
    print("└── deployment/                 # Deployment artifacts")
    
    print(f"\n🚀 Quick Start Commands:")
    print("# Check setup")
    print("python scripts/diagnostics/check_permissions.py")
    print()
    print("# Run master setup")
    print("python scripts/setup/master_setup.py")
    print()
    print("# Test the agent")
    print("python tests/integration/final_agent_test.py")
    
    print(f"\n📚 Documentation available in docs/ folder")


if __name__ == "__main__":
    main()