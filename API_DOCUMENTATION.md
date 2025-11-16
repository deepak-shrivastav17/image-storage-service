# API Documentation

## Base URL

For LocalStack: `http://localhost:4566`

## Authentication

Currently, the API does not implement authentication.

## Endpoints

### 1. Upload Image

Upload an image with metadata to the storage service.

**Endpoint:** `POST /images`

**Request Body:**
```json
{
  "user_id": "string (required)",
  "image_data": "string (required, base64 encoded image)",
  "file_name": "string (optional, default: 'image.jpg')",
  "description": "string (optional)",
  "tags": ["string"] (optional)
}
```

**Response (201 Created):**
```json
{
  "message": "Image uploaded successfully",
  "image_id": "uuid",
  "metadata": {
    "image_id": "uuid",
    "user_id": "string",
    "s3_key": "string",
    "file_name": "string",
    "content_type": "string",
    "file_size": "integer",
    "uploaded_at": "ISO 8601 datetime",
    "width": "integer",
    "height": "integer",
    "description": "string",
    "tags": ["string"]
  }
}
```

**Error Responses:**
- `400 Bad Request`: Missing required fields or invalid image data
- `500 Internal Server Error`: Server error during upload

**Example:**
```bash
curl -X POST http://localhost:4566/images \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "user123",
    "image_data": "base64_encoded_image_data",
    "file_name": "vacation.jpg",
    "description": "Summer vacation photo",
    "tags": ["vacation", "summer", "beach"]
  }'
```

---

### 2. List Images

List all images with optional filtering.

**Endpoint:** `GET /images`

**Query Parameters:**
- `user_id` (optional): Filter by user ID
- `tags` (optional): Comma-separated list of tags to filter by
- `limit` (optional): Maximum number of results (default: 100, max: 1000)
- `last_evaluated_key` (optional): Pagination token (JSON string)

**Response (200 OK):**
```json
{
  "images": [
    {
      "image_id": "uuid",
      "user_id": "string",
      "s3_key": "string",
      "file_name": "string",
      "content_type": "string",
      "file_size": "integer",
      "uploaded_at": "ISO 8601 datetime",
      "width": "integer",
      "height": "integer",
      "description": "string",
      "tags": ["string"]
    }
  ],
  "count": "integer",
  "has_more": "boolean",
  "last_evaluated_key": "string (optional, if has_more is true)"
}
```

**Example Requests:**
```bash
# List all images
curl http://localhost:4566/images

# Filter by user_id
curl "http://localhost:4566/images?user_id=user123"

# Filter by tags
curl "http://localhost:4566/images?tags=nature,landscape"

# Filter by user_id and tags
curl "http://localhost:4566/images?user_id=user123&tags=nature"

# With pagination
curl "http://localhost:4566/images?limit=10&last_evaluated_key={\"image_id\":{\"S\":\"previous_id\"}}"
```

---

### 3. Get Image

Retrieve an image or its metadata.

**Endpoint:** `GET /images/{image_id}`

**Path Parameters:**
- `image_id` (required): The unique identifier of the image

**Query Parameters:**
- `metadata_only` (optional): If `true`, returns only metadata without image data (default: `false`)

**Response (200 OK):**

If `metadata_only=false` (default):
- Content-Type: `image/jpeg` (or appropriate image type)
- Body: Binary image data (base64 encoded in API Gateway response)

If `metadata_only=true`:
```json
{
  "image_id": "uuid",
  "metadata": {
    "image_id": "uuid",
    "user_id": "string",
    "s3_key": "string",
    "file_name": "string",
    "content_type": "string",
    "file_size": "integer",
    "uploaded_at": "ISO 8601 datetime",
    "width": "integer",
    "height": "integer",
    "description": "string",
    "tags": ["string"]
  }
}
```

**Error Responses:**
- `400 Bad Request`: Missing image_id
- `404 Not Found`: Image not found
- `500 Internal Server Error`: Server error

**Example Requests:**
```bash
# Download image
curl http://localhost:4566/images/{image_id} -o image.jpg

# Get metadata only
curl "http://localhost:4566/images/{image_id}?metadata_only=true"
```

---

### 4. Delete Image

Delete an image from storage and database.

**Endpoint:** `DELETE /images/{image_id}`

**Path Parameters:**
- `image_id` (required): The unique identifier of the image

**Response (200 OK):**
```json
{
  "message": "Image deleted successfully",
  "image_id": "uuid"
}
```

**Error Responses:**
- `400 Bad Request`: Missing image_id
- `404 Not Found`: Image not found
- `500 Internal Server Error`: Server error

**Example:**
```bash
curl -X DELETE http://localhost:4566/images/{image_id}
```

---

## Data Models

### Image Metadata

```json
{
  "image_id": "uuid (primary key)",
  "user_id": "string",
  "s3_key": "string",
  "file_name": "string",
  "content_type": "string (e.g., 'image/jpeg')",
  "file_size": "integer (bytes)",
  "uploaded_at": "ISO 8601 datetime",
  "width": "integer (pixels)",
  "height": "integer (pixels)",
  "description": "string",
  "tags": ["string"]
}
```

## Error Response Format

All error responses follow this format:

```json
{
  "error": "Error message description"
}
```

## CORS

The API includes CORS headers allowing all origins. In production, restrict this to specific domains.

## Supported Image Formats

The service supports common image formats:
- JPEG
- PNG
- GIF
- BMP
- WebP

