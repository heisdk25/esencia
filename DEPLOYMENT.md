# Deployment Guide

## Free Tier Deployment Options

### 1. Backend Deployment (Flask)

#### Option A: Railway.app (Recommended - Free Tier)
```bash
# Install Railway CLI
npm install -g @railway/cli

# Login and init
railway login
railway init

# Add environment variables in Railway dashboard
GOOGLE_API_KEY=your-key
SARVAM_API_KEY=your-key
FLASK_ENV=production

# Deploy
railway up
```

#### Option B: Render.com (Free Tier)
1. Create account at [Render.com](https://render.com)
2. New Web Service → Connect GitHub repo
3. Configure:
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `gunicorn app:app`
   - **Environment**: Add API keys
4. Deploy automatically on push

#### Option C: PythonAnywhere (Free Tier)
1. Sign up at [PythonAnywhere.com](https://www.pythonanywhere.com)
2. Upload files via web interface or git clone
3. Create virtual environment and install requirements
4. Configure WSGI file pointing to `app.py`
5. Add environment variables in web app settings

### 2. Frontend Deployment (Next.js)

#### Option A: Vercel (Recommended - Free Tier)
```bash
# Install Vercel CLI
npm install -g vercel

# Deploy from frontend directory
cd frontend
vercel

# Add environment variable in Vercel dashboard:
# NEXT_PUBLIC_API_URL=https://your-backend-url.com
```

#### Option B: Netlify (Free Tier)
1. Create account at [Netlify.com](https://netlify.com)
2. New site from Git → Select repository
3. Configure:
   - **Build command**: `cd frontend && npm run build`
   - **Publish directory**: `frontend/.next`
   - **Environment**: `NEXT_PUBLIC_API_URL=https://your-backend-url.com`
4. Deploy

### 3. Database (FAISS)
- FAISS runs in-memory or saves to disk
- For production: Use persistent storage (Railway/Render provides this)
- Data stored in `/data/vectors` directory
- Automatically backed up with deployment

## Production Checklist

### Backend
- [ ] Set `FLASK_ENV=production` in environment
- [ ] Add `gunicorn` to requirements.txt (already included)
- [ ] Configure CORS for frontend domain
- [ ] Set proper `SECRET_KEY`
- [ ] Limit file upload size (already set to 16MB)
- [ ] Enable HTTPS (provided by Railway/Render)

### Frontend
- [ ] Update `NEXT_PUBLIC_API_URL` to production backend
- [ ] Run `npm run build` to verify no errors
- [ ] Enable production optimizations (automatic in Vercel/Netlify)
- [ ] Configure custom domain (optional)

### Security
- [ ] Never commit `.env` files
- [ ] Use environment variables for all secrets
- [ ] Enable rate limiting (consider Cloudflare free tier)
- [ ] Add input validation (already implemented)
- [ ] Use HTTPS for all API calls

## Environment Variables

### Backend (.env)
```env
FLASK_ENV=production
SECRET_KEY=generate-random-secret
GOOGLE_API_KEY=your-gemini-key
SARVAM_API_KEY=your-sarvam-key
VECTOR_STORE_PATH=./data/vectors
MAX_UPLOAD_SIZE=16777216
```

### Frontend (.env.local)
```env
NEXT_PUBLIC_API_URL=https://your-backend.railway.app
```

## Cost Breakdown (All Free Tier)

| Service | Free Tier Limits | Cost |
|---------|-----------------|------|
| Google Gemini 2.5 | 15 RPM, 1M TPM, 1.5M TPD | $0/month |
| Railway.app | 500 hours/month, 512MB RAM | $0/month |
| Vercel | Unlimited bandwidth, 100 deployments/day | $0/month |
| FAISS | Local storage | $0/month |
| Sarvam AI | Check current limits | $0/month* |

*Free tier available but check current limits

## Performance Optimization

### Backend
```python
# app.py - Add caching
from functools import lru_cache

@lru_cache(maxsize=128)
def get_cached_embedding(text):
    # Cache embeddings to reduce API calls
    pass
```

### Frontend
```typescript
// Add request deduplication
import { useState, useEffect } from 'react'

// Implement debouncing for user input
const useDebounce = (value: string, delay: number) => {
  const [debouncedValue, setDebouncedValue] = useState(value)
  
  useEffect(() => {
    const handler = setTimeout(() => {
      setDebouncedValue(value)
    }, delay)
    
    return () => clearTimeout(handler)
  }, [value, delay])
  
  return debouncedValue
}
```

## Monitoring (Free Tier)

### Backend Monitoring
- Railway/Render provide built-in logs
- Add error tracking: [Sentry.io](https://sentry.io) (free tier: 5k errors/month)

### Frontend Monitoring
- Vercel Analytics (free for hobby projects)
- Google Analytics (completely free)

## Scaling Considerations

### When to Upgrade
- **Gemini API**: If hitting 15 requests/minute limit
- **Hosting**: If need >500 hours/month (Railway) or >512MB RAM
- **Storage**: If FAISS index >1GB (consider cloud storage)

### Free Alternatives
- **LLM**: Ollama (self-hosted, completely free but requires more resources)
- **Vector DB**: Qdrant Cloud (free tier: 1GB storage)
- **Hosting**: Fly.io (free tier available)

## Backup Strategy

### Automated Backups (Free)
```bash
# Backup FAISS index
tar -czf backup-$(date +%Y%m%d).tar.gz data/vectors/

# Store in GitHub (private repo recommended)
git add data/vectors/
git commit -m "Backup vectors"
git push
```

### Recovery
```bash
# Restore from backup
tar -xzf backup-20260120.tar.gz
```

## Support

For deployment issues:
1. Check service-specific documentation (Railway, Vercel, etc.)
2. Review logs for errors
3. Verify environment variables are set correctly
4. Test API endpoints with curl/Postman
5. Check CORS configuration

---

**Remember**: All services used in this guide offer free tiers sufficient for personal projects and small-scale applications.
