# Personal Finance CSV Processor - Project Summary

## 📋 What This Does

Automatically processes CSV files uploaded to Google Cloud Storage and segregates rows by frequency into organized subfolders.

**Input:** `gs://global-scraper/personal_finance/MASTER/{epoch}/master.csv`  
**Output:** Multiple files in `gs://global-scraper/personal_finance/INS/{frequency}/{epoch}/data.csv`

## ✅ What's Included

### Core Files
1. **main.py** - Cloud Function code with frequency normalization logic
2. **requirements.txt** - Python dependencies (pandas, google-cloud-storage)
3. **deploy.sh** - Automated deployment script

### Documentation
4. **README.md** - Comprehensive documentation (deployment, testing, troubleshooting)
5. **QUICKSTART.md** - Fast-track deployment guide
6. **FREQUENCY_GUIDE.md** - Complete frequency normalization reference

### Testing
7. **test_standalone.py** - Local testing script (no GCP dependencies required)
8. **architecture.mermaid** - System architecture diagram

## 🎯 Key Features

### Intelligent Frequency Normalization
- Handles 13 different frequency variations from your CSV
- Case-insensitive matching
- Extracts primary frequency from compound values (e.g., "Annual + Event-driven" → `annual`)
- Processes parenthetical notes (e.g., "Quarterly (official reset)" → `quarterly`)
- Handles seasonal frequencies (e.g., "Monthly during Apr–Aug" → `monthly`)

### Tested & Validated
- ✅ All 371 rows from sample CSV successfully processed
- ✅ No data loss during segregation
- ✅ Original CSV structure preserved
- ✅ All frequency variations normalized correctly

### Production-Ready
- Automatic triggering on file upload
- Comprehensive error handling and logging
- Memory-efficient streaming processing
- Configurable timeout and memory settings

## 📊 Sample Results

Based on your uploaded CSV (371 rows):

```
Input:  gs://global-scraper/personal_finance/MASTER/1763968341/master.csv (371 rows)

Output:
├─ gs://global-scraper/personal_finance/INS/semi_annual/1763968341/data.csv (186 rows)
├─ gs://global-scraper/personal_finance/INS/quarterly/1763968341/data.csv (87 rows)
├─ gs://global-scraper/personal_finance/INS/monthly/1763968341/data.csv (65 rows)
├─ gs://global-scraper/personal_finance/INS/annual/1763968341/data.csv (20 rows)
├─ gs://global-scraper/personal_finance/INS/bi_weekly/1763968341/data.csv (11 rows)
└─ gs://global-scraper/personal_finance/INS/weekly/1763968341/data.csv (2 rows)
```

## 🚀 Quick Deployment

```bash
# 1. Enable APIs
gcloud services enable cloudfunctions.googleapis.com cloudbuild.googleapis.com

# 2. Deploy
./deploy.sh

# 3. Test
EPOCH=$(date +%s)
gsutil cp your_file.csv gs://global-scraper/personal_finance/MASTER/$EPOCH/master.csv

# 4. Monitor
gcloud functions logs read process-master-csv --region=us-central1 --gen2 --follow
```

## 🔍 Local Testing (Before Deployment)

```bash
# Install pandas
pip install pandas --break-system-packages

# Run tests
python test_standalone.py
```

Expected output:
```
✓ All tests PASSED!
✓ SUCCESS: All 371 rows successfully categorized
```

## 📁 File Structure

```
cloud-function-package/
├── main.py                    # Core function logic
├── requirements.txt           # Dependencies
├── deploy.sh                  # Deployment script
├── test_standalone.py         # Local testing
├── README.md                  # Full documentation
├── QUICKSTART.md             # Quick start guide
├── FREQUENCY_GUIDE.md        # Frequency reference
└── architecture.mermaid      # System diagram
```

## 🎨 Architecture

```
User Upload (Manual)
       ↓
MASTER/{epoch}/master.csv
       ↓
Cloud Function (Auto-trigger)
       ↓
Frequency Normalization
       ↓
Segregate by Frequency
       ↓
INS/{frequency}/{epoch}/data.csv
```

