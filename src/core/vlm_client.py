"""
VLM Client for LM Studio API integration
"""
import base64
import json
import logging
from typing import Optional, Dict, Any
from pathlib import Path

import requests
from openai import OpenAI
from PIL import Image

from config.settings import settings


logger = logging.getLogger(__name__)


class VLMClient:
    """Client for interacting with LM Studio API"""
    
    def __init__(self, base_url: Optional[str] = None, timeout: Optional[int] = None):
        """
        Initialize VLM client
        
        Args:
            base_url: LM Studio API base URL (defaults to settings)
            timeout: Request timeout in seconds (defaults to settings)
        """
        self.base_url = base_url or settings.LM_STUDIO_URL
        self.timeout = timeout or settings.REQUEST_TIMEOUT
        self.model_name = settings.LM_STUDIO_MODEL
        self.temperature = settings.LM_STUDIO_TEMPERATURE
        self.max_tokens = settings.LM_STUDIO_MAX_TOKENS
        self.stream = settings.LM_STUDIO_STREAM
        
        # Initialize OpenAI client pointed at LM Studio
        self.client = OpenAI(
            base_url=self.base_url,
            api_key="not-needed"  # LM Studio doesn't require API key
        )
        
        logger.info(f"VLM Client initialized with base_url: {self.base_url}")
        logger.info(f"Model: {self.model_name}, Temperature: {self.temperature}, Max Tokens: {self.max_tokens}")
    
    def check_health(self) -> bool:
        """
        Check if LM Studio is running and accessible
        
        Returns:
            True if connection successful, False otherwise
        """
        try:
            # Try to ping the base URL
            response = requests.get(
                self.base_url.replace("/v1", ""),
                timeout=5
            )
            return response.status_code == 200
        except requests.exceptions.RequestException as e:
            logger.error(f"Health check failed: {e}")
            return False
    
    def analyze_text(self, system_prompt: str, user_prompt: str, 
                    temperature: Optional[float] = None,
                    max_tokens: Optional[int] = None,
                    stream: Optional[bool] = None) -> Dict[str, Any]:
        """
        Analyze text-based email content
        
        Args:
            system_prompt: System prompt with instructions
            user_prompt: User prompt with email content
            temperature: Generation temperature (defaults to settings)
            max_tokens: Maximum tokens to generate (defaults to settings)
            stream: Enable streaming (defaults to settings)
            
        Returns:
            Dictionary containing the response
            
        Raises:
            Exception: If API call fails
        """
        try:
            temp = temperature if temperature is not None else self.temperature
            max_tok = max_tokens if max_tokens is not None else self.max_tokens
            do_stream = stream if stream is not None else self.stream
            
            response = self.client.chat.completions.create(
                model=self.model_name,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=temp,
                max_tokens=max_tok,
                top_p=settings.TOP_P,
                frequency_penalty=settings.FREQUENCY_PENALTY,
                presence_penalty=settings.PRESENCE_PENALTY,
                stream=do_stream,
                timeout=self.timeout
            )
            
            content = response.choices[0].message.content
            finish_reason = response.choices[0].finish_reason
            
            # Check if response was truncated
            if finish_reason == "length":
                logger.warning(f"⚠️ Response truncated due to max_tokens limit! "
                             f"Current: {max_tok}, Used: {response.usage.completion_tokens}")
                logger.warning("💡 Increase LM_STUDIO_MAX_TOKENS in .env file to at least 2048")
            
            logger.info("Text analysis completed successfully")
            
            return {
                "content": content,
                "model": response.model,
                "finish_reason": finish_reason,
                "usage": {
                    "prompt_tokens": response.usage.prompt_tokens,
                    "completion_tokens": response.usage.completion_tokens,
                    "total_tokens": response.usage.total_tokens
                }
            }
            
        except Exception as e:
            logger.error(f"Text analysis failed: {e}")
            raise
    
    def analyze_image(self, system_prompt: str, user_prompt: str, 
                     image_path: str, temperature: Optional[float] = None,
                     max_tokens: Optional[int] = None,
                     stream: Optional[bool] = None) -> Dict[str, Any]:
        """
        Analyze image-based email screenshot
        
        Args:
            system_prompt: System prompt with instructions
            user_prompt: User prompt with analysis instructions
            image_path: Path to image file
            temperature: Generation temperature (defaults to settings)
            max_tokens: Maximum tokens to generate (defaults to settings)
            stream: Enable streaming (defaults to settings)
            
        Returns:
            Dictionary containing the response
            
        Raises:
            Exception: If API call fails or image processing fails
        """
        try:
            # Encode image to base64
            image_data = self._encode_image(image_path)
            
            temp = temperature if temperature is not None else self.temperature
            max_tok = max_tokens if max_tokens is not None else self.max_tokens
            do_stream = stream if stream is not None else self.stream
            
            response = self.client.chat.completions.create(
                model=self.model_name,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {
                        "role": "user",
                        "content": [
                            {"type": "text", "text": user_prompt},
                            {
                                "type": "image_url",
                                "image_url": {
                                    "url": f"data:image/jpeg;base64,{image_data}"
                                }
                            }
                        ]
                    }
                ],
                temperature=temp,
                max_tokens=max_tok,
                top_p=settings.TOP_P,
                frequency_penalty=settings.FREQUENCY_PENALTY,
                presence_penalty=settings.PRESENCE_PENALTY,
                stream=do_stream,
                timeout=self.timeout
            )
            
            content = response.choices[0].message.content
            finish_reason = response.choices[0].finish_reason
            
            # Check if response was truncated
            if finish_reason == "length":
                logger.warning(f"⚠️ Response truncated due to max_tokens limit! "
                             f"Current: {max_tok}, Used: {response.usage.completion_tokens}")
                logger.warning("💡 Increase LM_STUDIO_MAX_TOKENS in .env file to at least 2048")
            
            logger.info("Image analysis completed successfully")
            
            return {
                "content": content,
                "model": response.model,
                "finish_reason": finish_reason,
                "usage": {
                    "prompt_tokens": response.usage.prompt_tokens,
                    "completion_tokens": response.usage.completion_tokens,
                    "total_tokens": response.usage.total_tokens
                }
            }
            
        except Exception as e:
            logger.error(f"Image analysis failed: {e}")
            raise
    
    def _encode_image(self, image_path: str) -> str:
        """
        Encode image to base64 string
        
        Args:
            image_path: Path to image file
            
        Returns:
            Base64 encoded image string
            
        Raises:
            FileNotFoundError: If image file doesn't exist
            Exception: If image processing fails
        """
        try:
            path = Path(image_path)
            
            if not path.exists():
                raise FileNotFoundError(f"Image file not found: {image_path}")
            
            # Read and encode image
            with open(path, "rb") as image_file:
                return base64.b64encode(image_file.read()).decode('utf-8')
                
        except Exception as e:
            logger.error(f"Image encoding failed: {e}")
            raise
    
    def extract_json_from_response(self, response_content: str) -> Dict[str, Any]:
        """
        Extract and parse JSON from VLM response with robust error handling
        
        Args:
            response_content: Raw response content from VLM
            
        Returns:
            Parsed JSON dictionary
            
        Raises:
            json.JSONDecodeError: If JSON parsing fails after all attempts
        """
        import re
        
        content = response_content.strip()
        logger.debug(f"VLM Response (first 1000 chars): {content[:1000]}")
        
        # Method 1: Direct JSON parsing
        try:
            result = json.loads(content)
            logger.info("JSON parsed successfully with direct method")
            return result
        except json.JSONDecodeError as e:
            logger.debug(f"Direct JSON parsing failed: {e}")
        
        # Method 2: Extract from markdown code blocks
        if "```" in content:
            # Try to find JSON in code blocks
            patterns = [
                r'```json\s*([\s\S]*?)\s*```',
                r'```\s*([\s\S]*?)\s*```',
            ]
            
            for pattern in patterns:
                match = re.search(pattern, content)
                if match:
                    try:
                        return json.loads(match.group(1).strip())
                    except json.JSONDecodeError:
                        continue
        
        # Method 3: Find JSON object in text
        json_match = re.search(r'\{[\s\S]*\}', content)
        if json_match:
            try:
                return json.loads(json_match.group())
            except json.JSONDecodeError:
                pass
        
        # Method 4: Fix common JSON issues and retry
        fixed_content = self._fix_json_content(content)
        try:
            return json.loads(fixed_content)
        except json.JSONDecodeError:
            pass
        
        # Method 5: Try to find and fix JSON object
        if json_match:
            fixed_json = self._fix_json_content(json_match.group())
            try:
                result = json.loads(fixed_json)
                logger.info("JSON parsed successfully after fixing")
                return result
            except json.JSONDecodeError as e:
                logger.error(f"Failed to parse JSON after all attempts: {e}")
                logger.error(f"Full VLM Response:\n{response_content}")
                logger.error(f"Attempted to parse:\n{fixed_json[:1000]}")
                raise ValueError(f"Failed to parse VLM response as JSON: {e}")
        
        logger.error(f"No valid JSON found in response:\n{response_content}")
        raise ValueError("No valid JSON found in response")
    
    def _fix_json_content(self, content: str) -> str:
        """
        Fix common JSON formatting issues from LLM responses
        
        Args:
            content: Raw JSON string
            
        Returns:
            Fixed JSON string
        """
        import re
        
        # Remove any leading/trailing whitespace
        content = content.strip()
        
        # Remove trailing commas before } or ]
        content = re.sub(r',\s*}', '}', content)
        content = re.sub(r',\s*]', ']', content)
        
        # Fix unquoted property names (simple cases)
        content = re.sub(r'(\{|\,)\s*([a-zA-Z_][a-zA-Z0-9_]*)\s*:', r'\1"\2":', content)
        
        # Fix single quotes to double quotes
        # Be careful not to replace single quotes inside strings
        content = re.sub(r"'([^']*)':", r'"\1":', content)
        
        # Fix boolean values
        content = re.sub(r'\bTrue\b', 'true', content)
        content = re.sub(r'\bFalse\b', 'false', content)
        content = re.sub(r'\bNone\b', 'null', content)
        
        # Fix missing commas between array/object elements
        # Add comma after } if followed by { or " (for objects in arrays)
        content = re.sub(r'\}\s*\n\s*\{', '},\n{', content)
        content = re.sub(r'\}\s*\n\s*"', '},\n"', content)
        
        # Add comma after ] if followed by { or " or [
        content = re.sub(r'\]\s*\n\s*\{', '],\n{', content)
        content = re.sub(r'\]\s*\n\s*"', '],\n"', content)
        content = re.sub(r'\]\s*\n\s*\[', '],\n[', content)
        
        # Add comma after closing quote if followed by quote on new line (array items)
        content = re.sub(r'"\s*\n\s*"([a-zA-Z_])', '",\n"\1', content)
        
        # Fix missing comma before closing brace (value followed by newline and })
        content = re.sub(r'(["\}\]])\s*\n\s*(["\{])', r'\1,\n\2', content)
        
        return content

