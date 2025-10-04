# Action Group Setup Guide

This guide explains how to create and configure the "TimeActions" action group for the Bedrock agent.

## Overview

The action group connects the Bedrock agent to the Lambda function, allowing the agent to invoke the function when users ask about date and time. The action group uses an OpenAPI schema to define the available operations.

## Files Created

1. **action_group_schema.yaml** - OpenAPI 3.0 schema defining the time API
2. **manage_action_groups.py** - Script to create and manage action groups
3. **configure_lambda_permissions.py** - Script to configure Lambda permissions
4. **Updated bedrock_agent_config.json** - Configuration including action group settings

## Action Group Configuration

The action group is configured with the following properties:

- **Name**: TimeActions
- **Description**: Action group for date and time operations
- **Type**: Define with API schemas
- **Lambda Function**: DateTimeFunction
- **API Schema**: OpenAPI 3.0 YAML specification
- **State**: ENABLED

## OpenAPI Schema

The schema defines a single endpoint:

```yaml
/get-current-date-and-time:
  get:
    summary: Gets the current date and time
    operationId: getDateAndTime
    responses:
      '200':
        description: Successfully retrieved current date and time
        content:
          'application/json':
            schema:
              type: object
              properties:
                date:
                  type: string
                  description: The current date in YYYY-MM-DD format
                time:
                  type: string
                  description: The current time in HH:MM:SS format
```

## Setup Steps

### Method 1: Using the Management Script

1. **Run the action group management script**:
   ```bash
   python manage_action_groups.py
   ```

2. **Enter your agent ID** when prompted

3. **The script will**:
   - Load the configuration from `bedrock_agent_config.json`
   - Get the Lambda function ARN
   - Create the TimeActions action group
   - Link it to the Lambda function

### Method 2: Manual Console Setup

1. **Go to Amazon Bedrock Console**
2. **Navigate to Agents**
3. **Select your agent**
4. **Go to Action Groups section**
5. **Click "Add Action Group"**
6. **Configure**:
   - Name: `TimeActions`
   - Description: `Action group for date and time operations`
   - Action group type: `Define with API schemas`
   - Lambda function: Select `DateTimeFunction`
   - API Schema: Upload or paste the content from `action_group_schema.yaml`

### Method 3: Using the Complete Setup Script

The updated `setup_bedrock_agent.py` script now includes action group creation:

```bash
python setup_bedrock_agent.py
```

## Lambda Permissions

The Lambda function needs permission to be invoked by the Bedrock service. Use the permissions script:

```bash
python configure_lambda_permissions.py
```

This adds a resource-based policy to the Lambda function allowing Bedrock to invoke it.

## Verification

After creating the action group:

1. **Check the Bedrock Console**:
   - Verify the action group appears in the agent configuration
   - Ensure it's in "ENABLED" state
   - Confirm the Lambda function is properly linked

2. **Test the Agent**:
   - Use the built-in test interface
   - Try queries like:
     - "What time is it?"
     - "Can you tell me today's date?"
     - "What's the current date and time?"

3. **Check Trace Information**:
   - Enable trace in the test interface
   - Verify the agent correctly identifies when to invoke the function
   - Confirm the Lambda function is called and returns proper data

## Troubleshooting

### Common Issues

1. **Permission Denied**:
   - Ensure the Lambda function has the correct resource-based policy
   - Verify the Bedrock service role has lambda:InvokeFunction permission

2. **Action Group Not Found**:
   - Check that the action group was created successfully
   - Verify the agent ID is correct

3. **Schema Validation Errors**:
   - Ensure the OpenAPI schema is valid YAML
   - Check that all required fields are present

4. **Function Not Invoked**:
   - Verify the operationId in the schema matches expectations
   - Check CloudWatch logs for both the agent and Lambda function

### Debugging Steps

1. **Check CloudWatch Logs**:
   - Lambda function logs: `/aws/lambda/DateTimeFunction`
   - Bedrock agent logs: Look for agent-specific log groups

2. **Use Trace Information**:
   - Enable trace in the Bedrock console test interface
   - Review the step-by-step execution flow

3. **Verify Configuration**:
   - Ensure all ARNs are correct
   - Check that the Lambda function exists and is deployable

## Next Steps

After successfully creating the action group:

1. **Test thoroughly** with various date/time queries
2. **Create an agent alias** for production deployment
3. **Implement SDK integration** for programmatic access
4. **Add monitoring and logging** for production use

## Requirements Satisfied

This implementation satisfies the following requirements:

- **2.4**: Action group created and linked to Lambda function
- **2.5**: OpenAPI schema defines the API structure and operations
- **2.6**: Proper IAM permissions configured for function invocation

The action group enables the Bedrock agent to understand natural language queries about date and time and convert them into structured function calls to the Lambda function.