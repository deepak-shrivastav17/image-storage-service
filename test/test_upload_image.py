import pytest
import json
import base64
from moto import mock_aws
import boto3
from PIL import Image
import io
import os

# Set environment variables before importing Lambda functions
os.environ['IMAGES_TABLE_NAME'] = 'images'
os.environ['IMAGES_BUCKET_NAME'] = 'image-storage'
os.environ['DYNAMODB_ENDPOINT_URL'] = ''
os.environ['S3_ENDPOINT_URL'] = ''

from src.lambda_upload_image import lambda_handler

def create_test_image():
    """Create a test image in memory"""
    img = Image.new('RGB', (100, 100), color='red')
    img_bytes = io.BytesIO()
    img.save(img_bytes, format='JPEG')
    return img_bytes.getvalue()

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
        
        yield

def test_upload_image_success(setup_aws_resources):
    """Test successful image upload"""
    image_data = create_test_image()
    image_base64 = base64.b64encode(image_data).decode('utf-8')
    
    event = {
        'body': json.dumps({
            'user_id': 'user123',
            'image_data': image_base64,
            'file_name': 'test.jpg',
            'description': 'Test image',
            'tags': ['test', 'sample']
        }),
        'isBase64Encoded': False
    }
    
    response = lambda_handler(event, {})
    
    assert response['statusCode'] == 201
    body = json.loads(response['body'])
    assert body['message'] == 'Image uploaded successfully'
    assert 'image_id' in body
    assert 'metadata' in body
    assert body['metadata']['user_id'] == 'user123'
    assert body['metadata']['file_name'] == 'test.jpg'
    assert body['metadata']['description'] == 'Test image'
    assert body['metadata']['tags'] == ['test', 'sample']
    assert body['metadata']['width'] == 100
    assert body['metadata']['height'] == 100

def test_upload_image_missing_user_id(setup_aws_resources):
    """Test upload with missing user_id"""
    image_data = create_test_image()
    image_base64 = base64.b64encode(image_data).decode('utf-8')
    
    event = {
        'body': json.dumps({
            'image_data': image_base64,
            'file_name': 'test.jpg'
        }),
        'isBase64Encoded': False
    }
    
    response = lambda_handler(event, {})
    
    assert response['statusCode'] == 400
    body = json.loads(response['body'])
    assert 'error' in body
    assert 'user_id' in body['error'].lower()

def test_upload_image_missing_image_data(setup_aws_resources):
    """Test upload with missing image_data"""
    event = {
        'body': json.dumps({
            'user_id': 'user123',
            'file_name': 'test.jpg'
        }),
        'isBase64Encoded': False
    }
    
    response = lambda_handler(event, {})
    
    assert response['statusCode'] == 400
    body = json.loads(response['body'])
    assert 'error' in body
    assert 'image_data' in body['error'].lower()

def test_upload_image_invalid_base64(setup_aws_resources):
    """Test upload with invalid base64 data"""
    event = {
        'body': json.dumps({
            'user_id': 'user123',
            'image_data': 'invalid_base64!!!',
            'file_name': 'test.jpg'
        }),
        'isBase64Encoded': False
    }
    
    response = lambda_handler(event, {})
    
    assert response['statusCode'] == 400
    body = json.loads(response['body'])
    assert 'error' in body

def test_upload_image_invalid_image_format(setup_aws_resources):
    """Test upload with invalid image format"""
    invalid_data = base64.b64encode(b'not an image').decode('utf-8')
    
    event = {
        'body': json.dumps({
            'user_id': 'user123',
            'image_data': invalid_data,
            'file_name': 'test.jpg'
        }),
        'isBase64Encoded': False
    }
    
    response = lambda_handler(event, {})
    
    assert response['statusCode'] == 400
    body = json.loads(response['body'])
    assert 'error' in body

def test_upload_image_with_base64_encoded_body(setup_aws_resources):
    """Test upload with base64 encoded request body"""
    image_data = create_test_image()
    image_base64 = base64.b64encode(image_data).decode('utf-8')
    
    body = json.dumps({
        'user_id': 'user123',
        'image_data': image_base64,
        'file_name': 'test.jpg'
    })
    body_base64 = base64.b64encode(body.encode('utf-8')).decode('utf-8')
    
    event = {
        'body': body_base64,
        'isBase64Encoded': True
    }
    
    response = lambda_handler(event, {})
    
    assert response['statusCode'] == 201
    body = json.loads(response['body'])
    assert 'image_id' in body

