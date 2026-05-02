# AI DevOps Co-Pilot - Detaylı İmplementasyon Planı

## 📅 3 Günlük MVP Geliştirme Planı

### 🎯 Genel Strateji

**Yaklaşım**: Hybrid Development (Mock + Real API Ready)
- Tüm servisler mock implementation ile başlar
- Interface'ler gerçek API'lere uyumlu tasarlanır
- IBM API erişimi geldiğinde sadece implementation değişir, interface aynı kalır

**Ekip**: 2 Kişi
- **Developer 1**: Backend (FastAPI, IBM servisleri, veritabanı)
- **Developer 2**: Frontend (Dashboard) + Entegrasyonlar (GitHub, Slack, Jira)

---

## 📆 GÜN 1: Temel Pipeline ve Bob Entegrasyonu

### Sabah Seansı (09:00 - 13:00) - 4 saat

#### Developer 1: Backend İskelet
**Hedef**: FastAPI servisi ayağa kalkmalı, webhook alabilmeli

**Görevler**:
1. **Proje yapısını oluştur** (30 dk)
   ```bash
   mkdir -p backend/app/{api,services,models,db,integrations,utils}
   touch backend/app/__init__.py
   touch backend/requirements.txt
   ```

2. **Dependencies kurulumu** (30 dk)
   ```txt
   # requirements.txt
   fastapi==0.104.1
   uvicorn[standard]==0.24.0
   pydantic==2.5.0
   pydantic-settings==2.1.0
   sqlalchemy==2.0.23
   asyncpg==0.29.0
   redis==5.0.1
   httpx==0.25.2
   python-jose[cryptography]==3.3.0
   python-multipart==0.0.6
   tree-sitter==0.20.4
   tree-sitter-python==0.20.4
   tree-sitter-javascript==0.20.3
   pytest==7.4.3
   pytest-asyncio==0.21.1
   ```

3. **FastAPI main.py oluştur** (1 saat)
   ```python
   # backend/app/main.py
   from fastapi import FastAPI, Request
   from fastapi.middleware.cors import CORSMiddleware
   import logging
   
   app = FastAPI(title="AI DevOps Co-Pilot", version="1.0.0")
   
   # CORS
   app.add_middleware(
       CORSMiddleware,
       allow_origins=["*"],
       allow_credentials=True,
       allow_methods=["*"],
       allow_headers=["*"],
   )
   
   @app.get("/health")
   async def health_check():
       return {"status": "healthy"}
   
   @app.post("/webhook/github")
   async def github_webhook(request: Request):
       payload = await request.json()
       return {"status": "received", "pr": payload.get("number")}
   ```

4. **Configuration management** (1 saat)
   ```python
   # backend/app/config.py
   from pydantic_settings import BaseSettings
   
   class Settings(BaseSettings):
       # App
       APP_NAME: str = "AI DevOps Co-Pilot"
       DEBUG: bool = True
       
       # IBM Services
       USE_MOCK_SERVICES: bool = True
       IBM_BOB_API_KEY: str = ""
       WATSONX_API_KEY: str = ""
       WATSONX_PROJECT_ID: str = ""
       ORCHESTRATE_API_KEY: str = ""
       
       # Database
       DATABASE_URL: str = "postgresql+asyncpg://user:pass@localhost/copilot"
       
       # Redis
       REDIS_URL: str = "redis://localhost:6379"
       
       # GitHub
       GITHUB_WEBHOOK_SECRET: str = ""
       GITHUB_TOKEN: str = ""
       
       class Config:
           env_file = ".env"
   
   settings = Settings()
   ```

5. **Test et** (30 dk)
   ```bash
   cd backend
   uvicorn app.main:app --reload
   curl http://localhost:8000/health
   ```

#### Developer 2: Demo PR Senaryoları Hazırlığı
**Hedef**: 5 farklı risk seviyesi için örnek PR diff'leri hazırla

**Görevler**:
1. **Demo repository oluştur** (1 saat)
   - GitHub'da test repository
   - Basit e-commerce uygulaması (payment, order, user servisleri)
   - Her servis için test dosyaları

