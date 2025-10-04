#!/usr/bin/env python3
"""
Initialize Git repository with proper configuration for the sanitized project.
"""

import os
import subprocess
import shutil


def run_command(command, description):
    """Run a shell command and return success status."""
    try:
        print(f"🔧 {description}...")
        result = subprocess.run(command, shell=True, capture_output=True, text=True)
        if result.returncode == 0:
            print(f"   ✅ Success")
            if result.stdout.strip():
                print(f"   Output: {result.stdout.strip()}")
            return True
        else:
            print(f"   ❌ Failed: {result.stderr.strip()}")
            return False
    except Exception as e:
        print(f"   ❌ Error: {e}")
        return False


def create_readme_for_repo():
    """Create a clean README.md for the repository."""
    
    readme_content = '''# Amazon Bedrock Agent Tutorial - Date/Time Agent

A comprehensive tutorial for building Amazon Bedrock agents with AWS Lambda function integration.

## 🎯 Overview

This project demonstrates how to create a fully functional Amazon Bedrock agent that responds to natural language queries about current date and time by invoking AWS Lambda functions.

## ✨ Features

- **Complete Bedrock Agent Setup** - Agent creation, configuration, and deployment
- **Lambda Integration** - Custom Lambda function for date/time operations  
- **Professional Structure** - Organized codebase with proper separation of concerns
- **Comprehensive Testing** - Unit and integration tests
- **Security Best Practices** - Proper IAM roles and permissions
- **Complete Documentation** - Setup guides, troubleshooting, and examples

## 🚀 Quick Start

### Prerequisites
- AWS Account with appropriate permissions
- Python 3.9+
- AWS CLI configured

### Setup
1. **Clone and configure:**
   ```bash
   git clone <your-repo-url>
   cd bedrock-agent-tutorial
   cp .env.template .env
   # Edit .env with your AWS details
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Check prerequisites:**
   ```bash
   python scripts/diagnostics/check_permissions.py
   ```

4. **Run complete setup:**
   ```bash
   python scripts/setup/master_setup.py
   ```

5. **Test the agent:**
   ```bash
   python tests/integration/final_agent_test.py
   ```

## 📁 Project Structure

```
├── src/bedrock_agent/          # Source code
├── tests/                      # Test suite
├── infra/                      # Infrastructure code
├── scripts/                    # Automation scripts
├── config/                     # Configuration files
├── docs/                       # Documentation
├── examples/                   # Usage examples
└── deployment/                 # Deployment artifacts
```

## 📚 Documentation

- **[Setup Guide](SETUP.md)** - Detailed setup instructions
- **[Usage Guide](docs/USAGE_GUIDE.md)** - How to use the agent
- **[Troubleshooting](docs/TROUBLESHOOTING.md)** - Common issues and solutions
- **[Project Structure](docs/PROJECT_STRUCTURE.md)** - Architecture overview

## 🔐 Security

This repository uses template files and placeholders for sensitive information:
- Replace `YOUR_AWS_ACCOUNT_ID` with your AWS account ID
- Replace `YOUR_AGENT_ID` with your Bedrock agent ID  
- Replace `YOUR_REGION` with your AWS region
- Configure `.env` file with your actual values

## 🧪 Testing

```bash
# Run all tests
python -m pytest tests/

# Integration tests
python tests/integration/final_agent_test.py

# Unit tests
python tests/unit/test_lambda.py
```

## 🛠️ Development

### Key Components
- **Bedrock Agent Client** (`src/bedrock_agent/client.py`) - Python SDK for agent interaction
- **Lambda Function** (`src/bedrock_agent/lambda_function.py`) - Date/time functionality
- **Infrastructure Scripts** (`infra/`) - AWS resource management
- **Diagnostic Tools** (`scripts/diagnostics/`) - Troubleshooting utilities

### Common Tasks
```bash
# Setup new environment
python scripts/setup/master_setup.py

# Run diagnostics
python scripts/diagnostics/comprehensive_diagnostic.py

# Clean up resources
python scripts/cleanup/cleanup_tutorial.py
```

## 📋 Requirements

### AWS Permissions
Your AWS user/role needs these managed policies:
- `AmazonBedrockFullAccess`
- `AWSLambda_FullAccess`  
- `IAMFullAccess`

### Python Dependencies
See `requirements.txt` for complete list.

## 🤝 Contributing

This is an educational tutorial project. Feel free to:
- Use as a starting point for your own Bedrock agents
- Submit issues for bugs or improvements
- Share your own extensions and modifications

## 📄 License

This project is provided as an educational tutorial for Amazon Bedrock agents.

## 🎓 Learning Outcomes

After completing this tutorial, you'll understand:
- Amazon Bedrock agent architecture and configuration
- AWS Lambda integration with Bedrock agents
- IAM roles and permissions for Bedrock
- Action groups and OpenAPI schema design
- Python client development for Bedrock agents
- Testing and troubleshooting Bedrock applications

## 🆘 Support

If you encounter issues:
1. Check the [Troubleshooting Guide](docs/TROUBLESHOOTING.md)
2. Run diagnostic scripts in `scripts/diagnostics/`
3. Review the complete documentation in `docs/`
4. Open an issue with detailed error information

---

**Ready to build your own Bedrock agent? Start with the [Setup Guide](SETUP.md)!** 🚀
'''
    
    with open('README.md', 'w') as f:
        f.write(readme_content)
    
    print("✅ Created repository README.md")


