#!/usr/bin/env python3
"""
Setup API Gateway for the image storage service.
"""

import boto3
import json
import time
import sys

# LocalStack endpoint
ENDPOINT_URL = 'http://localhost:4566'
REGION = 'us-east-1'

API_NAME = 'image-storage-api'
STAGE_NAME = 'dev'

def create_api_gateway():
    """Create API Gateway REST API"""
    try:
        apigw_client = boto3.client('apigateway', endpoint_url=ENDPOINT_URL, region_name=REGION)
        lambda_client = boto3.client('lambda', endpoint_url=ENDPOINT_URL, region_name=REGION)
        
        # Check if API already exists
        apis = apigw_client.get_rest_apis()
        api_id = None
        for api in apis.get('items', []):
            if api['name'] == API_NAME:
                api_id = api['id']
                print(f"[OK] API Gateway '{API_NAME}' already exists (ID: {api_id})")
                break
        
        if not api_id:
            # Create REST API
            response = apigw_client.create_rest_api(
                name=API_NAME,
                description='Image Storage Service API'
            )
            api_id = response['id']
            print(f"[OK] Created API Gateway '{API_NAME}' (ID: {api_id})")
        
        # Get root resource
        resources = apigw_client.get_resources(restApiId=api_id)
        root_resource_id = None
        for resource in resources['items']:
            if resource['path'] == '/':
                root_resource_id = resource['id']
                break
        
        # Create /images resource
        images_resource_id = None
        for resource in resources['items']:
            if resource['path'] == '/images':
                images_resource_id = resource['id']
                break
        
        if not images_resource_id:
            images_resource = apigw_client.create_resource(
                restApiId=api_id,
                parentId=root_resource_id,
                pathPart='images'
            )
            images_resource_id = images_resource['id']
            print(f"[OK] Created /images resource")
        
        # Create /images/{image_id} resource
        image_id_resource_id = None
        for resource in resources['items']:
            if resource['path'] == '/images/{image_id}':
                image_id_resource_id = resource['id']
                break
        
        if not image_id_resource_id:
            image_id_resource = apigw_client.create_resource(
                restApiId=api_id,
                parentId=images_resource_id,
                pathPart='{image_id}'
            )
            image_id_resource_id = image_id_resource['id']
            print(f"[OK] Created /images/{{image_id}} resource")
        
        # Setup methods and integrations
        setup_methods(apigw_client, lambda_client, api_id, images_resource_id, image_id_resource_id)
        
        # Deploy API
        try:
            apigw_client.create_deployment(
                restApiId=api_id,
                stageName=STAGE_NAME
            )
            print(f"[OK] Deployed API to stage '{STAGE_NAME}'")
        except:
            # Update deployment if it exists
            apigw_client.create_deployment(
                restApiId=api_id,
                stageName=STAGE_NAME
            )
            print(f"[OK] Updated deployment to stage '{STAGE_NAME}'")
        
        # Print API endpoint
        api_url = f"{ENDPOINT_URL}/restapis/{api_id}/{STAGE_NAME}/_user_request_/images"
        print(f"\n[OK] API Gateway setup complete!")
        print(f"  API URL: {api_url}")
        print(f"\n  Note: For LocalStack, use the endpoint above or configure")
        print(f"  your API Gateway integration manually.")
        
        return True
        
    except Exception as e:
        print(f"[ERROR] Failed to setup API Gateway: {e}")
        import traceback
        traceback.print_exc()
        return False

def setup_methods(apigw_client, lambda_client, api_id, images_resource_id, image_id_resource_id):
    """Setup HTTP methods and Lambda integrations"""
    
    # POST /images - Upload image
    try:
        apigw_client.put_method(
            restApiId=api_id,
            resourceId=images_resource_id,
            httpMethod='POST',
            authorizationType='NONE'
        )
        apigw_client.put_integration(
            restApiId=api_id,
            resourceId=images_resource_id,
            httpMethod='POST',
            type='AWS_PROXY',
            integrationHttpMethod='POST',
            uri=f"arn:aws:apigateway:{REGION}:lambda:path/2015-03-31/functions/arn:aws:lambda:{REGION}:000000000000:function:upload-image/invocations"
        )
        print(f"[OK] Configured POST /images")
    except Exception as e:
        if 'already exists' not in str(e).lower():
            print(f"  Note: POST /images method setup: {e}")
    
    # GET /images - List images
    try:
        apigw_client.put_method(
            restApiId=api_id,
            resourceId=images_resource_id,
            httpMethod='GET',
            authorizationType='NONE'
        )
        apigw_client.put_integration(
            restApiId=api_id,
            resourceId=images_resource_id,
            httpMethod='GET',
            type='AWS_PROXY',
            integrationHttpMethod='POST',
            uri=f"arn:aws:apigateway:{REGION}:lambda:path/2015-03-31/functions/arn:aws:lambda:{REGION}:000000000000:function:list-images/invocations"
        )
        print(f"[OK] Configured GET /images")
    except Exception as e:
        if 'already exists' not in str(e).lower():
            print(f"  Note: GET /images method setup: {e}")
    
    # GET /images/{image_id} - Get image
    try:
        apigw_client.put_method(
            restApiId=api_id,
            resourceId=image_id_resource_id,
            httpMethod='GET',
            authorizationType='NONE'
        )
        apigw_client.put_integration(
            restApiId=api_id,
            resourceId=image_id_resource_id,
            httpMethod='GET',
            type='AWS_PROXY',
            integrationHttpMethod='POST',
            uri=f"arn:aws:apigateway:{REGION}:lambda:path/2015-03-31/functions/arn:aws:lambda:{REGION}:000000000000:function:get-image/invocations"
        )
        print(f"[OK] Configured GET /images/{{image_id}}")
    except Exception as e:
        if 'already exists' not in str(e).lower():
            print(f"  Note: GET /images/{{image_id}} method setup: {e}")
    
    # DELETE /images/{image_id} - Delete image
    try:
        apigw_client.put_method(
            restApiId=api_id,
            resourceId=image_id_resource_id,
            httpMethod='DELETE',
            authorizationType='NONE'
        )
        apigw_client.put_integration(
            restApiId=api_id,
            resourceId=image_id_resource_id,
            httpMethod='DELETE',
            type='AWS_PROXY',
            integrationHttpMethod='POST',
            uri=f"arn:aws:apigateway:{REGION}:lambda:path/2015-03-31/functions/arn:aws:lambda:{REGION}:000000000000:function:delete-image/invocations"
        )
        print(f"[OK] Configured DELETE /images/{{image_id}}")
    except Exception as e:
        if 'already exists' not in str(e).lower():
            print(f"  Note: DELETE /images/{{image_id}} method setup: {e}")

def main():
    """Main setup function"""
    print("Setting up API Gateway...")
    print("=" * 50)
    
    success = create_api_gateway()
    
    print()
    print("=" * 50)
    if success:
        print("[SUCCESS] API Gateway setup completed!")
        print("\nNote: LocalStack API Gateway integration may require")
        print("additional configuration. You can also invoke Lambda")
        print("functions directly for testing.")
    else:
        print("[FAILED] API Gateway setup completed with errors")
        sys.exit(1)

if __name__ == '__main__':
    main()