2. **5 Demo PR senaryosu hazırla** (2 saat)
   
   **Senaryo 1: LOW Risk (Score: 15)**
   ```
   PR: Update README.md
   - Documentation değişikliği
   - Kod değişikliği yok
   - Risk: Minimal
   ```
   
   **Senaryo 2: MEDIUM Risk (Score: 45)**
   ```
   PR: Add logging to user service
   - Non-critical kod değişikliği
   - Test coverage var
   - Config değişikliği yok
   ```
   
   **Senaryo 3: HIGH Risk (Score: 72)**
   ```
   PR: Refactor payment retry logic
   - Critical path (payment)
   - Test coverage eksik
   - Environment variable değişikliği
   ```
   
   **Senaryo 4: CRITICAL Risk (Score: 91)**
   ```
   PR: Change database connection pooling
   - Tüm servisleri etkiler
   - Test yok
   - Config değişikliği var
   - Production incident riski yüksek
   ```
   
   **Senaryo 5: Edge Case (Score: 38)**
   ```
   PR: Fix typo in error message
   - Kod değişikliği minimal
   - Ama critical path'te
   - Test var
   ```

3. **Diff dosyalarını kaydet** (1 saat)
   ```bash
   mkdir -p backend/tests/fixtures/demo_prs
   # Her senaryo için diff dosyası
   ```

### Öğleden Sonra Seansı (14:00 - 18:00) - 4 saat

#### Developer 1: IBM Bob Mock Service

**Görevler**:
1. **Pydantic modelleri oluştur** (1 saat)
   ```python
   # backend/app/models/pr_analysis.py
   from pydantic import BaseModel
   from typing import List, Dict, Optional
   
   class ChangedFile(BaseModel):
       path: str
       type: str  # core_business_logic, config, test, documentation
       lines_added: int
       lines_removed: int
       has_corresponding_test: bool
       functions_modified: List[str] = []
   
   class DependencyImpact(BaseModel):
       direct: int
       transitive: int
   
   class RiskIndicators(BaseModel):
       critical_path_touched: bool
       missing_tests: bool
       config_changed: bool
       env_variable_changed: List[str] = []
   
   class BobAnalysisResult(BaseModel):
       pr_id: str
       changed_files: List[ChangedFile]
       affected_services: List[str]
       dependency_impact: DependencyImpact
       risk_indicators: RiskIndicators
   ```

2. **Mock Bob Service** (2 saat)
   ```python
   # backend/app/services/bob_service.py
   from app.models.pr_analysis import BobAnalysisResult
   import re
   
   class BobService:
       def __init__(self, use_mock: bool = True):
           self.use_mock = use_mock
       
       async def analyze_pr(self, diff: str, pr_number: int) -> BobAnalysisResult:
           if self.use_mock:
               return await self._mock_analysis(diff, pr_number)
           else:
               return await self._real_bob_api(diff, pr_number)
       
       async def _mock_analysis(self, diff: str, pr_number: int) -> BobAnalysisResult:
           # Parse diff and extract features
           changed_files = self._parse_diff(diff)
           
           # Detect patterns
           critical_path = self._detect_critical_path(changed_files)
           missing_tests = self._check_test_coverage(changed_files)
           config_changed = self._detect_config_changes(changed_files)
           
           return BobAnalysisResult(
               pr_id=f"PR-{pr_number}",
               changed_files=changed_files,
               affected_services=self._extract_services(changed_files),
               dependency_impact=self._calculate_dependencies(changed_files),
               risk_indicators=RiskIndicators(
                   critical_path_touched=critical_path,
                   missing_tests=missing_tests,
                   config_changed=config_changed,
                   env_variable_changed=self._extract_env_vars(diff)
               )
           )
       
       def _parse_diff(self, diff: str) -> List[ChangedFile]:
           # Simple diff parser
           files = []
           # Implementation...
           return files
   ```

3. **Test et** (1 saat)
   ```python
   # backend/tests/test_bob_service.py
   import pytest
   from app.services.bob_service import BobService
   
   @pytest.mark.asyncio
   async def test_mock_analysis():
       service = BobService(use_mock=True)
       with open("tests/fixtures/demo_prs/high_risk.diff") as f:
           diff = f.read()
       
       result = await service.analyze_pr(diff, 1247)
       assert result.pr_id == "PR-1247"
       assert result.risk_indicators.critical_path_touched == True
   ```

#### Developer 2: GitHub Webhook Handler

**Görevler**:
1. **Webhook signature validation** (1 saat)
   ```python
   # backend/app/utils/validators.py
   import hmac
   import hashlib
   
   def verify_github_signature(payload: bytes, signature: str, secret: str) -> bool:
       expected = hmac.new(
           secret.encode(),
           payload,
           hashlib.sha256
       ).hexdigest()
       return hmac.compare_digest(f"sha256={expected}", signature)
   ```

