# Bedrock Agent Examples

This directory contains comprehensive examples demonstrating how to use the Bedrock Agent Client to interact with your DateTimeAgent. These examples cover all the key functionality and usage patterns.

## 📁 Example Files

### Core Examples
- **`basic_agent_usage.py`** - Simple agent invocation for beginners
- **`streaming_example.py`** - Real-time streaming responses
- **`session_management_example.py`** - Conversation context and session handling
- **`error_handling_example.py`** - Comprehensive error handling patterns

### Configuration
- **`README.md`** - This file with usage instructions

## 🚀 Quick Start

### Prerequisites

1. **Deployed Bedrock Agent:**
   ```bash
   # Run setup if you haven't already
   python setup_master.py
   
   # Or validate existing setup
   python validate_complete_setup.py
   ```

2. **Update Configuration:**
   Edit the example files to include your actual agent ID and alias ID:
   ```python
   AGENT_ID = "YOUR_ACTUAL_AGENT_ID"      # e.g., "ABCD1234EF"
   AGENT_ALIAS_ID = "YOUR_ACTUAL_ALIAS_ID"  # e.g., "TSTALIASID"
   ```

3. **AWS Credentials:**
   Ensure AWS credentials are configured:
   ```bash
   aws configure
   # or
   export AWS_PROFILE=your-profile
   ```

### Running Examples

```bash
# Start with basic usage
python examples/basic_agent_usage.py

# Try streaming responses
python examples/streaming_example.py

# Explore session management
python examples/session_management_example.py

# Learn error handling
python examples/error_handling_example.py
```

## 📚 Example Details

### 1. Basic Agent Usage (`basic_agent_usage.py`)

**Purpose:** Introduction to agent invocation with simple queries.

**What it demonstrates:**
- Client initialization
- Session creation
- Simple agent invocation
- Response handling

**Key features:**
- Non-streaming responses
- Basic error handling
- Multiple query examples
- Configuration validation

**Sample output:**
```
🤖 Basic Bedrock Agent Usage Example
========================================
🔧 Initializing client for region: us-east-1
✅ Client initialized successfully
📝 Created session: 12345678...

🗣️  Testing agent with sample queries:
----------------------------------------

1. 👤 User: Hello! What time is it?
   🤖 Agent: Hello! The current time is 14:30:25 UTC, and today's date is 2024-03-10.

2. 👤 User: Can you tell me today's date?
   🤖 Agent: Today's date is March 10, 2024 (2024-03-10 in UTC).
```

**Best for:** First-time users, basic integration testing

### 2. Streaming Example (`streaming_example.py`)

**Purpose:** Demonstrates real-time streaming responses for better user experience.

**What it demonstrates:**
- Streaming vs non-streaming comparison
- Real-time response processing
- Performance metrics
- Event handling

**Key features:**
- Live response streaming
- Chunk processing
- Timing analysis
- Trace event handling

**Sample output:**
```
🌊 Streaming Response Demo
------------------------------
👤 User: Can you tell me about the current date and time?
🤖 Agent: Hello! I'd be happy to help you with the current date and time information...

📊 Streaming Statistics:
   • Total time: 2.34 seconds
   • Chunks received: 12
   • Total characters: 156
   • Trace events: 3
```

**Best for:** Interactive applications, real-time interfaces

### 3. Session Management (`session_management_example.py`)

**Purpose:** Shows how to maintain conversation context across multiple interactions.

**What it demonstrates:**
- Session continuity
- Multiple independent sessions
- Session attributes
- Context preservation

**Key features:**
- Conversation flow
- Session isolation
- Attribute passing
- Context management

**Sample output:**
```
🔗 Session Continuity Demo
------------------------------
📝 Created session: 12345678...

💬 Conversation with session continuity:

1. 👤 User: Hello! What time is it right now?
   🤖 Agent: Hello! The current time is 14:30:25 UTC.

2. 👤 User: Thank you! Can you also tell me the date?
   🤖 Agent: You're welcome! Today's date is March 10, 2024.
```

**Best for:** Chatbots, conversational applications, multi-turn interactions

### 4. Error Handling (`error_handling_example.py`)

**Purpose:** Comprehensive error handling patterns and recovery strategies.

**What it demonstrates:**
- Validation error handling
- AWS service error handling
- Retry logic
- Graceful degradation

**Key features:**
- Error type identification
- Recovery strategies
- Retry mechanisms
- Debugging guidance

**Sample output:**
```
🔍 Validation Error Handling Demo
-----------------------------------

🧪 Testing: Empty agent ID
   ✅ Caught ValueError: agent_id, agent_alias_id, and input_text are required

☁️  AWS Service Error Handling Demo
-----------------------------------

🧪 Testing: Non-existent agent
   ✅ Caught expected error: ResourceNotFoundException
   📝 Message: Agent not found
```

**Best for:** Production applications, robust error handling, debugging

## 🎯 Usage Patterns

### Pattern 1: Simple Query-Response

```python
from bedrock_agent_client import BedrockAgentClient

client = BedrockAgentClient(region_name='us-east-1')

response = client.invoke_agent(
    agent_id="YOUR_AGENT_ID",
    agent_alias_id="YOUR_ALIAS_ID",
    input_text="What time is it?",
    stream_response=False
)

print(response['completion'])
```

### Pattern 2: Streaming Response

```python
for event in client.invoke_agent(
    agent_id="YOUR_AGENT_ID",
    agent_alias_id="YOUR_ALIAS_ID",
    input_text="Tell me about the current date and time",
    stream_response=True
):
    if event['type'] == 'chunk':
        print(event['content'], end='', flush=True)
```

