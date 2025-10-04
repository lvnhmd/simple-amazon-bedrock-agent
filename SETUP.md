# Setup Instructions for Bedrock Agent Tutorial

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
