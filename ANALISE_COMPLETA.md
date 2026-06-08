# Análise Completa do PRD — Sistema Swarm de Agentes (Clínica de Psicologia)

**Gerado em:** 08/06/2026  
**Baseado no:** PRD v1.1.0 (`agents-psi.xml`)

---

## Sumário

1. [Visão Geral do Projeto](#1-visão-geral-do-projeto)
2. [Arquitetura do Sistema](#2-arquitetura-do-sistema)
3. [Estrutura de Diretórios Necessária](#3-estrutura-de-diretórios-necessária)
4. [Módulo a Módulo — O que precisa ser criado](#4-módulo-a-módulo--o-que-precisa-ser-criado)
5. [Docker Compose Detalhado](#5-docker-compose-detalhado)
6. [Agentes do Swarm](#6-agentes-do-swarm)
7. [Requisitos Funcionais (RF)](#7-requisitos-funcionais-rf)
8. [Requisitos Não-Funcionais (NRF)](#8-requisitos-não-funcionais-nrf)
9. [Estratégia de Testes](#9-estratégia-de-testes)
10. [CI/CD Pipeline](#10-cicd-pipeline)
11. [Segurança e Privacidade](#11-segurança-e-privacidade)
12. [Cronograma (Fases)](#12-cronograma-fases)
13. [Dependências e Tecnologias](#13-dependências-e-tecnologias)
14. [Riscos e Pontos de Atenção](#14-riscos-e-pontos-de-atenção)

---

## 1. Visão Geral do Projeto

**Produto:** Swarm de Agentes Autônomos de IA para automatização do funil de pacientes de clínica de psicologia online.

**Stack principal:**
- **LLM Local:** Ollama (modelo quantizado, ex: Llama 3 8B Q4)
- **Orquestração:** Hermes Agent (framework de agentes)
- **Mensageria:** Telegram Bot API (Long Polling)
- **Estado:** Redis 7 Alpine
- **Infra:** Docker Compose (local) → Hostinger VPS
- **CI/CD:** GitHub Actions
- **Linguagem:** Python 3.11+

**Ambientes:**
| Ambiente | Ollama | Redis | Deploy |
|----------|--------|-------|--------|
| Local | `host.docker.internal:11434` | Container interno | `docker compose up` |
| VPS (Hostinger) | Container ou host local | Container interno | GitHub Actions → SSH |

---

## 2. Arquitetura do Sistema

```
┌─────────────────────────────────────────────────────┐
│                    Telegram Bot                       │
│                   (Long Polling)                      │
└──────────────────────┬──────────────────────────────┘
                       │ HTTP
┌──────────────────────▼──────────────────────────────┐
│               telegram-gateway                       │
│   (Serviço Python: recebe/envia mensagens Telegram)   │
└──┬────────────────────┬─────────────────────────────┘
   │ Redis              │ HTTP/gRPC
┌──▼──────────┐  ┌─────▼──────────────────────────────┐
│  redis-memory │  │          hermes-core               │
│  (Estado/     │  │                                    │
│   Contexto)   │  │  ┌──────────────────────────────┐ │
└──────────────┘  │  │  Agente A - Recepcionista/    │ │
                  │  │            Triagem             │ │
                  │  ├──────────────────────────────┤ │
                  │  │  Agente B - Gerente de        │ │
                  │  │        Agendamento            │ │
                  │  │  Tools: list_available_slots  │ │
                  │  │         book_slot             │ │
                  │  ├──────────────────────────────┤ │
                  │  │  Agente C - Notificador       │ │
                  │  │        Interno                │ │
                  │  ├──────────────────────────────┤ │
                  │  │  Agente D - Social Media      │ │
                  │  │  (Expansão - Fase 5)          │ │
                  │  ├──────────────────────────────┤ │
                  │  │  Agente E - Prospector SDR    │ │
                  │  │  (Expansão - Fase 5)          │ │
                  │  └──────────────────────────────┘ │
                  │                                    │
                  │  ┌──────────────────────────────┐ │
                  │  │  Ollama (LLM Local)           │ │
                  │  │  Modelo: llama3.1:8b Q4       │ │
                  │  └──────────────────────────────┘ │
                  │                                    │
                  │  ┌──────────────────────────────┐ │
                  │  │  Google Calendar API Client   │ │
                  │  │  (credentials json)           │ │
                  │  └──────────────────────────────┘ │
                  └────────────────────────────────────┘
```

### Fluxo de Mensagens

```
Usuário → Telegram → telegram-gateway → Redis (state) + hermes-core
  → hermes-core decide agente (A/B/C)
  → agente executa tools (Google Calendar, etc.)
  → resposta → telegram-gateway → Telegram → Usuário
```

---

## 3. Estrutura de Diretórios Necessária

```
agents-psi/
├── .env                           # Variáveis de ambiente (NÃO versionar)
├── .env.example                   # Template do .env (versionar)
├── .gitignore
├── docker-compose.yml             # Orquestração principal
├── ANALISE_COMPLETA.md            # Este documento
│
├── hermes_core/
│   ├── Dockerfile
│   ├── pyproject.toml             # Dependências Python
│   ├── requirements.txt           # Alternativo ao pyproject
│   ├── config/
│   │   ├── agents.yaml            # Configuração dos agentes
│   │   ├── prompts/
│   │   │   ├── triage_agent.yaml  # Prompt Agente A
│   │   │   ├── scheduler_agent.yaml  # Prompt Agente B
│   │   │   └── notifier_agent.yaml   # Prompt Agente C
│   │   └── crisis_patterns.yaml   # Padrões para detecção de crise
│   │
│   ├── src/
│   │   ├── __init__.py
│   │   ├── main.py                # Entrypoint do Hermes Core
│   │   ├── orchestrator.py        # Orquestrador de agentes
│   │   │
│   │   ├── agents/
│   │   │   ├── __init__.py
│   │   │   ├── base_agent.py      # Classe base para agentes
│   │   │   ├── triage_agent.py    # Agente A
│   │   │   ├── scheduler_agent.py # Agente B
│   │   │   ├── notifier_agent.py  # Agente C
│   │   │   ├── social_agent.py    # Agente D (Fase 5)
│   │   │   └── prospector_agent.py # Agente E (Fase 5)
│   │   │
│   │   ├── tools/
│   │   │   ├── __init__.py
│   │   │   ├── google_calendar.py          # Implementação real
│   │   │   ├── list_available_slots.py     # Tool A
│   │   │   ├── book_slot.py                # Tool B
│   │   │   └── crisis_detector.py          # Detecção de crise
│   │   │
│   │   ├── llm/
│   │   │   ├── __init__.py
│   │   │   ├── ollama_client.py    # Cliente Ollama
│   │   │   └── prompts.py          # Templates de prompt
│   │   │
│   │   ├── state/
│   │   │   ├── __init__.py
│   │   │   ├── redis_manager.py    # Gerenciamento de estado
│   │   │   └── session.py          # Sessão de conversa
│   │   │
│   │   └── utils/
│   │       ├── __init__.py
│   │       └── config_loader.py    # Carregamento de configs
│   │
│   └── tests/
│       ├── __init__.py
│       ├── conftest.py             # Fixtures pytest
│       ├── test_crisis_detection.py # Testes de segurança
│       ├── test_triage_agent.py
│       ├── test_scheduler_agent.py
│       ├── test_google_calendar_mock.py # Mocks
│       └── test_state_management.py
│
├── gateways/
│   └── telegram/
│       ├── Dockerfile
│       ├── pyproject.toml
│       ├── requirements.txt
│       ├── src/
│       │   ├── __init__.py
│       │   ├── main.py             # Entrypoint do bot
│       │   ├── bot.py              # Lógica do bot Telegram
│       │   ├── long_polling.py     # Long polling loop
│       │   ├── handlers.py         # Handlers de mensagens
│       │   ├── state.py            # Cliente Redis
│       │   └── hermes_client.py    # HTTP client para hermes-core
│       └── tests/
│           ├── __init__.py
│           └── test_telegram_gateway.py
│
├── shared_credentials/
│   ├── .gitkeep                    # Placeholder
│   └── google_creds.json           # (NÃO versionar)
│
├── mocks/
│   ├── __init__.py
│   ├── google_calendar_mock.py     # Mock para testes
│   └── telegram_mock.py            # Mock para testes
│
├── scripts/
│   ├── setup_ollama.sh             # Script de setup Ollama local
│   └── test_local.sh               # Script para testes locais
│
└── .github/
    └── workflows/
        └── ci-cd.yml               # GitHub Actions pipeline
```

---

## 4. Módulo a Módulo — O que precisa ser criado

### 4.1 `.env` e `.env.example`

| Variável | Descrição | Obrigatório |
|----------|-----------|:-----------:|
| `TELEGRAM_BOT_TOKEN` | Token do Bot do Telegram | Sim |
| `TELEGRAM_CHAT_ID_PSICOLOGO` | Chat ID do psicólogo (notificações) | Sim |
| `OLLAMA_HOST` | URL do Ollama (`http://host.docker.internal:11434` local / `http://ollama:11434` VPS) | Sim |
| `OLLAMA_MODEL` | Modelo a usar (ex: `llama3.1:8b`) | Sim |
| `REDIS_HOST` | Host Redis (`redis-memory`) | Sim |
| `REDIS_PORT` | Porta Redis (`6379`) | Sim |
| `GOOGLE_APPLICATION_CREDENTIALS` | Path para credentials JSON | Sim |
| `GOOGLE_CALENDAR_ID` | ID da agenda Google | Sim |
| `LOG_LEVEL` | `DEBUG`, `INFO`, `WARNING`, `ERROR` | Não |
| `ENVIRONMENT` | `local` ou `production` | Sim |

### 4.2 Docker Compose

**Serviços:**
1. `redis-memory` — Redis 7 Alpine, volume persistente
2. `telegram-gateway` — Build `./gateways/telegram`, depende de redis e hermes-core
3. `hermes-core` — Build `./hermes_core`, depende de redis, com volume de config e credentials

**Pontos críticos:**
- Nenhuma porta exposta desnecessariamente
- Redis e Ollama acessíveis apenas na rede interna do Compose
- `OLLAMA_HOST` configurável via `.env`

### 4.3 Hermes Core

#### 4.3.1 `main.py`
- Entrypoint do serviço
- Inicializa cliente Ollama
- Inicializa Redis
- Inicializa orquestrador
- Expõe API HTTP (FastAPI ou Flask) para o gateway se comunicar
- Health check endpoint

**Endpoints da API:**
- `POST /process` — Recebe mensagem do gateway, retorna resposta
- `GET /health` — Healthcheck

#### 4.3.2 `orchestrator.py`
- Recebe payload (chat_id, message, context)
- Detecta crise (se for o caso, resposta imediata)
- Decide qual agente deve lidar (router)
- Chama o agente e retorna resposta

#### 4.3.3 Agent A — Triage Agent (`triage_agent.py`)
- **Propósito:** Primeiro contato, dúvidas, triagem
- **Regra crítica:** Detecção de crise → mensagem humanizada + CVV 188
- **Comportamento:**
  1. Usa `crisis_detector.py` para verificar input
  2. Se crise: resposta padrão + CVV 188
  3. Se não: conversa normal, identifica intenção (agendar, info, etc.)
  4. Se intenção de agendamento → redireciona para Agente B
- **Prompt em Português (BR)**

#### 4.3.4 Agent B — Scheduler Agent (`scheduler_agent.py`)
- **Propósito:** Efetivar agendamento
- **Tools:**
  - `list_available_slots()` — Consulta Google Calendar
  - `book_slot(datetime, patient_info)` — Bloqueia horário + gera Meet
- **Comportamento:**
  1. Pergunta dados do paciente
  2. Consulta slots disponíveis
  3. Oferece opções
  4. Confirma e agenda
  5. Retorna link do Meet
- **Prompt em Português (BR)**

#### 4.3.5 Agent C — Notifier Agent (`notifier_agent.py`)
- **Propósito:** Notificar psicólogo sobre eventos
- **Comportamento:**
  1. Recebe evento (agendamento, cancelamento, alteração)
  2. Formata mensagem
  3. Envia para chat do psicólogo via Telegram (chama gateway)
- **Prompt mínimo (só formatação)**

#### 4.3.6 Agent D — Social Media Agent (`social_agent.py`) [Fase 5]
- **Propósito:** Conteúdo ético para Instagram
- **Temas:** Ansiedade, Burnout, saúde mental
- **Restrições:** Código de Ética do CFP — proibido promessas de cura, exposição de casos
- **Output:** Posts/textos para revisão humana

#### 4.3.7 Agent E — Prospector SDR (`prospector_agent.py`) [Fase 5]
- **Propósito:** Prospecção B2B para RHs corporativos
- **Target:** Empresas que podem oferecer psicoterapia como benefício

### 4.4 Gateway Telegram

#### 4.4.1 `main.py`
- Entrypoint
- Inicializa bot, Redis client, hermes client
- Inicia long polling

#### 4.4.2 `bot.py`
- Configurações do bot Telegram
- Handlers de comandos (`/start`, `/help`)
- Handler de mensagens de texto

#### 4.4.3 `long_polling.py`
- Loop de long polling (biblioteca `python-telegram-bot` ou raw `requests`)
- Processa updates sem webhook

#### 4.4.4 `handlers.py`
- Funções de tratamento de mensagens
- Encaminha para hermes-core via HTTP
- Envia resposta de volta

#### 4.4.5 `state.py`
- Cliente Redis para leitura/escrita de estado
- Sessões por chat_id

#### 4.4.6 `hermes_client.py`
- HTTP client para se comunicar com hermes-core
- `POST /process` com `{chat_id, message, context}`

### 4.5 Tools

#### 4.5.1 `google_calendar.py`
- Integração real com Google Calendar API
- `list_available_slots(calendar_id, date_range)` → lista horários
- `book_slot(calendar_id, start_time, end_time, patient_info)` → cria evento + Meet
- Usa `google-auth` e `google-api-python-client`

#### 4.5.2 `crisis_detector.py`
- Regex + LLM para detectar menções de crise
- Padrões: suicídio, automutilação, ideação suicida, etc.
- Carregado de `config/crisis_patterns.yaml`

### 4.6 LLM Client

#### 4.6.1 `ollama_client.py`
- Cliente HTTP para API Ollama
- `generate(prompt, model, system_prompt, context)` → resposta
- Configurações de temperatura, max_tokens, etc.

### 4.7 State Management

#### 4.7.1 `redis_manager.py`
- Cliente genérico Redis
- `get_session(chat_id)`, `set_session(chat_id, data)`
- `append_message(chat_id, role, content)`
- TTL para expiração de sessão

---

## 5. Docker Compose Detalhado

### Produção (igual ao PRD)

```yaml
version: '3.8'
services:
  redis-memory:
    image: redis:7-alpine
    container_name: clinica_redis
    volumes:
      - redis_data:/data
    restart: unless-stopped

  telegram-gateway:
    build: ./gateways/telegram
    container_name: clinica_telegram
    depends_on:
      - redis-memory
      - hermes-core
    env_file:
      - .env
    restart: unless-stopped

  hermes-core:
    build: ./hermes_core
    container_name: clinica_hermes
    environment:
      - OLLAMA_HOST=${OLLAMA_HOST}
      - GOOGLE_APPLICATION_CREDENTIALS=/app/credentials/google_creds.json
    volumes:
      - ./hermes_core/config:/app/config
      - ./shared_credentials:/app/credentials
    restart: unless-stopped

volumes:
  redis_data:
```

### Local (com suporte a debug)

```yaml
# Extends produção com:
# - Portas expostas para debug
# - OLLAMA_HOST=http://host.docker.internal:11434
# - Volume bind para hot-reload
```

---

## 6. Agentes do Swarm

| ID | Agente | Fase | Propósito | Tools | Regra Crítica |
|:---|:-------|:----:|:----------|:------|:--------------|
| A | Recepcionista/Triagem | 2 | Primeiro contato, dúvidas, triagem | Crisis Detector | CVV 188 em crise |
| B | Gerente Agendamento | 2 | Marcar consultas | Google Calendar | — |
| C | Notificador Interno | 2 | Notificar psicólogo | Telegram API | — |
| D | Social Media | 5 | Conteúdo Instagram | — | Código Ética CFP |
| E | Prospector SDR | 5 | Prospecção B2B RH | — | — |

### Regras de Roteamento (Orquestrador)

1. Input chega → **crisis_detector** verifica
2. Se crise → resposta imediata (Agente A), **não passa para LLM**
3. Se não crise:
   - Saudação/perguntas gerais → **Agente A**
   - Intenção de agendar → **Agente B**
   - Evento de notificação → **Agente C** (chamado internamente)
   - Comando de conteúdo → **Agente D** (Fase 5)
   - Comando de prospecção → **Agente E** (Fase 5)

---

## 7. Requisitos Funcionais (RF)

| ID | Nome | Prioridade | Status | Descrição |
|:---|:-----|:----------:|:------:|:----------|
| RF01 | Integração Telegram (Long Polling) | Alta | Pendente | Sem Ngrok, sem webhook complexo |
| RF02 | Gestão de Estado no Redis | Alta | Pendente | Contexto por Chat ID |
| RF03 | Sincronização Google Agenda | Alta | Pendente | API Google Cloud |
| RF04 | Módulos de IA (dev em Inglês, interface PT-BR) | Média | Pendente | Código em Inglês, prompts em PT-BR |
| RF05 | Detecção de Crise | **Crítica** | Pendente | CVV 188, resposta humanizada |
| RF06 | Notificação ao Psicólogo | Alta | Pendente | Chat privado |
| RF07 | Cancelamento/Remarcação | Média | Pendente | Fluxo de alteração |

---

## 8. Requisitos Não-Funcionais (NRF)

| ID | Nome | Descrição |
|:---|:-----|:----------|
| NRF01 | Portabilidade Local→Hostinger | Mesmo compose, `OLLAMA_HOST` variável |
| NRF02 | Privacidade por Design | Sem logs de conteúdo sensível |
| NRF03 | Pipeline CI/CD | GitHub Actions com testes antes do deploy |
| NRF04 | Segurança de Rede | UFW bloqueando 6379 e 11434 externamente |
| NRF05 | Performance | Modelo quantizado (8B Q4) para latência aceitável |
| NRF06 | Disponibilidade | Containers com `restart: unless-stopped` |

---

## 9. Estratégia de Testes

### 9.1 Testes Unitários (Fase 1)
- `test_crisis_detection.py`
  - Input com "quero me matar" → deve retornar crise
  - Input com "estou triste" → não deve disparar crise
  - Input com "suicídio" → crise
  - Input normal → sem crise

- `test_triage_agent.py`
  - Saudação → resposta amigável
  - Pergunta sobre valores → resposta informativa
  - Intenção de agendar → redireciona para agendamento

- `test_scheduler_agent.py`
  - Seleção de horário → confirma
  - Dados do paciente → valida

### 9.2 Testes com Mock (Fase 1)
- `test_google_calendar_mock.py`
  - Mock do `list_available_slots()` → retorna slots previsíveis
  - Mock do `book_slot()` → simula sucesso/falha
  - Sem chamadas reais à API Google

- `test_state_management.py`
  - Redis mock → verifica persistência de contexto
  - Sessão expira após TTL

### 9.3 Testes de Carga (Fase 2)
- Latência do Ollama local
- Throughput de mensagens
- Uso de memória dos containers

### 9.4 Ferramentas de Teste
- `pytest` + `pytest-asyncio` (para código async)
- `unittest.mock` (para mocks)
- `httpx` (para testar endpoints HTTP)
- `docker compose` (para integração)

---

## 10. CI/CD Pipeline

### GitHub Actions (`.github/workflows/ci-cd.yml`)

**Eventos:** `push` na `main`, `pull_request`

**Jobs:**

1. **lint-and-test**
   - `actions/checkout@v4`
   - Setup Python 3.11
   - `pip install -e hermes_core`
   - `pip install -e gateways/telegram`
   - `ruff check .`
   - `pytest hermes_core/tests/`
   - `pytest gateways/telegram/tests/`

2. **build-docker**
   - Build `hermes_core`
   - Build `telegram-gateway`
   - Push para Docker Hub / GitHub Container Registry

3. **deploy-hostinger**
   - SSH para VPS
   - `docker compose pull`
   - `docker compose up -d`

---

## 11. Segurança e Privacidade

### Medidas Obrigatórias

1. **Firewall (UFW) na VPS:**
   - Porta 6379 (Redis) — bloquear externo
   - Porta 11434 (Ollama) — bloquear externo
   - Permitir apenas SSH, HTTP/HTTPS se necessário

2. **Rede Docker:**
   - Redis e Ollama na rede interna do Compose
   - Nenhum container expõe portas ao host sem necessidade

3. **Credentials:**
   - `google_creds.json` NUNCA versionado
   - `.env` NUNCA versionado
   - `TELEGRAM_BOT_TOKEN` via `.env`

4. **Privacidade de Dados:**
   - Sessões Redis com TTL (expira automática)
   - Logs sem conteúdo sensível
   - Conteúdo de triagem não persiste após sessão

5. **Conformidade CFP:**
   - Proibido "terapia automatizada"
   - Proibido promessas de cura
   - Proibido exposição de casos
   - Crise → sempre CVV 188

---

## 12. Cronograma (Fases)

| Fase | Nome | Duração Estimada | Dependências | Entregáveis |
|:----|:-----|:----------------:|:-------------|:------------|
| 1 | Setup Local e Testes | 3-4 dias | Nenhuma | Docker Compose, Redis, pytest, mocks, `.env.example` |
| 2 | Hermes Core | 5-7 dias | Fase 1 | Ollama client, agentes A/B/C, tools, orquestrador |
| 3 | Gateway Telegram | 3-4 dias | Fase 2 | Long Polling, handlers, Redis state, integração com core |
| 4 | Google Calendar | 2-3 dias | Fase 2 | Tools reais, credentials, mocks |
| 5 | CI/CD + Deploy Hostinger | 2-3 dias | Fases 1-4 | GitHub Actions, deploy automatizado, VPS config |
| 6 | Expansão (Agentes D/E) | 3-5 dias | Fase 5 | Social Media, SDR |

**Ordem recomendada:** Fase 1 → Fase 2 → Fase 3 → Fase 4 → Fase 5 → Fase 6

---

## 13. Dependências e Tecnologias

### Python (hermes-core)
```toml
dependencies = [
    "ollama>=0.4.0",                    # Cliente Ollama
    "redis>=5.2.0",                     # Redis
    "google-api-python-client>=2.150.0", # Google API
    "google-auth-httplib2>=0.2.0",      # Auth Google
    "google-auth-oauthlib>=1.2.0",      # OAuth Google
    "fastapi>=0.115.0",                 # API HTTP
    "uvicorn>=0.32.0",                  # Servidor ASGI
    "pyyaml>=6.0",                      # Config files
    "pydantic>=2.0",                    # Validação
    "httpx>=0.28.0",                    # HTTP client
    "hermes-agent>=0.1.0",              # Framework Hermes Agent
]
```

### Python (telegram-gateway)
```toml
dependencies = [
    "python-telegram-bot>=21.0",        # Telegram Bot API
    "redis>=5.2.0",                     # Redis
    "httpx>=0.28.0",                    # HTTP client
    "pydantic>=2.0",                    # Validação
]
```

### Dev Dependencies
```toml
dev-dependencies = [
    "pytest>=8.0",
    "pytest-asyncio>=0.24.0",
    "ruff>=0.7.0",
    "pytest-cov>=5.0",
]
```

### Infraestrutura
- **Docker** 24+
- **Docker Compose** v2
- **Ollama** (no host local ou container)
- **Modelo:** `llama3.1:8b` (ou `qwen2.5:7b`, `mistral:7b`)

---

## 14. Riscos e Pontos de Atenção

| Risco | Impacto | Probabilidade | Mitigação |
|:------|:-------:|:-------------:|:----------|
| Latência do Ollama local | Alto | Média | Modelo quantizado, testes de carga |
| Custo VPS Hostinger | Médio | Média | Modelo pequeno, monitoramento |
| Falso positivo de crise | **Crítico** | Baixa | Revisão humana + LLM + regex |
| Falso negativo de crise | **Crítico** | Baixa | Múltiplos padrões, revisão periódica |
| Google API rate limits | Médio | Baixa | Cache, retry, fallback |
| Telegram API mudanças | Médio | Baixa | Long Polling é estável |
| Vazamento de dados | **Crítico** | Baixa | Sem logs sensíveis, TTL Redis |
| Modelo "fazer terapia" | **Crítico** | Baixa | System prompt explícito, testes |

---

## 15. Checklist de Desenvolvimento

### Fase 1 — Setup Local e Testes
- [ ] Criar estrutura de diretórios
- [ ] `docker-compose.yml` base (redis apenas inicialmente)
- [ ] `.env.example` com todas as variáveis
- [ ] `.gitignore` (__pycache__, .env, credentials, *.pyc)
- [ ] `hermes_core/pyproject.toml` com dependências
- [ ] `gateways/telegram/pyproject.toml` com dependências
- [ ] `hermes_core/config/crisis_patterns.yaml` (padrões de crise)
- [ ] `mocks/google_calendar_mock.py`
- [ ] `mocks/telegram_mock.py`
- [ ] Testes unitários de crise (`test_crisis_detection.py`)
- [ ] Testes de state management
- [ ] `scripts/setup_ollama.sh`

### Fase 2 — Hermes Core
- [ ] `src/llm/ollama_client.py`
- [ ] `src/state/redis_manager.py`
- [ ] `src/tools/crisis_detector.py`
- [ ] `src/agents/base_agent.py`
- [ ] `src/agents/triage_agent.py` (Agente A)
- [ ] `src/agents/scheduler_agent.py` (Agente B)
- [ ] `src/agents/notifier_agent.py` (Agente C)
- [ ] `src/orchestrator.py` (router)
- [ ] `src/main.py` (FastAPI + endpoints)
- [ ] `Dockerfile` do hermes-core

### Fase 3 — Gateway Telegram
- [ ] `src/bot.py` (configurações)
- [ ] `src/long_polling.py` (loop)
- [ ] `src/handlers.py` (message handlers)
- [ ] `src/hermes_client.py` (HTTP client)
- [ ] `src/state.py` (Redis no gateway)
- [ ] `src/main.py` (entrypoint)
- [ ] `Dockerfile` do telegram-gateway

### Fase 4 — Google Calendar
- [ ] Configurar Google Cloud Project
- [ ] `src/tools/google_calendar.py` (list/book)
- [ ] `google_creds.json` (credentials reais)
- [ ] Testes com mock + integração

### Fase 5 — CI/CD e Deploy
- [ ] `.github/workflows/ci-cd.yml`
- [ ] Configurar Hostinger VPS
- [ ] Instalar Docker + Docker Compose na VPS
- [ ] Configurar UFW na VPS
- [ ] Deploy manual inicial
- [ ] Testes de latência VPS

### Fase 6 — Expansão
- [ ] `src/agents/social_agent.py` (Agente D)
- [ ] `src/agents/prospector_agent.py` (Agente E)
- [ ] Prompts e configurações adicionais
- [ ] Testes dos novos agentes

---

## 16. Fluxo de Diálogo Homologado (do PRD)

```
1.  Paciente → Telegram Gateway:
    "Olá, gostaria de saber os horários livres para atendimento."

2.  Telegram Gateway → Redis / Hermes Core:
    Captura via Long Polling, atualiza estado e encaminha payload.

3.  Hermes Core (Agente Agendador) → Google Calendar API:
    Executa a tool `list_available_slots`.

4.  Google Calendar API → Hermes Core:
    Retorna slots livres: ["Terça 14:00", "Quarta 10:00"].

5.  Hermes Core → Paciente:
    "Olá! Temos estes horários disponíveis... Qual deles fica melhor para você?"

6.  Paciente → Hermes Core:
    "Pode ser na quarta-feira às 10h."

7.  Hermes Core → Google / Notificador:
    Dispara `book_slot`, recebe link do Meet e aciona Agente Notificador.

8.  Agente Notificador → Psicólogo (Privado):
    "⚠️ Novo Agendamento Realizado! Paciente: João Silva | Quarta-feira às 10h00."

9.  Telegram Gateway → Paciente:
    Entrega mensagem final com orientações e link do Google Meet.
```

---

## 17. Decisões de Arquitetura (ADRs)

### ADR-001: Comunicação Gateway ↔ Core via HTTP (não Redis Pub/Sub)
**Contexto:** Precisamos de request/response síncrono para cada mensagem.  
**Decisão:** Gateway faz `POST /process` para hermes-core e aguarda resposta.  
**Consequência:** Simplicidade, mas dependência de rede. Se core cair, fila de mensagens no Redis.

### ADR-002: Detecção de Crise antes do LLM
**Contexto:** Segurança do paciente é crítica.  
**Decisão:** `crisis_detector` roda antes de qualquer chamada ao LLM, em uma camada separada.  
**Consequência:** Baixa latência para resposta de crise, independente do modelo.

### ADR-003: Long Polling (não Webhook)
**Contexto:** Evitar exposição de portas e simplificar deploy.  
**Decisão:** Usar Long Polling do Telegram.  
**Consequência:** Sem Ngrok, sem configuração de webhook.

### ADR-004: Redis para estado do Hermes Core e Gateway compartilharem
**Contexto:** Gateway e Core precisam acessar o mesmo estado.  
**Decisão:** Redis é o source of truth, ambos os serviços acessam.  
**Consequência:** Gateway pode verificar estado antes de enviar para core.

---

## 18. Modelo de Dados (Redis)

### Sessão por Chat ID

```json
{
  "chat_id": 123456789,
  "session_id": "uuid",
  "created_at": "2026-06-08T10:00:00Z",
  "last_activity": "2026-06-08T10:05:00Z",
  "ttl": 1800,
  "context": {
    "current_agent": "triage",
    "step": "greeting",
    "patient_name": null,
    "patient_phone": null,
    "selected_slot": null
  },
  "message_history": [
    {"role": "user", "content": "Olá", "timestamp": "..."},
    {"role": "assistant", "content": "Olá! Como posso ajudar?", "timestamp": "..."}
  ]
}
```

### Chaves Redis

| Chave | Tipo | TTL | Descrição |
|:------|:----:|:---:|:----------|
| `session:{chat_id}` | Hash | 30 min | Sessão e contexto |
| `session:{chat_id}:history` | List | 30 min | Histórico de mensagens |
| `session:{chat_id}:state` | String | 30 min | Estado atual do agente |
| `appointments:{event_id}` | Hash | 7 dias | Dados de agendamento |

---

*Fim da Análise Completa*