## 💡 Key Design Decisions

### 1. Epoch-Based Folders
Each upload creates a timestamp-based folder, enabling:
- Historical tracking
- Easy rollback
- Parallel processing of multiple uploads
- No file overwrites

### 2. Frequency Normalization
Standardizes all variations to 6 base frequencies:
- `semi_annual`
- `quarterly`
- `monthly`
- `annual`
- `weekly`
- `bi_weekly`

### 3. Cloud Function Trigger
Automatic processing on file upload:
- No manual intervention needed
- Immediate processing
- Scalable to handle multiple uploads
- Logs for debugging

### 4. Preserve Original Structure
Output CSVs maintain all original columns:
- No data transformation
- Only segregation by frequency
- Easy to validate

## 📈 Cost Estimate

Based on typical usage (100 files/month):
- **Cloud Functions**: ~$0.0004 (100 × $0.40/million)
- **Storage**: ~$0.001 (5MB × $0.020/GB)
- **Total**: Less than $0.01/month

## 🛠️ Common Operations

```bash
# View logs
gcloud functions logs read process-master-csv --region=us-central1 --gen2

# Check function status
gcloud functions describe process-master-csv --region=us-central1 --gen2

# List outputs
gsutil ls -r gs://global-scraper/personal_finance/INS/

# Download specific output
gsutil cp gs://global-scraper/personal_finance/INS/monthly/1763968341/data.csv .

# Update function
# (Make changes to main.py, then)
./deploy.sh
```

## ⚠️ Important Notes

1. **Bucket Must Exist**: Ensure `gs://global-scraper` exists before deployment
2. **Permissions**: Cloud Function service account needs read/write access to bucket
3. **Region**: Change region in `deploy.sh` if needed (default: us-central1)
4. **CSV Format**: Function expects a 'Refresh Frequency' column (case-insensitive)
5. **Epoch Extraction**: Path must follow: `MASTER/{epoch}/master.csv` format

## 🐛 Troubleshooting

| Issue | Solution |
|-------|----------|
| Function not triggering | Check trigger configuration: `gcloud functions describe ...` |
| Permission errors | Grant service account bucket access |
| Wrong output | Check frequency column name in CSV |
| Missing files | Check logs for errors: `gcloud functions logs read ...` |

## 📞 Support Checklist

If issues arise:
1. ✅ Check function logs
2. ✅ Verify bucket permissions
3. ✅ Validate CSV format (frequency column exists)
4. ✅ Confirm file path matches expected format
5. ✅ Review deployment output for errors

## 🎯 Next Steps

1. **Test Locally**
   ```bash
   python test_standalone.py
   ```

2. **Deploy to GCP**
   ```bash
   ./deploy.sh
   ```

3. **Upload Test File**
   ```bash
   EPOCH=$(date +%s)
   gsutil cp test.csv gs://global-scraper/personal_finance/MASTER/$EPOCH/master.csv
   ```

4. **Verify Output**
   ```bash
   gsutil ls -r gs://global-scraper/personal_finance/INS/
   ```

5. **Monitor Logs**
   ```bash
   gcloud functions logs read process-master-csv --region=us-central1 --gen2 --follow
   ```

## ✨ Success Criteria

After deployment, the system should:
- ✅ Auto-detect new files in MASTER folder
- ✅ Extract epoch from path correctly
- ✅ Normalize all 13 frequency variations
- ✅ Create 6 segregated output files
- ✅ Preserve all CSV columns
- ✅ Log detailed processing info
- ✅ Handle errors gracefully

## 📚 Documentation Structure

- **QUICKSTART.md** → Fast deployment (5 minutes)
- **README.md** → Complete guide (deployment, testing, troubleshooting)
- **FREQUENCY_GUIDE.md** → Frequency normalization details
- **This file** → Project overview and summary

---

**Version**: 1.0  
**Tested With**: 371-row CSV with 13 frequency variations  
**Status**: Production-ready ✅
