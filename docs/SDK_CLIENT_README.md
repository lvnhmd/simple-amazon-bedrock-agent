# Bedrock Agent SDK Client

This directory contains a Python SDK client for interacting with Amazon Bedrock agents. The client provides comprehensive functionality for invoking agents programmatically with support for streaming responses, session management, trace logging, and error handling.

## Files Overview

### Core Client
- **`bedrock_agent_client.py`** - Main SDK client implementation with full feature support
- **`invoke_agent_example.py`** - Comprehensive example showing various usage patterns
- **`test_agent_client.py`** - Simple command-line testing utility

### Configuration
- **`bedrock_agent_config.json`** - Agent configuration file (contains agent settings)
- **`requirements.txt`** - Python dependencies

## Features

The BedrockAgentClient supports all requirements from Requirement 5:

### ✅ 5.1: InvokeAgent Operation Support
- Agent ID and alias ID parameter support
- Flexible session management
- Optional session attributes

### ✅ 5.2: Request Processing and Response Handling
- Structured request formatting
- Response parsing and processing
- Content extraction from agent responses

### ✅ 5.3: Real-time Response Streaming
- Configurable streaming vs non-streaming modes
- Event-based streaming processing
- Real-time content delivery

### ✅ 5.4: Detailed Trace Logging
- Optional trace enablement
- Comprehensive logging for debugging
- Trace event processing and display

### ✅ 5.5: Comprehensive Error Handling
- ClientError exception handling
- Specific error code guidance
- Graceful error recovery

### ✅ 5.6: Session State Management
- Session ID generation and management
- Session continuity across interactions
- Session and prompt attributes support

## Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Configure AWS Credentials
Ensure your AWS credentials are configured via:
- AWS CLI: `aws configure`
- Environment variables: `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`
- IAM roles (for EC2/Lambda)
- AWS profiles

### 3. Basic Usage

```python
from bedrock_agent_client import BedrockAgentClient

# Initialize client
client = BedrockAgentClient(region_name='us-east-1')

# Invoke agent
response = client.invoke_agent(
    agent_id='YOUR_AGENT_ID',
    agent_alias_id='YOUR_AGENT_ALIAS_ID',
    input_text='What time is it?',
    enable_trace=True
)

print(response['completion'])
```

### 4. Command-Line Testing
```bash
# Quick test
python test_agent_client.py AGENT_ID ALIAS_ID "What time is it?"

# With streaming
python test_agent_client.py AGENT_ID ALIAS_ID "Today's date?" --stream

# With trace logging
python test_agent_client.py AGENT_ID ALIAS_ID "Hello" --trace
```

## Advanced Usage

### Streaming Responses
```python
for event in client.invoke_agent(
    agent_id=agent_id,
    agent_alias_id=agent_alias_id,
    input_text="Tell me about the current date and time",
    stream_response=True,
    enable_trace=True
):
    if event['type'] == 'chunk':
        print(event['content'], end='', flush=True)
    elif event['type'] == 'trace':
        print(f"Trace: {event['trace']}")
```

### Session Management
```python
# Create and maintain session
session_id = client.create_session()

# Multiple interactions with same session
queries = ["Hello", "What time is it?", "Thank you"]
for query in queries:
    response = client.invoke_agent(
        agent_id=agent_id,
        agent_alias_id=agent_alias_id,
        input_text=query,
        session_id=session_id  # Same session for continuity
    )
    print(f"Q: {query}")
    print(f"A: {response['completion']}")
```

### Error Handling
```python
from botocore.exceptions import ClientError

try:
    response = client.invoke_agent(
        agent_id=agent_id,
        agent_alias_id=agent_alias_id,
        input_text="What time is it?"
    )
except ClientError as e:
    error_code = e.response['Error']['Code']
    if error_code == 'ResourceNotFoundException':
        print("Agent not found - check agent ID and alias")
    elif error_code == 'AccessDeniedException':
        print("Permission denied - check IAM permissions")
    else:
        print(f"AWS Error: {e}")
except Exception as e:
    print(f"Unexpected error: {e}")
```

## Configuration

### Client Initialization Options
```python
# Basic initialization
client = BedrockAgentClient()

# With specific region
client = BedrockAgentClient(region_name='us-west-2')

# With AWS profile
client = BedrockAgentClient(region_name='us-east-1', profile_name='my-profile')
```

### Agent Invocation Parameters
- **agent_id** (required): Unique identifier of the agent
- **agent_alias_id** (required): Alias ID of the agent
- **input_text** (required): Query or prompt to send
- **session_id** (optional): Session ID for conversation continuity
- **enable_trace** (optional): Enable detailed trace logging
- **stream_response** (optional): Enable streaming response mode
- **session_attributes** (optional): Session-level attributes
- **prompt_session_attributes** (optional): Prompt-level attributes

