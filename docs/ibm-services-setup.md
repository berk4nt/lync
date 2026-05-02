# IBM Services Setup Guide

## 🎯 Gerekli IBM Servisleri

Bu proje için 3 IBM servisi gereklidir:
1. **IBM Bob** - Code analysis
2. **watsonx.ai** - LLM for risk scoring
3. **watsonx Orchestrate** - Workflow automation

## 📋 Adım Adım Kurulum

### 1. IBM Cloud Hesabı Oluşturma

1. [IBM Cloud](https://cloud.ibm.com/registration) adresinden ücretsiz hesap oluşturun
2. Email doğrulaması yapın
3. IBM Cloud Console'a giriş yapın

### 2. watsonx.ai Erişimi

#### Ücretsiz Deneme
1. IBM Cloud Console → Catalog → AI / Machine Learning
2. "watsonx.ai" servisini bulun
3. "Lite" (ücretsiz) planı seçin
4. Servis oluşturun

#### API Credentials
```bash
# IBM Cloud CLI kurulumu
curl -fsSL https://clis.cloud.ibm.com/install/linux | sh

# Login
ibmcloud login

# watsonx.ai API key oluşturma
ibmcloud iam api-key-create watsonx-api-key -d "API key for watsonx.ai"
```

#### Environment Variables
```bash
WATSONX_API_KEY=your_api_key_here
WATSONX_PROJECT_ID=your_project_id
WATSONX_URL=https://us-south.ml.cloud.ibm.com
```

### 3. IBM Bob Erişimi

**Not**: IBM Bob, IBM'in internal code analysis tool'udur. Hackathon katılımcıları için özel erişim gerekebilir.

#### Hackathon Katılımcıları İçin
1. Hackathon organizatörlerine başvurun
2. IBM Bob API endpoint ve credentials alın
3. Sandbox environment erişimi isteyin

#### Alternatif: Mock Implementation
Gerçek API erişimi yoksa, mock implementation kullanın:
```python
# Mock Bob service ile geliştirmeye devam edebilirsiniz
USE_MOCK_BOB=true
```

### 4. watsonx Orchestrate Erişimi

#### Setup
1. IBM Cloud Console → watsonx Orchestrate
2. Workspace oluşturun
3. Skills ekleyin:
   - Slack integration
   - Jira integration
   - GitHub Actions

#### API Configuration
```bash
ORCHESTRATE_API_KEY=your_orchestrate_key
ORCHESTRATE_WORKSPACE_ID=your_workspace_id
ORCHESTRATE_URL=https://orchestrate.ibm.com/api
```

### 5. Entegrasyon Testi

#### Test Script
```python
# scripts/test-ibm-services.py
import asyncio
from app.services.bob_service import BobService
from app.services.watsonx_service import WatsonxService

async def test_services():
    # Test Bob
    bob = BobService(use_mock=False)
    result = await bob.analyze_pr("sample diff")
    print(f"Bob test: {'✓' if result else '✗'}")
    
    # Test watsonx.ai
    watsonx = WatsonxService()
    score = await watsonx.calculate_risk_score({})
    print(f"watsonx test: {'✓' if score else '✗'}")

asyncio.run(test_services())
```

## 🔐 Güvenlik Best Practices

1. **API Keys**: Asla git'e commit etmeyin
2. **Environment Variables**: `.env` dosyası kullanın
3. **Secrets Management**: Production'da IBM Cloud Secrets Manager kullanın
4. **Rate Limiting**: API quota'larını takip edin

## 📊 API Quota Limitleri

### watsonx.ai Lite Plan
- **Requests**: 1000/month
- **Tokens**: 100K/month
- **Models**: granite-13b-chat-v2

### Öneriler
- Cache kullanın (Redis)
- Batch processing yapın
- Demo için sabit test case'leri hazırlayın

## 🆘 Sorun Giderme

### "API Key Invalid" Hatası
```bash
# API key'i yeniden oluşturun
ibmcloud iam api-key-create watsonx-api-key-new -d "New API key"
```

### "Quota Exceeded" Hatası
- Mock mode'a geçin: `USE_MOCK_SERVICES=true`
- Cache'i kontrol edin
- Lite plan'dan paid plan'a geçin

### IBM Bob Erişim Sorunu
- Hackathon organizatörlerine ulaşın
- Mock implementation kullanın
- Alternatif: OpenAI Codex API (geçici)

## 📞 Destek

- **IBM Cloud Support**: https://cloud.ibm.com/unifiedsupport
- **watsonx Documentation**: https://www.ibm.com/docs/en/watsonx
- **Hackathon Slack**: #ibm-bob-support (varsa)

## ✅ Checklist

- [ ] IBM Cloud hesabı oluşturuldu
- [ ] watsonx.ai servisi aktif
- [ ] API keys oluşturuldu ve test edildi
- [ ] Environment variables ayarlandı
- [ ] Mock services test edildi
- [ ] Real services test edildi (erişim varsa)