2. **Webhook endpoint** (2 saat)
   ```python
   # backend/app/api/webhooks.py
   from fastapi import APIRouter, Request, HTTPException, BackgroundTasks
   from app.utils.validators import verify_github_signature
   from app.services.bob_service import BobService
   
   router = APIRouter()
   
   @router.post("/github")
   async def github_webhook(
       request: Request,
       background_tasks: BackgroundTasks
   ):
       # Validate signature
       signature = request.headers.get("X-Hub-Signature-256")
       payload = await request.body()
       
       if not verify_github_signature(payload, signature, settings.GITHUB_WEBHOOK_SECRET):
           raise HTTPException(status_code=401, detail="Invalid signature")
       
       # Parse event
       event = request.headers.get("X-GitHub-Event")
       data = await request.json()
       
       if event == "pull_request":
           action = data.get("action")
           if action in ["opened", "synchronize"]:
               # Queue analysis
               background_tasks.add_task(analyze_pr, data)
       
       return {"status": "received"}
   
   async def analyze_pr(pr_data: dict):
       # Get diff
       pr_number = pr_data["number"]
       # Fetch diff from GitHub
       # Call Bob service
       # Store results
       pass
   ```

3. **Test webhook locally** (1 saat)
   ```bash
   # Use ngrok for local testing
   ngrok http 8000
   # Configure GitHub webhook
   ```

### Akşam Değerlendirmesi (18:00 - 19:00)

**Checklist**:
- [ ] FastAPI servisi çalışıyor
- [ ] Webhook endpoint hazır
- [ ] Bob mock service implement edildi
- [ ] 5 demo PR senaryosu hazır
- [ ] Temel testler yazıldı

**Çıktı**: Webhook → Bob analizi akışı çalışır durumda

---

## 📆 GÜN 2: Risk Skorlama ve Orkestrasyon

### Sabah Seansı (09:00 - 13:00) - 4 saat

#### Developer 1: watsonx.ai Mock Service

**Görevler**:
1. **Risk skorlama modelleri** (1 saat)
   ```python
   # backend/app/models/risk_assessment.py
   from pydantic import BaseModel
   from typing import List
   
   class RiskAssessment(BaseModel):
       risk_score: int  # 0-100
       risk_level: str  # LOW, MEDIUM, HIGH, CRITICAL
       primary_concerns: List[str]
       confidence: float  # 0-1
   
   class PersonaExplanation(BaseModel):
       persona: str
       explanation: str
       action_items: List[str] = []
   ```

2. **Mock watsonx.ai service** (2 saat)
   ```python
   # backend/app/services/watsonx_service.py
   from app.models.pr_analysis import BobAnalysisResult
   from app.models.risk_assessment import RiskAssessment, PersonaExplanation
   
   class WatsonxService:
       def __init__(self, use_mock: bool = True):
           self.use_mock = use_mock
       
       async def calculate_risk_score(
           self,
           bob_result: BobAnalysisResult,
           diff_summary: str
       ) -> RiskAssessment:
           if self.use_mock:
               return self._mock_risk_calculation(bob_result)
           else:
               return await self._real_watsonx_api(bob_result, diff_summary)
       
       def _mock_risk_calculation(self, bob_result: BobAnalysisResult) -> RiskAssessment:
           # Deterministic base score
           base_score = 0
           indicators = bob_result.risk_indicators
           
           if indicators.critical_path_touched:
               base_score += 30
           if indicators.missing_tests:
               base_score += 25
           if indicators.config_changed:
               base_score += 20
           if bob_result.dependency_impact.transitive > 5:
               base_score += 15
           if len(indicators.env_variable_changed) > 0:
               base_score += 10
           
           # Normalize to 0-100
           risk_score = min(base_score, 100)
           
           # Determine level
           if risk_score <= 30:
               risk_level = "LOW"
           elif risk_score <= 65:
               risk_level = "MEDIUM"
           elif risk_score <= 85:
               risk_level = "HIGH"
           else:
               risk_level = "CRITICAL"
           
           # Generate concerns
           concerns = []
           if indicators.critical_path_touched:
               concerns.append("Critical business logic modified")
           if indicators.missing_tests:
               concerns.append("No test coverage for changes")
           if indicators.config_changed:
               concerns.append("Configuration changes detected")
           
           return RiskAssessment(
               risk_score=risk_score,
               risk_level=risk_level,
               primary_concerns=concerns,
               confidence=0.85
           )
       
       async def generate_persona_explanations(
           self,
           bob_result: BobAnalysisResult,
           risk_assessment: RiskAssessment
       ) -> List[PersonaExplanation]:
           # Generate 4 persona-specific explanations
           return [
               self._generate_junior_dev_explanation(bob_result, risk_assessment),
               self._generate_senior_dev_explanation(bob_result, risk_assessment),
               self._generate_manager_explanation(bob_result, risk_assessment),
               self._generate_sre_explanation(bob_result, risk_assessment)
           ]
   ```

