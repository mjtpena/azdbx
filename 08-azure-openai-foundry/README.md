# 08 - Microsoft Foundry Integration (Azure OpenAI Models)

This demo shows how to integrate Azure Databricks with Microsoft AI Foundry and Azure OpenAI models for enterprise AI applications.

## 📋 Overview

Microsoft AI Foundry (formerly Azure AI Studio) provides:
- Enterprise-grade AI model deployment
- Model customization and fine-tuning
- Prompt flow orchestration
- Responsible AI tools

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                          Azure Databricks                                    │
│  ┌───────────────────────────────────────────────────────────────────────┐  │
│  │                   AI/ML Workflows                                      │  │
│  │  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐                   │  │
│  │  │   Data      │  │   Feature   │  │   Model     │                   │  │
│  │  │   Prep      │  │   Store     │  │   Training  │                   │  │
│  │  └──────┬──────┘  └──────┬──────┘  └──────┬──────┘                   │  │
│  │         └────────────────┴────────────────┘                           │  │
│  └─────────────────────────────┬─────────────────────────────────────────┘  │
└────────────────────────────────┼────────────────────────────────────────────┘
                                 │
                        ┌────────▼────────┐
                        │  Azure AI       │
                        │  Foundry        │
                        │  (AI Studio)    │
                        └────────┬────────┘
                                 │
        ┌────────────────────────┼────────────────────────┐
        │                        │                        │
        ▼                        ▼                        ▼
┌───────────────┐    ┌───────────────────┐    ┌──────────────────┐
│  Azure OpenAI │    │   Model Catalog   │    │    Prompt Flow   │
│  (GPT-4, etc) │    │   (Llama, Phi,    │    │   Orchestration  │
│               │    │    Mistral, etc)  │    │                  │
└───────────────┘    └───────────────────┘    └──────────────────┘
```

## 🚀 Setup Steps

### Prerequisites

1. Azure subscription with OpenAI access approved
2. Azure AI Foundry project created
3. Azure Databricks workspace
4. Network connectivity between services

### Deploy Infrastructure

```bash
cd terraform
terraform init
terraform plan -out=tfplan
terraform apply tfplan
```

## 📓 Demo Notebooks

| Notebook | Description |
|----------|-------------|
| `01-azure-openai-setup.py` | Configure Azure OpenAI connection |
| `02-ai-foundry-integration.py` | Integrate with AI Foundry features |
| `03-enterprise-ai-patterns.py` | Enterprise AI application patterns |

## 🔧 Available Models

### Azure OpenAI Models
| Model | Use Case |
|-------|----------|
| GPT-4 Turbo | Complex reasoning, coding |
| GPT-4 Vision | Image understanding |
| GPT-3.5 Turbo | Fast, cost-effective chat |
| text-embedding-ada-002 | Embeddings |
| DALL-E 3 | Image generation |
| Whisper | Speech-to-text |

### Azure AI Model Catalog
| Model | Provider |
|-------|----------|
| Llama 2/3 | Meta |
| Phi-3 | Microsoft |
| Mistral | Mistral AI |
| Cohere | Cohere |

## 📤 Key Features

| Feature | Description |
|---------|-------------|
| **Managed Endpoints** | Scalable model deployments |
| **Content Filtering** | Built-in safety |
| **Prompt Flow** | Orchestration workflows |
| **Fine-tuning** | Custom model training |
| **Evaluation** | Model performance testing |

## ⚠️ Important Notes

- Azure OpenAI requires approval for access
- Regional availability varies by model
- Consider content filtering requirements
- Monitor token usage and costs

## 🧹 Cleanup

```bash
cd terraform
terraform destroy
```
