import json
from src.utils.dynamodb_helper import list_images
from src.utils.response_helpers import success_response, error_response

def lambda_handler(event, context):
    """Lambda handler for listing images with filters"""
    try:
        # Parse query parameters
        query_params = event.get('queryStringParameters') or {}
        
        user_id = query_params.get('user_id')
        tags_param = query_params.get('tags')
        limit = int(query_params.get('limit', 100))
        last_evaluated_key_param = query_params.get('last_evaluated_key')
        
        # Parse tags (comma-separated)
        tags = None
        if tags_param:
            tags = [tag.strip() for tag in tags_param.split(',') if tag.strip()]
        
        # Parse last evaluated key (JSON string)
        last_evaluated_key = None
        if last_evaluated_key_param:
            try:
                last_evaluated_key = json.loads(last_evaluated_key_param)
            except json.JSONDecodeError:
                return error_response('Invalid last_evaluated_key format', 400)
        
        # Validate limit
        if limit < 1 or limit > 1000:
            limit = 100
        
        # List images
        result = list_images(
            user_id=user_id,
            tags=tags,
            limit=limit,
            last_evaluated_key=last_evaluated_key
        )
        
        # Format response
        response_data = {
            'images': result['items'],
            'count': result['count']
        }
        
        if result['last_evaluated_key']:
            response_data['last_evaluated_key'] = json.dumps(result['last_evaluated_key'])
            response_data['has_more'] = True
        else:
            response_data['has_more'] = False
        
        return success_response(response_data)
        
    except Exception as e:
        print(f"Unexpected error: {str(e)}")
        return error_response(f'Internal server error: {str(e)}', 500)

