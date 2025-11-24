# Deployment Checklist

Use this checklist to ensure successful deployment and operation.

## Pre-Deployment ✓

### Google Cloud Setup
- [ ] GCP Project created
- [ ] Billing enabled
- [ ] gcloud CLI installed
- [ ] Authenticated: `gcloud auth login`
- [ ] Project set: `gcloud config set project YOUR_PROJECT_ID`

### Required APIs
```bash
gcloud services enable cloudfunctions.googleapis.com
gcloud services enable cloudbuild.googleapis.com
gcloud services enable storage.googleapis.com
```
- [ ] Cloud Functions API enabled
- [ ] Cloud Build API enabled
- [ ] Cloud Storage API enabled

### Storage Bucket
```bash
gsutil ls gs://global-scraper
```
- [ ] Bucket `gs://global-scraper` exists
- [ ] Bucket is accessible

### Local Testing (Optional but Recommended)
```bash
python test_standalone.py
```
- [ ] All tests passed
- [ ] Frequency normalization validated
- [ ] CSV structure verified

## Deployment ✓

### Deploy Function
```bash
./deploy.sh
```
**OR**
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

- [ ] Deployment initiated
- [ ] Deployment successful (check for "SUCCESS" message)
- [ ] No errors in deployment output

### Verify Deployment
```bash
gcloud functions describe process-master-csv --region=us-central1 --gen2
```
- [ ] Function status: ACTIVE
- [ ] Trigger type: STORAGE
- [ ] Trigger bucket: global-scraper

## Post-Deployment Testing ✓

### Upload Test File
```bash
EPOCH=$(date +%s)
echo "Test epoch: $EPOCH"
gsutil cp /path/to/your/master.csv gs://global-scraper/personal_finance/MASTER/$EPOCH/master.csv
```
- [ ] File uploaded successfully
- [ ] File path follows format: `MASTER/{epoch}/master.csv`

### Monitor Execution
```bash
gcloud functions logs read process-master-csv --region=us-central1 --gen2 --follow
```
- [ ] Function triggered automatically
- [ ] No errors in logs
- [ ] Processing completed message appears
- [ ] "SUCCESS: File processed successfully" message

### Verify Output Files
```bash
gsutil ls -r gs://global-scraper/personal_finance/INS/
```
**Expected output:**
- [ ] `INS/semi_annual/{epoch}/data.csv` created
- [ ] `INS/quarterly/{epoch}/data.csv` created
- [ ] `INS/monthly/{epoch}/data.csv` created
- [ ] `INS/annual/{epoch}/data.csv` created
- [ ] `INS/bi_weekly/{epoch}/data.csv` created
- [ ] `INS/weekly/{epoch}/data.csv` created

### Validate Output Content
```bash
# Download and check one file
gsutil cat gs://global-scraper/personal_finance/INS/monthly/$EPOCH/data.csv | head -5
```
- [ ] CSV headers present
- [ ] Data rows present
- [ ] All original columns preserved
- [ ] Row counts match expectations

### Row Count Validation
```bash
# Count rows in original
gsutil cat gs://global-scraper/personal_finance/MASTER/$EPOCH/master.csv | wc -l

# Sum rows in all outputs (should match)
for freq in semi_annual quarterly monthly annual bi_weekly weekly; do
    gsutil cat gs://global-scraper/personal_finance/INS/$freq/$EPOCH/data.csv | wc -l
done
```
- [ ] Total output rows = Input rows
- [ ] No rows lost during segregation

## Troubleshooting Checklist ✓

### If Function Doesn't Trigger
```bash
# Check trigger configuration
gcloud functions describe process-master-csv --region=us-central1 --gen2 --format="value(eventTrigger)"
```
- [ ] Trigger configured correctly
- [ ] Bucket name matches
- [ ] Event type is correct

### If Permission Errors Occur
```bash
# Grant service account access
PROJECT_NUMBER=$(gcloud projects describe $(gcloud config get-value project) --format="value(projectNumber)")
gsutil iam ch serviceAccount:$PROJECT_NUMBER-compute@developer.gserviceaccount.com:objectAdmin gs://global-scraper
```
- [ ] Service account has bucket access
- [ ] Permissions verified

### If Processing Fails
```bash
# View detailed logs
gcloud functions logs read process-master-csv --region=us-central1 --gen2 --limit=100
```
- [ ] Error messages identified
- [ ] CSV format correct
- [ ] Frequency column present
- [ ] Epoch extracted correctly

## Production Readiness ✓

### Monitoring Setup
- [ ] Log alerts configured (optional)
- [ ] Monitoring dashboard created (optional)
- [ ] Error notifications set up (optional)

### Documentation
- [ ] Team briefed on system
- [ ] Upload procedures documented
- [ ] Troubleshooting guide accessible

### Performance
- [ ] Function memory adequate (512MB)
- [ ] Timeout sufficient (540s)
- [ ] Cold start acceptable

### Cost Monitoring
- [ ] Billing alerts configured
- [ ] Cost estimates reviewed
- [ ] Usage quotas understood

## Ongoing Operations ✓

### Regular Tasks
- [ ] Monitor function logs periodically
- [ ] Verify output file creation
- [ ] Check for any errors or warnings
- [ ] Review bucket usage

### Monthly Review
- [ ] Check processing stats
- [ ] Review costs
- [ ] Validate data quality
- [ ] Update documentation if needed

## Quick Reference Commands

```bash
# View logs
gcloud functions logs read process-master-csv --region=us-central1 --gen2 --limit=50

# Check status
gcloud functions describe process-master-csv --region=us-central1 --gen2

# List outputs
gsutil ls -r gs://global-scraper/personal_finance/INS/

# Upload file
EPOCH=$(date +%s)
gsutil cp file.csv gs://global-scraper/personal_finance/MASTER/$EPOCH/master.csv

# Download output
gsutil cp gs://global-scraper/personal_finance/INS/monthly/$EPOCH/data.csv .

# Update function
./deploy.sh

# Delete function
gcloud functions delete process-master-csv --region=us-central1 --gen2
```

## Success Criteria Summary

✅ **Deployment Success** = All deployment steps completed without errors  
✅ **Function Active** = Status shows ACTIVE in Cloud Console  
✅ **Auto-Trigger Works** = Function executes on file upload  
✅ **Output Created** = All 6 frequency files generated  
✅ **Data Validated** = Row counts match, no data loss  
✅ **Logs Clean** = No errors in function logs  

---

## Current Status: [ ]

**Date:** __________  
**Deployed By:** __________  
**Notes:** __________

---

## Sign-Off

- [ ] Pre-deployment checks completed
- [ ] Deployment successful
- [ ] Post-deployment testing passed
- [ ] Documentation reviewed
- [ ] System ready for production

**Approved By:** __________  
**Date:** __________

---

**Version:** 1.0  
**Last Updated:** 2024
