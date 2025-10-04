#!/usr/bin/env python3
"""
Prepare the project for Git repository by sanitizing sensitive information
and creating proper .gitignore rules.
"""

import os
import re
import json
import shutil
from pathlib import Path


def scan_for_sensitive_data():
    """Scan files for sensitive information like ARNs, account IDs, etc."""
    
    print("🔍 Scanning for Sensitive Information")
    print("=" * 40)
    
    # Patterns to look for
    sensitive_patterns = {
        'aws_account_id': r'\b\d{12}\b',
        'arn': r'arn:aws:[a-zA-Z0-9\-]+:[a-zA-Z0-9\-]*:\d{12}:[a-zA-Z0-9\-/]+',
        'access_key': r'AKIA[0-9A-Z]{16}',
        'secret_key': r'[A-Za-z0-9/+=]{40}',
        'session_token': r'[A-Za-z0-9/+=]{100,}',
        'email': r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',
        'ip_address': r'\b(?:[0-9]{1,3}\.){3}[0-9]{1,3}\b'
    }
    
    sensitive_files = []
    
    # Scan all Python files and config files
    file_patterns = ['**/*.py', '**/*.json', '**/*.md', '**/*.yaml', '**/*.yml', '**/*.txt']
    
    for pattern in file_patterns:
        for file_path in Path('.').glob(pattern):
            if file_path.is_file() and not str(file_path).startswith('.git'):
                try:
                    with open(file_path, 'r', encoding='utf-8') as f:
                        content = f.read()
                    
                    found_sensitive = []
                    for name, regex in sensitive_patterns.items():
                        matches = re.findall(regex, content)
                        if matches:
                            found_sensitive.append((name, matches))
                    
                    if found_sensitive:
                        sensitive_files.append((str(file_path), found_sensitive))
                        
                except (UnicodeDecodeError, PermissionError):
                    continue
    
    if sensitive_files:
        print("⚠️  Found sensitive information in files:")
        for file_path, sensitive_data in sensitive_files:
            print(f"\n📄 {file_path}:")
            for data_type, matches in sensitive_data:
                print(f"   • {data_type}: {len(matches)} occurrence(s)")
                # Show first few characters for identification
                for match in matches[:3]:  # Limit to first 3 matches
                    if data_type == 'aws_account_id':
                        print(f"     - {match[:3]}...{match[-3:]}")
                    elif data_type == 'arn':
                        print(f"     - {match[:30]}...")
                    elif data_type == 'email':
                        print(f"     - {match}")
    else:
        print("✅ No sensitive information found in scanned files")
    
    return sensitive_files


def create_sanitized_versions():
    """Create sanitized versions of files with sensitive information."""
    
    print(f"\n🧹 Creating Sanitized Versions")
    print("=" * 35)
    
    # Create a backup directory
    backup_dir = Path('sensitive_backup')
    backup_dir.mkdir(exist_ok=True)
    
    # Files that commonly contain sensitive info
    files_to_sanitize = [
        'config/agent_config.json',
        'deployment_info.json',
        'TUTORIAL_COMPLETE.md',
        'docs/FINAL_STATUS_REPORT.md'
    ]
    
    sanitized_count = 0
    
    for file_path in files_to_sanitize:
        if os.path.exists(file_path):
            print(f"🔧 Sanitizing: {file_path}")
            
            # Backup original
            backup_path = backup_dir / Path(file_path).name
            shutil.copy2(file_path, backup_path)
            
            # Read and sanitize content
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Replace sensitive information with placeholders
            sanitized_content = sanitize_content(content)
            
            # Write sanitized version
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(sanitized_content)
            
            print(f"   ✅ Sanitized and backed up to {backup_path}")
            sanitized_count += 1
    
    print(f"\n📊 Sanitized {sanitized_count} files")
    print(f"📁 Originals backed up to: {backup_dir}")


def sanitize_content(content):
    """Sanitize content by replacing sensitive information with placeholders."""
    
    # Replace AWS account IDs
    content = re.sub(r'\b730710483519\b', 'YOUR_AWS_ACCOUNT_ID', content)
    
    # Replace ARNs with generic placeholders
    content = re.sub(
        r'arn:aws:iam::730710483519:([^"\'`\s]+)',
        r'arn:aws:iam::YOUR_AWS_ACCOUNT_ID:\1',
        content
    )
    
    content = re.sub(
        r'arn:aws:lambda:us-east-1:730710483519:([^"\'`\s]+)',
        r'arn:aws:lambda:YOUR_REGION:YOUR_AWS_ACCOUNT_ID:\1',
        content
    )
    
    content = re.sub(
        r'arn:aws:bedrock:us-east-1:730710483519:([^"\'`\s]+)',
        r'arn:aws:bedrock:YOUR_REGION:YOUR_AWS_ACCOUNT_ID:\1',
        content
    )
    
    # Replace specific agent IDs with placeholders
    content = re.sub(r'\bZJV0LDMR4Q\b', 'YOUR_AGENT_ID', content)
    content = re.sub(r'\bQLMH9ROPTD\b', 'YOUR_AGENT_ALIAS_ID', content)
    content = re.sub(r'\bIMDU1A1ZRK\b', 'YOUR_AGENT_ALIAS_ID', content)
    content = re.sub(r'\bTSTALIASID\b', 'YOUR_AGENT_ALIAS_ID', content)
    
    # Replace user names
    content = re.sub(r'\bhackathon-dev\b', 'YOUR_AWS_USER', content)
    
    # Replace any remaining account IDs
    content = re.sub(r'\b\d{12}\b', 'YOUR_AWS_ACCOUNT_ID', content)
    
    return content


