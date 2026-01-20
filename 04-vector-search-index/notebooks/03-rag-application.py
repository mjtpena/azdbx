# Databricks notebook source
# MAGIC %md
# MAGIC # 03 - RAG Application with Vector Search
# MAGIC 
# MAGIC This notebook demonstrates building a Retrieval-Augmented Generation (RAG) application using Vector Search.

# COMMAND ----------

# MAGIC %md
# MAGIC ## RAG Architecture
# MAGIC 
# MAGIC ```
# MAGIC ┌─────────────┐     ┌─────────────────┐     ┌─────────────────┐
# MAGIC │   User      │────►│  Embedding      │────►│  Vector Search  │
# MAGIC │   Query     │     │  Model          │     │  Index          │
# MAGIC └─────────────┘     └─────────────────┘     └────────┬────────┘
# MAGIC                                                      │
# MAGIC                                              ┌───────▼────────┐
# MAGIC                                              │  Retrieved     │
# MAGIC                                              │  Documents     │
# MAGIC                                              └───────┬────────┘
# MAGIC                                                      │
# MAGIC ┌─────────────┐     ┌─────────────────┐     ┌───────▼────────┐
# MAGIC │   Response  │◄────│  LLM (GPT-4)    │◄────│  Augmented     │
# MAGIC │             │     │                 │     │  Prompt        │
# MAGIC └─────────────┘     └─────────────────┘     └────────────────┘
# MAGIC ```

# COMMAND ----------

# MAGIC %md
# MAGIC ## Setup

# COMMAND ----------

from databricks.vector_search.client import VectorSearchClient
import numpy as np

# Initialize clients
vsc = VectorSearchClient()

# Configuration
ENDPOINT_NAME = "demo-vector-endpoint"
INDEX_NAME = "main.vector_search_demo.documents_index"

# Mock embedding function (replace with actual embedding model)
def generate_embedding(text, dim=1536):
    np.random.seed(hash(text) % (2**32 - 1))
    return np.random.randn(dim).tolist()

print("✅ Setup complete")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Retrieval Component

# COMMAND ----------

def retrieve_context(query, num_results=3):
    """Retrieve relevant documents for a query"""
    query_embedding = generate_embedding(query)
    
    results = vsc.get_index(ENDPOINT_NAME, INDEX_NAME).similarity_search(
        query_vector=query_embedding,
        columns=["id", "title", "content"],
        num_results=num_results
    )
    
    # Extract documents
    documents = []
    for row in results.get('result', {}).get('data_array', []):
        documents.append({
            "id": row[0],
            "title": row[1],
            "content": row[2]
        })
    
    return documents

# Test retrieval
query = "How do I track machine learning experiments?"
context_docs = retrieve_context(query)

