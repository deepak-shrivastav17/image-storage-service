import pytest
import json
from moto import mock_aws
import boto3
from datetime import datetime, timezone
import os

os.environ['IMAGES_TABLE_NAME'] = 'images'
os.environ['IMAGES_BUCKET_NAME'] = 'image-storage'
os.environ['DYNAMODB_ENDPOINT_URL'] = ''
os.environ['S3_ENDPOINT_URL'] = ''

from src.lambda_list_images import lambda_handler
from src.utils.dynamodb_helper import put_image_metadata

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
        
        # Add test data
        put_image_metadata('img1', 'user1', {
            's3_key': 'user1/img1/test1.jpg',
            'file_name': 'test1.jpg',
            'content_type': 'image/jpeg',
            'file_size': 1000,
            'uploaded_at': datetime.now(timezone.utc).isoformat(),
            'tags': ['nature', 'landscape'],
            'description': 'Test image 1'
        })
        
        put_image_metadata('img2', 'user1', {
            's3_key': 'user1/img2/test2.jpg',
            'file_name': 'test2.jpg',
            'content_type': 'image/jpeg',
            'file_size': 2000,
            'uploaded_at': datetime.now(timezone.utc).isoformat(),
            'tags': ['portrait', 'people'],
            'description': 'Test image 2'
        })
        
        put_image_metadata('img3', 'user2', {
            's3_key': 'user2/img3/test3.jpg',
            'file_name': 'test3.jpg',
            'content_type': 'image/jpeg',
            'file_size': 3000,
            'uploaded_at': datetime.now(timezone.utc).isoformat(),
            'tags': ['nature', 'wildlife'],
            'description': 'Test image 3'
        })
        
        yield

def test_list_all_images(setup_aws_resources):
    """Test listing all images"""
    event = {
        'queryStringParameters': None
    }
    
    response = lambda_handler(event, {})
    
    assert response['statusCode'] == 200
    body = json.loads(response['body'])
    assert 'images' in body
    assert body['count'] >= 3

def test_list_images_by_user_id(setup_aws_resources):
    """Test filtering images by user_id"""
    event = {
        'queryStringParameters': {
            'user_id': 'user1'
        }
    }
    
    response = lambda_handler(event, {})
    
    assert response['statusCode'] == 200
    body = json.loads(response['body'])
    assert 'images' in body
    assert body['count'] == 2
    for image in body['images']:
        assert image['user_id'] == 'user1'

def test_list_images_by_tags(setup_aws_resources):
    """Test filtering images by tags"""
    event = {
        'queryStringParameters': {
            'tags': 'nature'
        }
    }
    
    response = lambda_handler(event, {})
    
    assert response['statusCode'] == 200
    body = json.loads(response['body'])
    assert 'images' in body
    assert body['count'] >= 2
    # Verify all returned images have 'nature' tag
    for image in body['images']:
        assert 'nature' in image.get('tags', [])

def test_list_images_by_user_and_tags(setup_aws_resources):
    """Test filtering images by both user_id and tags"""
    event = {
        'queryStringParameters': {
            'user_id': 'user1',
            'tags': 'nature'
        }
    }
    
    response = lambda_handler(event, {})
    
    assert response['statusCode'] == 200
    body = json.loads(response['body'])
    assert 'images' in body
    # Should return only user1's images with 'nature' tag
    for image in body['images']:
        assert image['user_id'] == 'user1'
        assert 'nature' in image.get('tags', [])

def test_list_images_with_limit(setup_aws_resources):
    """Test listing images with limit"""
    event = {
        'queryStringParameters': {
            'limit': '2'
        }
    }
    
    response = lambda_handler(event, {})
    
    assert response['statusCode'] == 200
    body = json.loads(response['body'])
    assert 'images' in body
    assert body['count'] <= 2

def test_list_images_with_invalid_limit(setup_aws_resources):
    """Test listing images with invalid limit"""
    event = {
        'queryStringParameters': {
            'limit': '5000'  # Too high, should default to 100
        }
    }
    
    response = lambda_handler(event, {})
    
    assert response['statusCode'] == 200
    body = json.loads(response['body'])
    assert 'images' in body

def test_list_images_empty_result(setup_aws_resources):
    """Test listing images with filter that returns no results"""
    event = {
        'queryStringParameters': {
            'user_id': 'nonexistent_user'
        }
    }
    
    response = lambda_handler(event, {})
    
    assert response['statusCode'] == 200
    body = json.loads(response['body'])
    assert 'images' in body
    assert body['count'] == 0
    assert body['images'] == []

