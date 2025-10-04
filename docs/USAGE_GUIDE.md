# Bedrock Agent Tutorial - Complete Usage Guide

This comprehensive guide walks you through using the Bedrock Agent Tutorial system, from basic setup to advanced usage patterns. Whether you're a beginner or experienced developer, this guide provides everything you need to successfully work with Bedrock agents.

## 📋 Table of Contents

1. [Quick Start](#-quick-start)
2. [Basic Usage](#-basic-usage)
3. [Advanced Features](#-advanced-features)
4. [Configuration Options](#-configuration-options)
5. [Examples and Patterns](#-examples-and-patterns)
6. [Production Deployment](#-production-deployment)
7. [Troubleshooting](#-troubleshooting)
8. [Best Practices](#-best-practices)

## 🚀 Quick Start

### Prerequisites Checklist

- [ ] AWS account with appropriate permissions
- [ ] AWS CLI configured (`aws configure`)
- [ ] Python 3.9+ installed
- [ ] Required Python packages (`pip install boto3`)

### 5-Minute Setup

```bash
# 1. Clone or download the project
cd bedrock-agent-tutorial

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run automated setup
python setup_master.py

# 4. Validate setup
python validate_complete_setup.py

# 5. Test your agent
python examples/basic_agent_usage.py
```

### First Test

Once setup is complete, try this simple test:

```python
from bedrock_agent_client import BedrockAgentClient

# Initialize client
client = BedrockAgentClient(region_name='us-east-1')

# Replace with your actual agent ID and alias ID
response = client.invoke_agent(
    agent_id='YOUR_AGENT_ID',
    agent_alias_id='YOUR_ALIAS_ID',
    input_text='What time is it?'
)

print(response['completion'])
```

## 💡 Basic Usage

### Understanding the Components

The Bedrock Agent Tutorial consists of several key components:

1. **Lambda Function** (`lambda_function.py`) - Provides date/time functionality
2. **Bedrock Agent** - Processes natural language and invokes functions
3. **Action Groups** - Define the interface between agent and Lambda
4. **Python SDK Client** (`bedrock_agent_client.py`) - Programmatic access

### Basic Agent Interaction

```python
from bedrock_agent_client import BedrockAgentClient

# Initialize the client
client = BedrockAgentClient(region_name='us-east-1')

# Simple query
response = client.invoke_agent(
    agent_id='YOUR_AGENT_ID',
    agent_alias_id='YOUR_ALIAS_ID',
    input_text='Hello! What time is it right now?'
)

print(f"Agent response: {response['completion']}")
```

### Common Query Types

The DateTimeAgent can handle various types of date and time queries:

```python
queries = [
    "What time is it?",
    "Can you tell me today's date?",
    "What's the current date and time?",
    "I need to know the time right now",
    "Please give me today's date",
    "What day is it today?",
    "Can you provide the current UTC time?"
]

for query in queries:
    response = client.invoke_agent(
        agent_id='YOUR_AGENT_ID',
        agent_alias_id='YOUR_ALIAS_ID',
        input_text=query
    )
    print(f"Q: {query}")
    print(f"A: {response['completion']}\n")
```

## 🔧 Advanced Features

### Streaming Responses

For better user experience, especially with longer responses:

```python
print("Agent response: ", end="")

for event in client.invoke_agent(
    agent_id='YOUR_AGENT_ID',
    agent_alias_id='YOUR_ALIAS_ID',
    input_text='Can you tell me about the current date and time with some context?',
    stream_response=True
):
    if event['type'] == 'chunk':
        print(event['content'], end='', flush=True)

print()  # New line after streaming
```

### Session Management

Maintain conversation context across multiple interactions:

```python
# Create a session
session_id = client.create_session()

# First interaction
response1 = client.invoke_agent(
    agent_id='YOUR_AGENT_ID',
    agent_alias_id='YOUR_ALIAS_ID',
    input_text='Hello! What time is it?',
    session_id=session_id
)

# Follow-up interaction (maintains context)
response2 = client.invoke_agent(
    agent_id='YOUR_AGENT_ID',
    agent_alias_id='YOUR_ALIAS_ID',
    input_text='Thank you! Can you also tell me the date?',
    session_id=session_id  # Same session
)
```

### Trace Logging

Enable detailed trace information for debugging:

```python
response = client.invoke_agent(
    agent_id='YOUR_AGENT_ID',
    agent_alias_id='YOUR_ALIAS_ID',
    input_text='What time is it?',
    enable_trace=True
)

# Access trace information
if response['trace']:
    print(f"Trace entries: {len(response['trace'])}")
    for trace in response['trace']:
        print(f"Trace: {trace}")
```

### Error Handling with Retry

Implement robust error handling:

```python
from botocore.exceptions import ClientError

try:
    response = client.invoke_agent_with_retry(
        agent_id='YOUR_AGENT_ID',
        agent_alias_id='YOUR_ALIAS_ID',
        input_text='What time is it?',
        max_retries=3,
        base_delay=1.0
    )
    print(response['completion'])
    
except ClientError as e:
    error_code = e.response['Error']['Code']
    
    if error_code == 'ResourceNotFoundException':
        print("❌ Agent not found. Check your agent ID and alias ID.")
    elif error_code == 'AccessDeniedException':
        print("❌ Permission denied. Check your AWS credentials and IAM permissions.")
    elif error_code == 'ThrottlingException':
        print("❌ Request throttled. Try again later.")
    else:
        print(f"❌ AWS Error [{error_code}]: {e}")
        
except Exception as e:
    print(f"❌ Unexpected error: {e}")
```

## ⚙️ Configuration Options

### Region Configuration

Choose the best region for your use case:

```python
# Use region selector to find the best region
python config/region_selector.py --interactive

# Or list all available regions
python config/region_selector.py --list

# Generate region-specific configuration
python config/region_selector.py --region us-west-2 --output my-config.json
```

### Client Configuration

Customize the client for your needs:

```python
from bedrock_agent_client import BedrockAgentClient

# Basic configuration
client = BedrockAgentClient(region_name='us-east-1')

# With AWS profile
client = BedrockAgentClient(
    region_name='us-east-1',
    profile_name='my-aws-profile'
)

# With custom timeout and retry settings
from botocore.config import Config

config = Config(
    read_timeout=60,
    connect_timeout=60,
    retries={'max_attempts': 5}
)

client = BedrockAgentClient(region_name='us-east-1')
client.bedrock_agent_runtime = boto3.client(
    'bedrock-agent-runtime',
    region_name='us-east-1',
    config=config
)
```

### Environment Variables

Use environment variables for configuration:

```bash
# Set environment variables
export BEDROCK_AGENT_ID="YOUR_AGENT_ID"
export BEDROCK_AGENT_ALIAS_ID="YOUR_ALIAS_ID"
export AWS_DEFAULT_REGION="us-east-1"
export AWS_PROFILE="bedrock-tutorial"
```

```python
import os

# Use environment variables in your code
AGENT_ID = os.getenv('BEDROCK_AGENT_ID')
AGENT_ALIAS_ID = os.getenv('BEDROCK_AGENT_ALIAS_ID')
REGION = os.getenv('AWS_DEFAULT_REGION', 'us-east-1')

if not AGENT_ID or not AGENT_ALIAS_ID:
    raise ValueError("Please set BEDROCK_AGENT_ID and BEDROCK_AGENT_ALIAS_ID environment variables")
```

## 📚 Examples and Patterns

### Pattern 1: Simple Chatbot

```python
def simple_chatbot():
    client = BedrockAgentClient(region_name='us-east-1')
    session_id = client.create_session()
    
    print("DateTimeBot: Hello! I can help you with date and time information.")
    print("Type 'quit' to exit.\n")
    
    while True:
        user_input = input("You: ").strip()
        
        if user_input.lower() in ['quit', 'exit', 'bye']:
            print("DateTimeBot: Goodbye!")
            break
        
        try:
            response = client.invoke_agent(
                agent_id='YOUR_AGENT_ID',
                agent_alias_id='YOUR_ALIAS_ID',
                input_text=user_input,
                session_id=session_id
            )
            print(f"DateTimeBot: {response['completion']}\n")
            
        except Exception as e:
            print(f"DateTimeBot: Sorry, I encountered an error: {e}\n")

# Run the chatbot
simple_chatbot()
```

### Pattern 2: Batch Processing

```python
def process_queries_batch(queries):
    client = BedrockAgentClient(region_name='us-east-1')
    results = []
    
    for i, query in enumerate(queries):
        try:
            print(f"Processing query {i+1}/{len(queries)}: {query}")
            
            response = client.invoke_agent(
                agent_id='YOUR_AGENT_ID',
                agent_alias_id='YOUR_ALIAS_ID',
                input_text=query
            )
            
            results.append({
                'query': query,
                'response': response['completion'],
                'success': True
            })
            
        except Exception as e:
            results.append({
                'query': query,
                'error': str(e),
                'success': False
            })
    
    return results

# Example usage
queries = [
    "What time is it?",
    "What's today's date?",
    "Can you tell me the current date and time?"
]

results = process_queries_batch(queries)
for result in results:
    if result['success']:
        print(f"✅ {result['query']} -> {result['response']}")
    else:
        print(f"❌ {result['query']} -> Error: {result['error']}")
```

### Pattern 3: Web API Integration

```python
from flask import Flask, request, jsonify

app = Flask(__name__)
client = BedrockAgentClient(region_name='us-east-1')

@app.route('/chat', methods=['POST'])
def chat():
    try:
        data = request.json
        user_message = data.get('message', '')
        session_id = data.get('session_id')
        
        if not user_message:
            return jsonify({'error': 'Message is required'}), 400
        
        # Create session if not provided
        if not session_id:
            session_id = client.create_session()
        
        response = client.invoke_agent(
            agent_id='YOUR_AGENT_ID',
            agent_alias_id='YOUR_ALIAS_ID',
            input_text=user_message,
            session_id=session_id
        )
        
        return jsonify({
            'response': response['completion'],
            'session_id': session_id
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True)
```

## 🏭 Production Deployment

### Security Considerations

1. **IAM Permissions:**
   ```json
   {
     "Version": "2012-10-17",
     "Statement": [
       {
         "Effect": "Allow",
         "Action": [
           "bedrock:InvokeAgent"
         ],
         "Resource": "arn:aws:bedrock:*:*:agent/*"
       }
     ]
   }
   ```

2. **Environment Variables:**
   ```bash
   # Use AWS Systems Manager Parameter Store or AWS Secrets Manager
   aws ssm put-parameter \
     --name "/bedrock-agent/agent-id" \
     --value "YOUR_AGENT_ID" \
     --type "SecureString"
   ```

3. **Network Security:**
   - Use VPC endpoints for private connectivity
   - Implement proper firewall rules
   - Consider using AWS PrivateLink

### Monitoring and Logging

```python
import logging
from datetime import datetime

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('bedrock_agent.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

def invoke_agent_with_logging(client, agent_id, agent_alias_id, input_text):
    start_time = datetime.now()
    
    try:
        logger.info(f"Invoking agent with query: {input_text[:50]}...")
        
        response = client.invoke_agent(
            agent_id=agent_id,
            agent_alias_id=agent_alias_id,
            input_text=input_text
        )
        
        duration = (datetime.now() - start_time).total_seconds()
        logger.info(f"Agent invocation successful in {duration:.2f}s")
        
        return response
        
    except Exception as e:
        duration = (datetime.now() - start_time).total_seconds()
        logger.error(f"Agent invocation failed after {duration:.2f}s: {e}")
        raise
```

### Performance Optimization

1. **Connection Pooling:**
   ```python
   # Reuse client instances
   class AgentClientPool:
       def __init__(self, region_name):
           self.client = BedrockAgentClient(region_name=region_name)
       
       def get_client(self):
           return self.client
   
   # Global client pool
   client_pool = AgentClientPool('us-east-1')
   ```

2. **Caching:**
   ```python
   import time
   from functools import lru_cache
   
   @lru_cache(maxsize=100)
   def cached_agent_response(query, cache_duration=300):
       # Simple time-based cache key
       cache_key = int(time.time() // cache_duration)
       
       response = client.invoke_agent(
           agent_id='YOUR_AGENT_ID',
           agent_alias_id='YOUR_ALIAS_ID',
           input_text=query
       )
       
       return response['completion']
   ```

## 🐛 Troubleshooting

### Quick Diagnostics

```bash
# Run comprehensive validation
python validate_complete_setup.py

# Test specific components
python test_agent_client.py YOUR_AGENT_ID YOUR_ALIAS_ID "Hello" --validate-only

# Check AWS configuration
aws sts get-caller-identity
aws bedrock list-foundation-models --region us-east-1
```

### Common Issues and Solutions

1. **Agent Not Found:**
   ```bash
   # List all agents
   aws bedrock-agent list-agents --region us-east-1
   
   # Check agent status
   aws bedrock-agent get-agent --agent-id YOUR_AGENT_ID --region us-east-1
   ```

2. **Permission Errors:**
   ```bash
   # Check IAM permissions
   aws iam simulate-principal-policy \
     --policy-source-arn $(aws sts get-caller-identity --query Arn --output text) \
     --action-names bedrock:InvokeAgent \
     --resource-arns "arn:aws:bedrock:us-east-1:123456789012:agent/*"
   ```

3. **Lambda Function Issues:**
   ```bash
   # Test Lambda function directly
   python test_lambda.py
   
   # Check CloudWatch logs
   aws logs describe-log-groups --log-group-name-prefix "/aws/lambda/DateTimeFunction"
   ```

For detailed troubleshooting, see [TROUBLESHOOTING.md](TROUBLESHOOTING.md).

## 🎯 Best Practices

### Code Organization

```python
# config.py
import os

class Config:
    AGENT_ID = os.getenv('BEDROCK_AGENT_ID')
    AGENT_ALIAS_ID = os.getenv('BEDROCK_AGENT_ALIAS_ID')
    REGION = os.getenv('AWS_DEFAULT_REGION', 'us-east-1')
    
    @classmethod
    def validate(cls):
        if not cls.AGENT_ID or not cls.AGENT_ALIAS_ID:
            raise ValueError("Agent configuration missing")

# agent_service.py
from bedrock_agent_client import BedrockAgentClient
from config import Config

class AgentService:
    def __init__(self):
        Config.validate()
        self.client = BedrockAgentClient(region_name=Config.REGION)
    
    def query(self, text, session_id=None):
        return self.client.invoke_agent(
            agent_id=Config.AGENT_ID,
            agent_alias_id=Config.AGENT_ALIAS_ID,
            input_text=text,
            session_id=session_id
        )
```

### Error Handling

```python
class AgentError(Exception):
    """Base exception for agent-related errors"""
    pass

class AgentNotFoundError(AgentError):
    """Agent or alias not found"""
    pass

class AgentPermissionError(AgentError):
    """Permission denied"""
    pass

def safe_invoke_agent(client, agent_id, agent_alias_id, input_text):
    try:
        return client.invoke_agent(
            agent_id=agent_id,
            agent_alias_id=agent_alias_id,
            input_text=input_text
        )
    except ClientError as e:
        error_code = e.response['Error']['Code']
        
        if error_code == 'ResourceNotFoundException':
            raise AgentNotFoundError(f"Agent {agent_id} not found")
        elif error_code == 'AccessDeniedException':
            raise AgentPermissionError("Permission denied")
        else:
            raise AgentError(f"AWS Error: {error_code}")
```

### Testing

```python
import unittest
from unittest.mock import Mock, patch

class TestAgentService(unittest.TestCase):
    def setUp(self):
        self.agent_service = AgentService()
    
    @patch('bedrock_agent_client.BedrockAgentClient')
    def test_successful_query(self, mock_client):
        # Mock successful response
        mock_client.return_value.invoke_agent.return_value = {
            'completion': 'The current time is 14:30:25 UTC'
        }
        
        result = self.agent_service.query("What time is it?")
        self.assertIn('14:30:25', result['completion'])
    
    @patch('bedrock_agent_client.BedrockAgentClient')
    def test_agent_not_found(self, mock_client):
        # Mock ResourceNotFoundException
        mock_client.return_value.invoke_agent.side_effect = ClientError(
            error_response={'Error': {'Code': 'ResourceNotFoundException'}},
            operation_name='InvokeAgent'
        )
        
        with self.assertRaises(AgentNotFoundError):
            self.agent_service.query("What time is it?")

if __name__ == '__main__':
    unittest.main()
```

## 📈 Next Steps

### Extending Functionality

1. **Add More Lambda Functions:**
   - Weather information
   - Calendar integration
   - Database queries
   - External API calls

2. **Multiple Action Groups:**
   - Organize functions by category
   - Different permission levels
   - Specialized functionality

3. **Custom Foundation Models:**
   - Fine-tuned models
   - Different model capabilities
   - Cost optimization

### Integration Patterns

1. **Web Applications:**
   - REST APIs
   - WebSocket connections
   - Real-time chat interfaces

2. **Mobile Applications:**
   - SDK integration
   - Offline capabilities
   - Push notifications

3. **Enterprise Systems:**
   - SSO integration
   - Audit logging
   - Compliance requirements

### Advanced Topics

1. **Multi-Agent Systems:**
   - Agent orchestration
   - Specialized agents
   - Agent communication

2. **Custom Training:**
   - Domain-specific knowledge
   - Custom datasets
   - Model fine-tuning

3. **Monitoring and Analytics:**
   - Usage metrics
   - Performance monitoring
   - Cost optimization

## 📚 Additional Resources

- **Main Documentation:** `README.md`
- **SDK Client Guide:** `SDK_CLIENT_README.md`
- **Setup Instructions:** `SETUP_README.md`
- **Lambda Permissions Setup:** `LAMBDA_PERMISSIONS_SETUP.md`
- **Troubleshooting:** `TROUBLESHOOTING.md`
- **AWS Documentation:** [Amazon Bedrock User Guide](https://docs.aws.amazon.com/bedrock/)
- **API Reference:** [Bedrock Agent Runtime API](https://docs.aws.amazon.com/bedrock/latest/APIReference/)
- **Best Practices:** [Bedrock Best Practices Guide](https://docs.aws.amazon.com/bedrock/latest/userguide/best-practices.html)
- **Community:** [AWS re:Post Bedrock](https://repost.aws/tags/TA4IvCeWI1TE66q4jEj4Z9zg/amazon-bedrock)

This usage guide provides a comprehensive foundation for working with Bedrock agents. Start with the basic patterns and gradually incorporate more advanced features as your application requirements grow.