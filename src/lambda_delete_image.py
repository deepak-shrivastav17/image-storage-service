from src.utils.dynamodb_helper import get_image_metadata, delete_image_metadata
from src.utils.s3_helper import delete_image
from src.utils.response_helpers import success_response, error_response

def lambda_handler(event, context):
    try:
        # Extract image_id from path parameters
        path_params = event.get('pathParameters') or {}
        image_id = path_params.get('image_id')
        
        if not image_id:
            return error_response('image_id is required in path', 400)
        
        # Get metadata to find S3 key
        metadata = get_image_metadata(image_id)
        
        if not metadata:
            return error_response('Image not found', 404)
        
        s3_key = metadata.get('s3_key')
        
        # Delete from S3
        if s3_key:
            s3_success = delete_image(s3_key)
            if not s3_success:
                print(f"Warning: Failed to delete image from S3: {s3_key}")
        
        # Delete from DynamoDB
        db_success = delete_image_metadata(image_id)
        
        if not db_success:
            return error_response('Failed to delete image metadata', 500)
        
        return success_response({
            'message': 'Image deleted successfully',
            'image_id': image_id
        })
        
    except Exception as e:
        print(f"Unexpected error: {str(e)}")
        return error_response(f'Internal server error: {str(e)}', 500)

