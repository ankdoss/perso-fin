# 🚀 Quick Start Guide

## Prerequisites Checklist
- [ ] Google Cloud Project created
- [ ] gcloud CLI installed and authenticated
- [ ] Billing enabled on project
- [ ] Bucket `gs://global-scraper` exists

## Deploy in 3 Steps

### Step 1: Enable Required APIs
```bash
gcloud services enable cloudfunctions.googleapis.com
gcloud services enable cloudbuild.googleapis.com
gcloud services enable storage.googleapis.com
```

### Step 2: Deploy the Function
```bash
./deploy.sh
```

Or manually:
```bash
gcloud functions deploy process-master-csv \
    --gen2 \
    --region=us-central1 \
    --runtime=python311 \
    --source=. \
    --entry-point=process_master_file \
    --trigger-event-filters="type=google.cloud.storage.object.v1.finalized" \
    --trigger-event-filters="bucket=global-scraper" \
    --trigger-location=us-central1 \
    --memory=512MB \
    --timeout=540s
```

### Step 3: Test It
```bash
# Upload a test file
EPOCH=$(date +%s)
gsutil cp /path/to/your/master.csv gs://global-scraper/personal_finance/MASTER/$EPOCH/master.csv

# Monitor logs
gcloud functions logs read process-master-csv --region=us-central1 --gen2 --follow

# Check output
gsutil ls -r gs://global-scraper/personal_finance/INS/
```

## Expected Result

After uploading the sample CSV (371 rows), you should see:
- `gs://global-scraper/personal_finance/INS/semi_annual/{epoch}/data.csv` - 186 rows
- `gs://global-scraper/personal_finance/INS/quarterly/{epoch}/data.csv` - 87 rows
- `gs://global-scraper/personal_finance/INS/monthly/{epoch}/data.csv` - 65 rows
- `gs://global-scraper/personal_finance/INS/annual/{epoch}/data.csv` - 20 rows
- `gs://global-scraper/personal_finance/INS/bi_weekly/{epoch}/data.csv` - 11 rows
- `gs://global-scraper/personal_finance/INS/weekly/{epoch}/data.csv` - 2 rows

## Common Commands

```bash
# View logs
gcloud functions logs read process-master-csv --region=us-central1 --gen2 --limit=50

# Check function status
gcloud functions describe process-master-csv --region=us-central1 --gen2

# List all output files
gsutil ls -r gs://global-scraper/personal_finance/INS/

# Download outputs
gsutil -m cp -r gs://global-scraper/personal_finance/INS/{epoch}/ ./output/

# Delete function
gcloud functions delete process-master-csv --region=us-central1 --gen2
```

## Troubleshooting

**Function not triggering?**
```bash
# Check trigger configuration
gcloud functions describe process-master-csv --region=us-central1 --gen2 --format="value(eventTrigger)"
```

**Permission errors?**
```bash
# Grant service account access
PROJECT_NUMBER=$(gcloud projects describe $(gcloud config get-value project) --format="value(projectNumber)")
gsutil iam ch serviceAccount:$PROJECT_NUMBER-compute@developer.gserviceaccount.com:objectAdmin gs://global-scraper
```

**View detailed errors?**
```bash
gcloud functions logs read process-master-csv --region=us-central1 --gen2 --limit=100
```

## File Structure
```
📁 Cloud Function Package
├── main.py              # Core function logic
├── requirements.txt     # Dependencies
├── deploy.sh           # Deployment script
├── test_standalone.py  # Local testing
├── README.md           # Full documentation
└── QUICKSTART.md       # This file
```

## Need Help?
- Full docs: See `README.md`
- Test locally: `python test_standalone.py`
- View logs: `gcloud functions logs read process-master-csv --region=us-central1 --gen2`
