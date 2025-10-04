# Amazon Bedrock Agent Tutorial - Date/Time Agent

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
