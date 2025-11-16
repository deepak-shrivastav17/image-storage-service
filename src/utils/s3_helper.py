from typing import Optional, Dict, Any
from botocore.exceptions import ClientError
from src.utils.aws_helpers import get_s3_client, BUCKET_NAME
import uuid
from datetime import datetime, timezone

def upload_image(image_data: bytes, file_name: str, content_type: str, user_id: str) -> Optional[Dict[str, Any]]:
    try:
        s3_client = get_s3_client()
        image_id = str(uuid.uuid4())
        
        s3_key = f"{user_id}/{image_id}/{file_name}"
        
        s3_client.put_object(
            Bucket=BUCKET_NAME,
            Key=s3_key,
            Body=image_data,
            ContentType=content_type
        )
        
        file_size = len(image_data)
        
        return {
            'image_id': image_id,
            's3_key': s3_key,
            'file_name': file_name,
            'content_type': content_type,
            'file_size': file_size,
            'uploaded_at': datetime.now(timezone.utc).isoformat()
        }
    except ClientError as e:
        print(f"Error uploading to S3: {e}")
        return None

def get_image(s3_key: str) -> Optional[bytes]:
    try:
        s3_client = get_s3_client()
        response = s3_client.get_object(Bucket=BUCKET_NAME, Key=s3_key)
        return response['Body'].read()
    except ClientError as e:
        print(f"Error getting object from S3: {e}")
        return None

def get_image_content_type(s3_key: str) -> Optional[str]:
    try:
        s3_client = get_s3_client()
        response = s3_client.head_object(Bucket=BUCKET_NAME, Key=s3_key)
        return response.get('ContentType', 'application/octet-stream')
    except ClientError as e:
        print(f"Error getting object metadata from S3: {e}")
        return None

def delete_image(s3_key: str) -> bool:
    try:
        s3_client = get_s3_client()
        s3_client.delete_object(Bucket=BUCKET_NAME, Key=s3_key)
        return True
    except ClientError as e:
        print(f"Error deleting object from S3: {e}")
        return False