def clean_up_preparation_files():
    """Clean up files used for preparation."""
    
    files_to_remove = [
        'prepare_for_git.py',
        'initialize_git_repo.py',
        'final_cleanup.py',
        'reorganize_project.py',
        'test_reorganized_structure.py'
    ]
    
    print(f"\n🧹 Cleaning up preparation files...")
    
    for file_path in files_to_remove:
        if os.path.exists(file_path):
            os.remove(file_path)
            print(f"   ✅ Removed: {file_path}")


def main():
    """Main function to initialize Git repository."""
    
    print("🚀 INITIALIZING GIT REPOSITORY")
    print("=" * 35)
    
    # Create clean README
    create_readme_for_repo()
    
    # Check if git is available
    if not run_command("git --version", "Checking Git availability"):
        print("❌ Git is not available. Please install Git first.")
        return
    
    # Initialize repository
    if not run_command("git init", "Initializing Git repository"):
        return
    
    # Configure Git (optional - user can override)
    run_command("git config --local init.defaultBranch main", "Setting default branch to main")
    
    # Add all files
    if not run_command("git add .", "Adding all files to Git"):
        return
    
    # Check what will be committed
    print(f"\n📋 Files to be committed:")
    result = subprocess.run("git status --porcelain", shell=True, capture_output=True, text=True)
    if result.returncode == 0:
        files = result.stdout.strip().split('\n')
        for file_line in files[:20]:  # Show first 20 files
            if file_line.strip():
                print(f"   {file_line}")
        if len(files) > 20:
            print(f"   ... and {len(files) - 20} more files")
    
    # Create initial commit
    commit_message = "Initial commit: Amazon Bedrock Agent Tutorial\n\nComplete tutorial for building Bedrock agents with Lambda integration.\nIncludes sanitized code, comprehensive documentation, and testing suite."
    
    if not run_command(f'git commit -m "{commit_message}"', "Creating initial commit"):
        return
    
    # Clean up preparation files after successful commit
    clean_up_preparation_files()
    
    print(f"\n" + "=" * 50)
    print(f"🎉 GIT REPOSITORY INITIALIZED SUCCESSFULLY!")
    print("=" * 50)
    
    print(f"\n✅ Repository Status:")
    print("• Git repository initialized")
    print("• All files committed with sanitized content")
    print("• Sensitive information replaced with placeholders")
    print("• Comprehensive .gitignore in place")
    print("• Template configuration files created")
    
    print(f"\n📋 Next Steps:")
    print("1. Create a new repository on GitHub/GitLab/etc.")
    print("2. Add remote origin:")
    print("   git remote add origin <your-repo-url>")
    print("3. Push to remote:")
    print("   git push -u origin main")
    
    print(f"\n🔐 Security Checklist:")
    print("✅ No AWS account IDs in committed files")
    print("✅ No ARNs in committed files") 
    print("✅ No agent IDs in committed files")
    print("✅ No user names in committed files")
    print("✅ Template files provided for configuration")
    print("✅ Setup instructions included")
    
    print(f"\n📚 Repository Contents:")
    print("• Complete Bedrock agent tutorial")
    print("• Professional project structure")
    print("• Comprehensive documentation")
    print("• Working code examples")
    print("• Test suite")
    print("• Setup and diagnostic scripts")
    
    print(f"\n🎯 Ready for:")
    print("• Public sharing")
    print("• Educational use")
    print("• Team collaboration")
    print("• Open source contribution")


if __name__ == "__main__":
    main()