import os
from langchain_aws import ChatBedrock
from botocore.config import Config

def get_llm():
    """
    Initializes and returns the Bedrock LLM using LangChain.
    """
    region = os.getenv("AWS_REGION", "ap-south-1")
    # Default to a widely available model if Amazon Nova Micro is not accessible in the region.
    # The user can override this via BEDROCK_MODEL_ID in .env
    model_id = os.getenv("BEDROCK_MODEL_ID", "anthropic.claude-3-haiku-20240307-v1:0")
    
    # Configure botocore client for bedrock runtime
    my_config = Config(
        region_name=region,
        signature_version='v4',
        retries={
            'max_attempts': 3,
            'mode': 'standard'
        }
    )
    
    # We use ChatBedrock for chat models (like Claude 3, Llama 3, Nova)
    llm = ChatBedrock(
        model_id=model_id,
        client=None, # will use default boto3 session
        model_kwargs={"temperature": 0},
        config=my_config,
        region_name=region
    )
    
    return llm
