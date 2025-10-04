#!/usr/bin/env python3
"""
Lambda function cleanup utility for Bedrock Agent Tutorial.
This script specifically handles deletion of Lambda functions created during the tutorial.
"""

import json
import boto3
import logging
import os
from botocore.exceptions import ClientError

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class LambdaCleanup:
    def __init__(self):
        """Initialize the Lambda cleanup utility."""
        self.lambda_client = boto3.client('lambda')
        self.region = boto3.Session().region_name or 'us-east-1'
        
    def get_tutorial_lambda_functions(self):
        """Get list of Lambda functions created for the tutorial."""
        function_names = [
            'DateTimeFunction',  # From deploy_lambda_function.py
            'bedrock-agent-datetime-function'  # From deployment_config.json
        ]
        
        # Try to load from deployment info if available
        try:
            if os.path.exists('deployment_info.json'):
                with open('deployment_info.json', 'r') as f:
                    deployment_info = json.load(f)
                    if 'function_name' in deployment_info:
                        function_names.append(deployment_info['function_name'])
                logger.info("Loaded function names from deployment_info.json")
        except Exception as e:
            logger.warning(f"Could not load deployment_info.json: {e}")
        
        # Remove duplicates
        return list(set(function_names))
    
    def delete_lambda_function(self, function_name):
        """Delete a specific Lambda function."""
        try:
            # Check if function exists
            try:
                function_info = self.lambda_client.get_function(FunctionName=function_name)
                logger.info(f"Found Lambda function: {function_name}")
                
                # Get function details for logging
                function_arn = function_info['Configuration']['FunctionArn']
                runtime = function_info['Configuration']['Runtime']
                logger.info(f"Function ARN: {function_arn}")
                logger.info(f"Runtime: {runtime}")
                
            except ClientError as e:
                if e.response['Error']['Code'] == 'ResourceNotFoundException':
                    logger.info(f"Lambda function {function_name} not found (already deleted or never created)")
                    return True
                else:
                    logger.error(f"Error checking function {function_name}: {e}")
                    return False
            
            # Remove resource-based policies first (if any)
            try:
                policy_response = self.lambda_client.get_policy(FunctionName=function_name)
                logger.info("Found resource-based policy, attempting to remove...")
                
                # Try to remove the Bedrock permission specifically
                try:
                    self.lambda_client.remove_permission(
                        FunctionName=function_name,
                        StatementId='bedrock-agent-invoke'
                    )
                    logger.info("✓ Removed Bedrock resource-based policy")
                except ClientError as e:
                    logger.warning(f"Could not remove Bedrock permission: {e}")
                    
            except ClientError as e:
                if e.response['Error']['Code'] == 'ResourceNotFoundException':
                    logger.info("No resource-based policy found")
                else:
                    logger.warning(f"Could not check resource-based policy: {e}")
            
            # Delete the function
            self.lambda_client.delete_function(FunctionName=function_name)
            logger.info(f"✓ Successfully deleted Lambda function: {function_name}")
            return True
            
        except ClientError as e:
            logger.error(f"Error deleting Lambda function {function_name}: {e}")
            return False
        except Exception as e:
            logger.error(f"Unexpected error deleting Lambda function {function_name}: {e}")
            return False
    
    def list_all_lambda_functions(self):
        """List all Lambda functions to help identify tutorial-related ones."""
        try:
            logger.info("Listing all Lambda functions in the region...")
            
            response = self.lambda_client.list_functions()
            functions = response.get('Functions', [])
            
            if not functions:
                logger.info("No Lambda functions found in the region")
                return []
            
            tutorial_related = []
            other_functions = []
            
            for func in functions:
                function_name = func['FunctionName']
                description = func.get('Description', '')
                
                # Check if this looks like a tutorial function
                is_tutorial = (
                    'datetime' in function_name.lower() or
                    'bedrock' in function_name.lower() or
                    'bedrock' in description.lower() or
                    'date' in function_name.lower() and 'time' in function_name.lower()
                )
                
                if is_tutorial:
                    tutorial_related.append({
                        'name': function_name,
                        'arn': func['FunctionArn'],
                        'runtime': func['Runtime'],
                        'description': description
                    })
                else:
                    other_functions.append(function_name)
            
            if tutorial_related:
                logger.info(f"Found {len(tutorial_related)} potential tutorial functions:")
                for func in tutorial_related:
                    logger.info(f"  - {func['name']} ({func['runtime']})")
                    if func['description']:
                        logger.info(f"    Description: {func['description']}")
            
            if other_functions:
                logger.info(f"Found {len(other_functions)} other functions (not tutorial-related)")
            
            return tutorial_related
            
        except Exception as e:
            logger.error(f"Error listing Lambda functions: {e}")
            return []
    
    def cleanup_lambda_functions(self, confirm=True):
        """Clean up Lambda functions with optional confirmation."""
        try:
            print("=== Lambda Function Cleanup ===")
            print()
            
            # Get functions to delete
            function_names = self.get_tutorial_lambda_functions()
            
            if not function_names:
                print("No tutorial Lambda functions configured for cleanup")
                return True
            
            if confirm:
                print("The following Lambda functions will be deleted:")
                for name in function_names:
                    print(f"  - {name}")
                print()
                
                # Also show discovered functions
                discovered = self.list_all_lambda_functions()
                if discovered:
                    print("Additional functions that appear tutorial-related:")
                    for func in discovered:
                        if func['name'] not in function_names:
                            print(f"  - {func['name']} ({func['runtime']})")
                    print()
                
                response = input("Proceed with deletion? (yes/no): ").lower().strip()
                if response not in ['yes', 'y']:
                    print("Cleanup cancelled.")
                    return False
                print()
            
            # Delete functions
            success_count = 0
            for function_name in function_names:
                print(f"Deleting Lambda function: {function_name}")
                if self.delete_lambda_function(function_name):
                    success_count += 1
                print()
            
            print(f"=== Cleanup Complete ===")
            print(f"Successfully deleted {success_count} out of {len(function_names)} Lambda functions")
            
            if success_count < len(function_names):
                print("⚠ Some functions could not be deleted - check the logs above")
                return False
            else:
                print("✓ All tutorial Lambda functions have been removed")
                return True
            
        except Exception as e:
            logger.error(f"Lambda cleanup failed: {e}")
            print(f"Cleanup failed: {e}")
            return False

def main():
    """Main function for Lambda cleanup."""
    try:
        cleanup = LambdaCleanup()
        return cleanup.cleanup_lambda_functions()
        
    except Exception as e:
        logger.error(f"Lambda cleanup initialization failed: {e}")
        print(f"Cleanup failed: {e}")
        return False

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)