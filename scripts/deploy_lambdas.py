#!/usr/bin/env python3
"""
Deploy Lambda functions to LocalStack.
"""

import boto3
import zipfile
import os
import sys
import shutil
from pathlib import Path
from botocore.exceptions import ClientError

# LocalStack endpoint
ENDPOINT_URL = 'http://localhost:4566'
REGION = 'us-east-1'

# Lambda function configurations
LAMBDA_FUNCTIONS = [
    {
        'name': 'upload-image',
        'handler': 'src.lambda_upload_image.lambda_handler',
        'file': 'src/lambda_upload_image.py'
    },
    {
        'name': 'list-images',
        'handler': 'src.lambda_list_images.lambda_handler',
        'file': 'src/lambda_list_images.py'
    },
    {
        'name': 'get-image',
        'handler': 'src.lambda_get_image.lambda_handler',
        'file': 'src/lambda_get_image.py'
    },
    {
        'name': 'delete-image',
        'handler': 'src.lambda_delete_image.lambda_handler',
        'file': 'src/lambda_delete_image.py'
    }
]

def create_lambda_package(function_config):
    """Create a zip package for Lambda function"""
    package_dir = Path('lambda_packages')
    package_dir.mkdir(exist_ok=True)
    
    zip_path = package_dir / f"{function_config['name']}.zip"
    
    # Remove existing zip if it exists
    if zip_path.exists():
        zip_path.unlink()
    
    # Find venv site-packages directory
    venv_site_packages = None
    
    # Check VIRTUAL_ENV environment variable first
    if 'VIRTUAL_ENV' in os.environ:
        venv_path = Path(os.environ['VIRTUAL_ENV'])
        site_packages = venv_path / 'Lib' / 'site-packages'
        if site_packages.exists():
            venv_site_packages = site_packages
    
    # Check if sys.executable is in a venv
    elif 'venv' in sys.executable or 'VIRTUAL_ENV' in str(sys.executable):
        venv_path = Path(sys.executable).parent.parent
        site_packages = venv_path / 'Lib' / 'site-packages'
        if site_packages.exists():
            venv_site_packages = site_packages
    
    # Check for local venv directory (relative to script location)
    if not venv_site_packages:
        script_dir = Path(__file__).parent.parent  # Go up from scripts/ to project root
        local_venv = script_dir / 'venv'
        if local_venv.exists():
            site_packages = local_venv / 'Lib' / 'site-packages'
            if site_packages.exists():
                venv_site_packages = site_packages
    
    with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
        # Add the Lambda function file
        zipf.write(function_config['file'], function_config['file'])
        
        # Add utils directory
        utils_dir = Path('src/utils')
        if utils_dir.exists():
            for file in utils_dir.rglob('*.py'):
                arcname = str(file)
                zipf.write(file, arcname)
        
        # Add required dependencies (only for upload-image which needs PIL)
        if function_config['name'] == 'upload-image' and venv_site_packages:
            # Add PIL/Pillow - include all files including .pyd binaries
            pil_path = venv_site_packages / 'PIL'
            if pil_path.exists():
                print(f"  Adding PIL from {pil_path}")
                for file in pil_path.rglob('*'):
                    if file.is_file() and not file.name.endswith('.pyc'):
                        arcname = str(file.relative_to(venv_site_packages))
                        zipf.write(file, arcname)
                        if file.suffix in ['.pyd', '.so']:
                            print(f"    Added binary: {file.name}")
    
    return zip_path

def deploy_lambda(function_config):
    """Deploy a Lambda function to LocalStack"""
    try:
        lambda_client = boto3.client('lambda', endpoint_url=ENDPOINT_URL, region_name=REGION)
        
        # Create package
        zip_path = create_lambda_package(function_config)
        
        # Read zip file
        with open(zip_path, 'rb') as f:
            zip_content = f.read()
        
        function_name = function_config['name']
        
        # Try to update existing function first
        try:
            lambda_client.update_function_code(
                FunctionName=function_name,
                ZipFile=zip_content
            )
            # Update environment variables
            lambda_client.update_function_configuration(
                FunctionName=function_name,
                Environment={
                    'Variables': {
                        'IMAGES_TABLE_NAME': 'images',
                        'IMAGES_BUCKET_NAME': 'image-storage',
                        'DYNAMODB_ENDPOINT_URL': '',  # Empty string = use default LocalStack endpoint
                        'S3_ENDPOINT_URL': ''  # Empty string = use default LocalStack endpoint
                    }
                }
            )
            print(f"[OK] Updated Lambda function '{function_name}'")
        except ClientError as e:
            error_code = e.response.get('Error', {}).get('Code', '')
            if error_code == 'ResourceNotFoundException':
                # Function doesn't exist, create it
                lambda_client.create_function(
                    FunctionName=function_name,
                    Runtime='python3.9',
                    Role='arn:aws:iam::123456789012:role/lambda-role',  # Dummy role for LocalStack
                    Handler=function_config['handler'],
                    Code={'ZipFile': zip_content},
                    Timeout=30,
                    Environment={
                        'Variables': {
                            'IMAGES_TABLE_NAME': 'images',
                            'IMAGES_BUCKET_NAME': 'image-storage',
                            # For LocalStack, Lambda functions should connect without endpoint URL
                            # or use the LocalStack internal endpoint
                            'DYNAMODB_ENDPOINT_URL': '',  # Empty string = use default LocalStack endpoint
                            'S3_ENDPOINT_URL': ''  # Empty string = use default LocalStack endpoint
                        }
                    }
                )
                print(f"[OK] Created Lambda function '{function_name}'")
            else:
                # Re-raise if it's a different error
                raise
        
        return True
        
    except Exception as e:
        error_msg = str(e)
        if 'ConnectionRefusedError' in error_msg or 'Could not connect' in error_msg:
            print(f"[ERROR] Failed to connect to LocalStack at {ENDPOINT_URL}")
            print(f"        Make sure LocalStack is running: docker-compose up -d")
        else:
            print(f"[ERROR] Failed to deploy Lambda function '{function_config['name']}': {error_msg}")
        return False

def main():
    """Main deployment function"""
    print("Deploying Lambda functions to LocalStack...")
    print("=" * 50)
    
    success = True
    for func_config in LAMBDA_FUNCTIONS:
        success &= deploy_lambda(func_config)
    
    print()
    print("=" * 50)
    if success:
        print("[SUCCESS] Deployment completed successfully!")
    else:
        print("[FAILED] Deployment completed with errors")
        print("\nTroubleshooting:")
        print("1. Make sure LocalStack is running: docker-compose up -d")
        print("2. Wait 30-60 seconds for LocalStack to be ready")
        print("3. Check LocalStack logs: docker-compose logs localstack")
        sys.exit(1)

if __name__ == '__main__':
    main()