print(f"Query: {query}\n")
print("Retrieved Documents:")
for doc in context_docs:
    print(f"  - {doc['title']}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Prompt Engineering

# COMMAND ----------

def build_rag_prompt(query, context_docs):
    """Build a prompt for the LLM with retrieved context"""
    
    # Format context
    context_text = "\n\n".join([
        f"Document: {doc['title']}\n{doc['content']}"
        for doc in context_docs
    ])
    
    prompt = f"""You are a helpful assistant that answers questions about Azure Databricks.
Use the following context to answer the question. If the answer is not in the context, 
say "I don't have enough information to answer that question."

Context:
{context_text}

Question: {query}

Answer:"""
    
    return prompt

# Build prompt
prompt = build_rag_prompt(query, context_docs)
print("Generated Prompt:")
print("-" * 50)
print(prompt)

# COMMAND ----------

# MAGIC %md
# MAGIC ## LLM Integration
# MAGIC 
# MAGIC In production, you would use Azure OpenAI or a Databricks Model Serving endpoint.

# COMMAND ----------

# Option 1: Using Azure OpenAI
# Requires: azure-openai package and API credentials

def call_azure_openai(prompt):
    """Call Azure OpenAI for completion"""
    # Uncomment and configure in production:
    # 
    # from openai import AzureOpenAI
    # 
    # client = AzureOpenAI(
    #     azure_endpoint=dbutils.secrets.get("azure-openai", "endpoint"),
    #     api_key=dbutils.secrets.get("azure-openai", "api-key"),
    #     api_version="2024-02-15-preview"
    # )
    # 
    # response = client.chat.completions.create(
    #     model="gpt-4",
    #     messages=[{"role": "user", "content": prompt}],
    #     temperature=0.7,
    #     max_tokens=500
    # )
    # 
    # return response.choices[0].message.content
    
    # Mock response for demo
    return "Based on the context, MLflow is the tool used to track machine learning experiments in Databricks. It provides experiment tracking, model packaging, and model deployment capabilities."

# COMMAND ----------

# Option 2: Using Databricks Foundation Model API
def call_databricks_llm(prompt):
    """Call Databricks Foundation Model endpoint"""
    # Uncomment for production:
    #
    # import mlflow.deployments
    # 
    # client = mlflow.deployments.get_deploy_client("databricks")
    # 
    # response = client.predict(
    #     endpoint="databricks-llama-2-70b-chat",
    #     inputs={"prompt": prompt, "max_tokens": 500}
    # )
    # 
    # return response["choices"][0]["text"]
    
    # Mock response for demo
    return "Based on the context provided, you can track machine learning experiments using MLflow, which is integrated into Databricks. MLflow is an open source platform for managing the end-to-end machine learning lifecycle, including experiment tracking."

# COMMAND ----------

# MAGIC %md
# MAGIC ## Complete RAG Pipeline

# COMMAND ----------

class RAGPipeline:
    """Complete RAG pipeline for question answering"""
    
    def __init__(self, endpoint_name, index_name):
        self.vsc = VectorSearchClient()
        self.endpoint_name = endpoint_name
        self.index_name = index_name
    
    def get_embedding(self, text):
        """Generate embedding for text"""
        # Replace with actual embedding model
        np.random.seed(hash(text) % (2**32 - 1))
        return np.random.randn(1536).tolist()
    
    def retrieve(self, query, num_results=3):
        """Retrieve relevant documents"""
        query_embedding = self.get_embedding(query)
        
        results = self.vsc.get_index(self.endpoint_name, self.index_name).similarity_search(
            query_vector=query_embedding,
            columns=["id", "title", "content"],
            num_results=num_results
        )
        
        return [
            {"title": row[1], "content": row[2]}
            for row in results.get('result', {}).get('data_array', [])
        ]
    
    def build_prompt(self, query, documents):
        """Build augmented prompt"""
        context = "\n\n".join([
            f"**{doc['title']}**: {doc['content']}"
            for doc in documents
        ])
        
        return f"""Answer the question based on the following context.

Context:
{context}

Question: {query}

Provide a clear and concise answer:"""
    
    def generate(self, prompt):
        """Generate response from LLM"""
        # Replace with actual LLM call
        return "This is a mock response. In production, this would be generated by Azure OpenAI or Databricks Foundation Model."
    
    def answer(self, query):
        """Complete RAG pipeline"""
        # Retrieve
        documents = self.retrieve(query)
        
        # Augment
        prompt = self.build_prompt(query, documents)
        
        # Generate
        response = self.generate(prompt)
        
        return {
            "query": query,
            "retrieved_documents": documents,
            "response": response
        }

# COMMAND ----------

# MAGIC %md
# MAGIC ## Test RAG Pipeline

# COMMAND ----------

# Initialize pipeline
rag = RAGPipeline(ENDPOINT_NAME, INDEX_NAME)

# Test queries
test_queries = [
    "What is Delta Lake and why should I use it?",
    "How can I govern data in Databricks?",
    "What is the lakehouse architecture?",
    "How do I build real-time data pipelines?"
]

for query in test_queries:
    print(f"\n{'='*60}")
    print(f"Question: {query}")
    print("-" * 60)
    
    result = rag.answer(query)
    
    print("Retrieved Documents:")
    for doc in result["retrieved_documents"]:
        print(f"  • {doc['title']}")
    
    print(f"\nAnswer: {result['response'][:200]}...")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Evaluation Metrics

# COMMAND ----------

# RAG evaluation considerations
evaluation_metrics = """
## RAG Evaluation Metrics

### Retrieval Quality
- **Precision@K**: % of retrieved docs that are relevant
- **Recall@K**: % of relevant docs that were retrieved
- **MRR**: Mean Reciprocal Rank of first relevant doc

### Generation Quality
- **Faithfulness**: Is the answer grounded in retrieved context?
- **Relevance**: Does the answer address the question?
- **Coherence**: Is the answer well-structured?

### End-to-End
- **Answer Accuracy**: Compared to ground truth
- **Latency**: Time to generate response
- **User Satisfaction**: Feedback scores
"""

print(evaluation_metrics)

# COMMAND ----------

# MAGIC %md
# MAGIC ## Production Considerations
# MAGIC 
# MAGIC 1. **Use actual embedding models** - Azure OpenAI text-embedding-ada-002 or similar
# MAGIC 2. **Configure model serving** - Use Databricks Model Serving for LLMs
# MAGIC 3. **Add caching** - Cache embeddings and frequent queries
# MAGIC 4. **Implement guardrails** - Content filtering and safety checks
# MAGIC 5. **Monitor performance** - Track latency, accuracy, and costs
# MAGIC 6. **Handle errors gracefully** - Fallback responses when retrieval fails
