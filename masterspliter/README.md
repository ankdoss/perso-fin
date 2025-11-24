# Personal Finance CSV Processor - Cloud Function

This Google Cloud Function automatically processes CSV files uploaded to the `MASTER` folder and segregates them by frequency into the `INS` folder structure.

## 📁 Folder Structure

```
global-scraper/
└── personal_finance/
    ├── MASTER/
    │   └── {epoch}/
    │       └── master.csv          # Input file (uploaded manually)
    ├── INS/
    │   ├── semi_annual/
    │   │   └── {epoch}/
    │   │       └── data.csv        # Output: Semi-annual rows
    │   ├── monthly/
    │   │   └── {epoch}/
    │   │       └── data.csv        # Output: Monthly rows
    │   ├── quarterly/
    │   │   └── {epoch}/
    │   │       └── data.csv        # Output: Quarterly rows
    │   ├── annual/
    │   │   └── {epoch}/
    │   │       └── data.csv        # Output: Annual rows
    │   ├── weekly/
    │   │   └── {epoch}/
    │   │       └── data.csv        # Output: Weekly rows
    │   └── bi_weekly/
    │       └── {epoch}/
    │           └── data.csv        # Output: Bi-weekly rows
    └── OUTS/
```

## 🚀 How It Works

1. **Upload**: Manually upload a CSV file to `gs://global-scraper/personal_finance/MASTER/{epoch}/master.csv`
2. **Trigger**: Cloud Function automatically triggers on file creation
3. **Process**: 
   - Reads the CSV file
   - Normalizes frequency values (handles mixed cases and compound frequencies)
   - Segregates rows by frequency
4. **Output**: Creates separate CSV files in `INS/{frequency}/{epoch}/data.csv`

## 📊 Supported Frequencies

The function normalizes various frequency formats:

| Input Format | Normalized Output |
|-------------|-------------------|
| Semi-annual, semi-annual | `semi_annual` |
| Monthly, monthly | `monthly` |
| Quarterly, quarterly | `quarterly` |
| Annual, annual | `annual` |
| Weekly, weekly | `weekly` |
| Bi-weekly, bi-weekly, biweekly | `bi_weekly` |
| Annual + Event-driven | `annual` |
| Monthly + Event-driven | `monthly` |
| Quarterly (official reset) | `quarterly` |
| Monthly during Apr–Aug | `monthly` |
| Bi-weekly (light sweep) | `bi_weekly` |

## 🛠️ Prerequisites

1. **Google Cloud Project** with billing enabled
2. **gcloud CLI** installed and configured
   ```bash
   # Install gcloud CLI
   # Visit: https://cloud.google.com/sdk/docs/install
   
   # Authenticate
   gcloud auth login
   
   # Set project
   gcloud config set project YOUR_PROJECT_ID
   ```

3. **Enable Required APIs**:
   ```bash
   gcloud services enable cloudfunctions.googleapis.com
   gcloud services enable cloudbuild.googleapis.com
   gcloud services enable storage.googleapis.com
   ```

4. **GCS Bucket**: Ensure `gs://global-scraper` bucket exists
   ```bash
   # Check if bucket exists
   gsutil ls gs://global-scraper
   
   # Create if it doesn't exist
   gsutil mb -p YOUR_PROJECT_ID gs://global-scraper
   ```

## 📦 Deployment

### Option 1: Using the Deployment Script

```bash
# Make script executable (if not already)
chmod +x deploy.sh

# Run deployment
./deploy.sh
```

### Option 2: Manual Deployment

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

**Configuration Options**:
- `--region`: Change to your preferred region (e.g., `asia-south1` for Mumbai)
- `--memory`: Adjust based on file size (256MB, 512MB, 1GB, etc.)
- `--timeout`: Maximum execution time (default 540s = 9 minutes)

## 🧪 Testing

### 1. Upload Test File

```bash
# Get current epoch time
EPOCH=$(date +%s)
echo "Using epoch: $EPOCH"

# Upload your CSV file
gsutil cp your_master_file.csv gs://global-scraper/personal_finance/MASTER/$EPOCH/master.csv
```

### 2. Monitor Function Execution

```bash
# View real-time logs
gcloud functions logs read process-master-csv --region=us-central1 --gen2 --limit=50

# Follow logs in real-time
gcloud functions logs read process-master-csv --region=us-central1 --gen2 --limit=50 --follow
```

### 3. Verify Output

