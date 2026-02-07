# Hugging Face MedGemma Setup Guide

## 🏆 BEST FOR COMPETITION

Using Hugging Face gives you access to the **actual MedGemma model** (`google/medgemma-1.5-4b-it`), not just Gemini API.

**Why Hugging Face is better:**
- ✅ **Actual MedGemma model** - the real HAI-DEF model
- ✅ **Multimodal** - can process MRI images directly
- ✅ **Open-weight** - runs locally or in cloud
- ✅ **Competition-aligned** - judges can verify model identity
- ✅ **No API rate limits** - once downloaded, runs offline

---

## Step 1: Create Hugging Face Account

1. Visit: https://huggingface.co/join
2. Sign up with email or GitHub
3. Verify your email

---

## Step 2: Create Access Token

1. Go to: https://huggingface.co/settings/tokens
2. Click **"New token"**
3. Name it: `medgemma-fpy-project`
4. Type: **"Read"** (sufficient for model access)
5. Click **"Generate a token"**
6. **Copy the token** (starts with `hf_...`)

---

## Step 3: Accept Model License

MedGemma requires accepting the terms:

1. Visit: https://huggingface.co/google/medgemma-1.5-4b-it
2. Scroll to **"License"** section
3. Click **"Accept license"**
4. Read and accept the terms

**Important:** Without this, model download will fail!

---

## Step 4: Configure Your Project

### Option A: Environment Variable (Recommended)

Edit `backend\.env`:

```env
HUGGINGFACE_TOKEN=hf_YourActualTokenHere
MEDGEMMA_PROVIDER=huggingface
MEDGEMMA_MODEL=google/medgemma-1.5-4b-it
MEDGEMMA_USE_REAL_API=true
```

### Option B: CLI Login (Alternative)

```bash
cd backend
pip install huggingface_hub
huggingface-cli login
# Paste your token when prompted
```

---

## Step 5: Install Dependencies

```bash
cd backend
call myenv\Scripts\activate.bat
pip install -r requirements.txt
```

**What gets installed:**
- `transformers` - Hugging Face models
- `torch` - PyTorch framework
- `accelerate` - Fast loading
- `huggingface_hub` - Authentication

**Installation time:** ~5-10 minutes (downloads ~2GB)

---

## Step 6: Download MedGemma Model

**First run will download the model (~4GB):**

```bash
cd backend
python -c "from agents.medgemma_reasoner import MedGemmaReasoner; MedGemmaReasoner()"
```

**Expected output:**
```
Downloading (…)lve/main/config.json: 100%|████| 1.2k/1.2k
Downloading model.safetensors: 100%|████████| 4.1G/4.1G
✅ MedGemma initialized: google/medgemma-1.5-4b-it on GPU (Hugging Face)
   Using ACTUAL MedGemma model - COMPETITION READY! 🏆
```

**Download location:** `~/.cache/huggingface/hub/`

**Note:** 
- First run: 10-20 minutes (download + load)
- Subsequent runs: 30-60 seconds (load only)
- GPU recommended but CPU works (slower)

---

## Step 7: Verify Setup

### Test 1: Configuration Check

```bash
python -c "from agents.config import Config; import json; print(json.dumps(Config.validate_config(), indent=2))"
```

**Expected:**
```json
{
  "medgemma_enabled": true,
  "provider": "huggingface",
  "model": "google/medgemma-1.5-4b-it",
  "huggingface_token_configured": true,
  "ready": true
}
```

### Test 2: Model Loading

```bash
python -c "from agents.medgemma_reasoner import MedGemmaReasoner; r = MedGemmaReasoner()"
```

**Expected:**
```
✅ MedGemma initialized: google/medgemma-1.5-4b-it on GPU (Hugging Face)
   Using ACTUAL MedGemma model - COMPETITION READY! 🏆
```

### Test 3: Full Workflow

```bash
cd agents
python main.py --case 1
```

**Expected:**
```
[Step 3] MedGemma Reasoner: 3.245s  ← First inference
```

