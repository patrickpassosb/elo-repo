# ELO - Assistente de Acessibilidade Cidadã

<div align="center">

![Status](https://img.shields.io/badge/status-active-success.svg)
![Python](https://img.shields.io/badge/python-3.11+-blue.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-green.svg)
![License](https://img.shields.io/badge/license-MIT-blue.svg)

*Democratizando o acesso à informação pública através da tecnologia*

</div>

## 📋 Sobre o Projeto

**ELO** é um assistente conversacional inteligente focado em **acessibilidade cidadã**, desenvolvido para facilitar o acesso da população a informações sobre serviços públicos e direitos. 

Originalmente focado no WhatsApp, o projeto evoluiu para ser **multi-plataforma**, atendendo também no **Telegram** com suporte nativo a áudio e documentos. Utilizando tecnologias de ponta como **Speech-to-Text (STT)**, **Visão Computacional**, **Large Language Models (LLM)** e **Text-to-Speech (TTS)**, o ELO quebra barreiras de comunicação e torna informações complexas acessíveis em linguagem simples.

### 🎯 Objetivos

- **Democratizar o acesso** a informações sobre serviços públicos e direitos do cidadão
- **Reduzir a barreira tecnológica** através de interfaces conversacionais intuitivas (áudio e texto)
- **Promover transparência** no acompanhamento de atividades parlamentares
- **Facilitar a compreensão** de documentos complexos (PDFs, PPTX) através de linguagem simples

### ✨ Características Principais

- 🗣️ **Multimodal Completo**:
    - **Áudio**: Envie e receba mensagens de voz (STT/TTS integrados)
    - **Imagens**: Envie fotos para análise (Visão Computacional)
    - **Documentos**: Suporte a leitura e análise de **PDFs** e **PowerPoint (PPTX)**
- 🤖 **IA Flexível**:
    - Suporte a **OpenAI (GPT-4o-mini, GPT-5-mini)** e **Azure OpenAI**
    - **Switch de API**: Script simples para alternar entre provedores
- 📱 **Multi-Canal**:
    - **Telegram**: Bot nativo com suporte a polling e webhook
    - **WhatsApp**: Integração via WAHA ou Twilio
- 🏛️ **Transparência**: Acompanhamento de atividades parlamentares e análise de documentos oficiais

## 🚀 Funcionalidades

### Fluxo ELO (Serviços Públicos)
- Informações sobre direitos do cidadão
- Orientações sobre serviços públicos
- Esclarecimento de dúvidas sobre processos administrativos
- Suporte em linguagem acessível e inclusiva

### Fluxo VOTOS (Acompanhamento Parlamentar)
- Informações sobre votações e plenário
- Dados sobre deputados e senadores
- Acompanhamento de projetos de lei

### Fluxo ORÁCULO (Análise Documental)
- Envie um **PDF** ou **PPTX**
- O bot lê o conteúdo e responde perguntas sobre o documento
- Ideal para entender editais, leis e apresentações governamentais

## 🏗️ Arquitetura

```
┌─────────────────────────────────────────────────────────────────────┐
│                          👤 CIDADÃO                                 │
└────────────────┬────────────────────────────────────────────────────┘
                 │
        ┌────────┴────────┐
        │                 │
┌───────▼──────┐  ┌──────▼───────┐
│   Telegram   │  │   WhatsApp   │
│     Bot      │  │ (WAHA/Twilio)│
└───────┬──────┘  └──────┬───────┘
        │                │
        └────────┬────────┘
                 │
        ┌────────▼────────────────────────────────────────────┐
        │          FastAPI Backend (Python 3.11+)             │
        │                                                     │
        │  ┌──────────────────────────────────────────────┐  │
        │  │         🔀 Intent Router                     │  │
        │  │    (Classifica intenção do usuário)          │  │
        │  └────┬─────────────┬──────────────┬────────────┘  │
        │       │             │              │                │
        │  ┌────▼────┐   ┌───▼────┐   ┌────▼─────┐          │
        │  │   ELO   │   │ VOTOS  │   │ ORÁCULO  │          │
        │  │Cidadania│   │Política│   │Documentos│          │
        │  └────┬────┘   └───┬────┘   └────┬─────┘          │
        │       │            │              │                │
        │       └────────────┼──────────────┘                │
        │                    │                               │
        │  ┌─────────────────▼─────────────────────────┐    │
        │  │         🤖 LLM Service                     │    │
        │  │    (GPT-4o-mini / GPT-5-mini)              │    │
        │  │    (OpenAI / Azure OpenAI)                 │    │
        │  └─────────────────┬─────────────────────────┘    │
        │                    │                               │
        │       ┌────────────┼────────────┐                 │
        │       │            │            │                 │
        │  ┌────▼────┐  ┌───▼───┐  ┌────▼──────┐           │
        │  │   RAG   │  │  TTS  │  │ Document  │           │
        │  │ Busca   │  │ Áudio │  │ PDF/PPTX  │           │
        │  │Semântica│  │       │  │  Reader   │           │
        │  └─────────┘  └───────┘  └───────────┘           │
        │                                                   │
        └───────────────────────────────────────────────────┘
```

### Componentes Principais

- **Intent Router**: Classifica a intenção do usuário e direciona para o fluxo apropriado
- **LLM Service**: Processa perguntas usando modelos de linguagem avançados (GPT-4o-mini/GPT-5-mini)
- **RAG Service**: Realiza busca semântica para enriquecer respostas com informações relevantes
- **TTS/STT**: Converte texto em áudio e vice-versa para acessibilidade
- **Document Reader**: Extrai e analisa conteúdo de PDFs e apresentações PowerPoint

## 🛠️ Tecnologias

- **Linguagem**: Python 3.11+
- **Framework Web**: FastAPI
- **IA/LLM**: OpenAI (GPT-4o-mini, GPT-5-mini), Azure OpenAI
- **Processamento de Documentos**: `pypdf`, `python-pptx`
- **Mensageria**: `python-telegram-bot`, `httpx`
- **Gerenciamento de Dependências**: `uv` (moderno e rápido)

## 🚀 Começando

### Pré-requisitos

- Python 3.11 ou superior
- Gerenciador de pacotes `uv` (recomendado) ou `pip`
- Conta OpenAI (API Key) ou Azure OpenAI

### Instalação

1. **Clone o repositório**
   ```bash
   git clone https://github.com/patrickpassosb/elo-repo.git
   cd elo-repo
   ```

2. **Configure o ambiente**
   ```bash
   cp .env.example .env
   ```
   Edite o arquivo `.env` com suas chaves (OpenAI ou Azure).

3. **Instale as dependências**
   ```bash
   uv sync
   # ou
   pip install -r requirements.txt
   ```

### ⚙️ Configuração Rápida (Switch API)

O projeto possui um script facilitador para alternar entre OpenAI e Azure:

- **Mudar para OpenAI (Pública):**
  ```bash
  uv run python switch_api.py
  # Selecione a opção para OpenAI
  ```

- **Mudar para Azure OpenAI:**
  ```bash
  uv run python switch_api.py
  # Selecione a opção para Azure
  ```

### ▶️ Executando o Bot (Telegram)

Para rodar o bot do Telegram localmente (modo Polling):

1. Certifique-se de ter o `TELEGRAM_BOT_TOKEN` no seu `.env`.
2. Execute:
   ```bash
   uv run python run_telegram_polling.py
   ```
3. Abra seu bot no Telegram e mande um "Oi"!

## 👥 Equipe

- **Henrique Castilho** - [@henriquescastilho](https://github.com/henriquescastilho)
- **Leonardo Costa** - [@leonardocosta](https://www.linkedin.com/in/eng-leonardo-costa/)
- **Patrick Passos** - [@patrickpassosb](https://github.com/patrickpassosb)
- **Vitoriano Martin** - [@vitorianofm](https://github.com/VitorianoFM)

## 📄 Licença

Este projeto está sob a licença MIT. Veja o arquivo [LICENSE](LICENSE) para mais detalhes.

---

<div align="center">

**Feito com ❤️ para o Hackathon**

[⬆ Voltar ao topo](#elo---assistente-de-acessibilidade-cidadã)

</div>