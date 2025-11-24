#!/bin/bash

# Deployment script for GCS-triggered Cloud Function
# This script deploys the function to Google Cloud

# Configuration
FUNCTION_NAME="process-master-csv"
REGION="asia-southeast1"  # Change as needed
BUCKET_NAME="global_scraper"
TRIGGER_PATH="personal_finance/MASTER/"

# Colors for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

echo -e "${YELLOW}========================================${NC}"
echo -e "${YELLOW}Deploying Cloud Function${NC}"
echo -e "${YELLOW}========================================${NC}"
echo ""
echo "Function Name: $FUNCTION_NAME"
echo "Region: $REGION"
echo "Trigger Bucket: gs://$BUCKET_NAME"
echo "Trigger Path: $TRIGGER_PATH"
echo ""

# Check if gcloud is installed
if ! command -v gcloud &> /dev/null; then
    echo -e "${RED}ERROR: gcloud CLI is not installed${NC}"
    echo "Please install it from: https://cloud.google.com/sdk/docs/install"
    exit 1
fi

# Check if user is authenticated
if ! gcloud auth list --filter=status:ACTIVE --format="value(account)" &> /dev/null; then
    echo -e "${RED}ERROR: Not authenticated with gcloud${NC}"
    echo "Run: gcloud auth login"
    exit 1
fi

# Get current project
PROJECT_ID=$(gcloud config get-value project 2>/dev/null)
if [ -z "$PROJECT_ID" ]; then
    echo -e "${RED}ERROR: No GCP project set${NC}"
    echo "Run: gcloud config set project YOUR_PROJECT_ID"
    exit 1
fi

echo -e "${GREEN}Current Project: $PROJECT_ID${NC}"
echo ""

# Confirm deployment
read -p "Deploy function to this project? (y/n) " -n 1 -r
echo
if [[ ! $REPLY =~ ^[Yy]$ ]]; then
    echo "Deployment cancelled"
    exit 0
fi

echo ""
echo -e "${YELLOW}Deploying Cloud Function...${NC}"

# Deploy the function
gcloud functions deploy process-master-csv \
    --gen2 \
    --region=asia-southeast1 \
    --runtime=python311 \
    --source=. \
    --entry-point=process_master_file \
    --trigger-event-filters="type=google.cloud.storage.object.v1.finalized" \
    --trigger-event-filters="bucket=global_scraper" \
    --trigger-location=asia-southeast1 \
    --project=eloquent-drive-271508 \
    --memory=512MB \
    --timeout=540s \
    --max-instances=10 \
    --service-account=personal-finance@eloquent-drive-271508.iam.gserviceaccount.com \

if [ $? -eq 0 ]; then
    echo ""
    echo -e "${GREEN}========================================${NC}"
    echo -e "${GREEN}Deployment Successful!${NC}"
    echo -e "${GREEN}========================================${NC}"
    echo ""
    echo "The function will trigger when files are uploaded to:"
    echo "gs://$BUCKET_NAME/$TRIGGER_PATH"
    echo ""
    echo "View logs with:"
    echo "gcloud functions logs read $FUNCTION_NAME --region=$REGION --gen2"
else
    echo ""
    echo -e "${RED}========================================${NC}"
    echo -e "${RED}Deployment Failed${NC}"
    echo -e "${RED}========================================${NC}"
    exit 1
fi
