"""
Amazon Bedrock Agent SDK Client

This module provides a Python client for interacting with Amazon Bedrock agents,
supporting both streaming and non-streaming responses, session management,
trace logging, and comprehensive error handling.
"""

import boto3
import json
import uuid
import logging
from typing import Dict, Any, Optional, Iterator, Union
from botocore.exceptions import ClientError, NoCredentialsError, BotoCoreError


class BedrockAgentClient:
    """
    A client for interacting with Amazon Bedrock agents.
    
    This client provides methods to invoke Bedrock agents with support for:
    - Agent invocation with agent ID and alias ID parameters
    - Real-time response streaming
    - Session state management across interactions
    - Detailed trace logging for debugging
    - Comprehensive error handling
    """
    
    def __init__(self, region_name: str = 'us-east-1', profile_name: Optional[str] = None):
        """
        Initialize the Bedrock agent client.
        
        Args:
            region_name (str): AWS region name. Defaults to 'us-east-1'.
            profile_name (Optional[str]): AWS profile name for credentials.
        """
        self.region_name = region_name
        self.profile_name = profile_name
        self.logger = self._setup_logging()
        
        try:
            # Initialize boto3 session and client
            if profile_name:
                session = boto3.Session(profile_name=profile_name)
                self.bedrock_agent_runtime = session.client(
                    'bedrock-agent-runtime',
                    region_name=region_name
                )
            else:
                self.bedrock_agent_runtime = boto3.client(
                    'bedrock-agent-runtime',
                    region_name=region_name
                )
            
            self.logger.info(f"Initialized Bedrock agent client for region: {region_name}")
            
        except NoCredentialsError as e:
            self.logger.error("AWS credentials not found")
            raise ClientError(
                error_response={'Error': {'Code': 'NoCredentialsError', 'Message': str(e)}},
                operation_name='InitializeClient'
            )
        except Exception as e:
            self.logger.error(f"Failed to initialize Bedrock client: {str(e)}")
            raise
    
    def _setup_logging(self) -> logging.Logger:
        """Set up logging for the client."""
        logger = logging.getLogger(__name__)
        if not logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
            handler.setFormatter(formatter)
            logger.addHandler(handler)
            logger.setLevel(logging.INFO)
        return logger
    
    def invoke_agent(
        self,
        agent_id: str,
        agent_alias_id: str,
        input_text: str,
        session_id: Optional[str] = None,
        enable_trace: bool = False,
        stream_response: bool = False,
        session_attributes: Optional[Dict[str, str]] = None,
        prompt_session_attributes: Optional[Dict[str, str]] = None
    ) -> Union[Dict[str, Any], Iterator[Dict[str, Any]]]:
        """
        Invoke a Bedrock agent with the specified parameters.
        
        Args:
            agent_id (str): The unique identifier of the agent.
            agent_alias_id (str): The alias ID of the agent.
            input_text (str): The prompt or query to send to the agent.
            session_id (Optional[str]): Session ID for maintaining conversation state.
                                      If None, a new UUID will be generated.
            enable_trace (bool): Whether to enable trace logging for debugging.
            stream_response (bool): Whether to stream the response in real-time.
            session_attributes (Optional[Dict[str, str]]): Session-level attributes.
            prompt_session_attributes (Optional[Dict[str, str]]): Prompt-level attributes.
        
        Returns:
            Union[Dict[str, Any], Iterator[Dict[str, Any]]]: 
                Response data or iterator for streaming responses.
        
        Raises:
            ClientError: For AWS service-related errors.
            ValueError: For invalid input parameters.
        """
        # Generate session ID if not provided
        if session_id is None:
            session_id = str(uuid.uuid4())
        
        # Validate required parameters
        if not agent_id or not agent_alias_id or not input_text:
            raise ValueError("agent_id, agent_alias_id, and input_text are required")
        
        # Prepare request parameters
        request_params = {
            'agentId': agent_id,
            'agentAliasId': agent_alias_id,
            'sessionId': session_id,
            'inputText': input_text,
            'enableTrace': enable_trace
        }
        
        # Add optional session attributes
        if session_attributes:
            request_params['sessionAttributes'] = session_attributes
        
        if prompt_session_attributes:
            request_params['promptSessionAttributes'] = prompt_session_attributes
        
        self.logger.info(f"Invoking agent {agent_id} with alias {agent_alias_id}")
        self.logger.debug(f"Request parameters: {json.dumps(request_params, indent=2)}")
        
        try:
            if stream_response:
                return self._invoke_agent_streaming(request_params)
            else:
                return self._invoke_agent_non_streaming(request_params)
                
        except ClientError as e:
            self.logger.error(f"AWS ClientError: {e}")
            self._handle_client_error(e)
            raise
        except BotoCoreError as e:
            self.logger.error(f"BotoCore error: {e}")
            raise ClientError(
                error_response={'Error': {'Code': 'BotoCoreError', 'Message': str(e)}},
                operation_name='InvokeAgent'
            )
        except Exception as e:
            self.logger.error(f"Unexpected error: {e}")
            raise ClientError(
                error_response={'Error': {'Code': 'UnexpectedError', 'Message': str(e)}},
                operation_name='InvokeAgent'
            )
    
    def _invoke_agent_non_streaming(self, request_params: Dict[str, Any]) -> Dict[str, Any]:
        """
        Invoke agent without streaming (single response).
        
        Args:
            request_params (Dict[str, Any]): Request parameters for the API call.
        
        Returns:
            Dict[str, Any]: Complete response from the agent.
        """
        response = self.bedrock_agent_runtime.invoke_agent(**request_params)
        
        # Process the response
        processed_response = self._process_response(response)
        
        self.logger.info("Agent invocation completed successfully")
        return processed_response
    
    def _invoke_agent_streaming(self, request_params: Dict[str, Any]) -> Iterator[Dict[str, Any]]:
        """
        Invoke agent with streaming response.
        
        Args:
            request_params (Dict[str, Any]): Request parameters for the API call.
        
        Yields:
            Dict[str, Any]: Streaming response chunks from the agent.
        """
        response = self.bedrock_agent_runtime.invoke_agent(**request_params)
        
        self.logger.info("Starting streaming response processing")
        
        # Process streaming response
        if 'completion' in response:
            for event in response['completion']:
                processed_event = self._process_streaming_event(event)
                if processed_event:
                    yield processed_event
        
        self.logger.info("Streaming response completed")
    
    def _process_response(self, response: Dict[str, Any]) -> Dict[str, Any]:
        """
        Process non-streaming response from Bedrock agent.
        
        Args:
            response (Dict[str, Any]): Raw response from Bedrock.
        
        Returns:
            Dict[str, Any]: Processed response with extracted content.
        """
        processed = {
            'sessionId': response.get('sessionId'),
            'contentType': response.get('contentType', 'text/plain'),
            'sessionAttributes': response.get('sessionAttributes', {}),
            'completion': '',
            'trace': []
        }
        
        # Extract completion text from streaming response
        if 'completion' in response:
            completion_parts = []
            for event in response['completion']:
                if 'chunk' in event:
                    chunk = event['chunk']
                    if 'bytes' in chunk:
                        completion_parts.append(chunk['bytes'].decode('utf-8'))
                elif 'trace' in event:
                    processed['trace'].append(event['trace'])
            
            processed['completion'] = ''.join(completion_parts)
        
        return processed
    
    def _process_streaming_event(self, event: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        Process individual streaming event from Bedrock agent.
        
        Args:
            event (Dict[str, Any]): Individual event from streaming response.
        
        Returns:
            Optional[Dict[str, Any]]: Processed event data or None if no content.
        """
        if 'chunk' in event:
            chunk = event['chunk']
            return {
                'type': 'chunk',
                'content': chunk.get('bytes', b'').decode('utf-8') if 'bytes' in chunk else '',
                'attribution': chunk.get('attribution', {})
            }
        elif 'trace' in event:
            return {
                'type': 'trace',
                'trace': event['trace']
            }
        elif 'returnControl' in event:
            return {
                'type': 'returnControl',
                'invocationId': event['returnControl'].get('invocationId'),
                'invocationInputs': event['returnControl'].get('invocationInputs', [])
            }
        
        return None
    
    def _handle_client_error(self, error: ClientError) -> None:
        """
        Handle and log ClientError exceptions with detailed information.
        
        Args:
            error (ClientError): The ClientError exception to handle.
        """
        error_code = error.response.get('Error', {}).get('Code', 'Unknown')
        error_message = error.response.get('Error', {}).get('Message', 'Unknown error')
        request_id = error.response.get('ResponseMetadata', {}).get('RequestId', 'Unknown')
        http_status = error.response.get('ResponseMetadata', {}).get('HTTPStatusCode', 'Unknown')
        
        self.logger.error(f"ClientError - Code: {error_code}, Message: {error_message}")
        self.logger.error(f"Request ID: {request_id}, HTTP Status: {http_status}")
        
        # Log full error response for debugging
        self.logger.debug(f"Full error response: {error.response}")
        
        # Provide specific guidance for common errors
        if error_code == 'ValidationException':
            self.logger.error("Validation error: Check agent ID, alias ID, and input parameters")
            self.logger.error("  → Ensure agent ID is in format: XXXXXXXXXX")
            self.logger.error("  → Ensure alias ID is valid (e.g., 'TSTALIASID' or version number)")
            self.logger.error("  → Verify input text is not empty and within size limits")
        elif error_code == 'ResourceNotFoundException':
            self.logger.error("Resource not found: Verify agent ID and alias ID exist")
            self.logger.error("  → Check agent exists in the specified region")
            self.logger.error("  → Verify alias is created and prepared")
            self.logger.error("  → Ensure agent is in 'PREPARED' state")
        elif error_code == 'AccessDeniedException':
            self.logger.error("Access denied: Check IAM permissions for Bedrock agent access")
            self.logger.error("  → Ensure bedrock:InvokeAgent permission is granted")
            self.logger.error("  → Verify AWS credentials are valid and not expired")
            self.logger.error("  → Check if MFA is required for the operation")
        elif error_code == 'ThrottlingException':
            self.logger.error("Request throttled: Consider implementing retry logic with backoff")
            self.logger.error("  → Implement exponential backoff retry strategy")
            self.logger.error("  → Reduce request frequency")
            self.logger.error("  → Consider using multiple agents for load distribution")
        elif error_code == 'ServiceQuotaExceededException':
            self.logger.error("Service quota exceeded: Request increase or optimize usage")
            self.logger.error("  → Check AWS Service Quotas console for current limits")
            self.logger.error("  → Request quota increase if needed")
            self.logger.error("  → Optimize request patterns to stay within limits")
        elif error_code == 'InternalServerException':
            self.logger.error("Internal server error: Temporary service issue")
            self.logger.error("  → Retry the request after a brief delay")
            self.logger.error("  → Check AWS Service Health Dashboard")
            self.logger.error("  → Contact AWS Support if issue persists")
        elif error_code == 'ConflictException':
            self.logger.error("Conflict error: Resource state conflict")
            self.logger.error("  → Check if agent is being modified by another process")
            self.logger.error("  → Ensure agent is in correct state for the operation")
        else:
            self.logger.error(f"Unhandled error code: {error_code}")
            self.logger.error("  → Check AWS documentation for this error code")
            self.logger.error("  → Consider contacting AWS Support")
    
    def create_session(self) -> str:
        """
        Create a new session ID for maintaining conversation state.
        
        Returns:
            str: New session ID (UUID).
        """
        session_id = str(uuid.uuid4())
        self.logger.info(f"Created new session: {session_id}")
        return session_id
    
    def invoke_agent_with_retry(
        self,
        agent_id: str,
        agent_alias_id: str,
        input_text: str,
        max_retries: int = 3,
        base_delay: float = 1.0,
        **kwargs
    ) -> Union[Dict[str, Any], Iterator[Dict[str, Any]]]:
        """
        Invoke agent with automatic retry logic for transient errors.
        
        Args:
            agent_id (str): The unique identifier of the agent.
            agent_alias_id (str): The alias ID of the agent.
            input_text (str): The prompt or query to send to the agent.
            max_retries (int): Maximum number of retry attempts. Defaults to 3.
            base_delay (float): Base delay in seconds for exponential backoff. Defaults to 1.0.
            **kwargs: Additional arguments passed to invoke_agent.
        
        Returns:
            Union[Dict[str, Any], Iterator[Dict[str, Any]]]: 
                Response data or iterator for streaming responses.
        
        Raises:
            ClientError: After all retry attempts are exhausted.
        """
        import time
        import random
        
        last_error = None
        
        for attempt in range(max_retries + 1):
            try:
                self.logger.info(f"Attempt {attempt + 1}/{max_retries + 1} to invoke agent")
                return self.invoke_agent(
                    agent_id=agent_id,
                    agent_alias_id=agent_alias_id,
                    input_text=input_text,
                    **kwargs
                )
                
            except ClientError as e:
                last_error = e
                error_code = e.response.get('Error', {}).get('Code', 'Unknown')
                
                # Only retry for specific transient errors
                retryable_errors = [
                    'ThrottlingException',
                    'InternalServerException',
                    'ServiceUnavailableException',
                    'TooManyRequestsException'
                ]
                
                if error_code not in retryable_errors or attempt == max_retries:
                    self.logger.error(f"Non-retryable error or max retries reached: {error_code}")
                    raise
                
                # Calculate delay with exponential backoff and jitter
                delay = base_delay * (2 ** attempt) + random.uniform(0, 1)
                self.logger.warning(f"Retryable error {error_code}, retrying in {delay:.2f} seconds")
                time.sleep(delay)
        
        # This should never be reached, but just in case
        if last_error:
            raise last_error
        else:
            raise ClientError(
                error_response={'Error': {'Code': 'UnexpectedError', 'Message': 'Retry logic failed unexpectedly'}},
                operation_name='InvokeAgentWithRetry'
            )
    
    def validate_agent_configuration(self, agent_id: str, agent_alias_id: str) -> Dict[str, Any]:
        """
        Validate agent configuration by performing a simple test invocation.
        
        Args:
            agent_id (str): The unique identifier of the agent.
            agent_alias_id (str): The alias ID of the agent.
        
        Returns:
            Dict[str, Any]: Validation results with status and details.
        """
        validation_result = {
            'valid': False,
            'agent_id': agent_id,
            'agent_alias_id': agent_alias_id,
            'errors': [],
            'warnings': [],
            'test_response': None
        }
        
        try:
            self.logger.info(f"Validating agent configuration: {agent_id}/{agent_alias_id}")
            
            # Perform a simple test invocation
            test_response = self.invoke_agent(
                agent_id=agent_id,
                agent_alias_id=agent_alias_id,
                input_text="Hello, this is a configuration test.",
                enable_trace=True,
                stream_response=False
            )
            
            validation_result['valid'] = True
            validation_result['test_response'] = test_response
            self.logger.info("Agent configuration validation successful")
            
            # Check for potential issues
            if not test_response.get('completion'):
                validation_result['warnings'].append("Agent response was empty")
            
            if not test_response.get('trace'):
                validation_result['warnings'].append("No trace information available")
            
        except ClientError as e:
            error_code = e.response.get('Error', {}).get('Code', 'Unknown')
            error_message = e.response.get('Error', {}).get('Message', 'Unknown error')
            
            validation_result['errors'].append({
                'code': error_code,
                'message': error_message,
                'type': 'ClientError'
            })
            
            self.logger.error(f"Agent configuration validation failed: {error_code} - {error_message}")
            
        except Exception as e:
            validation_result['errors'].append({
                'code': 'UnexpectedError',
                'message': str(e),
                'type': 'Exception'
            })
            
            self.logger.error(f"Unexpected error during validation: {str(e)}")
        
        return validation_result


# Example usage and utility functions
def main():
    """
    Example usage of the BedrockAgentClient.
    """
    # Initialize client
    client = BedrockAgentClient(region_name='us-east-1')
    
    # Example agent configuration (replace with actual values)
    agent_id = "YOUR_AGENT_ID"
    agent_alias_id = "YOUR_AGENT_ALIAS_ID"
    
    # Create a session
    session_id = client.create_session()
    
    try:
        # Example 1: Non-streaming invocation
        print("=== Non-streaming Example ===")
        response = client.invoke_agent(
            agent_id=agent_id,
            agent_alias_id=agent_alias_id,
            input_text="What time is it?",
            session_id=session_id,
            enable_trace=True,
            stream_response=False
        )
        
        print(f"Response: {response['completion']}")
        if response['trace']:
            print(f"Trace information available: {len(response['trace'])} entries")
        
        # Example 2: Streaming invocation
        print("\n=== Streaming Example ===")
        for event in client.invoke_agent(
            agent_id=agent_id,
            agent_alias_id=agent_alias_id,
            input_text="Can you tell me today's date?",
            session_id=session_id,
            enable_trace=True,
            stream_response=True
        ):
            if event['type'] == 'chunk':
                print(f"Chunk: {event['content']}", end='', flush=True)
            elif event['type'] == 'trace':
                print(f"\nTrace: {event['trace']}")
        
        print("\n")
        
    except ClientError as e:
        print(f"Error invoking agent: {e}")
    except ValueError as e:
        print(f"Invalid parameters: {e}")


if __name__ == "__main__":
    main()