# AI DevOps Co-Pilot - Sistem Mimarisi

## 🏛️ Mimari Genel Bakış

```
┌─────────────────────────────────────────────────────────────────────┐
│                          GitHub Repository                           │
│                     (Pull Request Events)                            │
└────────────────────────────┬────────────────────────────────────────┘
                             │ Webhook
                             ▼
┌─────────────────────────────────────────────────────────────────────┐
│                      FastAPI Backend Service                         │
│  ┌──────────────────────────────────────────────────────────────┐  │
│  │              Webhook Receiver & Router                        │  │
│  │  • Signature validation                                       │  │
│  │  • Event parsing                                              │  │
│  │  • Background job queue                                       │  │
│  └────────────────────┬─────────────────────────────────────────┘  │
│                       │                                              │
│  ┌────────────────────▼─────────────────────────────────────────┐  │
│  │         Code Intelligence Layer (IBM Bob)                     │  │
│  │  • Diff parsing & AST analysis                                │  │
│  │  • Dependency graph generation                                │  │
│  │  • Critical path detection                                    │  │
│  │  • Test coverage mapping                                      │  │
│  └────────────────────┬─────────────────────────────────────────┘  │
│                       │                                              │
│  ┌────────────────────▼─────────────────────────────────────────┐  │
│  │         AI Insight Layer (watsonx.ai)                         │  │
│  │  • Risk score calculation (0-100)                             │  │
│  │  • Confidence estimation                                      │  │
│  │  • Persona-aware explanations                                 │  │
│  │    - Junior Developer                                         │  │
│  │    - Senior Developer                                         │  │
│  │    - Engineering Manager                                      │  │
│  │    - SRE/On-call                                              │  │
│  └────────────────────┬─────────────────────────────────────────┘  │
│                       │                                              │
│  ┌────────────────────▼─────────────────────────────────────────┐  │
│  │      Automation Layer (watsonx Orchestrate)                   │  │
│  │  • Risk-based workflow routing                                │  │
│  │  • Multi-system coordination                                  │  │
│  │  • Action execution & tracking                                │  │
│  └────────────────────┬─────────────────────────────────────────┘  │
│                       │                                              │
└───────────────────────┼──────────────────────────────────────────────┘
                        │
        ┌───────────────┼───────────────┐
        │               │               │
        ▼               ▼               ▼
┌──────────────┐ ┌──────────────┐ ┌──────────────┐
│   GitHub     │ │    Slack     │ │     Jira     │
│   Actions    │ │  Webhooks    │ │   REST API   │
│              │ │              │ │              │
│ • PR comment │ │ • Notify     │ │ • Create     │
│ • Status     │ │   teams      │ │   tickets    │
│ • Freeze     │ │ • Thread     │ │ • Update     │
│   deploy     │ │   updates    │ │   priority   │
└──────────────┘ └──────────────┘ └──────────────┘

┌─────────────────────────────────────────────────────────────────────┐
│                        Data Layer                                    │
│  ┌──────────────────┐         ┌──────────────────┐                 │
│  │   PostgreSQL     │         │      Redis       │                 │
│  │                  │         │                  │                 │
│  │ • PR history     │         │ • AST cache      │                 │
│  │ • Analysis       │         │ • Rate limiting  │                 │
│  │   results        │         │ • Session data   │                 │
│  │ • Audit logs     │         │                  │                 │
│  └──────────────────┘         └──────────────────┘                 │
└─────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────┐
│                    Dashboard (Next.js)                               │
│  • Risk trend visualization                                          │
│  • PR analysis history                                               │
│  • Team metrics & KPIs                                               │
│  • Real-time notifications                                           │
└─────────────────────────────────────────────────────────────────────┘
```

## 🔄 Detaylı Akış Diyagramları

### 1. Pull Request Analysis Flow

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant GH as GitHub
    participant WH as Webhook Handler
    participant Bob as IBM Bob Service
    participant WX as watsonx.ai
    participant Orch as Orchestrate
    participant DB as Database
    participant Slack as Slack
    participant Jira as Jira

    Dev->>GH: Open/Update PR
    GH->>WH: POST /webhook/github
    WH->>WH: Validate signature
    WH->>DB: Store PR metadata
    WH-->>GH: 200 OK (fast response)
    
    WH->>Bob: Analyze diff
    Bob->>Bob: Parse AST
    Bob->>Bob: Build dependency graph
    Bob->>Bob: Detect critical paths
    Bob-->>WH: Analysis result
    
    WH->>WX: Calculate risk score
    Note over WX: Structured features +<br/>diff summary
    WX->>WX: Generate risk score
    WX->>WX: Create persona explanations
    WX-->>WH: Risk assessment
    
    WH->>DB: Store analysis
    
    WH->>Orch: Trigger workflow
    
    alt Risk: LOW (0-30)
        Orch->>GH: Post approval comment
    else Risk: MEDIUM (31-65)
        Orch->>GH: Request 2 reviewers
        Orch->>Slack: Notify team
    else Risk: HIGH (66-85)
        Orch->>GH: Freeze deployment
        Orch->>Jira: Create ticket
        Orch->>Slack: Alert team
    else Risk: CRITICAL (86-100)
        Orch->>GH: Block PR
        Orch->>Slack: Alert leads + SRE
        Orch->>Jira: Create high-priority ticket
    end
    
    Orch-->>WH: Actions completed
    WH->>DB: Log actions
