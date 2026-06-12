import os
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

from agent.graph import process_chat
import boto3

app = FastAPI(title="AWS DevOps Copilot API")

# Enable CORS for the frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ChatRequest(BaseModel):
    session_id: str
    message: str

class ChatResponse(BaseModel):
    response: str

@app.post("/chat", response_model=ChatResponse)
async def chat_endpoint(request: ChatRequest):
    try:
        response_text = process_chat(request.session_id, request.message)
        return ChatResponse(response=response_text)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/dashboard/summary")
async def get_dashboard_summary():
    """
    Returns a quick summary of AWS resources for the dashboard.
    """
    try:
        ec2_client = boto3.client('ec2', region_name=os.getenv("AWS_REGION", "ap-south-1"))
        s3_client = boto3.client('s3', region_name=os.getenv("AWS_REGION", "ap-south-1"))
        rds_client = boto3.client('rds', region_name=os.getenv("AWS_REGION", "ap-south-1"))
        lambda_client = boto3.client('lambda', region_name=os.getenv("AWS_REGION", "ap-south-1"))
        
        # EC2 Count
        ec2_response = ec2_client.describe_instances()
        ec2_count = sum(len(r.get('Instances', [])) for r in ec2_response.get('Reservations', []))
        
        # S3 Count
        s3_response = s3_client.list_buckets()
        s3_count = len(s3_response.get('Buckets', []))
        
        # RDS Count
        rds_response = rds_client.describe_db_instances()
        rds_count = len(rds_response.get('DBInstances', []))
        
        # Lambda Count
        lambda_response = lambda_client.list_functions()
        lambda_count = len(lambda_response.get('Functions', []))
        
        return {
            "ec2_count": ec2_count,
            "s3_count": s3_count,
            "rds_count": rds_count,
            "lambda_count": lambda_count
        }
    except Exception as e:
        # In case of permissions issue or other errors during local dev
        print(f"Error fetching summary: {e}")
        return {
            "ec2_count": 0,
            "s3_count": 0,
            "rds_count": 0,
            "lambda_count": 0,
            "error": str(e)
        }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
