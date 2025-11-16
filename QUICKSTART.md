# Quick Start Guide

Get the Image Storage Service up and running in minutes!

## Step 1: Install Dependencies

```bash
pip install -r requirements.txt
```

## Step 2: Start LocalStack

```bash
docker-compose up -d
```

Wait about 30-60 seconds for LocalStack to be ready. You can check with:

```bash
docker-compose ps
```

## Step 3: Setup Resources

Create S3 bucket and DynamoDB table:

```bash
python scripts/setup_localstack.py
```

## Step 4: Deploy Lambda Functions

```bash
python scripts/deploy_lambdas.py
```

## Step 5: Setup API Gateway (Optional)

```bash
python scripts/setup_api_gateway.py
```

## Step 6: Run Tests

Verify everything works:

```bash
pytest
```
