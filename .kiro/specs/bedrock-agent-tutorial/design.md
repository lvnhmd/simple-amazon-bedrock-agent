# Design Document

## Overview

The Amazon Bedrock Agent Tutorial system is designed as a serverless, event-driven architecture that demonstrates the integration between Amazon Bedrock's conversational AI capabilities and AWS Lambda functions. The system creates an intelligent agent that can understand natural language queries about date and time, process them through a foundation model, and invoke appropriate backend functions to provide accurate responses.

The architecture follows AWS best practices for serverless applications, utilizing managed services to minimize operational overhead while providing scalable, reliable functionality. The system is designed to be easily extensible for additional functions and can serve as a foundation for more complex agent implementations.

## Architecture

```mermaid
graph TB
    User[User] --> Console[AWS Console/Python SDK]
    Console --> Bedrock[Amazon Bedrock Agent]
    Bedrock --> Model[Foundation Model<br/>Claude 3 Haiku]
    Bedrock --> ActionGroup[Action Group]
    ActionGroup --> Lambda[Lambda Function<br/>DateTimeFunction]
    Lambda --> Response[Date/Time Response]
    
    subgraph "AWS Services"
        Bedrock
        Model
        ActionGroup
        Lambda
    end
    
    subgraph "IAM Permissions"
        BedrockRole[Bedrock Service Role]
        LambdaRole[Lambda Execution Role]
        BedrockRole --> Lambda
    end
    
    subgraph "API Schema"
        OpenAPI[OpenAPI 3.0 Schema]
        OpenAPI --> ActionGroup
    end
```

The system operates through the following flow:
1. User submits natural language query through console or Python SDK
2. Bedrock agent processes the query using the foundation model
3. Agent determines if Lambda function invocation is needed
4. Action group invokes Lambda function with structured parameters
5. Lambda function returns formatted date/time data
6. Agent formats and returns human-readable response

## Components and Interfaces

### Lambda Function Component

**Purpose:** Provides the core date/time functionality that the agent can invoke.

**Key Interfaces:**
- **Input Interface:** Receives Bedrock agent event with actionGroup, apiPath, httpMethod, sessionAttributes, and promptSessionAttributes
- **Output Interface:** Returns structured response with messageVersion, response object, and session attributes
- **Permissions Interface:** Configured with resource-based policy allowing bedrock.amazonaws.com to invoke

**Implementation Details:**
- Runtime: Python 3.9+
- Handler: `lambda_handler(event, context)`
- Response format includes both date (YYYY-MM-DD) and time (HH:MM:SS)
- Maintains session state by passing through sessionAttributes and promptSessionAttributes

### Bedrock Agent Component

**Purpose:** Serves as the intelligent interface that processes natural language and orchestrates function calls.

**Key Interfaces:**
- **User Interface:** Accepts natural language queries through console or SDK
- **Model Interface:** Integrates with Claude 3 Haiku foundation model for language understanding
- **Action Interface:** Connects to Lambda functions through action groups
- **Response Interface:** Returns formatted, conversational responses to users

**Configuration Elements:**
- **Instructions:** "You are a friendly chat bot. You have access to a function that returns information about the current date and time. When responding with date or time, please make sure to add the timezone UTC."
- **Service Role:** Custom IAM role with permissions to invoke Lambda functions
- **Action Groups:** Defined with OpenAPI schema for function discovery

### Action Group Component

**Purpose:** Defines the interface between the Bedrock agent and Lambda functions using OpenAPI specifications.

**Schema Definition:**
```yaml
openapi: 3.0.0
info:
  title: Time API
  version: 1.0.0
  description: API to get the current date and time
paths:
  /get-current-date-and-time:
    get:
      summary: Gets the current date and time
      operationId: getDateAndTime
      responses:
        '200':
          description: Gets the current date and time
          content:
            'application/json':
              schema:
                type: object
                properties:
                  date:
                    type: string
                    description: The current date
                  time:
                    type: string
                    description: The current time
```

### Python SDK Integration Component

**Purpose:** Enables programmatic access to the deployed agent for application integration.