```

### 2. Risk Scoring Algorithm

```
Input Features (from IBM Bob):
├── critical_path_touched: boolean
├── missing_tests: boolean
├── config_changed: boolean
├── env_variable_changed: string[]
├── dependency_impact: number
├── lines_changed: number
├── files_changed: number
└── affected_services: string[]

Deterministic Base Score:
base_score = (
    critical_path_touched * 30 +
    missing_tests * 25 +
    config_changed * 20 +
    (dependency_impact > 5) * 15 +
    (lines_changed > 200) * 10
)

watsonx.ai Enhancement:
├── Semantic understanding of diff
├── Context from commit messages
├── Historical pattern matching
└── Confidence estimation

Final Risk Score = weighted_average(
    base_score * 0.4,
    watsonx_score * 0.6
)

Risk Level Mapping:
├── 0-30:   LOW
├── 31-65:  MEDIUM
├── 66-85:  HIGH
└── 86-100: CRITICAL
```

## 🎯 Katman Detayları

### Layer 1: Code Intelligence (IBM Bob)

**Sorumluluklar:**
- PR diff'ini parse etme
- AST (Abstract Syntax Tree) oluşturma
- Dependency graph çıkarma
- Kritik iş akışlarını tespit etme
- Test coverage mapping

**Çıktı Formatı:**
```json
{
  "pr_id": "PR-1247",
  "changed_files": [
    {
      "path": "src/services/paymentService.js",
      "type": "core_business_logic",
      "lines_added": 47,
      "lines_removed": 12,
      "has_corresponding_test": false,
      "functions_modified": [
        "processPayment",
        "validateCard"
      ]
    }
  ],
  "affected_services": ["payment", "order", "notification"],
  "dependency_impact": {
    "direct": 3,
    "transitive": 11
  },
  "risk_indicators": {
    "critical_path_touched": true,
    "missing_tests": true,
    "config_changed": true,
    "env_variable_changed": ["PAYMENT_GATEWAY_URL"]
  }
}
```

### Layer 2: AI Insight (watsonx.ai)

**Sorumluluklar:**
- Yapısal veriyi semantik anlama dönüştürme
- Risk skoru hesaplama (0-100)
- Güven seviyesi belirleme
- Persona-aware açıklamalar üretme

**Prompt Template:**
```
You are an expert DevOps risk analyzer. Analyze this pull request:

Structured Features:
- Critical path touched: {critical_path}
- Missing tests: {missing_tests}
- Config changed: {config_changed}
- Dependency impact: {dependency_impact}

Diff Summary:
{diff_summary}

Provide:
1. Risk score (0-100)
2. Risk level (LOW/MEDIUM/HIGH/CRITICAL)
3. Primary concerns (list)
4. Confidence (0-1)

Output as JSON.
```

**Persona Templates:**

1. **Junior Developer:**
```
Focus: Step-by-step guidance
Tone: Educational, supportive
Content: 
- What files to review
- Common pitfalls to avoid
- Documentation links
- Suggested learning resources
```

2. **Senior Developer:**
```
Focus: Technical depth
Tone: Analytical, detailed
Content:
- Architectural impact
- Alternative approaches
- Regression risk analysis
- Performance implications
```

3. **Engineering Manager:**
```
Focus: Business impact
Tone: Strategic, concise
Content:
- Impact on delivery timeline
- Resource requirements
- Deployment decision recommendation
- Risk mitigation options
```

4. **SRE/On-call:**
```
Focus: Operational readiness
Tone: Actionable, urgent
Content:
- Production monitoring points
- Rollback procedures
- Alert configuration
- Incident response plan
```

### Layer 3: Automation (watsonx Orchestrate)

**Risk-Based Action Matrix:**

| Risk Level | Score Range | Actions |
|------------|-------------|---------|
| **LOW** | 0-30 | • Auto-approve comment<br>• Add persona summaries |
| **MEDIUM** | 31-65 | • Require 2 reviewers<br>• Create test task<br>• Slack #engineering notification |
| **HIGH** | 66-85 | • Freeze deployment pipeline<br>• Create Jira ticket (High priority)<br>• Notify affected teams |
| **CRITICAL** | 86-100 | • Block PR merge<br>• Alert engineering lead + SRE<br>• Prepare postmortem template |

**Workflow Orchestration:**
```python
async def execute_workflow(risk_level: str, analysis: Analysis):
    actions = []
    
    if risk_level == "LOW":
        actions.append(github.post_approval_comment())
        actions.append(github.add_persona_comments())
    
    elif risk_level == "MEDIUM":
        actions.append(github.request_reviewers(count=2))
        actions.append(jira.create_test_task())
        actions.append(slack.notify_channel("#engineering"))
    
    elif risk_level == "HIGH":
        actions.append(github.freeze_deployment())
        actions.append(jira.create_ticket(priority="High"))
        actions.append(slack.notify_teams(analysis.affected_services))
    
    elif risk_level == "CRITICAL":
        actions.append(github.block_pr())
        actions.append(slack.alert_leads())
        actions.append(slack.alert_sre_oncall())
        actions.append(jira.create_ticket(priority="Critical"))
        actions.append(jira.prepare_postmortem())
    
    # Execute all actions concurrently
    results = await asyncio.gather(*actions)
    return results
