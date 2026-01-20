# Contributing to Azure Databricks Integration Demos

First off, thanks for taking the time to contribute! 🎉

## Code of Conduct

This project adheres to a Code of Conduct. By participating, you are expected to uphold this code.

## How Can I Contribute?

### Reporting Bugs

Before creating a bug report, check the issue list as you might find out that you don't need to create one. When you are creating a bug report, please include as many details as possible:

- **Use a clear and descriptive title**
- **Describe the exact steps which reproduce the problem**
- **Provide specific examples to demonstrate the steps**
- **Describe the behavior you observed and what the problem is**
- **Include screenshots and animated GIFs if possible**
- **Include your environment details** (OS, Python version, Terraform version, etc.)

### Suggesting Enhancements

Enhancement suggestions are tracked as GitHub issues. When creating an enhancement suggestion, please include:

- **Use a clear and descriptive title**
- **Provide a step-by-step description of the suggested enhancement**
- **Provide specific examples to demonstrate the steps**
- **Describe the current behavior and the proposed new behavior**
- **Explain why this enhancement would be useful**

### Pull Requests

- Fill in the required template
- Follow the Python/Terraform code style guide
- Include appropriate comments and docstrings
- Add tests for new functionality
- Ensure no sensitive data is committed
- Update documentation as needed

## Development Setup

1. **Fork the repository**
   ```bash
   git clone https://github.com/your-username/azdbx.git
   cd azdbx
   ```

2. **Create a virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Create a feature branch**
   ```bash
   git checkout -b feature/your-feature-name
   ```

## Code Style Guide

### Python

- Follow PEP 8 style guidelines
- Use type hints where possible
- Include docstrings for functions and classes
- Keep functions focused and testable

### Terraform

- Use lowercase for resource names
- Add comments for complex configurations
- Include variable descriptions
- Use consistent indentation (2 spaces)

### Notebooks

- Add descriptive markdown cells explaining what each section does
- Include example outputs
- Add comments in code cells
- Use consistent naming conventions

## Testing

Before submitting a PR:

1. Test your changes locally
2. Verify no sensitive data is exposed
3. Ensure code follows style guidelines
4. Check that documentation is updated

## Commit Messages

- Use the present tense ("Add feature" not "Added feature")
- Use the imperative mood ("Move cursor to..." not "Moves cursor to...")
- Limit the first line to 72 characters or less
- Reference issues and pull requests liberally after the first line

Example:
```
Add support for Cosmos DB change feed processing

- Add new notebook demonstrating change feed patterns
- Include Terraform configuration for CosmosDB setup
- Update README with new demo documentation

Fixes #123
```

## Documentation

- Update the README.md for new features
- Add inline comments for complex code
- Include examples in documentation
- Keep documentation up to date with code changes

## Recognition

Contributors will be recognized in:
- The project's README
- Release notes
- GitHub contributors page

Thank you for contributing! 🚀