**Timing guide:**
- GPU: 1-5 seconds per inference
- CPU: 10-30 seconds per inference
- Simulation: <0.01 seconds (means it's not working!)

---

## Step 8: Run the Project

```bash
cd backend
.\run.bat
```

**Startup time:**
- TensorFlow loads: ~10 seconds
- MedGemma loads: ~30-60 seconds (GPU) or 2-5 minutes (CPU)
- **Total:** ~1 minute (first time)

**In Dashboard:**
1. Login
2. Upload MRI scan
3. Select **"Agentic Workflow"** mode
4. Click "Start Analysis"
5. Wait ~5-10 seconds for MedGemma reasoning
6. View results with actual AI reasoning

---

## Troubleshooting

### Error: "Token is required"

**Cause:** No Hugging Face token found

**Solution:**
```bash
huggingface-cli login
# Or add HUGGINGFACE_TOKEN to .env
```

### Error: "You need to accept the license"

**Cause:** MedGemma license not accepted

**Solution:**
1. Visit: https://huggingface.co/google/medgemma-1.5-4b-it
2. Click "Accept license"
3. Try again

### Error: "CUDA out of memory"

**Cause:** GPU RAM insufficient (model needs ~8GB)

**Solution 1 - Use CPU:**
```env
# Model will auto-detect CPU and use it
# Just slower (10-30s instead of 1-5s)
```

**Solution 2 - Use smaller model:**
```env
# Coming soon: medgemma-1.5-2b-it (smaller, faster)
```

### Model download is slow

**Normal:** 4GB model takes 5-20 minutes depending on internet speed

**Tip:** Download happens once, then cached locally

### Model loading is slow

**First load:** 30-60 seconds (GPU) or 2-5 minutes (CPU)
**Subsequent loads:** ~10 seconds (model stays in memory)

---

## Hardware Requirements

### Minimum (CPU only):
- RAM: 16GB
- Storage: 10GB free
- Inference: 10-30 seconds

### Recommended (GPU):
- GPU: NVIDIA with 8GB+ VRAM (RTX 3060+)
- RAM: 16GB
- Storage: 10GB free
- Inference: 1-5 seconds

### Cloud Options:
- Google Colab (free GPU)
- AWS SageMaker
- Azure ML
- Hugging Face Inference API

---

## Provider Comparison

| Feature | Hugging Face | Google API |
|---------|--------------|------------|
| **Model** | Actual MedGemma | Gemini (similar) |
| **Competition** | ✅ Best choice | ⚠️ Alternative |
| **Setup** | Complex (model download) | Easy (just API key) |
| **Speed** | 1-30s (hardware dependent) | 1-3s (cloud) |
| **Cost** | Free (local) | Free tier limited |
| **Offline** | ✅ Yes (after download) | ❌ No |
| **Images** | ✅ Direct support | Limited |
| **Verification** | ✅ Easy to verify model | ⚠️ Judges can't verify |

**Recommendation for competition:** Use Hugging Face

---

## Competition Checklist

- [ ] Hugging Face account created
- [ ] Token generated and copied
- [ ] License accepted for medgemma-1.5-4b-it
- [ ] Token added to `.env` file
- [ ] `MEDGEMMA_PROVIDER=huggingface` in `.env`
- [ ] Dependencies installed (`pip install -r requirements.txt`)
- [ ] Model downloaded (~4GB, first run)
- [ ] Verification tests pass
- [ ] Full workflow runs successfully
- [ ] Console shows "COMPETITION READY! 🏆"
- [ ] Demo video recorded showing actual model usage
- [ ] Can demonstrate model identity to judges

---

## Proof of MedGemma Usage

**For judges/reviewers:**

### 1. Model Identity
```python
from agents.medgemma_reasoner import MedGemmaReasoner
reasoner = MedGemmaReasoner()
print(reasoner.model_name)
# Output: google/medgemma-1.5-4b-it ✅
```

### 2. Provider Verification
```python
from agents.config import Config
print(Config.validate_config())
# Shows: "provider": "huggingface", "model": "google/medgemma-1.5-4b-it"
```

### 3. Runtime Evidence
- Console shows: "Using ACTUAL MedGemma model - COMPETITION READY! 🏆"
- Inference takes 1-30 seconds (real model, not simulation)
- Model files visible in cache: `~/.cache/huggingface/hub/models--google--medgemma-1.5-4b-it`

### 4. Code Evidence
- See [medgemma_reasoner.py#L90-120](backend/agents/medgemma_reasoner.py#L90-L120)
- Method: `_init_huggingface()`
- Uses: `pipeline("image-text-to-text", model="google/medgemma-1.5-4b-it")`

---

## Alternative: Quick Start with Google API

If you need faster setup for testing:

```env
MEDGEMMA_PROVIDER=google
MEDGEMMA_MODEL=gemini-1.5-flash
GOOGLE_API_KEY=your_google_api_key
```

**Switch to Hugging Face before final submission!**

---

## Support Resources

- **Hugging Face Hub:** https://huggingface.co
- **MedGemma Model Card:** https://huggingface.co/google/medgemma-1.5-4b-it
- **Transformers Docs:** https://huggingface.co/docs/transformers
- **Token Management:** https://huggingface.co/settings/tokens
- **License Info:** https://huggingface.co/google/medgemma-1.5-4b-it#license

---

**You're now using the ACTUAL MedGemma model!** 🏆

This is the best setup for the MedGemma Impact Challenge.
