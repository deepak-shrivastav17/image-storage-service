from typing import Dict, Any, List, Optional
from botocore.exceptions import ClientError
from src.utils.aws_helpers import get_dynamodb_resource, TABLE_NAME
import json
from datetime import datetime, timezone
from decimal import Decimal

def convert_decimals(obj):
    if isinstance(obj, Decimal):
        if obj % 1 == 0:
            return int(obj)
        return float(obj)
    elif isinstance(obj, dict):
        return {key: convert_decimals(value) for key, value in obj.items()}
    elif isinstance(obj, list):
        return [convert_decimals(item) for item in obj]
    return obj

def put_image_metadata(image_id: str, user_id: str, metadata: Dict[str, Any]) -> bool:
    try:
        table = get_dynamodb_resource().Table(TABLE_NAME)
        
        item = {
            'image_id': image_id,
            'user_id': user_id,
            's3_key': metadata.get('s3_key'),
            'file_name': metadata.get('file_name'),
            'content_type': metadata.get('content_type'),
            'file_size': metadata.get('file_size'),
            'uploaded_at': metadata.get('uploaded_at', datetime.now(timezone.utc).isoformat()),
            'tags': metadata.get('tags', []),
            'description': metadata.get('description', ''),
            'width': metadata.get('width'),
            'height': metadata.get('height')
        }
        
        table.put_item(Item=item)
        return True
    except ClientError as e:
        print(f"Error putting item to DynamoDB: {e}")
        return False

def get_image_metadata(image_id: str) -> Optional[Dict[str, Any]]:
    try:
        table = get_dynamodb_resource().Table(TABLE_NAME)
        response = table.get_item(Key={'image_id': image_id})
        
        if 'Item' in response:
            return convert_decimals(response['Item'])
        return None
    except ClientError as e:
        print(f"Error getting item from DynamoDB: {e}")
        return None

def list_images(user_id: Optional[str] = None, tags: Optional[List[str]] = None, 
                limit: int = 100, last_evaluated_key: Optional[Dict] = None) -> Dict[str, Any]:

    try:
        table = get_dynamodb_resource().Table(TABLE_NAME)
        filter_expressions = []
        expression_attribute_names = {}
        expression_attribute_values = {}
        
        if user_id:
            filter_expressions.append('#user_id = :user_id')
            expression_attribute_names['#user_id'] = 'user_id'
            expression_attribute_values[':user_id'] = user_id
        
        if tags:
            tag_conditions = []
            for i, tag in enumerate(tags):
                tag_key = f':tag{i}'
                tag_conditions.append(f'contains(tags, {tag_key})')
                expression_attribute_values[tag_key] = tag
            if tag_conditions:
                filter_expressions.append(f"({' OR '.join(tag_conditions)})")
        
        filter_expression = ' AND '.join(filter_expressions) if filter_expressions else None
        
        scan_kwargs = {
            'Limit': limit
        }
        
        if filter_expression:
            scan_kwargs['FilterExpression'] = filter_expression
            scan_kwargs['ExpressionAttributeNames'] = expression_attribute_names
            scan_kwargs['ExpressionAttributeValues'] = expression_attribute_values
        
        if last_evaluated_key:
            scan_kwargs['ExclusiveStartKey'] = last_evaluated_key
        
        response = table.scan(**scan_kwargs)
    
        items = [convert_decimals(item) for item in response.get('Items', [])]
        
        return {
            'items': items,
            'last_evaluated_key': response.get('LastEvaluatedKey'),
            'count': response.get('Count', 0)
        }
    except ClientError as e:
        print(f"Error scanning DynamoDB: {e}")
        return {'items': [], 'last_evaluated_key': None, 'count': 0}

def delete_image_metadata(image_id: str) -> bool:
    try:
        table = get_dynamodb_resource().Table(TABLE_NAME)
        table.delete_item(Key={'image_id': image_id})
        return True
    except ClientError as e:
        print(f"Error deleting item from DynamoDB: {e}")
        return False

