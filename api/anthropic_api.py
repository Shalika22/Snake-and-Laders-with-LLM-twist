import requests
import json
import os
import logging
from typing import Dict, List, Any, Optional, Union
import time
from dotenv import load_dotenv

load_dotenv()
# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("anthropic_api.log"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger("anthropic_api")

class AnthropicAPI:
    """A simple client for making requests to Anthropic's Claude API"""
    
    BASE_URL = "https://api.anthropic.com/v1/messages"
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize the Anthropic API client
        
        Args:
            api_key: Anthropic API key. If None, will try to load from ANTHROPIC_API_KEY env variable
        """
        self.api_key = api_key or os.environ.get("ANTHROPIC_API_KEY")
        if not self.api_key:
            raise ValueError("API key must be provided or set as ANTHROPIC_API_KEY environment variable")
        
        self.headers = {
            "Content-Type": "application/json",
            "X-Api-Key": self.api_key,
            "anthropic-version": "2023-06-01"
        }
    
    def send_message(
        self, 
        messages: List[Dict[str, str]],
        model: str = "claude-3-7-sonnet-20250219",
        max_tokens: int = 1024,
        temperature: float = 0.7,
        system: Optional[str] = None,
        stream: bool = False
    ) -> Dict[str, Any]:
        """
        Send a message to the Anthropic API
        
        Args:
            messages: List of message objects with role and content
            model: Model name to use
            max_tokens: Maximum number of tokens to generate
            temperature: Sampling temperature (0-1)
            system: System prompt to provide context
            stream: Whether to stream the response
        
        Returns:
            API response as a dictionary
        """
        payload = {
            "model": model,
            "messages": messages,
            "max_tokens": max_tokens,
            "temperature": temperature,
        }
        
        if system:
            payload["system"] = system
            
        if stream:
            payload["stream"] = True
        
        # Log the request
        logger.info(f"Sending request to Anthropic API: {json.dumps(payload, indent=2)}")
        
        start_time = time.time()
        try:
            response = requests.post(
                self.BASE_URL,
                headers=self.headers,
                json=payload
            )
            response.raise_for_status()
            
            if stream:
                # Return response object for streaming
                return response
            else:
                response_data = response.json()
                elapsed_time = time.time() - start_time
                
                # Log the response
                logger.info(f"Received response in {elapsed_time:.2f}s")
                logger.debug(f"Response data: {json.dumps(response_data, indent=2)}")
                
                return response_data
                
        except requests.exceptions.RequestException as e:
            logger.error(f"API request failed: {str(e)}")
            if hasattr(e, 'response') and e.response:
                logger.error(f"Response status: {e.response.status_code}")
                logger.error(f"Response body: {e.response.text}")
            raise
    
    def stream_response(self, response):
        """
        Process a streaming response from the API
        
        Args:
            response: Streaming response object from requests
            
        Yields:
            Text chunks as they arrive
        """
        for line in response.iter_lines():
            if line:
                line_text = line.decode('utf-8')
                
                # Skip the "data: " prefix and empty lines
                if line_text.startswith('data: '):
                    data_str = line_text[6:]  # Remove 'data: ' prefix
                    
                    # Handle the [DONE] marker
                    if data_str == "[DONE]":
                        logger.debug("Stream complete")
                        break
                    
                    try:
                        data = json.loads(data_str)
                        
                        # Extract the content delta
                        if 'delta' in data and 'text' in data['delta']:
                            chunk = data['delta']['text']
                            logger.debug(f"Received chunk: {chunk}")
                            yield chunk
                    except json.JSONDecodeError as e:
                        logger.error(f"Failed to parse streaming response: {e}")
                        logger.error(f"Problematic line: {line_text}")

# Example usage
def example_usage():
    api = AnthropicAPI()
    
    # Simple message request
    response = api.send_message(
        messages=[
            {"role": "user", "content": "Explain how Snakes and Ladders works in three sentences."}
        ],
        system="You are a helpful and concise assistant.",
        max_tokens=100
    )
    
    print("\nSample Response:")
    print(response['content'][0]['text'])
    
    # Streaming example
    print("\nStreaming Response:")
    streaming_response = api.send_message(
        messages=[
            {"role": "user", "content": "Count from 1 to 10 slowly."}
        ],
        system="You are a helpful assistant.",
        max_tokens=100,
        stream=True
    )
    
    # Process the streaming response
    for chunk in api.stream_response(streaming_response):
        print(chunk, end='', flush=True)
    print()

if __name__ == "__main__":
    # First set your API key as an environment variable:
    # export ANTHROPIC_API_KEY=your_api_key_here
    example_usage()