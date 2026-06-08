# Documento de Requisitos do Produto (PRD) — Sistema Swarm de Agentes Locais (Clínica de Psicologia)

**Status:** Aprovado (Revisão Focada em Testes e Deploy Hostinger)
**Versão:** 1.1.0
**Data:** 08 de Junho de 2026
**Autor:** Equipe de Arquitetura Hermes & Manus AI
**Ambiente Alvo:** Docker Local (Ollama + Redis) -> CI/CD -> Hostinger VPS (Docker Manager)

---

## 1. Visão Geral do Produto

### 1.1 Contexto e Escopo
O projeto consiste em um ecossistema autônomo de Inteligência Artificial (Agent Swarm) baseado no Hermes Agent, rodando inicialmente de forma local via Docker e, posteriormente, implantado em uma VPS da Hostinger. O objetivo é automatizar o funil de pacientes de uma clínica de psicologia online, cobrindo desde a prospecção ativa e criação de conteúdo até a triagem, agendamento integrado ao Google Agenda e notificações em tempo real.

### 1.2 Objetivos Estratégicos
- **Privacidade Total:** Processamento local (ou em VPS privada) de dados para garantir conformidade ética (CFP) e segurança absoluta do paciente.
- **Automação de Ponta a Ponta:** Reduzir o tempo gasto pelo profissional com tarefas administrativas, triagem e marketing.
- **Arquitetura Modular Unificada:** Estrutura unificada e robusta rodando em containers Docker para fácil manutenção, permitindo validar o fluxo no Telegram e migrar para o WhatsApp posteriormente sem alterar as regras de negócio dos agentes.
- **Paridade de Ambiente e Testabilidade:** Garantir que o ambiente de desenvolvimento local seja idêntico ao ambiente de produção na Hostinger, permitindo testes rigorosos antes de qualquer implantação.

---

## 2. Arquitetura do Sistema e Swarm de Agentes

O ecossistema é dividido em micro-serviços orquestrados via Docker Compose, utilizando Redis para controle de estado e mensagens assíncronas.

### 2.1 Módulos do Swarm

| ID | Nome do Agente | Propósito | Regras Críticas / Ferramentas |
| :--- | :--- | :--- | :--- |
| **A** | Agente de Recepcionista e Triagem | Interagir no primeiro contato, sanar dúvidas e filtrar intenção de agendamento. | **Regra Crítica:** Se o usuário relatar crises severas, exibir mensagem padrão humanizada e direcionar para CVV 188. Proibido fazer 'terapia automatizada'. |
| **B** | Agente Gerente de Agendamento | Intermediar e efetivar a marcação de consultas. | **Ferramentas:** `list_available_slots` (Google Agenda), `book_slot` (Gera link Google Meet). |
| **C** | Agente Notificador Interno | Manter o profissional atualizado instantaneamente. | **Ações:** Disparar mensagens para o chat privado do psicólogo sobre agendamentos (concluídos, alterados, cancelados). |
| **D** | Agente de Social Media (Instagram) | Geração e planejamento de conteúdo ético. | **Restrições:** Respeitar o Código de Ética do CFP (proibido promessas de cura, exposição de casos). |
| **E** | Agente Prospector (SDR) | Buscar parcerias corporativas com RHs de empresas. | Propor pacotes de psicoterapia como benefício corporativo. |

---

## 3. Requisitos Funcionais (FR)

- **RF01 - Integração de Mensageria (Fase 1: Telegram / Fase 2: WhatsApp):** O sistema deve receber e enviar mensagens de forma assíncrona. Para o Telegram, deve operar em modo Long Polling, eliminando a necessidade de expor portas locais via Ngrok ou configurar webhooks complexos na VPS.
- **RF02 - Gestão de Estado e Contexto:** O ecossistema deve monitorar o histórico através do Redis vinculado ao ID exclusivo do chat. Retoma a conversa do ponto de parada.
- **RF03 - Sincronização com Google Agenda:** Checar conflitos de horários em tempo real na API do Google Cloud antes de confirmar o agendamento.
- **RF04 - Módulos de IA (AI e AI Agents):** Os módulos de IA e Agentes de IA devem ser instalados em conjunto no sistema para garantir a correta exportação de configurações. O desenvolvimento dos módulos deve ser feito em Inglês, com o sistema perguntando o idioma preferido (ex: Português do Brasil) no momento da criação/interação com os agentes.

---

## 4. Requisitos Não-Funcionais (NFR)

- **NRF01 - Infraestrutura e Portabilidade (Local para Hostinger):** O ambiente deve ser inicializado via `docker-compose up --build`. O ambiente local usará aceleração por hardware (se disponível) para o Ollama. Na Hostinger VPS, será utilizado o Hostinger Docker Manager para orquestração dos containers.
- **NRF02 - Privacidade por Design:** Relatos profundos da triagem não devem ser persistidos em logs abertos.
- **NRF03 - Pipeline de Testes (CI/CD):** Antes do deploy na Hostinger, o código deve passar por testes automatizados (unitários e de integração) rodando localmente ou via GitHub Actions, garantindo que os agentes respondam corretamente aos prompts de segurança (ex: simulação de crise).

---

## 5. Estratégia de Testes e Deploy (Local -> Hostinger)

