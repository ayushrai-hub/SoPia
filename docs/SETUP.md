# Setup Guide - Police SOP Audit System

## Prerequisites

- Python 3.9+
- Node.js 18+
- Git
- 4GB RAM minimum (8GB recommended)

## Backend Setup

### 1. Create Virtual Environment
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

Note: First run will download sentence-transformers model (~400MB)

### 3. Configure Environment
```bash
cp .env.example .env
```

Edit `.env`:
```
DATABASE_URL=sqlite:///./police_audit.db
EXTRACTION_API_KEY=your_openai_or_anthropic_key
SECRET_KEY=your-secret-key-here
```

### 4. Initialize Database
```bash
python -c "from app.models.database import init_db; init_db()"
```

### 5. Load Sample SOP
```bash
python -c "
import json
from app.models.database import init_db, get_session, SOPStep
engine = init_db()
db = get_session(engine)
with open('sample_sop.json') as f:
    steps = json.load(f)
    for step in steps:
        db.add(SOPStep(**step))
    db.commit()
print('SOP steps loaded')
"
```

### 6. Run Server
```bash
python main.py
```

Server runs at `http://localhost:8000`

API docs at `http://localhost:8000/docs`

## Frontend Setup

### 1. Install Dependencies
```bash
cd frontend
npm install
```

### 2. Run Development Server
```bash
npm run dev
```

Frontend runs at `http://localhost:5173`

## Testing

### Run Backend Tests
```bash
cd backend
pytest tests/ -v
```

### Test with Sample FIR
```bash
curl -X POST "http://localhost:8000/api/v1/cases/upload" \
  -H "accept: application/json" \
  -F "file=@tests/sample_firs/fir_sample_1.txt"

# Process the case
curl -X POST "http://localhost:8000/api/v1/cases/{case_id}/process"

# Get report
curl "http://localhost:8000/api/v1/cases/{case_id}/report"
```

## Configuration

### SOP Thresholds
Edit thresholds in database:
```sql
UPDATE sop_steps 
SET done_threshold = 0.80, partial_threshold = 0.60 
WHERE step_id = 'OF-01';
```

### Adding New SOP Steps
1. Add entry to `sop_steps` table
2. Ensure `embedding_phrases` covers variations
3. Set appropriate thresholds
4. Add `gap_message` and `suggestion`

## Troubleshooting

### Model Download Issues
If sentence-transformers fails to download:
```python
from sentence_transformers import SentenceTransformer
model = SentenceTransformer('paraphrase-multilingual-MiniLM-L12-v2')
```

### Database Locked (SQLite)
Use PostgreSQL for concurrent access:
```
DATABASE_URL=postgresql://user:pass@localhost/police_audit
```

### LLM API Errors
- Check API key in `.env`
- Verify internet connectivity
- Check API rate limits

## Production Deployment

### Using Docker
```bash
docker-compose up --build
```

### Environment Variables
```
DEBUG=false
DATABASE_URL=postgresql://...  
EXTRACTION_API_KEY=sk-...
SECRET_KEY=strong-random-key
AUDIT_LOG_ENCRYPTION=true
```

### Security Checklist
- [ ] Change default SECRET_KEY
- [ ] Enable HTTPS
- [ ] Configure firewall rules
- [ ] Set up log rotation
- [ ] Enable database backups
- [ ] Configure monitoring