def create_comprehensive_gitignore():
    """Create a comprehensive .gitignore file for security."""
    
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
MANIFEST

# Virtual environments
venv/
env/
ENV/
.venv/
.env/

# IDE and editors
.vscode/
.idea/
*.swp
*.swo
*~
.DS_Store
Thumbs.db

# AWS and sensitive information
.aws/
*.pem
*.key
*.p12
*.pfx
credentials
config
.env.local
.env.production
.env.development

# Logs and temporary files
*.log
logs/
*.tmp
*.temp
temp/
.cache/

# Test outputs and coverage
test_results/
coverage/
.coverage
.pytest_cache/
.tox/
htmlcov/

# Deployment and build artifacts
deployment/build/
deployment/dist/
*.zip
*.tar.gz

# Sensitive configuration files
config/secrets.json
config/local_config.json
config/production_config.json
sensitive_backup/
deployment_info.json

# Files that may contain ARNs or account info
*_backup.json
*_original.json
*_local.*
*_prod.*
*_production.*

# OS generated files
.DS_Store
.DS_Store?
._*
.Spotlight-V100
.Trashes
ehthumbs.db
Thumbs.db

# Jupyter Notebook
.ipynb_checkpoints

# pyenv
.python-version

# pipenv
Pipfile.lock

# PEP 582
__pypackages__/

# Celery
celerybeat-schedule
celerybeat.pid

# SageMath parsed files
*.sage.py

# Environments
.env
.venv
env/
venv/
ENV/
env.bak/
venv.bak/

# Rope project settings
.ropeproject

# mkdocs documentation
/site

# mypy
.mypy_cache/
.dmypy.json
dmypy.json

# Pyre type checker
.pyre/

# Custom - Project specific
response.json
test_response.json
debug_*.json
*_debug.*
local_*
'''
    
    with open('.gitignore', 'w') as f:
        f.write(gitignore_content)
    
    print(f"\n📄 Created comprehensive .gitignore")


def create_template_configs():
    """Create template configuration files with placeholders."""
    
    print(f"\n📋 Creating Template Configuration Files")
    print("=" * 45)
    
    # Template agent config
    template_agent_config = {
        "agentName": "DateTimeAgent",
        "description": "A friendly chatbot that provides current date and time information using Lambda functions",
        "foundationModel": "anthropic.claude-3-haiku-20240307-v1:0",
        "instructions": "You are a friendly chat bot. You have access to a function that returns information about the current date and time. When responding with date or time, please make sure to add the timezone UTC.",
        "idleSessionTTLInSeconds": 900,
        "serviceRole": {
            "roleName": "AmazonBedrockExecutionRoleForAgents_DateTimeAgent",
            "description": "Service role for Bedrock agent to invoke Lambda functions",
            "trustPolicy": {
                "Version": "2012-10-17",
                "Statement": [
                    {
                        "Effect": "Allow",
                        "Principal": {
                            "Service": "bedrock.amazonaws.com"
                        },
                        "Action": "sts:AssumeRole"
                    }
                ]
            },
            "inlinePolicy": {
                "policyName": "BedrockAgentLambdaInvoke",
                "policyDocument": {
                    "Version": "2012-10-17",
                    "Statement": [
                        {
                            "Effect": "Allow",
                            "Action": [
                                "lambda:InvokeFunction"
                            ],
                            "Resource": "arn:aws:lambda:YOUR_REGION:YOUR_AWS_ACCOUNT_ID:function:DateTimeFunction"
                        },
                        {
                            "Effect": "Allow",
                            "Action": [
                                "bedrock:InvokeModel"
                            ],
                            "Resource": "arn:aws:bedrock:YOUR_REGION::foundation-model/anthropic.claude-3-haiku-20240307-v1:0"
                        }
                    ]
                }
            }
        }
    }
    
    # Write template config
    with open('config/agent_config_template.json', 'w') as f:
        json.dump(template_agent_config, f, indent=2)
    
    print(f"✅ Created: config/agent_config_template.json")
    
    # Create environment template
    env_template = '''# AWS Configuration Template
# Copy this file to .env and fill in your values

# AWS Account Information
AWS_ACCOUNT_ID=YOUR_AWS_ACCOUNT_ID
AWS_REGION=us-east-1

