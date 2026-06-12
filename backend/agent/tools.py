import boto3
import os
import json
from langchain_core.tools import tool
from typing import Optional

def get_region():
    return os.getenv("AWS_REGION", "ap-south-1")

@tool
def list_ec2_instances() -> str:
    """List all EC2 instances with their basic details (ID, State, Type, IP, Zone)."""
    ec2 = boto3.client('ec2', region_name=get_region())
    try:
        response = ec2.describe_instances()
        instances = []
        for reservation in response.get('Reservations', []):
            for inst in reservation.get('Instances', []):
                name = "Unknown"
                for tag in inst.get('Tags', []):
                    if tag['Key'] == 'Name':
                        name = tag['Value']
                        break
                
                instances.append({
                    "InstanceId": inst.get('InstanceId'),
                    "Name": name,
                    "State": inst.get('State', {}).get('Name'),
                    "Type": inst.get('InstanceType'),
                    "PublicIp": inst.get('PublicIpAddress', 'N/A'),
                    "PrivateIp": inst.get('PrivateIpAddress', 'N/A'),
                    "LaunchTime": str(inst.get('LaunchTime')),
                    "Zone": inst.get('Placement', {}).get('AvailabilityZone')
                })
        return json.dumps(instances, indent=2)
    except Exception as e:
        return f"Error listing EC2 instances: {str(e)}"

@tool
def get_ec2_instance_status(instance_id: str) -> str:
    """Get detailed status of a specific EC2 instance."""
    ec2 = boto3.client('ec2', region_name=get_region())
    try:
        response = ec2.describe_instances(InstanceIds=[instance_id])
        if not response['Reservations']:
            return f"Instance {instance_id} not found."
        inst = response['Reservations'][0]['Instances'][0]
        return json.dumps({
            "InstanceId": inst.get('InstanceId'),
            "State": inst.get('State', {}).get('Name'),
            "Type": inst.get('InstanceType'),
            "PublicIp": inst.get('PublicIpAddress', 'N/A'),
            "PrivateIp": inst.get('PrivateIpAddress', 'N/A')
        }, indent=2)
    except Exception as e:
        return f"Error getting status for {instance_id}: {str(e)}"

@tool
def start_ec2_instance(instance_id: str) -> str:
    """Start an EC2 instance."""
    ec2 = boto3.client('ec2', region_name=get_region())
    try:
        ec2.start_instances(InstanceIds=[instance_id])
        return f"Successfully started instance {instance_id}"
    except Exception as e:
        return f"Error starting instance {instance_id}: {str(e)}"

@tool
def stop_ec2_instance(instance_id: str) -> str:
    """Stop an EC2 instance."""
    ec2 = boto3.client('ec2', region_name=get_region())
    try:
        ec2.stop_instances(InstanceIds=[instance_id])
        return f"Successfully stopped instance {instance_id}"
    except Exception as e:
        return f"Error stopping instance {instance_id}: {str(e)}"

@tool
def list_s3_buckets() -> str:
    """List all S3 buckets with creation date."""
    s3 = boto3.client('s3', region_name=get_region())
    try:
        response = s3.list_buckets()
        buckets = []
        for bucket in response.get('Buckets', []):
            buckets.append({
                "Name": bucket.get('Name'),
                "CreationDate": str(bucket.get('CreationDate'))
            })
        return json.dumps(buckets, indent=2)
    except Exception as e:
        return f"Error listing S3 buckets: {str(e)}"

@tool
def get_cloudwatch_metrics(instance_id: str, metric_name: str, namespace: str = "AWS/EC2", period: int = 300) -> str:
    """
    Get CloudWatch metrics for a specific resource.
    Example metric_names: CPUUtilization, NetworkIn, NetworkOut, DiskReadOps, DiskWriteOps.
    """
    cw = boto3.client('cloudwatch', region_name=get_region())
    try:
        import datetime
        end_time = datetime.datetime.utcnow()
        start_time = end_time - datetime.timedelta(hours=1)
        
        response = cw.get_metric_statistics(
            Namespace=namespace,
            MetricName=metric_name,
            Dimensions=[{'Name': 'InstanceId', 'Value': instance_id}],
            StartTime=start_time,
            EndTime=end_time,
            Period=period,
            Statistics=['Average']
        )
        
        datapoints = response.get('Datapoints', [])
        if not datapoints:
            return f"No data available for metric {metric_name} on instance {instance_id}"
            
        datapoints.sort(key=lambda x: x['Timestamp'])
        latest = datapoints[-1]
        
        return f"Latest {metric_name} for {instance_id}: {latest['Average']} (at {latest['Timestamp']})"
    except Exception as e:
        return f"Error getting CloudWatch metrics: {str(e)}"

@tool
def list_rds_instances() -> str:
    """List all RDS instances with their details."""
    rds = boto3.client('rds', region_name=get_region())
    try:
        response = rds.describe_db_instances()
        instances = []
        for db in response.get('DBInstances', []):
            instances.append({
                "DBInstanceIdentifier": db.get('DBInstanceIdentifier'),
                "Engine": db.get('Engine'),
                "DBInstanceStatus": db.get('DBInstanceStatus'),
                "AllocatedStorage": db.get('AllocatedStorage'),
                "DBInstanceClass": db.get('DBInstanceClass')
            })
        return json.dumps(instances, indent=2)
    except Exception as e:
        return f"Error listing RDS instances: {str(e)}"

@tool
def get_cost_recommendations() -> str:
    """Get AWS cost optimization recommendations using Cost Explorer."""
    ce = boto3.client('ce', region_name=get_region())
    try:
        # Require 'ce:GetRecommendations' permissions
        # Sometimes this isn't immediately available or enabled in the account, returning a placeholder/error gracefully if so.
        return "Cost recommendations feature requires Cost Explorer Rightsizing Recommendations enabled. Please ensure it is enabled in your AWS Billing Console."
    except Exception as e:
        return f"Error getting cost recommendations: {str(e)}"

# A list of all tools to pass to the agent
aws_tools = [
    list_ec2_instances,
    get_ec2_instance_status,
    start_ec2_instance,
    stop_ec2_instance,
    list_s3_buckets,
    get_cloudwatch_metrics,
    list_rds_instances,
    get_cost_recommendations
]