## Response Format

### Non-Streaming Response
```python
{
    'sessionId': 'uuid-string',
    'contentType': 'text/plain',
    'sessionAttributes': {},
    'completion': 'Agent response text',
    'trace': [...]  # Trace information if enabled
}
```

### Streaming Events
```python
# Content chunk
{
    'type': 'chunk',
    'content': 'partial response text',
    'attribution': {}
}

# Trace event
{
    'type': 'trace',
    'trace': {...}  # Trace data
}

# Return control event
{
    'type': 'returnControl',
    'invocationId': 'string',
    'invocationInputs': [...]
}
```

## Error Handling

The client handles various error scenarios:

### Common Error Codes
- **ValidationException**: Invalid parameters
- **ResourceNotFoundException**: Agent or alias not found
- **AccessDeniedException**: Insufficient permissions
- **ThrottlingException**: Request rate exceeded

### Error Response Format
All errors are wrapped in `ClientError` exceptions with detailed error information and suggested remediation steps.

## Logging

The client uses Python's standard logging module:

```python
import logging

# Enable debug logging
logging.getLogger('bedrock_agent_client').setLevel(logging.DEBUG)

# Custom logging configuration
logger = logging.getLogger('bedrock_agent_client')
handler = logging.StreamHandler()
formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
handler.setFormatter(formatter)
logger.addHandler(handler)
```

## Examples

### Example 1: Simple Query
```python
client = BedrockAgentClient()
response = client.invoke_agent(
    agent_id='ABCD1234',
    agent_alias_id='ALIAS123',
    input_text='What time is it?'
)
print(response['completion'])
```

### Example 2: Conversation with Session
```python
client = BedrockAgentClient()
session_id = client.create_session()

# First interaction
response1 = client.invoke_agent(
    agent_id='ABCD1234',
    agent_alias_id='ALIAS123',
    input_text='Hello, what time is it?',
    session_id=session_id
)

# Follow-up interaction (maintains context)
response2 = client.invoke_agent(
    agent_id='ABCD1234',
    agent_alias_id='ALIAS123',
    input_text='And what about the date?',
    session_id=session_id
)
```

### Example 3: Streaming with Trace
```python
client = BedrockAgentClient()

print("Agent response: ", end='')
for event in client.invoke_agent(
    agent_id='ABCD1234',
    agent_alias_id='ALIAS123',
    input_text='Tell me about the current date and time',
    stream_response=True,
    enable_trace=True
):
    if event['type'] == 'chunk':
        print(event['content'], end='', flush=True)

print()  # New line after streaming
```

## Integration with Agent Setup

This SDK client is designed to work with agents created using the setup scripts in this project:

1. **Create Agent**: Use `setup_bedrock_agent.py` to create the agent
2. **Configure Action Groups**: Use `manage_action_groups.py` to set up function calling
3. **Deploy Lambda**: Use `deploy_lambda_function.py` to deploy the backend function
4. **Test with SDK**: Use this client to programmatically interact with the agent

## Troubleshooting

### Common Issues

1. **"ResourceNotFoundException"**
   - Verify agent ID and alias ID are correct
   - Check that the agent exists in the specified region
   - Ensure the alias is deployed (not just working draft)

2. **"AccessDeniedException"**
   - Check AWS credentials are configured
   - Verify IAM permissions include `bedrock:InvokeAgent`
   - Ensure the agent's service role has proper permissions

3. **"ValidationException"**
   - Check parameter formats (agent ID, alias ID)
   - Ensure input text is not empty
   - Verify session ID format if provided

4. **Connection Issues**
   - Check internet connectivity
   - Verify AWS region is correct
   - Test with AWS CLI: `aws bedrock-agent-runtime invoke-agent help`

### Debug Mode
Enable detailed logging for troubleshooting:

```python
import logging
logging.basicConfig(level=logging.DEBUG)

client = BedrockAgentClient()
# All API calls and responses will be logged
```

## Requirements Compliance

This implementation satisfies all requirements from Requirement 5:

- ✅ **5.1**: InvokeAgent operation with agent ID and alias ID parameters
- ✅ **5.2**: Request processing and appropriate response handling
- ✅ **5.3**: Real-time response streaming support
- ✅ **5.4**: Detailed execution information for debugging (trace)
- ✅ **5.5**: Graceful ClientError exception handling
- ✅ **5.6**: Session state management across multiple interactions

The client is production-ready and includes comprehensive error handling, logging, and documentation for easy integration into applications.