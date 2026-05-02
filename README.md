# 🤖 AI DevOps Co-Pilot

**Pre-Deployment Risk Analyzer for Regulated Enterprises**

IBM Bob + watsonx.ai + watsonx Orchestrate ile güçlendirilmiş, pull request bazlı risk analizi ve otomatik workflow yönetimi sistemi.

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-green.svg)](https://fastapi.tiangolo.com/)

---

## 🎯 Problem

Modern yazılım ekiplerinde günde onlarca pull request açılır ve bunların her biri manuel code review'a dayanır. İnsan reviewer'lar:
- Değişikliğin geniş kapsamlı etkilerini göremez
- Test coverage, config drift, dependency etkilerini manuel kontrol eder
- Zaman baskısı altında "merge" der ve sorun production'da ortaya çıkar

**Sonuç**: DORA 2023 raporuna göre change failure rate %5-46 arasında değişiyor.

## 💡 Çözüm

AI DevOps Co-Pilot, **proactive** bir yaklaşımla:
1. **IBM Bob** ile kod değişikliklerini yapısal olarak analiz eder
2. **watsonx.ai** ile semantik risk skorlaması yapar
3. **watsonx Orchestrate** ile risk seviyesine göre otomatik aksiyonlar tetikler

### 🌟 Temel Farklılaşma

| Özellik | GitHub Copilot | CodeRabbit | Snyk | **AI DevOps Co-Pilot** |
|---------|----------------|------------|------|------------------------|
| On-premise | ❌ | ❌ | ⚠️ | ✅ |
| Uçtan uca workflow | ❌ | ❌ | ❌ | ✅ |
| Deployment kontrolü | ❌ | ❌ | ❌ | ✅ |
| Regüle sektörlere uygun | ❌ | ❌ | ⚠️ | ✅ |
| Persona-aware açıklamalar | ❌ | ⚠️ | ❌ | ✅ |

---

## 🏗️ Mimari

```
GitHub PR → Webhook → IBM Bob (Analiz) → watsonx.ai (Risk Skoru) 
→ watsonx Orchestrate (Workflow) → GitHub/Slack/Jira (Aksiyonlar)
```

### Katmanlar

1. **Code Intelligence Layer (IBM Bob)**
   - AST parsing ve dependency graph
   - Kritik iş akışı tespiti
   - Test coverage mapping

2. **AI Insight Layer (watsonx.ai)**
   - Risk skorlama (0-100)
   - Persona-aware açıklamalar (Junior Dev, Senior Dev, Manager, SRE)
   - Güven seviyesi hesaplama

3. **Automation Layer (watsonx Orchestrate)**
   - Risk bazlı workflow routing
   - Multi-sistem koordinasyonu (GitHub, Slack, Jira)
   - Deployment freeze/unfreeze

### Risk Bazlı Aksiyon Matrisi

| Risk Seviyesi | Skor | Aksiyonlar |
|---------------|------|------------|
| **LOW** | 0-30 | ✅ Auto-approve comment |
| **MEDIUM** | 31-65 | 👥 2 reviewer zorunluluğu + Slack bildirimi |
| **HIGH** | 66-85 | 🚫 Deployment freeze + Jira ticket + Team alert |
| **CRITICAL** | 86-100 | ⛔ PR block + Lead/SRE alert + Postmortem prep |

---

## 🚀 Hızlı Başlangıç

### Gereksinimler

- Python 3.11+
- Docker & Docker Compose
- Node.js 18+ (Dashboard için)
- IBM Cloud hesabı (opsiyonel - mock mode ile çalışabilir)

### Kurulum

```bash
# Repository'yi klonla
git clone https://github.com/your-org/ai-devops-copilot.git
cd ai-devops-copilot

# Environment variables
cp .env.example .env
# .env dosyasını düzenle

# Docker ile başlat
docker-compose up -d

# Backend çalışıyor mu kontrol et
curl http://localhost:8000/health

# Dashboard
open http://localhost:3000
```

### Mock Mode ile Geliştirme

IBM servislerine erişiminiz yoksa mock mode ile başlayın:

```bash
# .env dosyasında
USE_MOCK_SERVICES=true
```

Mock mode, gerçek API'lere benzer davranış sergiler ve geliştirme için idealdir.

---

## 📖 Kullanım

### 1. GitHub Webhook Kurulumu

```bash
# Repository Settings → Webhooks → Add webhook
Payload URL: https://your-domain.com/webhook/github
Content type: application/json
Secret: <GITHUB_WEBHOOK_SECRET>
Events: Pull requests
```

### 2. PR Açma

```bash
git checkout -b feature/payment-refactor
# Kod değişiklikleri yap
git commit -m "Refactor payment service"
git push origin feature/payment-refactor
# GitHub'da PR aç
```

### 3. Otomatik Analiz

Sistem otomatik olarak:
1. PR diff'ini analiz eder
2. Risk skorunu hesaplar
3. Persona-aware açıklamalar üretir
4. Uygun workflow'u tetikler
5. GitHub'a yorum ekler

### 4. Dashboard'da İzleme

```
http://localhost:3000
```

- PR listesi ve risk skorları
- Trend grafikleri
- Team metrikleri
- Audit log

---

## 🎨 Demo Senaryoları

Proje 5 farklı risk seviyesi için demo senaryoları içerir:

### Senaryo 1: LOW Risk (Score: 15)
```
PR: Update README.md
✅ Auto-approved
```

### Senaryo 2: MEDIUM Risk (Score: 45)
```
PR: Add logging to user service
👥 2 reviewers required
📢 Slack notification sent
```

### Senaryo 3: HIGH Risk (Score: 72)
```
PR: Refactor payment retry logic
🚫 Deployment frozen
🎫 Jira ticket created (PAYMENT-892)
📢 Team alerted
```

### Senaryo 4: CRITICAL Risk (Score: 91)
```
PR: Change database connection pooling
⛔ PR blocked
🚨 Engineering lead + SRE alerted
📋 Postmortem template prepared
```

### Senaryo 5: Edge Case (Score: 38)
```
PR: Fix typo in error message (but in critical path)
👥 Review required
📝 Detailed explanation provided
```

---

## 🔧 Konfigürasyon

### Environment Variables

```bash
# App
APP_NAME=AI DevOps Co-Pilot
DEBUG=true

# IBM Services
USE_MOCK_SERVICES=true
IBM_BOB_API_KEY=your_bob_key
WATSONX_API_KEY=your_watsonx_key
WATSONX_PROJECT_ID=your_project_id
ORCHESTRATE_API_KEY=your_orchestrate_key

# Database
DATABASE_URL=postgresql+asyncpg://user:pass@localhost/copilot

# Redis
REDIS_URL=redis://localhost:6379

# GitHub
GITHUB_WEBHOOK_SECRET=your_webhook_secret
GITHUB_TOKEN=your_github_token

# Slack
SLACK_WEBHOOK_URL=your_slack_webhook

# Jira
JIRA_URL=https://your-domain.atlassian.net
JIRA_EMAIL=your_email
JIRA_API_TOKEN=your_jira_token
```

### Risk Skorlama Özelleştirme

```python
# backend/app/config.py
RISK_WEIGHTS = {
    "critical_path_touched": 30,
    "missing_tests": 25,
    "config_changed": 20,
    "high_dependency_impact": 15,
    "env_variable_changed": 10
}
```

---

## 📊 API Dokümantasyonu

### Webhook Endpoint

```http
POST /webhook/github
Content-Type: application/json
X-Hub-Signature-256: sha256=...

{
  "action": "opened",
  "number": 1247,
  "pull_request": { ... }
}
```

### Dashboard API

```http
GET /api/prs?limit=10
GET /api/prs/{pr_id}
GET /api/trends?days=30
GET /api/metrics
```

Detaylı API dokümantasyonu: http://localhost:8000/docs

---

## 🧪 Test

```bash
# Backend testleri
cd backend
pytest

# Specific test
pytest tests/test_bob_service.py -v

# Coverage
pytest --cov=app tests/

# Integration tests
pytest tests/test_integration.py
```

---

## 📦 Deployment

### Docker Production Build

```bash
# Build
docker-compose -f docker-compose.prod.yml build

# Deploy
docker-compose -f docker-compose.prod.yml up -d
```

### IBM Cloud Code Engine

```bash
# Login
ibmcloud login

# Deploy backend
ibmcloud ce application create \
  --name copilot-backend \
  --image your-registry/copilot-backend:latest \
  --port 8000

# Deploy frontend
ibmcloud ce application create \
  --name copilot-frontend \
  --image your-registry/copilot-frontend:latest \
  --port 3000
```

### On-Premise (OpenShift)

```bash
# Apply Kubernetes manifests
kubectl apply -f k8s/
```

Detaylı deployment guide: [`docs/deployment-guide.md`](docs/deployment-guide.md)

---

## 📚 Dokümantasyon

- [**Mimari Dokümantasyonu**](docs/architecture.md) - Sistem mimarisi ve katmanlar
- [**IBM Servis Kurulumu**](docs/ibm-services-setup.md) - IBM Cloud ve API erişimi
- [**İmplementasyon Planı**](docs/implementation-plan.md) - 3 günlük MVP geliştirme planı
- [**API Reference**](http://localhost:8000/docs) - OpenAPI/Swagger dokümantasyonu

---

## 🎯 Hedef KPI'lar

| Metrik | Mevcut Durum | Hedef | İyileşme |
|--------|--------------|-------|----------|
| Change Failure Rate | %15-20 | %10-14 | %30 ↓ |
| MTTR (Deploy Issue) | 4-8 saat | 3-6 saat | %25 ↓ |
| Onboarding Süresi | 3-6 hafta | 2-4 hafta | %40 ↓ |
| Code Review Süresi | 1-2 gün | 0.5-1.5 gün | %35 ↓ |
| Production Incidents | 8-12/ay | 5-9/ay | %30 ↓ |

---

## 🗺️ Roadmap

### ✅ MVP (3 gün)
- [x] Pre-deployment risk analysis
- [x] Risk-based workflow automation
- [x] Dashboard ve raporlama
- [x] Mock IBM services

### 🚧 Faz 1 (0-3 ay)
- [ ] Self-Healing DevOps
  - Auto test generation
  - Config fix suggestions
  - Refactor patch suggestions
- [ ] Gerçek IBM servis entegrasyonları
- [ ] Advanced caching ve performance optimization

### 📋 Faz 2 (3-6 ay)
- [ ] Onboarding Mode
  - Interactive kod tabanı turu
  - Kişiselleştirilmiş öğrenme yol haritası
- [ ] Multi-language support (Java, Go, C#)
- [ ] Custom risk rules (DSL)

### 🎯 Faz 3 (6-12 ay)
- [ ] Historical pattern learning
- [ ] Fine-tuned risk model
- [ ] Pilot kuruluş A/B test
- [ ] IBM Cloud Marketplace

---

## 🤝 Katkıda Bulunma

Katkılarınızı bekliyoruz! Lütfen şu adımları izleyin:

1. Fork yapın
2. Feature branch oluşturun (`git checkout -b feature/amazing-feature`)
3. Commit yapın (`git commit -m 'Add amazing feature'`)
4. Push edin (`git push origin feature/amazing-feature`)
5. Pull Request açın

---

## 📄 Lisans

Bu proje MIT lisansı altında lisanslanmıştır. Detaylar için [LICENSE](LICENSE) dosyasına bakın.

---

## 👥 Ekip

**IBM Bob Hackathon 2026**

- Developer 1 - Backend & IBM Services
- Developer 2 - Frontend & Integrations

---

## 🙏 Teşekkürler

- IBM Bob ekibine kod analizi yetenekleri için
- IBM watsonx.ai ekibine LLM desteği için
- IBM watsonx Orchestrate ekibine workflow automation için

---

## 📞 İletişim

- **Email**: team@ai-devops-copilot.com
- **Slack**: #ai-devops-copilot
- **Issues**: [GitHub Issues](https://github.com/your-org/ai-devops-copilot/issues)

---

## 🔗 Bağlantılar

- [IBM Bob Documentation](https://ibm.com/bob)
- [watsonx.ai Documentation](https://ibm.com/watsonx)
- [watsonx Orchestrate Documentation](https://ibm.com/orchestrate)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Next.js Documentation](https://nextjs.org/docs)

---

<div align="center">

**Made with ❤️ for IBM Bob Hackathon 2026**

[⭐ Star us on GitHub](https://github.com/your-org/ai-devops-copilot)

</div>