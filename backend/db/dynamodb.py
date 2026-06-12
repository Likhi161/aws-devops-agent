import boto3
import os
from datetime import datetime, timezone

def get_dynamodb_resource():
    region = os.getenv("AWS_REGION", "ap-south-1")
    return boto3.resource('dynamodb', region_name=region)

def get_chat_history(session_id: str):
    """
    Retrieve the chat history for a given session.
    """
    dynamodb = get_dynamodb_resource()
    table_name = os.getenv("DYNAMODB_TABLE_NAME", "ChatHistory")
    table = dynamodb.Table(table_name)
    
    try:
        response = table.query(
            KeyConditionExpression=boto3.dynamodb.conditions.Key('session_id').eq(session_id)
        )
        items = response.get('Items', [])
        # Sort by timestamp
        items.sort(key=lambda x: x['timestamp'])
        
        # Format for langchain
        history = []
        for item in items:
            if 'user_message' in item and item['user_message']:
                history.append(("user", item['user_message']))
            if 'assistant_response' in item and item['assistant_response']:
                history.append(("assistant", item['assistant_response']))
        return history
    except Exception as e:
        print(f"Error fetching chat history: {e}")
        return []

def save_chat_message(session_id: str, user_message: str, assistant_response: str):
    """
    Save a new chat interaction to DynamoDB.
    """
    dynamodb = get_dynamodb_resource()
    table_name = os.getenv("DYNAMODB_TABLE_NAME", "ChatHistory")
    table = dynamodb.Table(table_name)
    
    timestamp = datetime.now(timezone.utc).isoformat()
    
    try:
        table.put_item(
            Item={
                'session_id': session_id,
                'timestamp': timestamp,
                'user_message': user_message,
                'assistant_response': assistant_response
            }
        )
    except Exception as e:
        print(f"Error saving chat history: {e}")
