#!/usr/bin/env python3
"""
Setup script for LocalStack resources.
Creates S3 bucket and DynamoDB table.
"""

import boto3
import time
import sys

# LocalStack endpoint
ENDPOINT_URL = 'http://localhost:4566'
REGION = 'us-east-1'

# Resource names
BUCKET_NAME = 'image-storage'
TABLE_NAME = 'images'

def create_s3_bucket():
    """Create S3 bucket for image storage"""
    try:
        s3_client = boto3.client('s3', endpoint_url=ENDPOINT_URL, region_name=REGION)
        
        # Check if bucket exists
        try:
            s3_client.head_bucket(Bucket=BUCKET_NAME)
            print(f"[OK] S3 bucket '{BUCKET_NAME}' already exists")
            return True
        except:
            pass
        
        # Create bucket
        s3_client.create_bucket(Bucket=BUCKET_NAME)
        print(f"[OK] Created S3 bucket '{BUCKET_NAME}'")
        return True
        
    except Exception as e:
        error_msg = str(e)
        if 'ConnectionRefusedError' in error_msg or 'Could not connect' in error_msg:
            print(f"[ERROR] Failed to connect to LocalStack at {ENDPOINT_URL}")
            print(f"        Make sure LocalStack is running: docker-compose up -d")
        else:
            print(f"[ERROR] Failed to create S3 bucket: {e}")
        return False

def create_dynamodb_table():
    """Create DynamoDB table for image metadata"""
    try:
        dynamodb_client = boto3.client('dynamodb', endpoint_url=ENDPOINT_URL, region_name=REGION)
        
        # Check if table exists
        try:
            dynamodb_client.describe_table(TableName=TABLE_NAME)
            print(f"[OK] DynamoDB table '{TABLE_NAME}' already exists")
            return True
        except:
            pass
        
        # Create table
        dynamodb_client.create_table(
            TableName=TABLE_NAME,
            KeySchema=[
                {
                    'AttributeName': 'image_id',
                    'KeyType': 'HASH'
                }
            ],
            AttributeDefinitions=[
                {
                    'AttributeName': 'image_id',
                    'AttributeType': 'S'
                }
            ],
            BillingMode='PAY_PER_REQUEST'
        )
        
        # Wait for table to be active
        print(f"  Waiting for table '{TABLE_NAME}' to be active...")
        waiter = dynamodb_client.get_waiter('table_exists')
        waiter.wait(TableName=TABLE_NAME)
        
        print(f"[OK] Created DynamoDB table '{TABLE_NAME}'")
        return True
        
    except Exception as e:
        error_msg = str(e)
        if 'ConnectionRefusedError' in error_msg or 'Could not connect' in error_msg:
            print(f"[ERROR] Failed to connect to LocalStack at {ENDPOINT_URL}")
            print(f"        Make sure LocalStack is running: docker-compose up -d")
        else:
            print(f"[ERROR] Failed to create DynamoDB table: {e}")
        return False

def wait_for_localstack():
    """Wait for LocalStack to be ready"""
    print("Waiting for LocalStack to be ready...")
    max_attempts = 30
    for attempt in range(max_attempts):
        try:
            s3_client = boto3.client('s3', endpoint_url=ENDPOINT_URL, region_name=REGION)
            s3_client.list_buckets()
            print("[OK] LocalStack is ready")
            return True
        except Exception as e:
            if attempt < max_attempts - 1:
                time.sleep(2)
            else:
                error_msg = str(e)
                if 'ConnectionRefusedError' in error_msg or 'Could not connect' in error_msg:
                    print(f"[ERROR] LocalStack is not running at {ENDPOINT_URL}")
                    print(f"        Please start it with: docker-compose up -d")
                else:
                    print(f"[ERROR] LocalStack is not ready: {e}")
                return False
    return False

def main():
    """Main setup function"""
    print("Setting up LocalStack resources...")
    print("=" * 50)
    
    if not wait_for_localstack():
        print("\n[ERROR] LocalStack is not running. Please start it with: docker-compose up -d")
        sys.exit(1)
    
    print()
    
    success = True
    success &= create_s3_bucket()
    success &= create_dynamodb_table()
    
    print()
    print("=" * 50)
    if success:
        print("[SUCCESS] Setup completed successfully!")
    else:
        print("[FAILED] Setup completed with errors")
        print("\nTroubleshooting:")
        print("1. Make sure LocalStack is running: docker-compose up -d")
        print("2. Wait 30-60 seconds for LocalStack to be ready")
        print("3. Check LocalStack logs: docker-compose logs localstack")
        sys.exit(1)

if __name__ == '__main__':
    main()