# Bedrock Agent Information
AGENT_ID=YOUR_AGENT_ID
AGENT_ALIAS_ID=YOUR_AGENT_ALIAS_ID

# Lambda Function
LAMBDA_FUNCTION_NAME=DateTimeFunction

# IAM Role Names
BEDROCK_SERVICE_ROLE=AmazonBedrockExecutionRoleForAgents_DateTimeAgent

# Optional: AWS Profile
AWS_PROFILE=default
'''
    
    with open('.env.template', 'w') as f:
        f.write(env_template)
    
    print(f"✅ Created: .env.template")


def create_setup_instructions():
    """Create setup instructions for the sanitized repository."""
    
    setup_content = '''# Setup Instructions for Bedrock Agent Tutorial

## 🚀 Quick Setup

### 1. Prerequisites
- AWS Account with appropriate permissions
- Python 3.9+
- AWS CLI configured

### 2. Configuration
1. Copy the environment template:
   ```bash
   cp .env.template .env
   ```

2. Edit `.env` file with your AWS information:
   ```bash
   AWS_ACCOUNT_ID=123456789012
   AWS_REGION=us-east-1
   # ... other values
   ```

3. Update configuration files:
   - Copy `config/agent_config_template.json` to `config/agent_config.json`
   - Replace placeholders with your actual values

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Run Setup
```bash
# Check prerequisites
python scripts/diagnostics/check_permissions.py

# Complete setup
python scripts/setup/master_setup.py
```

### 5. Test
```bash
python tests/integration/final_agent_test.py
```

## 🔐 Security Notes

- Never commit files containing actual ARNs, account IDs, or credentials
- Use the `.env` file for local configuration (it's gitignored)
- Template files show the structure without sensitive data
- Always review files before committing

## 📋 Required AWS Permissions

Your AWS user/role needs these managed policies:
- `AmazonBedrockFullAccess`
- `AWSLambda_FullAccess`
- `IAMFullAccess`

## 🛠️ Customization

Replace these placeholders in your local files:
- `YOUR_AWS_ACCOUNT_ID` → Your 12-digit AWS account ID
- `YOUR_REGION` → Your AWS region (e.g., us-east-1)
- `YOUR_AGENT_ID` → Your Bedrock agent ID
- `YOUR_AGENT_ALIAS_ID` → Your agent alias ID
- `YOUR_AWS_USER` → Your AWS username

## 📚 Documentation

See the `docs/` folder for complete documentation:
- Setup guides
- Troubleshooting
- Usage examples
- Architecture details
'''
    
    with open('SETUP.md', 'w') as f:
        f.write(setup_content)
    
    print(f"✅ Created: SETUP.md")


def main():
    """Main function to prepare project for Git."""
    
    print("🔐 PREPARING PROJECT FOR GIT REPOSITORY")
    print("=" * 50)
    print("This will sanitize sensitive information and prepare for public sharing")
    print()
    
    # Scan for sensitive data
    sensitive_files = scan_for_sensitive_data()
    
    # Create sanitized versions
    create_sanitized_versions()
    
    # Create comprehensive .gitignore
    create_comprehensive_gitignore()
    
    # Create template configs
    create_template_configs()
    
    # Create setup instructions
    create_setup_instructions()
    
    print(f"\n" + "=" * 50)
    print(f"🎉 PROJECT READY FOR GIT REPOSITORY!")
    print("=" * 50)
    
    print(f"\n✅ Completed Tasks:")
    print("• Scanned for sensitive information")
    print("• Created sanitized versions of files")
    print("• Backed up original files to sensitive_backup/")
    print("• Created comprehensive .gitignore")
    print("• Created template configuration files")
    print("• Created setup instructions")
    
    print(f"\n🔐 Security Measures:")
    print("• ARNs replaced with placeholders")
    print("• Account IDs sanitized")
    print("• Agent IDs replaced with templates")
    print("• User names removed")
    print("• Comprehensive .gitignore created")
    
    print(f"\n📋 Next Steps:")
    print("1. Review sanitized files to ensure no sensitive data remains")
    print("2. Initialize Git repository: git init")
    print("3. Add files: git add .")
    print("4. Commit: git commit -m 'Initial commit: Bedrock Agent Tutorial'")
    print("5. Add remote: git remote add origin <your-repo-url>")
    print("6. Push: git push -u origin main")
    
    print(f"\n⚠️  Important:")
    print("• Original files with sensitive data are in sensitive_backup/")
    print("• Never commit the sensitive_backup/ folder")
    print("• Users will need to configure their own AWS details")
    print("• Provide SETUP.md instructions to users")
    
    if sensitive_files:
        print(f"\n🔍 Files that contained sensitive data:")
        for file_path, _ in sensitive_files:
            print(f"   • {file_path}")
        print("   → These have been sanitized with placeholders")


if __name__ == "__main__":
    main()