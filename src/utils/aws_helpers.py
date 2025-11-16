import boto3
import os

def get_dynamodb_client():
    endpoint_url = os.environ.get('DYNAMODB_ENDPOINT_URL', None)
    if endpoint_url:
        return boto3.client('dynamodb', endpoint_url=endpoint_url, region_name='us-east-1')
    return boto3.client('dynamodb', region_name='us-east-1')

def get_s3_client():
    endpoint_url = os.environ.get('S3_ENDPOINT_URL', None)
    if endpoint_url:
        return boto3.client('s3', endpoint_url=endpoint_url, region_name='us-east-1')
    return boto3.client('s3', region_name='us-east-1')

def get_dynamodb_resource():
    endpoint_url = os.environ.get('DYNAMODB_ENDPOINT_URL', None)
    if endpoint_url:
        return boto3.resource('dynamodb', endpoint_url=endpoint_url, region_name='us-east-1')
    return boto3.resource('dynamodb', region_name='us-east-1')

TABLE_NAME = os.environ.get('IMAGES_TABLE_NAME', 'images')
BUCKET_NAME = os.environ.get('IMAGES_BUCKET_NAME', 'image-storage')