```bash
# List all output files
gsutil ls -r gs://global-scraper/personal_finance/INS/

# View specific frequency output
gsutil cat gs://global-scraper/personal_finance/INS/monthly/$EPOCH/data.csv

# Download all outputs for inspection
gsutil -m cp -r gs://global-scraper/personal_finance/INS/$EPOCH/ ./output/
```

## 📋 Expected Output

After uploading a master CSV with 371 rows (as in the provided sample), you should see:

```
✓ Uploaded 186 rows to gs://global-scraper/personal_finance/INS/semi_annual/{epoch}/data.csv
✓ Uploaded 82 rows to gs://global-scraper/personal_finance/INS/quarterly/{epoch}/data.csv
✓ Uploaded 65 rows to gs://global-scraper/personal_finance/INS/monthly/{epoch}/data.csv
✓ Uploaded 16 rows to gs://global-scraper/personal_finance/INS/annual/{epoch}/data.csv
✓ Uploaded 13 rows to gs://global-scraper/personal_finance/INS/bi_weekly/{epoch}/data.csv
✓ Uploaded 2 rows to gs://global-scraper/personal_finance/INS/weekly/{epoch}/data.csv
```

## 🐛 Troubleshooting

### Function doesn't trigger
```bash
# Check function status
gcloud functions describe process-master-csv --region=us-central1 --gen2

# Check if trigger is properly configured
gcloud functions describe process-master-csv --region=us-central1 --gen2 --format="value(eventTrigger)"
```

### Permission errors
```bash
# Grant Cloud Functions service account access to bucket
PROJECT_ID=$(gcloud config get-value project)
PROJECT_NUMBER=$(gcloud projects describe $PROJECT_ID --format="value(projectNumber)")

gsutil iam ch serviceAccount:$PROJECT_NUMBER-compute@developer.gserviceaccount.com:objectAdmin gs://global-scraper
```

### View detailed error logs
```bash
# Get full error details
gcloud functions logs read process-master-csv \
    --region=us-central1 \
    --gen2 \
    --limit=100 \
    --format="table(LEVEL, TIME, LOG)"
```

### Test locally (without deploying)
```bash
# Install dependencies
pip install -r requirements.txt

# Set up local credentials
export GOOGLE_APPLICATION_CREDENTIALS="path/to/your/service-account-key.json"

# Run test (requires manual code modification for local testing)
python main.py
```

## 🔒 Security Considerations

1. **Service Account Permissions**: The Cloud Function runs with the default compute service account. Ensure it has only necessary permissions.

2. **Bucket Access**: Restrict bucket access to authorized users only:
   ```bash
   gsutil iam ch -d allUsers:objectViewer gs://global-scraper
   ```

3. **IAM Best Practices**: Use principle of least privilege for all service accounts.

## 💰 Cost Estimation

Based on typical usage:
- **Cloud Functions**: ~$0.40 per million invocations
- **Cloud Storage**: $0.020 per GB/month (Standard storage)
- **Data Transfer**: Minimal (within same region)

**Example**: Processing 100 files/month with ~50KB each:
- Function invocations: $0.00004 (100 × $0.40/million)
- Storage: ~$0.001 (5MB × $0.020/GB)
- **Total**: ~$0.001/month

## 📞 Support

For issues or questions:
1. Check function logs: `gcloud functions logs read process-master-csv --region=us-central1 --gen2`
2. Review GCP quotas: https://console.cloud.google.com/iam-admin/quotas
3. Check billing: https://console.cloud.google.com/billing

## 📝 File Structure

```
.
├── main.py              # Main Cloud Function code
├── requirements.txt     # Python dependencies
├── deploy.sh           # Deployment script
└── README.md           # This file
```

## 🔄 Updates and Maintenance

To update the function:
```bash
# Make changes to main.py
# Re-run deployment
./deploy.sh
```

To delete the function:
```bash
gcloud functions delete process-master-csv --region=us-central1 --gen2
```

## ✅ Validation

The function validates:
- ✓ File is uploaded to MASTER folder
- ✓ File has .csv extension
- ✓ CSV contains frequency column
- ✓ Epoch can be extracted from path
- ✓ All rows are properly categorized

## 🎯 Success Criteria

After deployment, the system should:
1. ✅ Automatically detect new files in MASTER folder
2. ✅ Extract epoch from folder path
3. ✅ Normalize all frequency variants
4. ✅ Create segregated files in INS subfolders
5. ✅ Maintain original CSV structure (all columns intact)
6. ✅ Log detailed processing information

---

**Version**: 1.0  
**Last Updated**: 2024  
**Python Runtime**: 3.11  
**GCP Generation**: 2nd Gen Cloud Functions
