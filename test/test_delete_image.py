import pytest
import json
from moto import mock_aws
import boto3
from datetime import datetime
import os

os.environ['IMAGES_TABLE_NAME'] = 'images'
os.environ['IMAGES_BUCKET_NAME'] = 'image-storage'
os.environ['DYNAMODB_ENDPOINT_URL'] = ''
os.environ['S3_ENDPOINT_URL'] = ''

from src.lambda_delete_image import lambda_handler
from src.utils.dynamodb_helper import put_image_metadata, get_image_metadata
from src.utils.s3_helper import upload_image

@pytest.fixture
def setup_aws_resources():
    """Setup AWS resources for testing"""
    with mock_aws():
        # Create S3 bucket
        s3_client = boto3.client('s3', region_name='us-east-1')
        s3_client.create_bucket(Bucket='image-storage')
        
        # Create DynamoDB table
        dynamodb_client = boto3.client('dynamodb', region_name='us-east-1')
        dynamodb_client.create_table(
            TableName='images',
            KeySchema=[{'AttributeName': 'image_id', 'KeyType': 'HASH'}],
            AttributeDefinitions=[{'AttributeName': 'image_id', 'AttributeType': 'S'}],
            BillingMode='PAY_PER_REQUEST'
        )
        
        # Upload test image to S3
        test_image_data = b'test image data'
        upload_metadata = upload_image(
            image_data=test_image_data,
            file_name='test.jpg',
            content_type='image/jpeg',
            user_id='user1'
        )
        
        # Store metadata in DynamoDB
        put_image_metadata(
            upload_metadata['image_id'],
            'user1',
            {
                **upload_metadata,
                'description': 'Test image',
                'tags': ['test'],
                'width': 100,
                'height': 100
            }
        )
        
        yield upload_metadata['image_id']

def test_delete_image_success(setup_aws_resources):
    """Test successful image deletion"""
    image_id = setup_aws_resources
    
    event = {
        'pathParameters': {
            'image_id': image_id
        }
    }
    
    response = lambda_handler(event, {})
    
    assert response['statusCode'] == 200
    body = json.loads(response['body'])
    assert body['message'] == 'Image deleted successfully'
    assert body['image_id'] == image_id
    
    # Verify image is deleted from DynamoDB
    metadata = get_image_metadata(image_id)
    assert metadata is None

def test_delete_image_not_found(setup_aws_resources):
    """Test deleting non-existent image"""
    event = {
        'pathParameters': {
            'image_id': 'nonexistent_id'
        }
    }
    
    response = lambda_handler(event, {})
    
    assert response['statusCode'] == 404
    body = json.loads(response['body'])
    assert 'error' in body
    assert 'not found' in body['error'].lower()

def test_delete_image_missing_image_id(setup_aws_resources):
    """Test deleting image without image_id"""
    event = {
        'pathParameters': None
    }
    
    response = lambda_handler(event, {})
    
    assert response['statusCode'] == 400
    body = json.loads(response['body'])
    assert 'error' in body
    assert 'image_id' in body['error'].lower()

