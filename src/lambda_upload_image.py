import json
import base64
from src.utils.s3_helper import upload_image
from src.utils.dynamodb_helper import put_image_metadata
from src.utils.response_helpers import success_response, error_response
from PIL import Image
import io

def lambda_handler(event, context):
    """Lambda handler for uploading images with metadata"""
    try:
        # Parse request body
        if event.get('isBase64Encoded'):
            body = json.loads(base64.b64decode(event['body']).decode('utf-8'))
        else:
            body = json.loads(event.get('body', '{}'))
        
        # Extract required fields
        user_id = body.get('user_id')
        if not user_id:
            return error_response('user_id is required', 400)
        
        # Extract image data (base64 encoded)
        image_data_base64 = body.get('image_data')
        if not image_data_base64:
            return error_response('image_data is required (base64 encoded)', 400)
        
        # Decode image
        try:
            image_data = base64.b64decode(image_data_base64)
        except Exception as e:
            return error_response(f'Invalid base64 image data: {str(e)}', 400)
        
        # Extract metadata
        file_name = body.get('file_name', 'image.jpg')
        description = body.get('description', '')
        tags = body.get('tags', [])
        
        # Validate image and get dimensions
        try:
            image = Image.open(io.BytesIO(image_data))
            width, height = image.size
            # Determine content type from image format
            if image.format:
                img_format = image.format.lower()
                if img_format == 'jpeg':
                    content_type = 'image/jpeg'
                elif img_format == 'png':
                    content_type = 'image/png'
                elif img_format == 'gif':
                    content_type = 'image/gif'
                elif img_format == 'webp':
                    content_type = 'image/webp'
                else:
                    content_type = f'image/{img_format}'
            else:
                # Default to JPEG if format cannot be determined
                content_type = 'image/jpeg'
        except Exception as e:
            return error_response(f'Invalid image format: {str(e)}', 400)
        
        # Upload to S3
        upload_metadata = upload_image(
            image_data=image_data,
            file_name=file_name,
            content_type=content_type,
            user_id=user_id
        )
        
        if not upload_metadata:
            return error_response('Failed to upload image to S3', 500)
        
        # Add image dimensions to metadata
        upload_metadata['width'] = width
        upload_metadata['height'] = height
        upload_metadata['description'] = description
        upload_metadata['tags'] = tags
        upload_metadata['user_id'] = user_id
        
        # Store metadata in DynamoDB
        success = put_image_metadata(
            image_id=upload_metadata['image_id'],
            user_id=user_id,
            metadata=upload_metadata
        )
        
        if not success:
            return error_response('Failed to store image metadata', 500)
        
        # Return success response
        return success_response({
            'message': 'Image uploaded successfully',
            'image_id': upload_metadata['image_id'],
            'metadata': upload_metadata
        }, 201)
        
    except json.JSONDecodeError:
        return error_response('Invalid JSON in request body', 400)
    except Exception as e:
        print(f"Unexpected error: {str(e)}")
        return error_response(f'Internal server error: {str(e)}', 500)

