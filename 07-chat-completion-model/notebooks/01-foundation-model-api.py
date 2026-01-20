# Databricks notebook source
# MAGIC %md
# MAGIC # 01 - Databricks Foundation Model API
# MAGIC 
# MAGIC This notebook demonstrates how to use Databricks Foundation Models for chat completion.

# COMMAND ----------

# MAGIC %md
# MAGIC ## Overview
# MAGIC 
# MAGIC Databricks Foundation Model APIs provide:
# MAGIC - Access to pre-deployed LLMs (Llama, DBRX, etc.)
# MAGIC - Pay-per-token pricing
# MAGIC - No model deployment required
# MAGIC - Unified API interface

# COMMAND ----------

# MAGIC %md
# MAGIC ## Setup

# COMMAND ----------

# Install required packages
%pip install mlflow>=2.9.0
dbutils.library.restartPython()

# COMMAND ----------

import mlflow.deployments

# Create deployment client
client = mlflow.deployments.get_deploy_client("databricks")

# List available endpoints
print("Available Foundation Model Endpoints:")
for endpoint in client.list_endpoints():
    print(f"  - {endpoint.get('name')}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Basic Chat Completion

# COMMAND ----------

# Get available endpoints and pick a working one
available_endpoints = [ep.get('name') for ep in client.list_endpoints()]
print(f"Available endpoints: {available_endpoints}")

# Try to find a working chat model endpoint
CHAT_ENDPOINT = None
preferred_models = [
    "databricks-meta-llama-3-1-70b-instruct",
    "databricks-meta-llama-3-70b-instruct", 
    "databricks-mixtral-8x7b-instruct",
    "databricks-llama-2-70b-chat",
    "databricks-dbrx-instruct"
]

for model in preferred_models:
    if model in available_endpoints:
        CHAT_ENDPOINT = model
        break

if not CHAT_ENDPOINT and available_endpoints:
    # Use any available endpoint that looks like a chat/instruct model
    for ep in available_endpoints:
        if 'instruct' in ep.lower() or 'chat' in ep.lower():
            CHAT_ENDPOINT = ep
            break

if not CHAT_ENDPOINT:
    print("⚠️ No Foundation Model endpoints available in this region.")
    print("   This demo requires Foundation Model APIs to be enabled.")
    dbutils.notebook.exit("No Foundation Model endpoints available")

print(f"\n✅ Using endpoint: {CHAT_ENDPOINT}")

# Simple chat completion
response = client.predict(
    endpoint=CHAT_ENDPOINT,
    inputs={
        "messages": [
            {"role": "system", "content": "You are a helpful assistant that provides concise answers."},
            {"role": "user", "content": "What is Azure Databricks?"}
        ],
        "max_tokens": 256,
        "temperature": 0.7
    }
)

print("\nResponse:")
print(response["choices"][0]["message"]["content"])

# COMMAND ----------

# MAGIC %md
# MAGIC ## Using Alternative Models

# COMMAND ----------

# Chat with the available model (demonstrating same API pattern)
response = client.predict(
    endpoint=CHAT_ENDPOINT,
    inputs={
        "messages": [
            {"role": "system", "content": "You are a data engineering expert."},
            {"role": "user", "content": "Explain the medallion architecture in 3 sentences."}
        ],
        "max_tokens": 200,
        "temperature": 0.5
    }
)

print(f"Response from {CHAT_ENDPOINT}:")
print(response["choices"][0]["message"]["content"])

# COMMAND ----------

# MAGIC %md
# MAGIC ## Multi-turn Conversation

# COMMAND ----------

def chat_with_model(messages, endpoint=None, max_tokens=256):
    """Send messages to LLM and get response"""
    if endpoint is None:
        endpoint = CHAT_ENDPOINT
    response = client.predict(
        endpoint=endpoint,
        inputs={
            "messages": messages,
            "max_tokens": max_tokens,
            "temperature": 0.7
        }
    )
    return response["choices"][0]["message"]["content"]

# Multi-turn conversation
conversation = [
    {"role": "system", "content": "You are a helpful data science tutor."}
]

# First turn
conversation.append({"role": "user", "content": "What is machine learning?"})
response1 = chat_with_model(conversation)
conversation.append({"role": "assistant", "content": response1})
print("User: What is machine learning?")
print(f"Assistant: {response1}\n")

# Second turn
conversation.append({"role": "user", "content": "Can you give me a simple example?"})
response2 = chat_with_model(conversation)
conversation.append({"role": "assistant", "content": response2})
print("User: Can you give me a simple example?")
print(f"Assistant: {response2}\n")

# Third turn
conversation.append({"role": "user", "content": "What Python library should I use?"})
response3 = chat_with_model(conversation)
print("User: What Python library should I use?")
print(f"Assistant: {response3}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Structured Output (JSON Mode)

# COMMAND ----------

# Request structured JSON output
response = client.predict(
    endpoint=CHAT_ENDPOINT,
    inputs={
        "messages": [
            {"role": "system", "content": "You are an API that returns JSON. Always respond with valid JSON only."},
            {"role": "user", "content": """Extract the following information as JSON:
            
            Text: "The customer John Smith from Sydney purchased 3 laptops for $4500 on January 15, 2024."
            
            Extract: customer_name, city, product, quantity, total_price, purchase_date"""}
        ],
        "max_tokens": 256,
        "temperature": 0.1
    }
)

print("Structured Output:")
print(response["choices"][0]["message"]["content"])

# COMMAND ----------

# MAGIC %md
# MAGIC ## Batch Processing

# COMMAND ----------

# Process multiple prompts
questions = [
    "What is Delta Lake?",
    "What is Unity Catalog?",
    "What is MLflow?",
    "What is Photon?",
]

print("Batch Processing Results:")
print("=" * 60)

for question in questions:
    response = client.predict(
        endpoint=CHAT_ENDPOINT,
        inputs={
            "messages": [
                {"role": "system", "content": "You are a Databricks expert. Answer in one sentence."},
                {"role": "user", "content": question}
            ],
            "max_tokens": 100,
            "temperature": 0.5
        }
    )
    answer = response["choices"][0]["message"]["content"]
    print(f"\nQ: {question}")
    print(f"A: {answer}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Using SQL AI Functions
# MAGIC 
# MAGIC Note: SQL AI functions require specific model endpoints. The examples below show the pattern,
# MAGIC but you may need to adjust the model name based on what's available in your region.

# COMMAND ----------

# Use Python to execute AI query with the available endpoint
ai_sql_query = f"""
SELECT ai_query(
  '{CHAT_ENDPOINT}',
  'What are the key benefits of using Delta Lake for data engineering?'
) as response
"""
try:
    result = spark.sql(ai_sql_query)
    display(result)
except Exception as e:
    print(f"⚠️ SQL AI functions may not be available: {e}")
    print("Using Python API instead:")
    response = client.predict(
        endpoint=CHAT_ENDPOINT,
        inputs={
            "messages": [{"role": "user", "content": "What are the key benefits of using Delta Lake for data engineering?"}],
            "max_tokens": 200
        }
    )
    print(response["choices"][0]["message"]["content"])

# COMMAND ----------

# MAGIC %md
# MAGIC ### Product Classification Example (Python)

# COMMAND ----------

# Process table data with AI - Python version that works with any available model
products = [
    'High-performance laptop for data science',
    'Wireless noise-cancelling headphones',
    'Enterprise backup and recovery solution'
]

print("Product Classification Results:")
print("=" * 60)
for product in products:
    response = client.predict(
        endpoint=CHAT_ENDPOINT,
        inputs={
            "messages": [
                {"role": "system", "content": "Classify products into categories: Electronics, Software, or Services. Return only the category name."},
                {"role": "user", "content": f"Product: {product}"}
            ],
            "max_tokens": 20,
            "temperature": 0.1
        }
    )
    category = response["choices"][0]["message"]["content"].strip()
    print(f"Product: {product}")
    print(f"Category: {category}\n")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Model Parameters Reference
# MAGIC 
# MAGIC | Parameter | Description | Range |
# MAGIC |-----------|-------------|-------|
# MAGIC | `temperature` | Randomness of output | 0.0 - 2.0 |
# MAGIC | `max_tokens` | Maximum response length | 1 - 4096 |
# MAGIC | `top_p` | Nucleus sampling | 0.0 - 1.0 |
# MAGIC | `top_k` | Top-k sampling | 1 - 100 |
# MAGIC | `stop` | Stop sequences | List of strings |

# COMMAND ----------

# MAGIC %md
# MAGIC ## Cost Considerations
# MAGIC 
# MAGIC - Foundation Models are billed per token
# MAGIC - Monitor usage in Databricks account console
# MAGIC - Use lower `max_tokens` when possible
# MAGIC - Cache responses for repeated queries
# MAGIC - Consider smaller models for simple tasks