3. **Persona template'leri** (1 saat)
   ```python
   def _generate_junior_dev_explanation(self, bob, risk) -> PersonaExplanation:
       explanation = f"""
       🎓 **For Junior Developers**
       
       This PR has a risk score of {risk.risk_score}/100 ({risk.risk_level}).
       
       **What to review:**
       {self._format_files_to_review(bob.changed_files)}
       
       **Common pitfalls to avoid:**
       - Always add tests for new functionality
       - Check if environment variables are documented
       - Verify error handling is in place
       
       **Learning resources:**
       - [Testing Best Practices](link)
       - [Safe Deployment Guide](link)
       """
       
       return PersonaExplanation(
           persona="junior_developer",
           explanation=explanation,
           action_items=[
               "Review the changed files listed above",
               "Add tests if missing",
               "Ask senior dev for code review"
           ]
       )
   ```

#### Developer 2: Database Setup

**Görevler**:
1. **SQLAlchemy models** (1.5 saat)
   ```python
   # backend/app/db/models.py
   from sqlalchemy import Column, Integer, String, DateTime, JSON, Float, ForeignKey
   from sqlalchemy.ext.declarative import declarative_base
   from datetime import datetime
   
   Base = declarative_base()
   
   class PullRequest(Base):
       __tablename__ = "pull_requests"
       
       id = Column(Integer, primary_key=True)
       pr_number = Column(Integer, nullable=False)
       repository = Column(String(255), nullable=False)
       title = Column(String)
       author = Column(String(100))
       status = Column(String(50))
       created_at = Column(DateTime, default=datetime.utcnow)
       updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
   
   class PRAnalysis(Base):
       __tablename__ = "pr_analyses"
       
       id = Column(Integer, primary_key=True)
       pr_id = Column(Integer, ForeignKey("pull_requests.id"))
       risk_score = Column(Integer)
       risk_level = Column(String(20))
       confidence = Column(Float)
       bob_analysis = Column(JSON)
       watsonx_analysis = Column(JSON)
       analysis_timestamp = Column(DateTime, default=datetime.utcnow)
   ```

2. **Database connection** (1 saat)
   ```python
   # backend/app/db/database.py
   from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
   from sqlalchemy.orm import sessionmaker
   from app.config import settings
   
   engine = create_async_engine(settings.DATABASE_URL, echo=True)
   async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
   
   async def get_db():
       async with async_session() as session:
           yield session
   ```

3. **Docker Compose setup** (30 dk)
   ```yaml
   # docker-compose.yml
   version: '3.8'
   services:
     postgres:
       image: postgres:15
       environment:
         POSTGRES_USER: copilot
         POSTGRES_PASSWORD: copilot123
         POSTGRES_DB: copilot
       ports:
         - "5432:5432"
       volumes:
         - postgres_data:/var/lib/postgresql/data
     
     redis:
       image: redis:7
       ports:
         - "6379:6379"
     
     backend:
       build: ./backend
       ports:
         - "8000:8000"
       depends_on:
         - postgres
         - redis
       environment:
         DATABASE_URL: postgresql+asyncpg://copilot:copilot123@postgres/copilot
         REDIS_URL: redis://redis:6379
   
   volumes:
     postgres_data:
   ```

### Öğleden Sonra Seansı (14:00 - 18:00) - 4 saat

#### Developer 1: Orchestrate Mock Service

**Görevler**:
1. **Workflow models** (30 dk)
   ```python
   # backend/app/models/workflow.py
   from pydantic import BaseModel
   from typing import List, Dict, Any
   
   class WorkflowAction(BaseModel):
       action_type: str
       action_status: str
       action_data: Dict[str, Any]
   
   class WorkflowResult(BaseModel):
       risk_level: str
       actions_triggered: List[WorkflowAction]
       success: bool
   ```

