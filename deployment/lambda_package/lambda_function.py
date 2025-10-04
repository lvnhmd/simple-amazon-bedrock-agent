import json
import datetime
import logging
import traceback

# Configure logging
logger = logging.getLogger()
logger.setLevel(logging.INFO)

def lambda_handler(event, context):
    """
    Lambda function to return current date and time for Bedrock agent.
    
    This function provides comprehensive error handling and logging for debugging
    and monitoring purposes. It handles various error scenarios gracefully and
    returns properly formatted responses for Bedrock agent consumption.
    
    Args:
        event: Bedrock agent event containing actionGroup, apiPath, httpMethod, etc.
        context: Lambda context object
        
    Returns:
        Formatted response for Bedrock agent consumption with proper error handling
    """
    # Log the incoming request for debugging
    logger.info(f"Lambda function invoked with request ID: {context.aws_request_id}")
    logger.debug(f"Event received: {json.dumps(event, default=str)}")
    
    try:
        # Validate event structure
        if not isinstance(event, dict):
            raise ValueError("Event must be a dictionary")
        
        # Log the action being performed
        action_group = event.get("actionGroup", "unknown")
        api_path = event.get("apiPath", "unknown")
        http_method = event.get("httpMethod", "unknown")
        
        logger.info(f"Processing request - ActionGroup: {action_group}, Path: {api_path}, Method: {http_method}")
        
        # Get current date and time with error handling
        try:
            now = datetime.datetime.utcnow()
            current_date = now.strftime("%Y-%m-%d")
            current_time = now.strftime("%H:%M:%S")
            
            logger.info(f"Generated date/time - Date: {current_date}, Time: {current_time}")
            
        except Exception as dt_error:
            logger.error(f"Error generating date/time: {str(dt_error)}")
            raise ValueError(f"Failed to generate current date/time: {str(dt_error)}")
        
        # Create response body
        response_body = {
            "date": current_date,
            "time": current_time,
            "timezone": "UTC"
        }
        
        # Format response for Bedrock agent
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
            "sessionAttributes": event.get("sessionAttributes", {}),
            "promptSessionAttributes": event.get("promptSessionAttributes", {})
        }
        
        logger.info("Successfully generated response")
        logger.debug(f"Response: {json.dumps(response, default=str)}")
        
        return response
        
    except ValueError as ve:
        # Handle validation errors
        logger.error(f"Validation error: {str(ve)}")
        return _create_error_response(event, context, 400, "ValidationError", str(ve))
        
    except json.JSONEncodeError as je:
        # Handle JSON encoding errors
        logger.error(f"JSON encoding error: {str(je)}")
        return _create_error_response(event, context, 500, "JSONError", "Failed to encode response as JSON")
        
    except Exception as e:
        # Handle all other unexpected errors
        logger.error(f"Unexpected error: {str(e)}")
        logger.error(f"Traceback: {traceback.format_exc()}")
        return _create_error_response(event, context, 500, "InternalError", "An unexpected error occurred")


def _create_error_response(event, context, status_code, error_type, error_message):
    """
    Create a standardized error response for Bedrock agent consumption.
    
    Args:
        event: Original event data
        context: Lambda context object
        status_code: HTTP status code for the error
        error_type: Type/category of the error
        error_message: Human-readable error message
        
    Returns:
        Formatted error response for Bedrock agent
    """
    logger.info(f"Creating error response - Status: {status_code}, Type: {error_type}")
    
    try:
        # Create error response body
        error_body = {
            "error": {
                "type": error_type,
                "message": error_message,
                "requestId": context.aws_request_id,
                "timestamp": datetime.datetime.utcnow().isoformat() + "Z"
            }
        }
        
        # Format error response for Bedrock agent
        error_response = {
            "messageVersion": "1.0",
            "response": {
                "actionGroup": event.get("actionGroup", "") if isinstance(event, dict) else "",
                "apiPath": event.get("apiPath", "") if isinstance(event, dict) else "",
                "httpMethod": event.get("httpMethod", "") if isinstance(event, dict) else "",
                "httpStatusCode": status_code,
                "responseBody": {
                    "application/json": {
                        "body": json.dumps(error_body)
                    }
                }
            },
            "sessionAttributes": event.get("sessionAttributes", {}) if isinstance(event, dict) else {},
            "promptSessionAttributes": event.get("promptSessionAttributes", {}) if isinstance(event, dict) else {}
        }
        
        logger.debug(f"Error response created: {json.dumps(error_response, default=str)}")
        return error_response
        
    except Exception as response_error:
        # Fallback error response if we can't create the standard error response
        logger.error(f"Failed to create error response: {str(response_error)}")
        
        # Minimal fallback response
        return {
            "messageVersion": "1.0",
            "response": {
                "actionGroup": "",
                "apiPath": "",
                "httpMethod": "",
                "httpStatusCode": 500,
                "responseBody": {
                    "application/json": {
                        "body": json.dumps({
                            "error": {
                                "type": "CriticalError",
                                "message": "Failed to process request and create error response",
                                "requestId": getattr(context, 'aws_request_id', 'unknown')
                            }
                        })
                    }
                }
            },
            "sessionAttributes": {},
            "promptSessionAttributes": {}
        }