Para garantir que o agente funcione perfeitamente antes de ir para a produção na Hostinger, o seguinte fluxo de trabalho deve ser adotado:

### 5.1 Fluxo de Testes Locais
1. **Testes Unitários de Prompts:** Utilizar frameworks como `pytest` para validar se o Agente A (Triagem) responde corretamente com o encaminhamento para o CVV 188 quando palavras-chave de crise são detectadas.
2. **Mock de APIs Externas:** Durante os testes locais, as chamadas para o Google Calendar e Telegram API devem ser "mockadas" (simuladas) para evitar agendamentos falsos e envios de mensagens indesejadas.
3. **Teste de Carga Local do Ollama:** Verificar o tempo de resposta do modelo rodando localmente para garantir que a experiência conversacional seja fluida.

### 5.2 Pipeline de CI/CD (GitHub Actions)
1. **Linting e Validação:** Checagem de sintaxe do código Python e validação do `docker-compose.yml`.
2. **Testes Automatizados:** Execução da suíte de testes (com mocks) no ambiente do GitHub Actions.
3. **Build de Imagens:** Criação das imagens Docker (`telegram-gateway`, `hermes-core`).
4. **Deploy Automatizado (Hostinger VPS):** Utilizar a action `hostinger/deploy-on-vps` (ou via SSH/rsync) para atualizar o `docker-compose.yml` na VPS e executar `docker compose pull && docker compose up -d`.

### 5.3 Configuração Hostinger VPS
- **Requisito Mínimo:** VPS com recursos suficientes para rodar o Ollama (recomenda-se modelos quantizados menores, como Llama 3 8B Q4, dependendo da RAM da VPS).
- **Docker Manager:** Utilizar o painel da Hostinger para gerenciar os containers, monitorar logs e uso de recursos.
- **Segurança:** Configurar firewall (UFW) na VPS para bloquear acesso externo à porta do Redis (6379) e do Ollama (11434), permitindo apenas tráfego interno entre os containers.

---

## 6. Especificação Técnica de Infraestrutura (Docker Compose)

```yaml
version: '3.8'

services:
  redis-memory:
    image: redis:7-alpine
    container_name: clinica_redis
    volumes:
      - redis_data:/data
    restart: unless-stopped
    # Em produção (Hostinger), não expor portas para o host, manter apenas na rede interna

  telegram-gateway:
    build: ./gateways/telegram
    container_name: clinica_telegram
    depends_on:
      - redis-memory
      - hermes-core
    restart: unless-stopped
    env_file:
      - .env

  hermes-core:
    build: ./hermes_core
    container_name: clinica_hermes
    environment:
      # Local: http://host.docker.internal:11434
      # Hostinger (Ollama no mesmo compose ou host): http://ollama:11434
      - OLLAMA_HOST=${OLLAMA_HOST:-http://host.docker.internal:11434}
      - GOOGLE_APPLICATION_CREDENTIALS=/app/credentials/google_creds.json
    volumes:
      - ./hermes_core/config:/app/config
      - ./shared_credentials:/app/credentials
    restart: unless-stopped

volumes:
  redis_data:
```

---

## 7. Fluxo de Diálogo Homologado (User Story)

1. **Paciente -> Telegram Gateway:** "Olá, gostaria de saber os horários livres para atendimento."
2. **Telegram Gateway -> Redis / Hermes Core:** Captura via Long Polling, atualiza estado e encaminha payload.
3. **Hermes Core (Agente Agendador) -> Google Calendar API:** Executa a tool `list_available_slots`.
4. **Google Calendar API -> Hermes Core:** Retorna slots livres: ["Terça 14:00", "Quarta 10:00"].
5. **Hermes Core -> Paciente:** "Olá! Temos estes horários disponíveis... Qual deles fica melhor para você?"
6. **Paciente -> Hermes Core:** "Pode ser na quarta-feira às 10h."
7. **Hermes Core -> Google / Notificador:** Dispara `book_slot`, recebe link do Meet e aciona Agente Notificador.
8. **Agente Notificador -> Psicólogo (Privado):** "⚠️ Novo Agendamento Realizado! Paciente: João Silva | Quarta-feira às 10h00."
9. **Telegram Gateway -> Paciente:** Entrega mensagem final com orientações e link do Google Meet.

---

## 8. Cronograma e Fases de Implementação

- **Fase 1: Infraestrutura Base e Testes Locais:** Configuração do Docker, Redis, e criação da suíte de testes unitários para os prompts de segurança.
- **Fase 2: Cérebro do Swarm (Hermes Core):** Carregamento do modelo via Ollama local. Configuração dos Prompts em Português (desenvolvimento dos módulos base em Inglês, conforme diretrizes).
- **Fase 3: Gateway de Mensageria:** Construção do Long Polling para Telegram e integração com Redis.
- **Fase 4: Integração Google Calendar:** Criação das tools e mocks para testes locais.
- **Fase 5: Pipeline CI/CD e Deploy Hostinger:** Configuração do GitHub Actions para rodar testes e fazer o deploy automatizado na Hostinger VPS via Docker Manager.
- **Fase 6: Módulos de Expansão:** Habilitação dos Agentes de Social Media e Prospector.
