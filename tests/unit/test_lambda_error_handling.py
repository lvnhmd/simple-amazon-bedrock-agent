#!/usr/bin/env python3
"""
Test script for Lambda function error handling and logging.

This script tests the enhanced error handling capabilities of the
Lambda function by simulating various error scenarios.
"""

import json
import sys
import os

# Add the lambda package to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'deployment', 'lambda_package'))

from lambda_function import lambda_handler


class MockContext:
    """Mock Lambda context for testing."""
    def __init__(self, request_id="test-request-123"):
        self.aws_request_id = request_id
        self.function_name = "test-function"
        self.function_version = "$LATEST"
        self.invoked_function_arn = "arn:aws:lambda:us-east-1:123456789012:function:test-function"
        self.memory_limit_in_mb = 128
        self.remaining_time_in_millis = lambda: 30000


def test_successful_invocation():
    """Test successful Lambda function invocation."""
    print("=== Testing Successful Invocation ===")
    
    event = {
        "actionGroup": "TimeActions",
        "apiPath": "/get-current-date-and-time",
        "httpMethod": "GET",
        "sessionAttributes": {"user": "test"},
        "promptSessionAttributes": {"context": "testing"}
    }
    
    context = MockContext()
    
    try:
        response = lambda_handler(event, context)
        
        print("✓ Function executed successfully")
        print(f"✓ Status Code: {response['response']['httpStatusCode']}")
        
        # Parse response body
        response_body = json.loads(response['response']['responseBody']['application/json']['body'])
        print(f"✓ Date: {response_body['date']}")
        print(f"✓ Time: {response_body['time']}")
        print(f"✓ Timezone: {response_body['timezone']}")
        
        return True
        
    except Exception as e:
        print(f"✗ Unexpected error: {str(e)}")
        return False


def test_invalid_event():
    """Test Lambda function with invalid event."""
    print("\n=== Testing Invalid Event ===")
    
    # Test with non-dict event
    event = "invalid_event_string"
    context = MockContext()
    
    try:
        response = lambda_handler(event, context)
        
        print("✓ Function handled invalid event gracefully")
        print(f"✓ Status Code: {response['response']['httpStatusCode']}")
        
        # Parse error response
        response_body = json.loads(response['response']['responseBody']['application/json']['body'])
        print(f"✓ Error Type: {response_body['error']['type']}")
        print(f"✓ Error Message: {response_body['error']['message']}")
        
        return response['response']['httpStatusCode'] == 400
        
    except Exception as e:
        print(f"✗ Unexpected error: {str(e)}")
        return False


def test_missing_event_fields():
    """Test Lambda function with missing event fields."""
    print("\n=== Testing Missing Event Fields ===")
    
    # Test with empty event
    event = {}
    context = MockContext()
    
    try:
        response = lambda_handler(event, context)
        
        print("✓ Function handled missing fields gracefully")
        print(f"✓ Status Code: {response['response']['httpStatusCode']}")
        
        # Should still work with empty fields
        if response['response']['httpStatusCode'] == 200:
            response_body = json.loads(response['response']['responseBody']['application/json']['body'])
            print(f"✓ Date: {response_body['date']}")
            print(f"✓ Time: {response_body['time']}")
            return True
        else:
            response_body = json.loads(response['response']['responseBody']['application/json']['body'])
            print(f"✓ Error handled: {response_body['error']['type']}")
            return True
        
    except Exception as e:
        print(f"✗ Unexpected error: {str(e)}")
        return False


def test_error_response_structure():
    """Test that error responses have the correct structure."""
    print("\n=== Testing Error Response Structure ===")
    
    event = "invalid"  # This will trigger an error
    context = MockContext("error-test-456")
    
    try:
        response = lambda_handler(event, context)
        
        # Verify response structure
        required_fields = ['messageVersion', 'response', 'sessionAttributes', 'promptSessionAttributes']
        for field in required_fields:
            if field not in response:
                print(f"✗ Missing required field: {field}")
                return False
        
        # Verify response sub-structure
        response_obj = response['response']
        required_response_fields = ['actionGroup', 'apiPath', 'httpMethod', 'httpStatusCode', 'responseBody']
        for field in required_response_fields:
            if field not in response_obj:
                print(f"✗ Missing required response field: {field}")
                return False
        
        # Verify error body structure
        response_body = json.loads(response_obj['responseBody']['application/json']['body'])
        if 'error' not in response_body:
            print("✗ Missing error object in response body")
            return False
        
        error_obj = response_body['error']
        required_error_fields = ['type', 'message', 'requestId', 'timestamp']
        for field in required_error_fields:
            if field not in error_obj:
                print(f"✗ Missing required error field: {field}")
                return False
        
        print("✓ Error response structure is correct")
        print(f"✓ Request ID: {error_obj['requestId']}")
        print(f"✓ Timestamp: {error_obj['timestamp']}")
        
        return True
        
    except Exception as e:
        print(f"✗ Unexpected error: {str(e)}")
        return False


def main():
    """Run all Lambda function error handling tests."""
    print("Lambda Function Error Handling Tests")
    print("=" * 40)
    
    tests = [
        test_successful_invocation,
        test_invalid_event,
        test_missing_event_fields,
        test_error_response_structure
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        if test():
            passed += 1
    
    print(f"\n{'=' * 40}")
    print(f"Tests passed: {passed}/{total}")
    
    if passed == total:
        print("✓ All tests passed!")
        return 0
    else:
        print("✗ Some tests failed!")
        return 1


if __name__ == "__main__":
    sys.exit(main())