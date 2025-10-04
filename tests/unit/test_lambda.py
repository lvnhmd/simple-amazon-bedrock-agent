#!/usr/bin/env python3
"""
Simple test script to verify the Lambda function works correctly.
"""

import json
from lambda_function import lambda_handler

def test_lambda_function():
    """Test the Lambda function with a sample Bedrock agent event."""
    
    # Sample event that mimics what Bedrock agent would send
    test_event = {
        "actionGroup": "TimeActions",
        "apiPath": "/get-current-date-and-time",
        "httpMethod": "GET",
        "sessionAttributes": {},
        "promptSessionAttributes": {}
    }
    
    # Mock context (not used in our function)
    class MockContext:
        pass
    
    context = MockContext()
    
    # Call the Lambda function
    response = lambda_handler(test_event, context)
    
    # Verify response structure
    print("Testing Lambda function...")
    print(f"Response: {json.dumps(response, indent=2)}")
    
    # Basic validation
    assert response["messageVersion"] == "1.0"
    assert response["response"]["httpStatusCode"] == 200
    assert "date" in json.loads(response["response"]["responseBody"]["application/json"]["body"])
    assert "time" in json.loads(response["response"]["responseBody"]["application/json"]["body"])
    
    print("✅ All tests passed!")

if __name__ == "__main__":
    test_lambda_function()