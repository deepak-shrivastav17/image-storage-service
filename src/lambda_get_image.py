from src.utils.dynamodb_helper import get_image_metadata
from src.utils.s3_helper import get_image, get_image_content_type
from src.utils.response_helpers import success_response, error_response, binary_response

def lambda_handler(event, context):
    try:
        # Extract image_id from path parameters
        path_params = event.get('pathParameters') or {}
        image_id = path_params.get('image_id')
        
        if not image_id:
            return error_response('image_id is required in path', 400)
        
        # Get metadata from DynamoDB
        metadata = get_image_metadata(image_id)
        
        if not metadata:
            return error_response('Image not found', 404)
        
        # Get image from S3
        s3_key = metadata.get('s3_key')
        if not s3_key:
            return error_response('Image S3 key not found', 404)
        
        image_data = get_image(s3_key)
        
        if not image_data:
            return error_response('Failed to retrieve image from storage', 500)
        
        # Get content type
        content_type = get_image_content_type(s3_key) or metadata.get('content_type', 'image/jpeg')
        
        # Check if client wants metadata only
        query_params = event.get('queryStringParameters') or {}
        metadata_only = query_params.get('metadata_only', 'false').lower() == 'true'
        
        if metadata_only:
            return success_response({
                'image_id': image_id,
                'metadata': metadata
            })
        
        # Return binary image data
        return binary_response(image_data, content_type)
        
    except Exception as e:
        print(f"Unexpected error: {str(e)}")
        return error_response(f'Internal server error: {str(e)}', 500)

