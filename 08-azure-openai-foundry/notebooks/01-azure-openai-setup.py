# Databricks notebook source
# MAGIC %md
# MAGIC # 01 - Azure OpenAI Setup
# MAGIC 
# MAGIC This notebook configures Azure OpenAI integration with Databricks.

# COMMAND ----------

# MAGIC %md
# MAGIC ## Install Dependencies

# COMMAND ----------

%pip install openai>=1.0.0 langchain langchain-openai tiktoken
dbutils.library.restartPython()

# COMMAND ----------

# MAGIC %md
# MAGIC ## Configure Azure OpenAI Client

# COMMAND ----------

from openai import AzureOpenAI
import os

# Get credentials from Databricks secrets
endpoint = dbutils.secrets.get(scope="azure-openai", key="endpoint")
api_key = dbutils.secrets.get(scope="azure-openai", key="api-key")

# Initialize client
client = AzureOpenAI(
    azure_endpoint=endpoint,
    api_key=api_key,
    api_version="2024-02-15-preview"
)

print(f"✅ Connected to Azure OpenAI")
print(f"   Endpoint: {endpoint}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Test GPT-4 Connection

# COMMAND ----------

# Test GPT-4o
response = client.chat.completions.create(
    model="gpt-4o",  # Deployment name
    messages=[
        {"role": "system", "content": "You are a helpful assistant."},
        {"role": "user", "content": "Hello! What can you help me with today?"}
    ],
    max_tokens=200
)

print("GPT-4o Response:")
print(response.choices[0].message.content)

# COMMAND ----------

# MAGIC %md
# MAGIC ## Test GPT-4o Mini

# COMMAND ----------

# Test GPT-4o Mini (faster, more cost-effective)
response = client.chat.completions.create(
    model="gpt-4o-mini",  # Deployment name
    messages=[
        {"role": "user", "content": "Explain Azure Databricks in one sentence."}
    ],
    max_tokens=100
)

print("GPT-4o Mini Response:")
print(response.choices[0].message.content)

# COMMAND ----------

# MAGIC %md
# MAGIC ## Test Embeddings

# COMMAND ----------

# Generate embeddings
texts = [
    "Azure Databricks is a data analytics platform.",
    "Microsoft Fabric unifies data and AI.",
    "Machine learning models need training data."
]

embeddings = []
for text in texts:
    response = client.embeddings.create(
        model="text-embedding-ada-002",
        input=text
    )
    embeddings.append(response.data[0].embedding)

print(f"Generated {len(embeddings)} embeddings")
print(f"Embedding dimension: {len(embeddings[0])}")

# Calculate similarity
import numpy as np
from numpy.linalg import norm

def cosine_similarity(a, b):
    return np.dot(a, b) / (norm(a) * norm(b))

print("\nSimilarity Matrix:")
for i, t1 in enumerate(texts):
    for j, t2 in enumerate(texts):
        sim = cosine_similarity(embeddings[i], embeddings[j])
        print(f"  {t1[:30]}... vs {t2[:30]}...: {sim:.4f}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Using LangChain with Azure OpenAI

# COMMAND ----------

from langchain_openai import AzureChatOpenAI, AzureOpenAIEmbeddings

# Initialize LangChain Azure OpenAI
llm = AzureChatOpenAI(
    azure_endpoint=endpoint,
    api_key=api_key,
    api_version="2024-02-15-preview",
    deployment_name="gpt-4o",
    temperature=0.7
)

# Test LangChain
response = llm.invoke("What are the benefits of using Delta Lake?")
print("LangChain Response:")
print(response.content)

# COMMAND ----------

# MAGIC %md
# MAGIC ## Create Helper Functions

# COMMAND ----------

class AzureOpenAIHelper:
    """Helper class for Azure OpenAI operations"""
    
    def __init__(self, endpoint, api_key, api_version="2024-02-15-preview"):
        self.client = AzureOpenAI(
            azure_endpoint=endpoint,
            api_key=api_key,
            api_version=api_version
        )
    
    def chat(self, messages, model="gpt-4o", max_tokens=500, temperature=0.7):
        """Send chat completion request"""
        response = self.client.chat.completions.create(
            model=model,
            messages=messages,
            max_tokens=max_tokens,
            temperature=temperature
        )
        return response.choices[0].message.content
    
    def embed(self, text, model="text-embedding-ada-002"):
        """Generate embedding for text"""
        response = self.client.embeddings.create(
            model=model,
            input=text
        )
        return response.data[0].embedding
    
    def summarize(self, text, max_words=100, model="gpt-4o"):
        """Summarize text"""
        messages = [
            {"role": "system", "content": f"Summarize the following text in {max_words} words or less."},
            {"role": "user", "content": text}
        ]
        return self.chat(messages, model=model)
    
    def classify(self, text, categories, model="gpt-4o"):
        """Classify text into categories"""
        cat_list = ", ".join(categories)
        messages = [
            {"role": "system", "content": f"Classify the following text into one of these categories: {cat_list}. Return only the category name."},
            {"role": "user", "content": text}
        ]
        return self.chat(messages, model=model, temperature=0)
    
    def extract_entities(self, text, entity_types, model="gpt-4o"):
        """Extract entities from text"""
        types_list = ", ".join(entity_types)
        messages = [
            {"role": "system", "content": f"Extract the following entity types from the text: {types_list}. Return as JSON."},
            {"role": "user", "content": text}
        ]
        return self.chat(messages, model=model, temperature=0)

# Initialize helper
ai = AzureOpenAIHelper(endpoint, api_key)

# COMMAND ----------

# MAGIC %md
# MAGIC ## Test Helper Functions

# COMMAND ----------

# Test summarization
long_text = """
Azure Databricks is a data analytics platform optimized for the Microsoft Azure cloud services platform. 
It offers two environments: Azure Databricks Workspace and Azure Databricks SQL. 
The workspace provides an interactive environment for data engineers and scientists to collaborate using notebooks.
Azure Databricks SQL provides a simple experience for analysts who want to run SQL queries on their data lake.
The platform is built on Apache Spark and provides automated cluster management, optimized Spark runtime, 
and integration with Azure services like Azure Data Lake Storage and Azure Cosmos DB.
"""

summary = ai.summarize(long_text, max_words=50)
print("Summary:")
print(summary)

# COMMAND ----------

# Test classification
review = "The product arrived quickly and works perfectly. Excellent customer service!"
categories = ["Positive", "Negative", "Neutral"]

classification = ai.classify(review, categories)
print(f"Review: {review}")
print(f"Classification: {classification}")

# COMMAND ----------

# Test entity extraction
text = "Microsoft CEO Satya Nadella announced the Azure AI partnership with OpenAI at Build 2024 in Seattle."
entities = ai.extract_entities(text, ["Person", "Organization", "Event", "Location", "Date"])
print("Entity Extraction:")
print(entities)

# COMMAND ----------

# MAGIC %md
# MAGIC ## Token Counting

# COMMAND ----------

import tiktoken

def count_tokens(text, model="gpt-4"):
    """Count tokens in text"""
    encoding = tiktoken.encoding_for_model(model)
    return len(encoding.encode(text))

# Test token counting
test_text = "Azure Databricks is a unified analytics platform."
tokens = count_tokens(test_text)
print(f"Text: {test_text}")
print(f"Token count: {tokens}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Summary
# MAGIC 
# MAGIC ✅ Configured Azure OpenAI connection  
# MAGIC ✅ Tested GPT-4o and GPT-4o Mini  
# MAGIC ✅ Tested embedding generation  
# MAGIC ✅ Set up LangChain integration  
# MAGIC ✅ Created helper functions  
# MAGIC ✅ Implemented token counting