2. **Mock Orchestrate service** (2 saat)
   ```python
   # backend/app/services/orchestrate_service.py
   from app.models.risk_assessment import RiskAssessment
   from app.models.workflow import WorkflowAction, WorkflowResult
   
   class OrchestrateService:
       def __init__(self, use_mock: bool = True):
           self.use_mock = use_mock
       
       async def execute_workflow(
           self,
           risk_assessment: RiskAssessment,
           pr_data: dict
       ) -> WorkflowResult:
           actions = []
           risk_level = risk_assessment.risk_level
           
           if risk_level == "LOW":
               actions.extend(await self._low_risk_workflow(pr_data))
           elif risk_level == "MEDIUM":
               actions.extend(await self._medium_risk_workflow(pr_data))
           elif risk_level == "HIGH":
               actions.extend(await self._high_risk_workflow(pr_data))
           elif risk_level == "CRITICAL":
               actions.extend(await self._critical_risk_workflow(pr_data))
           
           return WorkflowResult(
               risk_level=risk_level,
               actions_triggered=actions,
               success=all(a.action_status == "completed" for a in actions)
           )
       
       async def _high_risk_workflow(self, pr_data: dict) -> List[WorkflowAction]:
           actions = []
           
           # 1. Freeze deployment
           actions.append(WorkflowAction(
               action_type="freeze_deployment",
               action_status="completed",
               action_data={"pr_number": pr_data["number"]}
           ))
           
           # 2. Create Jira ticket
           actions.append(WorkflowAction(
               action_type="create_jira_ticket",
               action_status="completed",
               action_data={
                   "priority": "High",
                   "summary": f"High risk PR #{pr_data['number']}"
               }
           ))
           
           # 3. Notify Slack
           actions.append(WorkflowAction(
               action_type="slack_notification",
               action_status="completed",
               action_data={
                   "channel": "#engineering",
                   "message": f"⚠️ High risk PR detected: #{pr_data['number']}"
               }
           ))
           
           return actions
   ```

3. **Integration tests** (1.5 saat)
   ```python
   # backend/tests/test_integration.py
   @pytest.mark.asyncio
   async def test_full_pipeline():
       # Load demo PR
       with open("tests/fixtures/demo_prs/high_risk.diff") as f:
           diff = f.read()
       
       # Bob analysis
       bob_service = BobService(use_mock=True)
       bob_result = await bob_service.analyze_pr(diff, 1247)
       
       # watsonx risk scoring
       watsonx_service = WatsonxService(use_mock=True)
       risk = await watsonx_service.calculate_risk_score(bob_result, "")
       
       # Orchestrate workflow
       orchestrate = OrchestrateService(use_mock=True)
       workflow = await orchestrate.execute_workflow(risk, {"number": 1247})
       
       assert workflow.success == True
       assert len(workflow.actions_triggered) > 0
   ```

#### Developer 2: GitHub/Slack/Jira Integrations

**Görevler**:
1. **GitHub integration** (1.5 saat)
   ```python
   # backend/app/integrations/github.py
   import httpx
   from app.config import settings
   
   class GitHubClient:
       def __init__(self):
           self.token = settings.GITHUB_TOKEN
           self.base_url = "https://api.github.com"
       
       async def post_comment(self, repo: str, pr_number: int, body: str):
           async with httpx.AsyncClient() as client:
               response = await client.post(
                   f"{self.base_url}/repos/{repo}/issues/{pr_number}/comments",
                   headers={"Authorization": f"token {self.token}"},
                   json={"body": body}
               )
               return response.json()
       
       async def update_status(self, repo: str, sha: str, state: str, description: str):
           # Implementation...
           pass
       
       async def freeze_deployment(self, repo: str, pr_number: int):
           # Set deployment status to pending
           pass
   ```

2. **Slack integration** (1 saat)
   ```python
   # backend/app/integrations/slack.py
   import httpx
   
   class SlackClient:
       def __init__(self, webhook_url: str):
           self.webhook_url = webhook_url
       
       async def send_message(self, channel: str, text: str, blocks: list = None):
           async with httpx.AsyncClient() as client:
               payload = {
                   "channel": channel,
                   "text": text
               }
               if blocks:
                   payload["blocks"] = blocks
               
               response = await client.post(self.webhook_url, json=payload)
               return response.status_code == 200
   ```

