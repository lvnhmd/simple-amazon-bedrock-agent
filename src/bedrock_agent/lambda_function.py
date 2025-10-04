import json
import datetime
import logging

# Configure logging
logger = logging.getLogger()
logger.setLevel(logging.INFO)

def lambda_handler(event, context):
    """
    Lambda function handler for Bedrock agent date/time functionality.
    
    Args:
        event: Bedrock agent event containing actionGroup, apiPath, httpMethod, 
               sessionAttributes, and promptSessionAttributes
        context: Lambda context object
    
    Returns:
        Properly formatted response for Bedrock agent consumption
    """
    
    logger.info(f"Received event: {json.dumps(event)}")
    
    try:
        # Extract event parameters
        action_group = event.get('actionGroup', '')
        api_path = event.get('apiPath', '')
        http_method = event.get('httpMethod', '')
        session_attributes = event.get('sessionAttributes', {})
        prompt_session_attributes = event.get('promptSessionAttributes', {})
        
        # Get current date and time
        now = datetime.datetime.utcnow()
        current_date = now.strftime('%Y-%m-%d')  # YYYY-MM-DD format
        current_time = now.strftime('%H:%M:%S')  # HH:MM:SS format
        
        logger.info(f"Generated date: {current_date}, time: {current_time}")
        
        # Create response body with date and time
        response_body = {
            "date": current_date,
            "time": current_time
        }
        
        # Format response according to Bedrock agent event structure requirements
        response = {
            "messageVersion": "1.0",
            "response": {
                "actionGroup": action_group,
                "apiPath": api_path,
                "httpMethod": http_method,
                "httpStatusCode": 200,
                "responseBody": {
                    "application/json": {
                        "body": json.dumps(response_body)
                    }
                }
            },
            "sessionAttributes": session_attributes,
            "promptSessionAttributes": prompt_session_attributes
        }
        
        logger.info(f"Returning response: {json.dumps(response)}")
        return response
        
    except Exception as e:
        logger.error(f"Error processing request: {str(e)}")
        
        # Return error response in proper format
        error_response = {
            "messageVersion": "1.0",
            "response": {
                "actionGroup": event.get('actionGroup', ''),
                "apiPath": event.get('apiPath', ''),
                "httpMethod": event.get('httpMethod', ''),
                "httpStatusCode": 500,
                "responseBody": {
                    "application/json": {
                        "body": json.dumps({"error": "Internal server error"})
                    }
                }
            },
            "sessionAttributes": event.get('sessionAttributes', {}),
            "promptSessionAttributes": event.get('promptSessionAttributes', {})
        }
        
        return error_response