### Pattern 3: Session-Based Conversation

```python
session_id = client.create_session()

# First interaction
response1 = client.invoke_agent(
    agent_id="YOUR_AGENT_ID",
    agent_alias_id="YOUR_ALIAS_ID",
    input_text="Hello, what time is it?",
    session_id=session_id
)

# Follow-up interaction (maintains context)
response2 = client.invoke_agent(
    agent_id="YOUR_AGENT_ID",
    agent_alias_id="YOUR_ALIAS_ID",
    input_text="And what about the date?",
    session_id=session_id
)
```

### Pattern 4: Error Handling with Retry

```python
try:
    response = client.invoke_agent_with_retry(
        agent_id="YOUR_AGENT_ID",
        agent_alias_id="YOUR_ALIAS_ID",
        input_text="What time is it?",
        max_retries=3,
        base_delay=1.0
    )
    print(response['completion'])
    
except ClientError as e:
    error_code = e.response['Error']['Code']
    if error_code == 'ResourceNotFoundException':
        print("Agent not found - check configuration")
    elif error_code == 'AccessDeniedException':
        print("Permission denied - check IAM policies")
    else:
        print(f"AWS Error: {e}")
```

## 🔧 Configuration

### Getting Your Agent Configuration

1. **From Setup Scripts:**
   ```bash
   # Check agent_info.json (created by setup scripts)
   cat agent_info.json
   ```

2. **From AWS Console:**
   - Go to AWS Bedrock Console
   - Navigate to "Agents"
   - Click on your DateTimeAgent
   - Copy Agent ID and Alias ID

3. **From Validation Script:**
   ```bash
   python validate_complete_setup.py
   ```

### Environment Variables

You can also use environment variables:

```bash
export BEDROCK_AGENT_ID="YOUR_AGENT_ID"
export BEDROCK_AGENT_ALIAS_ID="YOUR_ALIAS_ID"
export AWS_DEFAULT_REGION="us-east-1"
```

Then in your code:
```python
import os

AGENT_ID = os.getenv('BEDROCK_AGENT_ID', 'YOUR_AGENT_ID_HERE')
AGENT_ALIAS_ID = os.getenv('BEDROCK_AGENT_ALIAS_ID', 'YOUR_ALIAS_ID_HERE')
REGION = os.getenv('AWS_DEFAULT_REGION', 'us-east-1')
```

## 🎨 Customization

### Adding Custom Examples

1. **Create New Example File:**
   ```python
   #!/usr/bin/env python3
   """
   Your Custom Example
   
   Description of what this example demonstrates.
   """
   
   import sys
   import os
   
   # Add parent directory to path
   sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
   
   from bedrock_agent_client import BedrockAgentClient
   
   def main():
       # Your example code here
       pass
   
   if __name__ == "__main__":
       main()
   ```

2. **Follow Naming Convention:**
   - Use descriptive names: `your_feature_example.py`
   - Include docstrings and comments
   - Add error handling
   - Provide clear output

### Extending Examples

You can extend existing examples by:
- Adding new query types
- Implementing different response processing
- Adding metrics and monitoring
- Integrating with other AWS services

## 🐛 Troubleshooting

### Common Issues

1. **"Please update the AGENT_ID and AGENT_ALIAS_ID variables"**
   - Replace placeholder values with your actual agent configuration
   - Check `agent_info.json` or AWS Console for correct values

2. **"ResourceNotFoundException"**
   - Verify agent exists and is deployed
   - Check region configuration
   - Ensure alias is created and prepared

3. **"AccessDeniedException"**
   - Check AWS credentials configuration
   - Verify IAM permissions for Bedrock access
   - Ensure agent service role has proper permissions

4. **Import errors**
   - Ensure `bedrock_agent_client.py` is in the parent directory
   - Check Python path configuration
   - Install required dependencies: `pip install boto3`

### Debug Mode

Enable debug logging in any example:

```python
import logging
logging.basicConfig(level=logging.DEBUG)

# Your example code here
```

### Getting Help

1. **Run Validation:**
   ```bash
   python validate_complete_setup.py
   ```

2. **Check Troubleshooting Guide:**
   ```bash
   cat TROUBLESHOOTING.md
   ```

3. **Test Agent Configuration:**
   ```bash
   python test_agent_client.py AGENT_ID ALIAS_ID --validate-only
   ```

## 📈 Next Steps

After running these examples:

1. **Integrate into Your Application:**
   - Use patterns from examples in your own code
   - Adapt error handling for your use case
   - Implement appropriate logging and monitoring

2. **Explore Advanced Features:**
   - Custom session attributes
   - Multiple action groups
   - Different foundation models
   - Integration with other AWS services

3. **Production Considerations:**
   - Implement proper error handling
   - Add monitoring and alerting
   - Consider rate limiting and throttling
   - Implement security best practices

4. **Extend Functionality:**
   - Add more Lambda functions
   - Create additional action groups
   - Implement custom business logic
   - Build user interfaces

## 📚 Additional Resources

- **Main Documentation:** `README.md`
- **SDK Client Guide:** `SDK_CLIENT_README.md`
- **Setup Instructions:** `SETUP_README.md`
- **Troubleshooting:** `TROUBLESHOOTING.md`
- **AWS Documentation:** [Amazon Bedrock User Guide](https://docs.aws.amazon.com/bedrock/)

These examples provide a comprehensive foundation for working with Bedrock agents. Start with the basic example and progress through the more advanced patterns as you become comfortable with the concepts.