```

## 🗄️ Veri Modeli

### Core Entities

```python
# Pull Request
class PullRequest:
    id: int
    pr_number: int
    repository: str
    title: str
    author: str
    status: str  # open, merged, closed
    created_at: datetime
    updated_at: datetime

# Analysis Result
class PRAnalysis:
    id: int
    pr_id: int
    risk_score: int  # 0-100
    risk_level: str  # LOW, MEDIUM, HIGH, CRITICAL
    confidence: float  # 0-1
    bob_analysis: dict
    watsonx_analysis: dict
    analysis_timestamp: datetime

# Risk Indicators
class RiskIndicator:
    id: int
    analysis_id: int
    indicator_type: str
    indicator_value: bool
    weight: float
    description: str

# Persona Explanation
class PersonaExplanation:
    id: int
    analysis_id: int
    persona: str  # junior_dev, senior_dev, manager, sre
    explanation: str

# Workflow Action
class WorkflowAction:
    id: int
    analysis_id: int
    action_type: str
    action_status: str  # pending, completed, failed
    action_data: dict
    executed_at: datetime
```

## 🔐 Güvenlik Mimarisi

### Authentication & Authorization
- GitHub webhook signature validation (HMAC-SHA256)
- API key rotation policy
- Role-based access control (RBAC)
- Audit logging for all actions

### Data Privacy
- On-premise deployment option
- No code sent to external services (IBM ecosystem only)
- Encrypted data at rest (PostgreSQL encryption)
- Encrypted data in transit (TLS 1.3)

### Rate Limiting
```python
# Redis-based rate limiting
@rate_limit(max_requests=100, window=60)  # 100 req/min
async def webhook_handler():
    pass
```

## 📊 Observability

### Metrics (Prometheus)
- `pr_analysis_duration_seconds` - Analysis latency
- `risk_score_distribution` - Score histogram
- `workflow_action_success_rate` - Action success %
- `api_request_total` - Request counter
- `cache_hit_rate` - Redis cache efficiency

### Logging (Structured JSON)
```json
{
  "timestamp": "2026-05-01T22:43:00Z",
  "level": "INFO",
  "service": "webhook-handler",
  "pr_number": 1247,
  "repository": "org/repo",
  "risk_score": 78,
  "risk_level": "HIGH",
  "duration_ms": 2340,
  "actions_triggered": ["freeze_deployment", "create_jira_ticket"]
}
```

### Alerting
- High error rate (>5% in 5min)
- API quota near limit (>80%)
- Analysis duration spike (>10s)
- Workflow action failures

## 🚀 Deployment Architecture

### Development
```
Docker Compose:
├── FastAPI (port 8000)
├── PostgreSQL (port 5432)
├── Redis (port 6379)
└── Next.js (port 3000)
```

### Production (IBM Cloud Code Engine)
```
├── Backend Service (auto-scaling 1-10 instances)
├── PostgreSQL (IBM Cloud Databases)
├── Redis (IBM Cloud Databases)
├── Frontend (Static hosting / CDN)
└── Load Balancer (IBM Cloud)
```

### On-Premise (OpenShift)
```
├── OpenShift Cluster
├── Backend Pods (3 replicas)
├── PostgreSQL StatefulSet
├── Redis StatefulSet
└── Ingress Controller
```

## 📈 Scalability Considerations

### Horizontal Scaling
- Stateless backend services
- Background job queue (Celery/RQ)
- Database read replicas
- Redis cluster mode

### Performance Optimization
- AST result caching (Redis, 1 hour TTL)
- Database query optimization (indexes)
- Async I/O throughout
- Connection pooling

### Cost Optimization
- Cache frequently analyzed files
- Batch similar PRs
- Use mock services in dev/test
- Monitor API quota usage

## 🔄 Disaster Recovery

### Backup Strategy
- PostgreSQL: Daily full backup + WAL archiving
- Redis: RDB snapshots every 6 hours
- Configuration: Git-based (Infrastructure as Code)

### Recovery Procedures
- RTO (Recovery Time Objective): 1 hour
- RPO (Recovery Point Objective): 6 hours
- Automated failover for critical services
- Regular DR drills (quarterly)