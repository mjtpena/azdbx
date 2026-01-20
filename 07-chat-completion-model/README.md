# 07 - Chat Completion Model Integration

This demo shows how to query chat completion models (LLMs) from Azure Databricks using Foundation Model APIs and external endpoints.

## 📋 Overview

Azure Databricks provides multiple ways to interact with LLMs:
1. **Databricks Foundation Models** - Built-in models (Llama, DBRX, etc.)
2. **External Model Endpoints** - Azure OpenAI, OpenAI, Anthropic
3. **Model Serving** - Custom deployed models

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                          Azure Databricks                                    │
│  ┌───────────────────────────────────────────────────────────────────────┐  │
│  │                        Notebooks / Jobs                                │  │
│  │  ┌─────────────────────────────────────────────────────────────────┐  │  │
│  │  │                   MLflow AI Gateway                              │  │  │
│  │  └──────────────────────────┬──────────────────────────────────────┘  │  │
│  └─────────────────────────────┼─────────────────────────────────────────┘  │
└────────────────────────────────┼────────────────────────────────────────────┘
                                 │
            ┌────────────────────┼────────────────────┐
            │                    │                    │
            ▼                    ▼                    ▼
┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐
│   Databricks    │  │   Azure OpenAI  │  │   Custom Model  │
│   Foundation    │  │    Service      │  │    Serving      │
│   Models        │  │                 │  │    Endpoint     │
│  (Llama, DBRX)  │  │   (GPT-4, etc)  │  │                 │
└─────────────────┘  └─────────────────┘  └─────────────────┘
```

## 🚀 Setup Steps

### Prerequisites

- Databricks workspace (Premium recommended)
- For Azure OpenAI: Deployed models in Azure OpenAI resource
- Model serving enabled

## 📓 Demo Notebooks

| Notebook | Description |
|----------|-------------|
| `01-foundation-model-api.py` | Use Databricks Foundation Models |
| `02-external-model-endpoints.py` | Connect to Azure OpenAI |
| `03-chat-applications.py` | Build chat-based applications |

## 🔧 Supported Models

### Databricks Foundation Models
- DBRX Instruct
- Llama 2 (7B, 13B, 70B)
- Llama 3 (8B, 70B)
- Mixtral 8x7B
- BGE Embeddings

### External Models (via AI Gateway)
- Azure OpenAI (GPT-4, GPT-3.5-turbo)
- OpenAI API
- Anthropic Claude
- Custom endpoints

## 📤 Key Features

| Feature | Description |
|---------|-------------|
| **Unified API** | Single interface for multiple models |
| **Rate Limiting** | Built-in token management |
| **Monitoring** | Request/response logging |
| **Cost Tracking** | Token usage metrics |

## ⚠️ Important Notes

- Foundation Models require specific cluster configurations
- External model costs are separate from Databricks
- Monitor token usage to control costs
- Consider response caching for repeated queries
