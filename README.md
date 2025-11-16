# Image Storage Service

A scalable image upload and storage service built with AWS Lambda, S3, and DynamoDB, designed to work with LocalStack for local development.

## Features

- **Upload Images**: Upload images with metadata (description, tags, dimensions)
- **List Images**: List all images with filtering by user_id and tags
- **View/Download Images**: Retrieve images or their metadata
- **Delete Images**: Remove images from storage and database
- **Scalable Architecture**: Built for concurrent user access

## Architecture

- **API Gateway**: RESTful API endpoints
- **Lambda Functions**: Serverless compute for each operation
- **S3**: Object storage for images
- **DynamoDB**: NoSQL database for image metadata

## Prerequisites

- Python 3.7 or higher
- Docker and Docker Compose
- AWS CLI (for LocalStack interaction)

## Setup Instructions

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Start LocalStack

```bash
docker-compose up -d
```

Wait for LocalStack to be ready (usually takes 30-60 seconds).

### 3. Create AWS Resources

Run the setup script to create S3 bucket and DynamoDB table:

```bash
python scripts/setup_localstack.py
```

### 4. Deploy Lambda Functions

Deploy all Lambda functions to LocalStack:

```bash
python scripts/deploy_lambdas.py
```

### 5. Create API Gateway

Create and configure API Gateway:

```bash
python scripts/setup_api_gateway.py
```

## Running Tests

Run all unit tests:

```bash
pytest
```

Run tests with coverage:

```bash
pytest --cov=src --cov-report=html
```

## Project Structure

```
.
├── src/
│   ├── lambda_upload_image.py    # Upload image Lambda function
│   ├── lambda_list_images.py      # List images Lambda function
│   ├── lambda_get_image.py        # Get image Lambda function
│   ├── lambda_delete_image.py     # Delete image Lambda function
│   └── utils/
│       ├── aws_helpers.py         # AWS client helpers
│       ├── dynamodb_helper.py     # DynamoDB operations
│       ├── s3_helper.py           # S3 operations
│       └── response_helpers.py    # API response helpers
├── tests/
│   ├── test_upload_image.py       # Upload image tests
│   ├── test_list_images.py        # List images tests
│   ├── test_get_image.py          # Get image tests
│   └── test_delete_image.py       # Delete image tests
├── scripts/
│   ├── setup_localstack.py        # Setup LocalStack resources
│   ├── deploy_lambdas.py          # Deploy Lambda functions
│   └── setup_api_gateway.py       # Setup API Gateway
├── docker-compose.yml              # LocalStack configuration
├── requirements.txt                # Python dependencies
└── README.md                       # This file
```

## Environment Variables

The following environment variables can be configured:

- `IMAGES_TABLE_NAME`: DynamoDB table name (default: `images`)
- `IMAGES_BUCKET_NAME`: S3 bucket name (default: `image-storage`)
- `DYNAMODB_ENDPOINT_URL`: DynamoDB endpoint URL (for LocalStack: `http://localhost:4566`)
- `S3_ENDPOINT_URL`: S3 endpoint URL (for LocalStack: `http://localhost:4566`)


## Development

### Local Development with LocalStack

1. Start LocalStack: `docker-compose up -d`
2. Run setup scripts to create resources
3. Test Lambda functions locally or deploy to LocalStack
4. Use AWS CLI with `--endpoint-url=http://localhost:4566` to interact with LocalStack

### Testing

All Lambda functions have comprehensive unit tests using `pytest` and `moto` for AWS service mocking.