# Master Prompt — Execução de Fases do Projeto Agents-PSI

## Instruções para o Assistente de IA

Este documento define o **protocolo de execução** para cada fase do projeto.  
Quando o usuário solicitar **"execute a Fase N"** (ex: "execute a Fase 1"), siga rigorosamente o fluxo abaixo.

---

## Fluxo de Execução por Fase

### 1. Preparação

1. **Leia este `MASTER_PROMPT.md`** e entenda o protocolo.
2. Leia o arquivo `ANALISE_COMPLETA.md` para consultar o checklist da fase solicitada e os detalhes de implementação.
3. Confirme com o usuário qual fase será executada e quantos itens do checklist daquela fase serão feitos nesta rodada.
4. Crie um `todowrite` com os sub-itens da fase.

### 2. Branch

1. **Garanta que `main` está atualizada localmente:** `git checkout main && git pull origin main`
2. **Crie a branch de feature:**
   ```
   git checkout -b feature/fase-{numero}
   ```
   Ex: `feature/fase-1`, `feature/fase-2`

### 3. Desenvolvimento

1. Execute **todos os itens** do checklist da fase (ou a quantidade combinada com o usuário), consultando `ANALISE_COMPLETA.md` como guia de implementação.
2. Siga rigorosamente a estrutura de diretórios, nomenclatura, e decisões de arquitetura documentadas.
3. Escreva **código limpo, sem comentários** (a menos que o usuário peça), seguindo as convenções do PRD.
4. **NÃO faça commit** enquanto estiver desenvolvendo. O usuário precisa autorizar.

### 4. Finalização (apenas quando o usuário disser "commit" ou "pode commit")

1. **Mostre ao usuário um resumo do que foi feito:** arquivos criados/modificados e o que cada um faz.
2. **Aguarde confirmação do usuário** para prosseguir.

3. Quando autorizado:
   ```
   git add -A
   git commit -m "feat(fase-{numero}): {nome da fase} — {descrição concisa}"
   git push origin feature/fase-{numero}
   ```

4. **Merge local para main:**
   ```
   git checkout main
   git merge feature/fase-{numero}
   git branch -d feature/fase-{numero}
   ```

5. **Push da main:**
   ```
   git push origin main
   ```

6. Informe o usuário que a fase N foi concluída e que a branch `feature/fase-{numero}` foi mergeada e removida.

7. Atualize o `todowrite` marcando a fase como concluída.

---

## Regras Obrigatórias

| Regra | Descrição |
|:-----|:----------|
| **Sem commit sem autorização** | Nunca commitar sem o usuário dizer "commit" ou "pode commit" |
| **Sempre em branch** | Todo desenvolvimento é em `feature/fase-{N}`, nunca em `main` |
| **Merge local** | O merge é feito localmente (git merge, não PR no GitHub) |
| **Push após merge** | Tanto a branch quanto a main são pusheadas para origin |
| **Consultar ANALISE_COMPLETA.md** | Antes de começar, leia o checklist e detalhes da fase |
| **Usar todowrite** | Crie e atualize a todo list durante a execução |
| **Resumo antes do commit** | Sempre mostre o que foi feito e peça confirmação |

---

## Checklist por Fase (extraído da ANÁLISE COMPLETA)

### Fase 1 — Setup Local e Testes
- [ ] `docker-compose.yml` base (redis apenas inicialmente)
- [ ] `.env.example` com todas as variáveis
- [ ] `.gitignore`
- [ ] `hermes_core/pyproject.toml`
- [ ] `gateways/telegram/pyproject.toml`
- [ ] `hermes_core/config/crisis_patterns.yaml`
- [ ] `shared_credentials/.gitkeep`
- [ ] `mocks/google_calendar_mock.py`
- [ ] `mocks/telegram_mock.py`
- [ ] Testes unitários (`test_crisis_detection.py`)
- [ ] Testes de state management
- [ ] `scripts/setup_ollama.sh`
- [ ] `scripts/test_local.sh`

### Fase 2 — Hermes Core
- [ ] `hermes_core/src/llm/ollama_client.py`
- [ ] `hermes_core/src/state/redis_manager.py`
- [ ] `hermes_core/src/tools/crisis_detector.py`
- [ ] `hermes_core/src/agents/base_agent.py`
- [ ] `hermes_core/src/agents/triage_agent.py` (Agente A)
- [ ] `hermes_core/src/agents/scheduler_agent.py` (Agente B)
- [ ] `hermes_core/src/agents/notifier_agent.py` (Agente C)
- [ ] `hermes_core/src/orchestrator.py`
- [ ] `hermes_core/src/main.py` (FastAPI + endpoints)
- [ ] `hermes_core/Dockerfile`

### Fase 3 — Gateway Telegram
- [ ] `gateways/telegram/src/bot.py`
- [ ] `gateways/telegram/src/long_polling.py`
- [ ] `gateways/telegram/src/handlers.py`
- [ ] `gateways/telegram/src/hermes_client.py`
- [ ] `gateways/telegram/src/state.py`
- [ ] `gateways/telegram/src/main.py`
- [ ] `gateways/telegram/Dockerfile`

### Fase 4 — Google Calendar
- [ ] Configurar Google Cloud Project (instruções)
- [ ] `hermes_core/src/tools/google_calendar.py`
- [ ] `google_creds.json.example`
- [ ] Testes com mock
- [ ] Testes de integração

### Fase 5 — CI/CD e Deploy Hostinger
- [ ] `.github/workflows/ci-cd.yml`
- [ ] Script de setup VPS
- [ ] Configuração UFW
- [ ] Deploy manual inicial

### Fase 6 — Expansão (Agentes D e E)
- [ ] `hermes_core/src/agents/social_agent.py` (Agente D)
- [ ] `hermes_core/src/agents/prospector_agent.py` (Agente E)
- [ ] Prompts e configurações
- [ ] Testes dos novos agentes

---

## Exemplo de Chamada

```
Usuário: "execute a Fase 1"
Assistente: 
  1. Lê este master prompt e a análise completa
  2. Cria branch feature/fase-1
  3. Executa todos os itens da Fase 1
  4. Mostra resumo e aguarda "commit"
  5. Quando autorizado: commit, push, merge → main
```

---

> **Nota:** Este master prompt cobre todas as 6 fases do PRD v1.1.0.  
> Cada fase constrói sobre a anterior. Siga a ordem sequencial.