3. **Jira integration** (1.5 saat)
   ```python
   # backend/app/integrations/jira.py
   import httpx
   from base64 import b64encode
   
   class JiraClient:
       def __init__(self, url: str, email: str, api_token: str):
           self.url = url
           self.auth = b64encode(f"{email}:{api_token}".encode()).decode()
       
       async def create_ticket(
           self,
           project: str,
           summary: str,
           description: str,
           priority: str = "Medium"
       ):
           async with httpx.AsyncClient() as client:
               response = await client.post(
                   f"{self.url}/rest/api/3/issue",
                   headers={
                       "Authorization": f"Basic {self.auth}",
                       "Content-Type": "application/json"
                   },
                   json={
                       "fields": {
                           "project": {"key": project},
                           "summary": summary,
                           "description": description,
                           "issuetype": {"name": "Task"},
                           "priority": {"name": priority}
                       }
                   }
               )
               return response.json()
   ```

### Akşam Değerlendirmesi (18:00 - 19:00)

**Checklist**:
- [ ] watsonx.ai mock service hazır
- [ ] Risk skorlama algoritması çalışıyor
- [ ] Persona açıklamaları üretiliyor
- [ ] Orchestrate workflow logic implement edildi
- [ ] GitHub/Slack/Jira client'ları hazır
- [ ] Database modelleri ve migrations hazır
- [ ] End-to-end test geçiyor

**Çıktı**: Webhook → Bob → watsonx → Orchestrate → Actions akışı çalışır

---

## 📆 GÜN 3: Dashboard, Demo ve Cila

### Sabah Seansı (09:00 - 13:00) - 4 saat

#### Developer 1: API Endpoints

**Görevler**:
1. **Dashboard API endpoints** (2 saat)
   ```python
   # backend/app/api/dashboard.py
   from fastapi import APIRouter, Depends
   from sqlalchemy.ext.asyncio import AsyncSession
   from app.db.database import get_db
   
   router = APIRouter()
   
   @router.get("/prs")
   async def list_prs(
       limit: int = 10,
       db: AsyncSession = Depends(get_db)
   ):
       # Query recent PRs with analysis
       pass
   
   @router.get("/prs/{pr_id}")
   async def get_pr_detail(pr_id: int, db: AsyncSession = Depends(get_db)):
       # Get PR with full analysis and persona explanations
       pass
   
   @router.get("/trends")
   async def get_risk_trends(days: int = 30, db: AsyncSession = Depends(get_db)):
       # Get risk score distribution over time
       pass
   
   @router.get("/metrics")
   async def get_metrics(db: AsyncSession = Depends(get_db)):
       # KPIs: avg risk score, high risk %, etc.
       pass
   ```

2. **Error handling & logging** (1 saat)
   ```python
   # backend/app/utils/logger.py
   import logging
   import json
   from datetime import datetime
   
   class JSONFormatter(logging.Formatter):
       def format(self, record):
           log_data = {
               "timestamp": datetime.utcnow().isoformat(),
               "level": record.levelname,
               "message": record.getMessage(),
               "module": record.module,
           }
           return json.dumps(log_data)
   
   # Setup logger
   logger = logging.getLogger("copilot")
   handler = logging.StreamHandler()
   handler.setFormatter(JSONFormatter())
   logger.addHandler(handler)
   logger.setLevel(logging.INFO)
   ```

3. **Cache implementation** (1 saat)
   ```python
   # backend/app/utils/cache.py
   import redis.asyncio as redis
   from app.config import settings
   import json
   
   class CacheService:
       def __init__(self):
           self.redis = redis.from_url(settings.REDIS_URL)
       
       async def get(self, key: str):
           value = await self.redis.get(key)
           return json.loads(value) if value else None
       
       async def set(self, key: str, value: any, ttl: int = 3600):
           await self.redis.set(key, json.dumps(value), ex=ttl)
   ```

#### Developer 2: Dashboard Frontend

**Görevler**:
1. **Next.js setup** (1 saat)
   ```bash
   npx create-next-app@latest frontend --typescript --tailwind --app
   cd frontend
   npm install recharts @tanstack/react-query axios
   ```

2. **Dashboard pages** (2 saat)
   ```typescript
   // frontend/app/page.tsx
   import { PRList } from '@/components/PRList'
   import { MetricsCards } from '@/components/MetricsCards'
   import { TrendChart } from '@/components/TrendChart'
   
   export default function Dashboard() {
     return (
       <div className="container mx-auto p-6">
         <h1 className="text-3xl font-bold mb-6">
           AI DevOps Co-Pilot Dashboard
         </h1>
         
         <MetricsCards />
         
         <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mt-6">
           <TrendChart />
           <PRList />
         </div>
       </div>
     )
   }
   ```

