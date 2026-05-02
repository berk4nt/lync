# IBM API Entegrasyon Kılavuzu

Bu dokümanda, AI DevOps Co-Pilot projesinde mock servisleri gerçek IBM API'larıyla nasıl değiştireceğinizi öğreneceksiniz.

## 📋 İçindekiler

1. [Gerekli API Key'leri](#gerekli-api-keyleri)
2. [IBM Bob Entegrasyonu](#ibm-bob-entegrasyonu)
3. [watsonx.ai Entegrasyonu](#watsonxai-entegrasyonu)
4. [watsonx Orchestrate Entegrasyonu](#watsonx-orchestrate-entegrasyonu)
5. [Yapılandırma](#yapılandırma)
6. [Test Etme](#test-etme)

---

## 🔑 Gerekli API Key'leri

### 1. IBM Cloud Account
Öncelikle bir IBM Cloud hesabına ihtiyacınız var:
- https://cloud.ibm.com/registration adresinden kayıt olun
- Kredi kartı bilgisi gerekebilir (ücretsiz tier mevcut)

### 2. IBM Bob API Key
**IBM Bob** (Build on Bob) - Code Intelligence Platform

**Nasıl Alınır:**
1. IBM Cloud Console'a giriş yapın
2. "Catalog" > "AI / Machine Learning" > "Bob" seçin
3. Servis instance'ı oluşturun
4. "Service Credentials" sekmesinden API key alın

**Gerekli Bilgiler:**
- `IBM_BOB_API_KEY`: API anahtarı
- `IBM_BOB_API_URL`: Endpoint URL (örn: `https://api.ibm.com/bob/v1`)

### 3. watsonx.ai API Key
**watsonx.ai** - Foundation Models ve AI Platform

**Nasıl Alınır:**
1. IBM Cloud Console > "Catalog" > "watsonx.ai"
2. Servis instance'ı oluşturun
3. Project oluşturun (watsonx.ai Studio'da)
4. "Manage" > "Access (IAM)" > "API keys" > "Create"

**Gerekli Bilgiler:**
- `WATSONX_API_KEY`: IBM Cloud API key
- `WATSONX_PROJECT_ID`: watsonx.ai project ID
- `WATSONX_URL`: Region endpoint (örn: `https://us-south.ml.cloud.ibm.com`)

**Desteklenen Region'lar:**
- US South: `https://us-south.ml.cloud.ibm.com`
- EU Germany: `https://eu-de.ml.cloud.ibm.com`
- Japan Tokyo: `https://jp-tok.ml.cloud.ibm.com`

### 4. watsonx Orchestrate API Key
**watsonx Orchestrate** - Workflow Automation Platform

**Nasıl Alınır:**
1. IBM Cloud Console > "Catalog" > "watsonx Orchestrate"
2. Servis instance'ı oluşturun
3. Workspace oluşturun
4. "Settings" > "API Keys" > "Generate"

**Gerekli Bilgiler:**
- `ORCHESTRATE_API_KEY`: API anahtarı
- `ORCHESTRATE_WORKSPACE_ID`: Workspace ID
- `ORCHESTRATE_URL`: Endpoint URL

---

## 🔧 IBM Bob Entegrasyonu

### Mevcut Mock Servis
Dosya: `backend/app/services/bob_service.py`

Mock servis şu özellikleri sağlıyor:
- Code diff parsing
- AST (Abstract Syntax Tree) analysis
- Dependency detection
- Critical path identification

### Gerçek API'ya Geçiş

**1. API Client Oluşturma**

```python
# backend/app/services/bob_service.py içinde

import httpx
from app.config import settings

class BobService:
    def __init__(self):
        self.api_key = settings.IBM_BOB_API_KEY
        self.base_url = settings.IBM_BOB_API_URL
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
    
    async def analyze_code(self, code: str, language: str) -> dict:
        """
        Analyze code using IBM Bob API
        """
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.base_url}/analyze",
                headers=self.headers,
                json={
                    "code": code,
                    "language": language,
                    "analysis_type": "full"
                },
                timeout=60.0
            )
            response.raise_for_status()
            return response.json()
```

**2. Mock'tan Gerçek API'ya Geçiş**

`backend/app/config.py` dosyasında:
```python
USE_MOCK_SERVICES = False  # Mock'ları devre dışı bırak
```

**3. API Response Mapping**

IBM Bob API response'unu mevcut format'a dönüştürün:

```python
def map_bob_response(self, api_response: dict) -> dict:
    """
    Map IBM Bob API response to internal format
    """
    return {
        "complexity_score": api_response.get("complexity", {}).get("score", 0),
        "critical_paths": api_response.get("critical_paths", []),
        "dependencies": api_response.get("dependencies", []),
        "security_issues": api_response.get("security", {}).get("issues", []),
        "code_smells": api_response.get("quality", {}).get("smells", [])
    }
```

---

## 🤖 watsonx.ai Entegrasyonu

### Mevcut Mock Servis
Dosya: `backend/app/services/watsonx_service.py`

Mock servis şu özellikleri sağlıyor:
- Risk scoring
- Persona-aware explanations (4 persona)
- Natural language generation

### Gerçek API'ya Geçiş

**1. IBM watsonx SDK Kurulumu**

```bash
pip install ibm-watsonx-ai
```

**2. API Client Oluşturma**

```python
# backend/app/services/watsonx_service.py içinde

from ibm_watsonx_ai import APIClient
from ibm_watsonx_ai.foundation_models import ModelInference
from app.config import settings

class WatsonxService:
    def __init__(self):
        # Initialize API client
        self.client = APIClient(
            credentials={
                "apikey": settings.WATSONX_API_KEY,
                "url": settings.WATSONX_URL
            },
            project_id=settings.WATSONX_PROJECT_ID
        )
        
        # Initialize model (örn: granite-13b-chat)
        self.model = ModelInference(
            model_id="ibm/granite-13b-chat-v2",
            api_client=self.client,
            params={
                "decoding_method": "greedy",
                "max_new_tokens": 500,
                "temperature": 0.7
            }
        )
    
    async def generate_explanation(
        self,
        risk_data: dict,
        persona: str
    ) -> str:
        """
        Generate persona-aware explanation using watsonx.ai
        """
        prompt = self._build_prompt(risk_data, persona)
        
        response = self.model.generate_text(prompt=prompt)
        return response
    
    def _build_prompt(self, risk_data: dict, persona: str) -> str:
        """
        Build prompt for watsonx.ai based on persona
        """
        persona_context = {
            "junior_dev": "Explain in simple terms for a junior developer",
            "senior_dev": "Provide technical details for a senior developer",
            "manager": "Focus on business impact for a manager",
            "sre": "Emphasize operational concerns for an SRE"
        }
        
        return f"""
{persona_context.get(persona, "")}

Risk Analysis Data:
- Risk Score: {risk_data.get('risk_score')}
- Risk Level: {risk_data.get('risk_level')}
- Indicators: {', '.join(risk_data.get('indicators', []))}

Generate a clear explanation of the risks and recommended actions.
"""
```

**3. Önerilen Model'ler**

- **granite-13b-chat-v2**: Genel amaçlı, iyi performans
- **llama-2-70b-chat**: Daha detaylı açıklamalar
- **flan-ul2-20b**: Hızlı response, düşük maliyet

---

## 🔄 watsonx Orchestrate Entegrasyonu

### Mevcut Mock Servis
Dosya: `backend/app/services/orchestrate_service.py`

Mock servis şu özellikleri sağlıyor:
- Workflow automation
- GitHub/Slack/Jira entegrasyonları
- Risk-based action execution

### Gerçek API'ya Geçiş

**1. Workflow Oluşturma**

watsonx Orchestrate UI'da workflow'lar oluşturun:

**LOW Risk Workflow:**
```yaml
name: low_risk_pr_workflow
triggers:
  - event: pr_analyzed
    condition: risk_level == "LOW"
actions:
  - type: github_comment
    template: "✅ Low risk PR - Auto-approved"
  - type: github_approve
```

**CRITICAL Risk Workflow:**
```yaml
name: critical_risk_pr_workflow
triggers:
  - event: pr_analyzed
    condition: risk_level == "CRITICAL"
actions:
  - type: github_comment
    template: "🚨 CRITICAL risk detected"
  - type: slack_alert
    channel: "#critical-alerts"
  - type: jira_ticket
    priority: "Highest"
  - type: github_block_merge
```

**2. API Client Oluşturma**

```python
# backend/app/services/orchestrate_service.py içinde

import httpx
from app.config import settings

class OrchestrateSer:
    def __init__(self):
        self.api_key = settings.ORCHESTRATE_API_KEY
        self.workspace_id = settings.ORCHESTRATE_WORKSPACE_ID
        self.base_url = settings.ORCHESTRATE_URL
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
    
    async def trigger_workflow(
        self,
        workflow_name: str,
        context: dict
    ) -> dict:
        """
        Trigger a workflow in watsonx Orchestrate
        """
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.base_url}/workspaces/{self.workspace_id}/workflows/{workflow_name}/trigger",
                headers=self.headers,
                json={
                    "context": context,
                    "async": True
                },
                timeout=30.0
            )
            response.raise_for_status()
            return response.json()
    
    async def execute_risk_workflow(
        self,
        risk_level: str,
        pr_data: dict
    ) -> dict:
        """
        Execute appropriate workflow based on risk level
        """
        workflow_map = {
            "LOW": "low_risk_pr_workflow",
            "MEDIUM": "medium_risk_pr_workflow",
            "HIGH": "high_risk_pr_workflow",
            "CRITICAL": "critical_risk_pr_workflow"
        }
        
        workflow_name = workflow_map.get(risk_level)
        if not workflow_name:
            raise ValueError(f"Unknown risk level: {risk_level}")
        
        return await self.trigger_workflow(
            workflow_name=workflow_name,
            context={
                "pr_number": pr_data.get("number"),
                "repository": pr_data.get("repository"),
                "risk_score": pr_data.get("risk_score"),
                "risk_level": risk_level
            }
        )
```

---

## ⚙️ Yapılandırma

### 1. Environment Variables

`backend/.env` dosyası oluşturun (`.env.example`'dan kopyalayın):

```bash
# IBM Services - GERÇEK API KEY'LERİ GİRİN
USE_MOCK_SERVICES=false

# IBM Bob
IBM_BOB_API_KEY=your_actual_bob_api_key_here
IBM_BOB_API_URL=https://api.ibm.com/bob/v1

# watsonx.ai
WATSONX_API_KEY=your_actual_watsonx_api_key_here
WATSONX_PROJECT_ID=your_actual_project_id_here
WATSONX_URL=https://us-south.ml.cloud.ibm.com

# watsonx Orchestrate
ORCHESTRATE_API_KEY=your_actual_orchestrate_api_key_here
ORCHESTRATE_WORKSPACE_ID=your_actual_workspace_id_here
ORCHESTRATE_URL=https://orchestrate.ibm.com/api/v1
```

### 2. Servis Seçimi

`backend/app/services/__init__.py` dosyasında:

```python
from app.config import settings

if settings.USE_MOCK_SERVICES:
    from app.services.bob_service import MockBobService as BobService
    from app.services.watsonx_service import MockWatsonxService as WatsonxService
    from app.services.orchestrate_service import MockOrchestrateService as OrchestrateService
else:
    from app.services.bob_service import RealBobService as BobService
    from app.services.watsonx_service import RealWatsonxService as WatsonxService
    from app.services.orchestrate_service import RealOrchestrateService as OrchestrateService
```

---

## 🧪 Test Etme

### 1. API Key Doğrulama

```bash
# Test script çalıştır
python backend/test_ibm_apis.py
```

Test script örneği:

```python
# backend/test_ibm_apis.py

import asyncio
from app.services.bob_service import BobService
from app.services.watsonx_service import WatsonxService
from app.services.orchestrate_service import OrchestrateService

async def test_apis():
    print("Testing IBM APIs...")
    
    # Test Bob
    print("\n1. Testing IBM Bob...")
    bob = BobService()
    try:
        result = await bob.analyze_code("print('hello')", "python")
        print("✅ Bob API working")
    except Exception as e:
        print(f"❌ Bob API failed: {e}")
    
    # Test watsonx.ai
    print("\n2. Testing watsonx.ai...")
    watsonx = WatsonxService()
    try:
        result = await watsonx.generate_explanation(
            {"risk_score": 75, "risk_level": "HIGH"},
            "senior_dev"
        )
        print("✅ watsonx.ai API working")
    except Exception as e:
        print(f"❌ watsonx.ai API failed: {e}")
    
    # Test Orchestrate
    print("\n3. Testing watsonx Orchestrate...")
    orchestrate = OrchestrateService()
    try:
        result = await orchestrate.trigger_workflow(
            "test_workflow",
            {"test": True}
        )
        print("✅ Orchestrate API working")
    except Exception as e:
        print(f"❌ Orchestrate API failed: {e}")

if __name__ == "__main__":
    asyncio.run(test_apis())
```

### 2. Gradual Rollout

Servisleri tek tek aktif edin:

```python
# Sadece Bob'u aktif et
USE_MOCK_BOB = False
USE_MOCK_WATSONX = True
USE_MOCK_ORCHESTRATE = True

# Hepsi çalışınca
USE_MOCK_SERVICES = False
```

### 3. Monitoring

API çağrılarını logla:

```python
import logging

logger = logging.getLogger(__name__)

async def analyze_with_logging(self, code: str):
    logger.info(f"Calling IBM Bob API...")
    start_time = time.time()
    
    try:
        result = await self.analyze_code(code)
        duration = time.time() - start_time
        logger.info(f"✅ Bob API success ({duration:.2f}s)")
        return result
    except Exception as e:
        logger.error(f"❌ Bob API failed: {e}")
        raise
```

---

## 💰 Maliyet Optimizasyonu

### 1. Caching
Redis cache kullanarak API çağrılarını azaltın:

```python
from app.services.cache_service import get_cache_service

cache = get_cache_service()

# Cache key oluştur
cache_key = f"bob_analysis:{hash(code)}"

# Cache'den kontrol et
cached_result = await cache.get(cache_key)
if cached_result:
    return cached_result

# API çağrısı yap
result = await self.analyze_code(code)

# Cache'e kaydet (1 saat)
await cache.set(cache_key, result, ttl=3600)
```

### 2. Rate Limiting
API rate limit'lerini aşmamak için:

```python
from app.services.cache_service import get_cache_service

cache = get_cache_service()

async def check_rate_limit(self, service: str) -> bool:
    key = f"rate_limit:{service}"
    count = await cache.get(key) or 0
    
    if count >= 100:  # 100 request/hour limit
        return False
    
    await cache.incr(key)
    await cache.expire(key, 3600)  # 1 hour
    return True
```

### 3. Batch Processing
Birden fazla analizi toplu işle:

```python
async def analyze_batch(self, code_samples: list) -> list:
    """
    Analyze multiple code samples in a single API call
    """
    return await self.client.post(
        f"{self.base_url}/analyze/batch",
        json={"samples": code_samples}
    )
```

---

## 🔒 Güvenlik

### 1. API Key Güvenliği
- API key'leri asla git'e commit etmeyin
- `.env` dosyasını `.gitignore`'a ekleyin
- Production'da environment variables kullanın

### 2. Secret Management
Production için secret management kullanın:

```python
# AWS Secrets Manager örneği
import boto3

def get_secret(secret_name):
    client = boto3.client('secretsmanager')
    response = client.get_secret_value(SecretId=secret_name)
    return response['SecretString']

IBM_BOB_API_KEY = get_secret('ibm-bob-api-key')
```

### 3. API Key Rotation
Düzenli olarak API key'leri yenileyin:
- Her 90 günde bir
- Güvenlik ihlali durumunda hemen

---

## 📚 Ek Kaynaklar

### IBM Dokümantasyonu
- **IBM Bob**: https://www.ibm.com/docs/bob
- **watsonx.ai**: https://www.ibm.com/docs/watsonx-ai
- **watsonx Orchestrate**: https://www.ibm.com/docs/watsonx-orchestrate

### SDK'lar
- **watsonx Python SDK**: https://github.com/IBM/watsonx-ai-python-sdk
- **IBM Cloud SDK**: https://github.com/IBM/ibm-cloud-sdk-python

### Destek
- **IBM Cloud Support**: https://cloud.ibm.com/unifiedsupport
- **Community Forum**: https://community.ibm.com/

---

## ✅ Checklist

Gerçek API'lara geçmeden önce:

- [ ] IBM Cloud hesabı oluşturuldu
- [ ] Tüm API key'ler alındı
- [ ] `.env` dosyası yapılandırıldı
- [ ] Test script çalıştırıldı
- [ ] API key'ler doğrulandı
- [ ] Caching aktif edildi
- [ ] Rate limiting yapılandırıldı
- [ ] Monitoring kuruldu
- [ ] Backup plan hazırlandı (mock'lara geri dönüş)

---

**Not**: Bu entegrasyon için IBM Cloud ücretsiz tier'ı kullanabilirsiniz, ancak production kullanımı için ücretli plan gerekebilir. Maliyet tahminleri için IBM Cloud pricing calculator'ı kullanın.

Made with ❤️ by AI DevOps Co-Pilot Team