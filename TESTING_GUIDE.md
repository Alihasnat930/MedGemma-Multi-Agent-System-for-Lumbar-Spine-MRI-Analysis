# Quick Start: Testing the Integrated System

## Step 1: Start the Backend Server

Open a terminal and run:

```bash
cd "d:\FPY Project\FPY Project\backend"
call myenv\Scripts\activate.bat
uvicorn main:app --host 0.0.0.0 --port 8001 --reload
```

You should see:
```
INFO:     Application startup complete.
INFO:     Uvicorn running on http://0.0.0.0:8001
```

## Step 2: Start the Streamlit Dashboard

Open a **new terminal** and run:

```bash
cd "d:\FPY Project\FPY Project\backend"
call myenv\Scripts\activate.bat
streamlit run Dashboard.py --server.port 8501
```

The dashboard will open at: http://localhost:8501

## Step 3: Test All Three Modes

### Mode 1: CNN Only (Original System)
1. Login with your credentials
2. Upload an MRI scan image
3. Select **"CNN Only"** mode
4. Click **"Start Analysis"**
5. ✅ Should see traditional severity classifications

### Mode 2: Hybrid (CNN + Agents)
1. Upload an MRI scan
2. Select **"Hybrid (CNN + Agents)"** mode
3. Click **"Start Analysis"**
4. ✅ Should see:
   - CNN classifications
   - MedGemma enhanced analysis
   - Safety validation score
   - Synthetic report

### Mode 3: Agentic Workflow (Pure Agents)
1. Upload an MRI scan (used for metadata only)
2. Select **"Agentic Workflow"** mode
3. Click **"Start Analysis"**
4. ✅ Should see:
   - Full MedGemma report
   - Safety validation
   - Findings count
   - Urgency level
   - Execution time

## What to Look For

### Successful Integration Indicators:

✅ **Backend starts without errors**
- No import errors
- No module not found errors
- Agents load successfully

✅ **Dashboard shows 3 mode options**
- CNN Only
- Agentic Workflow  
- Hybrid (CNN + Agents)

✅ **All modes complete successfully**
- Progress bar reaches 100%
- Results display
- No error messages

✅ **Safety scores appear** (for Agentic/Hybrid)
- Score between 0.00-1.00
- Pass/Fail status
- Issue count

✅ **Reports can be saved**
- Save button works
- Reports appear in "My Reports"

## Expected Behavior by Mode

### CNN Mode
**Fast:** ~1-2 seconds
**Output:** 
- 5 severity classifications
- Text summary
- History and technique

### Agentic Mode
**Slower:** ~5-10 seconds (due to multi-agent processing)
**Output:**
- Professional radiology report
- Findings by spinal level
- Severity assessments with reasoning
- Safety validation
- Management recommendations

### Hybrid Mode
**Medium:** ~3-5 seconds
**Output:**
- CNN classifications (quick snapshot)
- Enhanced MedGemma analysis (detailed reasoning)
- Synthetic report showing CNN→Text conversion
- Safety validation

## Testing with Different Inputs

### Test Case 1: Normal MRI
- Should result in mostly "Normal/Mild" grades
- Low urgency
- High safety scores

### Test Case 2: Moderate Findings
- Mixed severity grades
- Routine referral urgency
- Good safety scores

### Test Case 3: Severe Findings
- High severity grades
- Urgent/semi-urgent urgency
- May have red flags

## Troubleshooting

### Backend Won't Start
```
Error: No module named 'agents'
```
**Fix:** Agents folder is in backend/, should auto-import

### Dashboard Error
```
Connection refused
```
**Fix:** Make sure backend is running on port 8001

### Analysis Fails
```
500 Internal Server Error
```
**Fix:** Check backend terminal for detailed error

### Safety Score Not Showing
**Fix:** Only appears in Agentic/Hybrid modes, not CNN mode

## Performance Notes

- **CNN Mode:** Fastest, uses GPU if available
- **Agentic Mode:** Slower, pure reasoning workflow
- **Hybrid Mode:** Balanced, best of both

## API Testing (Optional)

Test endpoints directly:

### Healthcheck
```bash
curl http://localhost:8001/health
```

### Login (get token first)
```bash
curl -X POST http://localhost:8001/token \
  -d "username=yourusername&password=yourpassword"
```

### Test Agentic Endpoint
```bash
curl -X POST http://localhost:8001/analyze-agentic \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"report_text": "L4-L5: Moderate left foraminal stenosis"}'
```

## Success Checklist

- [ ] Backend starts on port 8001
- [ ] Dashboard opens on port 8501
- [ ] Can see 3 analysis modes
- [ ] CNN mode works
- [ ] Hybrid mode works
- [ ] Agentic mode works
- [ ] Safety scores display
- [ ] Can save reports
- [ ] Reports appear in "My Reports"
- [ ] No console errors

## Demo Flow for Competition

1. **Show CNN Mode** → "Traditional AI classification"
2. **Show Agentic Mode** → "Multi-agent reasoning with transparency"
3. **Show Hybrid Mode** → "Best of both: speed + reasoning"
4. **Compare outputs** → Side-by-side analysis
5. **Highlight safety** → Validation scores, red flags
6. **Show explainability** → Step-by-step reasoning traces

Perfect for a 3-minute demo! 🎬

## Next Steps

1. ✅ Test all three modes
2. ✅ Compare output quality
3. ✅ Take screenshots for documentation
4. ✅ Prepare demo script
5. ✅ Record demo video
6. ✅ Write competition writeup

Your integrated system is ready! 🚀