3. **Components** (1 saat)
   ```typescript
   // frontend/components/RiskScoreCard.tsx
   export function RiskScoreCard({ score, level }: Props) {
     const colors = {
       LOW: 'bg-green-100 text-green-800',
       MEDIUM: 'bg-yellow-100 text-yellow-800',
       HIGH: 'bg-orange-100 text-orange-800',
       CRITICAL: 'bg-red-100 text-red-800'
     }
     
     return (
       <div className={`p-4 rounded-lg ${colors[level]}`}>
         <div className="text-4xl font-bold">{score}</div>
         <div className="text-sm">{level} Risk</div>
       </div>
     )
   }
   ```

### Öğleden Sonra Seansı (14:00 - 18:00) - 4 saat

#### Her İki Developer: Demo Hazırlığı

**Görevler**:
1. **5 demo senaryosunu test et** (2 saat)
   - Her senaryo için webhook simüle et
   - Sonuçları doğrula
   - Dashboard'da görüntüle
   - Screenshot'lar al

2. **Demo script hazırla** (1 saat)
   ```markdown
   # Demo Script (5 dakika)
   
   ## 1. Problem (30 saniye)
   "DevOps reactive çalışıyor - sorun production'da ortaya çıkıyor"
   
   ## 2. Çözüm (30 saniye)
   "AI DevOps Co-Pilot proactive - PR'da riski yakalar"
   
   ## 3. Live Demo (3 dakika)
   - Senaryo 1: LOW risk → Auto-approve
   - Senaryo 3: HIGH risk → Freeze + Jira + Slack
   - Dashboard: Trend görünümü
   
   ## 4. Farklılaşma (30 saniye)
   "On-prem + uçtan uca workflow - regüle sektörler için"
   
   ## 5. Roadmap (30 saniye)
   "Self-healing, onboarding mode, multi-language"
   ```

3. **Dokümantasyon tamamla** (1 saat)
   - README.md
   - API documentation
   - Deployment guide
   - Video demo kaydı

### Akşam: Final Polish (18:00 - 20:00)

**Görevler**:
1. **Bug fixes** (1 saat)
2. **Performance optimization** (30 dk)
3. **Pitch sunumu hazırlığı** (30 dk)

---

## 🎯 Başarı Kriterleri

### Teknik
- [ ] 5 demo senaryosu sorunsuz çalışıyor
- [ ] Webhook → Analysis → Actions pipeline çalışıyor
- [ ] Dashboard görsel olarak çekici ve fonksiyonel
- [ ] Tüm testler geçiyor
- [ ] Docker ile deploy edilebilir

### Demo
- [ ] 5 dakikalık demo akıcı
- [ ] IBM Bob, watsonx.ai, Orchestrate görünür
- [ ] Farklılaşma net anlatılıyor
- [ ] Soru-cevap için hazırlıklı

### Dokümantasyon
- [ ] README kapsamlı
- [ ] Mimari diyagram net
- [ ] API docs hazır
- [ ] Video demo kaydedildi

---

## 🚨 Risk Azaltma

### Zaman Yönetimi
- Her gün sonunda checkpoint
- Scope azaltma hazırlığı (dashboard → Streamlit)
- Paralel çalışma maksimize

### Teknik Riskler
- Mock services her zaman çalışır durumda
- Offline demo mode hazır
- Fallback mekanizmaları

### Demo Riskleri
- Cached responses hazır
- Network bağımsız demo
- Backup plan (video)

---

## 📊 Zaman Dağılımı Özeti

| Gün | Backend | Frontend | Entegrasyon | Test/Demo |
|-----|---------|----------|-------------|-----------|
| 1   | 6h      | 2h       | 0h          | 0h        |
| 2   | 5h      | 2h       | 1h          | 0h        |
| 3   | 2h      | 2h       | 1h          | 3h        |
| **Toplam** | **13h** | **6h** | **2h** | **3h** |

**Toplam**: 24 saat (2 kişi × 12 saat/gün × 3 gün = 72 saat kapasiteden %33 kullanım)

Bu plan, gerçekçi ve tamamlanabilir bir MVP için optimize edilmiştir.