**Key Features:**
- **InvokeAgent Operation:** Primary method for agent interaction
- **Streaming Support:** Configurable response streaming for real-time interaction
- **Trace Logging:** Detailed execution information for debugging
- **Session Management:** Maintains conversation context across interactions
- **Error Handling:** Comprehensive exception handling for production use

## Data Models

### Lambda Event Model
```python
{
    "actionGroup": "string",
    "apiPath": "string", 
    "httpMethod": "string",
    "sessionAttributes": {},
    "promptSessionAttributes": {}
}
```

### Lambda Response Model
```python
{
    "messageVersion": "1.0",
    "response": {
        "actionGroup": "string",
        "apiPath": "string",
        "httpMethod": "string", 
        "httpStatusCode": 200,
        "responseBody": {
            "application/json": {
                "body": "{\"date\": \"YYYY-MM-DD\", \"time\": \"HH:MM:SS\"}"
            }
        }
    },
    "sessionAttributes": {},
    "promptSessionAttributes": {}
}
```

### Agent Invocation Model
```python
{
    "agentId": "string",
    "agentAliasId": "string", 
    "sessionId": "string",
    "inputText": "string",
    "enableTrace": boolean,
    "streamingConfigurations": {
        "applyGuardrailInterval": integer,
        "streamFinalResponse": boolean
    }
}
```

## Error Handling

### Lambda Function Error Handling
- **Runtime Errors:** Function includes basic error handling for datetime operations
- **Event Processing:** Validates required event parameters before processing
- **Response Formatting:** Ensures consistent response structure even in error cases

### Bedrock Agent Error Handling
- **Model Errors:** Foundation model failures are handled by Bedrock service
- **Function Invocation Errors:** Lambda invocation failures are logged and can trigger fallback responses
- **Permission Errors:** IAM permission issues are surfaced through CloudWatch logs

### SDK Integration Error Handling
- **ClientError Handling:** Comprehensive exception handling for AWS SDK operations
- **Connection Errors:** Network and service availability issues are caught and logged
- **Parameter Validation:** Input validation prevents malformed requests

### Monitoring and Debugging
- **CloudWatch Logs:** All components log to CloudWatch for centralized monitoring
- **Trace Information:** Bedrock provides detailed trace information for request flow analysis
- **IAM Policy Validation:** Clear error messages for permission-related issues

## Testing Strategy

### Unit Testing Approach
- **Lambda Function Testing:** Direct function invocation with mock Bedrock events
- **Response Validation:** Verify correct date/time formatting and response structure
- **Error Scenario Testing:** Test function behavior with malformed or missing parameters

### Integration Testing Approach
- **End-to-End Flow Testing:** Test complete user query to Lambda response flow
- **Agent Behavior Testing:** Verify natural language understanding and function selection
- **Permission Testing:** Validate IAM roles and resource-based policies

### Console Testing Strategy
- **Interactive Testing:** Use built-in Bedrock console for manual testing
- **Trace Analysis:** Review trace information to understand agent decision-making
- **Alias Testing:** Verify both working draft and deployed alias functionality

### SDK Testing Strategy
- **Programmatic Testing:** Test Python SDK integration with various query types
- **Streaming Testing:** Validate both streaming and non-streaming response modes
- **Session Testing:** Verify session state maintenance across multiple interactions

### Performance Testing Considerations
- **Lambda Cold Start:** Monitor and optimize function initialization time
- **Agent Response Time:** Measure end-to-end response latency
- **Concurrent Usage:** Test system behavior under multiple simultaneous requests

## Deployment and Versioning

### Agent Versioning Strategy
- **Working Draft:** Development and testing version
- **Versioned Releases:** Immutable versions for production deployment
- **Alias Management:** Stable endpoints that can point to different versions

### Infrastructure as Code Considerations
- **Manual Setup:** Tutorial focuses on console-based setup for learning
- **Automation Potential:** Components can be automated using CloudFormation or CDK
- **Environment Management:** Clear separation between development and production resources

### Cleanup and Resource Management
- **Resource Tracking:** Clear documentation of all created resources
- **Deletion Order:** Proper sequence for resource cleanup to avoid dependency issues
- **Cost Management:** Immediate cleanup procedures to prevent unnecessary charges