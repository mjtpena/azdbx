# 03 - Secrets Management

This demo shows how to manage secrets in Azure Databricks using both native Databricks Secret Scopes and Azure Key Vault integration.

## 📋 What Gets Deployed

- Azure Key Vault
- Key Vault access policies
- Databricks Secret Scopes (both native and Key Vault-backed)
- Sample secrets for demo

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                     Azure Databricks                             │
│  ┌─────────────────────────────────────────────────────────────┐│
│  │                    Secret Scopes                             ││
│  │  ┌─────────────────────┐  ┌──────────────────────────────┐  ││
│  │  │  Native Scope       │  │   Azure Key Vault Scope      │  ││
│  │  │  (Managed by        │  │   (Backed by Azure KV)       │  ││
│  │  │   Databricks)       │  │                              │  ││
│  │  └─────────────────────┘  └──────────────┬───────────────┘  ││
│  └──────────────────────────────────────────┼──────────────────┘│
└─────────────────────────────────────────────┼──────────────────-┘
                                              │
                                              ▼
                              ┌───────────────────────────────────┐
                              │         Azure Key Vault           │
                              │  ┌─────────────┐ ┌─────────────┐  │
                              │  │   Secrets   │ │    Keys     │  │
                              │  └─────────────┘ └─────────────┘  │
                              └───────────────────────────────────┘
```

## 🚀 Deployment Steps

### 1. Deploy Infrastructure

```bash
cd terraform
terraform init
terraform plan -out=tfplan
terraform apply tfplan
```

### 2. Run Demo Notebooks

Import the notebooks from the `notebooks/` folder into your Databricks workspace.

## 📓 Demo Notebooks

| Notebook | Description |
|----------|-------------|
| `01-databricks-native-secrets.py` | Create and use native Databricks secrets |
| `02-keyvault-backed-secrets.py` | Configure Azure Key Vault integration |
| `03-secrets-best-practices.py` | Security best practices and patterns |

## 🔐 Secret Scope Types

### 1. Databricks-backed Scopes
- Managed entirely within Databricks
- Simple setup, no external dependencies
- Good for development and testing

### 2. Azure Key Vault-backed Scopes
- Secrets stored in Azure Key Vault
- Centralized secret management
- Better for production and compliance
- Supports key rotation policies

## 📤 Outputs

| Output | Description |
|--------|-------------|
| `key_vault_name` | Name of the Azure Key Vault |
| `key_vault_uri` | URI of the Key Vault |
| `native_scope_name` | Name of native Databricks secret scope |
| `keyvault_scope_name` | Name of Key Vault-backed scope |

## ⚠️ Important Notes

- Premium Databricks workspace required for Key Vault-backed scopes
- Proper Azure AD permissions needed for Key Vault access
- Never expose secrets in notebooks or logs
- Use least-privilege access policies

## 🧹 Cleanup

```bash
cd terraform
terraform destroy
```
