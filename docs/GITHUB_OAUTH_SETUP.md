# GitHub OAuth Kurulum Kılavuzu

Bu dokümanda, AI DevOps Co-Pilot projesinde GitHub OAuth entegrasyonunu nasıl kuracağınızı öğreneceksiniz.

## 📋 İçindekiler

1. [GitHub OAuth App Oluşturma](#github-oauth-app-oluşturma)
2. [Backend Yapılandırması](#backend-yapılandırması)
3. [Dashboard Entegrasyonu](#dashboard-entegrasyonu)
4. [Test Etme](#test-etme)
5. [Sorun Giderme](#sorun-giderme)

---

## 🔧 GitHub OAuth App Oluşturma

### Adım 1: GitHub Settings'e Git

1. GitHub'da oturum açın
2. Sağ üst köşedeki profil fotoğrafınıza tıklayın
3. **Settings** > **Developer settings** > **OAuth Apps** seçin
4. **New OAuth App** butonuna tıklayın

### Adım 2: OAuth App Bilgilerini Girin

**Application name:**
```
AI DevOps Co-Pilot (Development)
```

**Homepage URL:**
```
http://localhost:8501
```

**Application description:**
```
Pre-Deployment Risk Analyzer for Regulated Enterprises
```

**Authorization callback URL:**
```
http://localhost:8000/auth/github/callback
```

### Adım 3: Client ID ve Secret Alın

1. **Register application** butonuna tıklayın
2. **Client ID**'yi kopyalayın
3. **Generate a new client secret** butonuna tıklayın
4. **Client Secret**'ı kopyalayın (bir daha gösterilmeyecek!)

---

## ⚙️ Backend Yapılandırması

### 1. Environment Variables

`backend/.env` dosyasını oluşturun veya güncelleyin:

```bash
# GitHub OAuth
GITHUB_CLIENT_ID=your_client_id_here
GITHUB_CLIENT_SECRET=your_client_secret_here
GITHUB_OAUTH_REDIRECT_URI=http://localhost:8000/auth/github/callback
```

### 2. Backend'i Yeniden Başlatın

Docker kullanıyorsanız:
```bash
docker-compose restart backend
```

Lokal çalıştırıyorsanız:
```bash
cd backend
uvicorn app.main:app --reload
```

### 3. API Endpoint'lerini Test Edin

```bash
# Health check
curl http://localhost:8000/health

# OAuth endpoints
curl http://localhost:8000/docs
# Swagger UI'da /auth/github/* endpoint'lerini göreceksiniz
```

---

## 🎨 Dashboard Entegrasyonu

### GitHub OAuth Flow

1. **Login Button**: Kullanıcı "Connect GitHub" butonuna tıklar
2. **Redirect**: Backend'e yönlendirilir (`/auth/github/login`)
3. **GitHub Authorization**: GitHub'a yönlendirilir, izinleri onaylar
4. **Callback**: Backend'e geri döner (`/auth/github/callback`)
5. **Token Storage**: Access token alınır ve session'da saklanır
6. **Repository Access**: Kullanıcı repo'larını görebilir ve PR'ları çekebilir

### Dashboard Kullanımı

Dashboard'da yeni bir "GitHub" sayfası eklenecek:

**Özellikler:**
- GitHub'a bağlan butonu
- Kullanıcı bilgileri (avatar, username, email)
- Repository listesi
- PR listesi (repository seçildikten sonra)
- PR analiz butonu

---

## 🧪 Test Etme

### 1. Backend Test

```bash
# Terminal'de
curl -X GET "http://localhost:8000/auth/github/login"
```

Bu komut sizi GitHub authorization sayfasına yönlendirecek bir URL döndürmelidir.

### 2. Dashboard Test

1. Dashboard'u açın: http://localhost:8501
2. "GitHub" sayfasına gidin
3. "Connect GitHub" butonuna tıklayın
4. GitHub'da izinleri onaylayın
5. Dashboard'a geri dönün
6. Repository'lerinizi görmelisiniz

### 3. API Test Script

```python
# test_github_oauth.py

import httpx
import asyncio

async def test_oauth_flow():
    async with httpx.AsyncClient() as client:
        # 1. Get authorization URL
        response = await client.get(
            "http://localhost:8000/auth/github/login"
        )
        print(f"Authorization URL: {response.url}")
        
        # 2. After manual authorization, test with token
        token = "your_access_token_here"
        
        # 3. Get user info
        response = await client.get(
            f"http://localhost:8000/auth/github/user?token={token}"
        )
        print(f"User: {response.json()}")
        
        # 4. Get repositories
        response = await client.get(
            f"http://localhost:8000/auth/github/repos?token={token}"
        )
        print(f"Repositories: {len(response.json()['repositories'])}")

if __name__ == "__main__":
    asyncio.run(test_oauth_flow())
```

---

## 🔒 Güvenlik

### 1. Client Secret Güvenliği

**❌ YAPMAYIN:**
- Client secret'ı frontend'de kullanmayın
- Git'e commit etmeyin
- Public repository'de paylaşmayın

**✅ YAPIN:**
- Backend'de saklayın
- Environment variable kullanın
- Production'da secret manager kullanın

### 2. Token Güvenliği

**Access Token Saklama:**
```python
# Backend'de session kullanın
from fastapi import Request, Response

@router.get("/callback")
async def callback(request: Request, response: Response, code: str):
    # Token al
    token_data = await exchange_code_for_token(code)
    
    # Session'da sakla (production'da Redis kullanın)
    request.session["github_token"] = token_data["access_token"]
    request.session["github_user"] = token_data["user"]
    
    return {"success": True}
```

### 3. Scope Yönetimi

Sadece gerekli izinleri isteyin:

```python
# Minimum scope
scope = "repo,read:user"

# Daha fazla izin gerekiyorsa
scope = "repo,read:user,user:email,write:repo_hook"
```

---

## 🐛 Sorun Giderme

### Hata: "redirect_uri_mismatch"

**Sebep:** Callback URL eşleşmiyor

**Çözüm:**
1. GitHub OAuth App settings'e gidin
2. Authorization callback URL'i kontrol edin
3. Tam olarak eşleşmeli: `http://localhost:8000/auth/github/callback`

### Hata: "bad_verification_code"

**Sebep:** Authorization code geçersiz veya süresi dolmuş

**Çözüm:**
1. OAuth flow'u yeniden başlatın
2. Code'u hemen kullanın (10 dakika geçerli)

### Hata: "401 Unauthorized"

**Sebep:** Client ID veya Secret yanlış

**Çözüm:**
1. `.env` dosyasını kontrol edin
2. GitHub OAuth App'ten yeni secret oluşturun
3. Backend'i yeniden başlatın

### Token Çalışmıyor

**Kontrol Listesi:**
- [ ] Token doğru alındı mı?
- [ ] Token expire olmadı mı?
- [ ] Scope'lar yeterli mi?
- [ ] API rate limit aşılmadı mı?

**Test:**
```bash
# Token'ı test et
curl -H "Authorization: token YOUR_TOKEN" \
     https://api.github.com/user
```

---

## 📊 API Endpoints

### Backend Endpoints

| Endpoint | Method | Açıklama |
|----------|--------|----------|
| `/auth/github/login` | GET | OAuth flow başlat |
| `/auth/github/callback` | GET | OAuth callback |
| `/auth/github/user` | GET | Kullanıcı bilgisi |
| `/auth/github/repos` | GET | Repository listesi |
| `/auth/github/repos/{owner}/{repo}/pulls` | GET | PR listesi |

### Örnek Kullanım

**1. Repository Listesi:**
```bash
curl -X GET "http://localhost:8000/auth/github/repos?token=YOUR_TOKEN&page=1&per_page=30"
```

**Response:**
```json
{
  "repositories": [
    {
      "id": 123456,
      "name": "my-repo",
      "full_name": "username/my-repo",
      "description": "My awesome repo",
      "private": false,
      "html_url": "https://github.com/username/my-repo",
      "clone_url": "https://github.com/username/my-repo.git",
      "default_branch": "main",
      "language": "Python",
      "updated_at": "2024-01-15T10:30:00Z"
    }
  ],
  "page": 1,
  "per_page": 30,
  "total": 1
}
```

**2. Pull Request Listesi:**
```bash
curl -X GET "http://localhost:8000/auth/github/repos/username/my-repo/pulls?token=YOUR_TOKEN&state=open"
```

**Response:**
```json
{
  "pull_requests": [
    {
      "number": 42,
      "title": "Add new feature",
      "state": "open",
      "user": {
        "login": "developer",
        "avatar_url": "https://avatars.githubusercontent.com/u/123456"
      },
      "created_at": "2024-01-15T10:00:00Z",
      "updated_at": "2024-01-15T11:00:00Z",
      "html_url": "https://github.com/username/my-repo/pull/42",
      "head": {
        "ref": "feature-branch",
        "sha": "abc123..."
      },
      "base": {
        "ref": "main",
        "sha": "def456..."
      }
    }
  ],
  "page": 1,
  "per_page": 30,
  "total": 1
}
```

---

## 🚀 Production Deployment

### 1. OAuth App (Production)

Production için ayrı bir OAuth App oluşturun:

**Homepage URL:**
```
https://your-domain.com
```

**Authorization callback URL:**
```
https://your-domain.com/auth/github/callback
```

### 2. Environment Variables

```bash
# Production .env
GITHUB_CLIENT_ID=prod_client_id
GITHUB_CLIENT_SECRET=prod_client_secret
GITHUB_OAUTH_REDIRECT_URI=https://your-domain.com/auth/github/callback
```

### 3. HTTPS Zorunluluğu

Production'da HTTPS kullanın:
- Let's Encrypt ile ücretsiz SSL
- Cloudflare ile SSL proxy
- AWS Certificate Manager

---

## 📚 Ek Kaynaklar

### GitHub Dokümantasyonu
- **OAuth Apps**: https://docs.github.com/en/developers/apps/building-oauth-apps
- **Scopes**: https://docs.github.com/en/developers/apps/building-oauth-apps/scopes-for-oauth-apps
- **API**: https://docs.github.com/en/rest

### Best Practices
- Token'ları güvenli saklayın
- Minimum scope kullanın
- Rate limiting uygulayın
- Error handling ekleyin
- Logging yapın

---

## ✅ Checklist

GitHub OAuth kurulumu için:

- [ ] GitHub OAuth App oluşturuldu
- [ ] Client ID ve Secret alındı
- [ ] `.env` dosyası yapılandırıldı
- [ ] Backend endpoint'leri test edildi
- [ ] Dashboard entegrasyonu tamamlandı
- [ ] OAuth flow test edildi
- [ ] Token güvenliği sağlandı
- [ ] Error handling eklendi
- [ ] Production OAuth App hazırlandı

---

**Not**: Development için `http://localhost` kullanabilirsiniz, ancak production'da mutlaka HTTPS kullanın.

Made with ❤️ by AI DevOps Co-Pilot Team