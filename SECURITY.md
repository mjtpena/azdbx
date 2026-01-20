# Security Policy

## Reporting Security Issues

**Please do not report security vulnerabilities through public GitHub issues.**

If you discover a security vulnerability, please email us at security@example.com with:
- Description of the vulnerability
- Steps to reproduce
- Potential impact
- Any suggested fixes

## Supported Versions

| Version | Supported          |
|---------|--------------------|
| 1.x     | :white_check_mark: |
| < 1.0   | :x:                |

## Security Best Practices

### Credentials & Secrets

- ✅ Use Azure Key Vault for all secrets storage
- ✅ Use managed identities for Azure service authentication
- ✅ Rotate credentials regularly
- ✅ Use separate credentials for development and production
- ❌ Never commit credentials to version control
- ❌ Never share credentials via chat or email

### Infrastructure Security

- ✅ Enable firewall rules on storage accounts
- ✅ Use private endpoints for Azure services
- ✅ Enable encryption at rest and in transit
- ✅ Use RBAC for access control
- ✅ Enable audit logging

### Code Security

- ✅ Review code before committing
- ✅ Use secret scanning tools locally
- ✅ Validate input in all notebooks
- ✅ Use authenticated connections only
- ❌ Don't use wildcards in firewall rules
- ❌ Don't expose internal endpoints

## Dependency Security

We use `pip audit` and dependency scanning to identify vulnerabilities. You can run:

```bash
pip audit
```

## Reporting Other Issues

For non-security related bugs, use the [Issues](https://github.com/your-org/azdbx/issues) tracker.
