terraform {
  required_version = ">= 1.5.0"

  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = "~> 3.85.0"
    }
  }
}

provider "azurerm" {
  features {}
  skip_provider_registration = true
}

# Data source for existing Resource Group
data "azurerm_resource_group" "main" {
  name = var.resource_group_name
}

# Data source for current Azure client configuration
data "azurerm_client_config" "current" {}

# Azure Data Factory
resource "azurerm_data_factory" "main" {
  name                = "adf-${var.prefix}-001"
  location            = data.azurerm_resource_group.main.location
  resource_group_name = data.azurerm_resource_group.main.name

  identity {
    type = "SystemAssigned"
  }

  tags = var.tags
}

# Linked Service to Azure Databricks using MSI authentication
resource "azurerm_data_factory_linked_service_azure_databricks" "main" {
  name            = "ls_databricks_demo"
  data_factory_id = azurerm_data_factory.main.id
  description     = "Linked service to Azure Databricks workspace"

  adb_domain = var.databricks_workspace_url

  # Use MSI (Managed Service Identity) authentication
  msi_work_space_resource_id = var.databricks_workspace_id

  # Use existing cluster
  existing_cluster_id = var.databricks_cluster_id
}

# Pipeline 1: Run ADLS Gen2 Integration Notebook
resource "azurerm_data_factory_pipeline" "adls_integration" {
  name            = "pipeline_adls_gen2_integration"
  data_factory_id = azurerm_data_factory.main.id
  description     = "Pipeline to run ADLS Gen2 setup notebook in Databricks"

  activities_json = jsonencode([
    {
      name = "Run_ADLS_Setup_Notebook"
      type = "DatabricksNotebook"
      dependsOn = []
      policy = {
        timeout = "0.01:00:00"
        retry   = 0
        retryIntervalInSeconds = 30
        secureOutput = false
        secureInput  = false
      }
      userProperties = []
      typeProperties = {
        notebookPath = "/Shared/azure-databricks-demos/01-adls-gen2-integration/01-setup-adls-connection"
      }
      linkedServiceName = {
        referenceName = azurerm_data_factory_linked_service_azure_databricks.main.name
        type          = "LinkedServiceReference"
      }
    }
  ])
}

# Pipeline 2: Run Cosmos DB Integration Notebook
resource "azurerm_data_factory_pipeline" "cosmos_integration" {
  name            = "pipeline_cosmos_db_integration"
  data_factory_id = azurerm_data_factory.main.id
  description     = "Pipeline to run Cosmos DB connection setup notebook"

  activities_json = jsonencode([
    {
      name = "Run_CosmosDB_Setup_Notebook"
      type = "DatabricksNotebook"
      dependsOn = []
      policy = {
        timeout = "0.01:00:00"
        retry   = 0
        retryIntervalInSeconds = 30
        secureOutput = false
        secureInput  = false
      }
      userProperties = []
      typeProperties = {
        notebookPath = "/Shared/azure-databricks-demos/02-cosmosdb-nosql-integration/01-cosmos-connection-setup"
      }
      linkedServiceName = {
        referenceName = azurerm_data_factory_linked_service_azure_databricks.main.name
        type          = "LinkedServiceReference"
      }
    }
  ])
}

# Pipeline 3: Run Azure OpenAI Integration Notebook
resource "azurerm_data_factory_pipeline" "openai_integration" {
  name            = "pipeline_azure_openai_integration"
  data_factory_id = azurerm_data_factory.main.id
  description     = "Pipeline to run Azure OpenAI setup notebook"

  activities_json = jsonencode([
    {
      name = "Run_OpenAI_Setup_Notebook"
      type = "DatabricksNotebook"
      dependsOn = []
      policy = {
        timeout = "0.01:00:00"
        retry   = 0
        retryIntervalInSeconds = 30
        secureOutput = false
        secureInput  = false
      }
      userProperties = []
      typeProperties = {
        notebookPath = "/Shared/azure-databricks-demos/08-azure-openai-foundry/01-azure-openai-setup"
      }
      linkedServiceName = {
        referenceName = azurerm_data_factory_linked_service_azure_databricks.main.name
        type          = "LinkedServiceReference"
      }
    }
  ])
}

# Pipeline 4: Master Pipeline - Run Multiple Notebooks in Sequence
resource "azurerm_data_factory_pipeline" "master_demo_pipeline" {
  name            = "pipeline_master_demo_orchestration"
  data_factory_id = azurerm_data_factory.main.id
  description     = "Master pipeline that orchestrates multiple Databricks notebook executions"

  activities_json = jsonencode([
    {
      name = "Step1_ADLS_Setup"
      type = "DatabricksNotebook"
      dependsOn = []
      policy = {
        timeout = "0.01:00:00"
        retry   = 0
        retryIntervalInSeconds = 30
        secureOutput = false
        secureInput  = false
      }
      userProperties = []
      typeProperties = {
        notebookPath = "/Shared/azure-databricks-demos/01-adls-gen2-integration/01-setup-adls-connection"
      }
      linkedServiceName = {
        referenceName = azurerm_data_factory_linked_service_azure_databricks.main.name
        type          = "LinkedServiceReference"
      }
    },
    {
      name = "Step2_Secrets_Management"
      type = "DatabricksNotebook"
      dependsOn = [
        {
          activity = "Step1_ADLS_Setup"
          dependencyConditions = ["Succeeded"]
        }
      ]
      policy = {
        timeout = "0.01:00:00"
        retry   = 0
        retryIntervalInSeconds = 30
        secureOutput = false
        secureInput  = false
      }
      userProperties = []
      typeProperties = {
        notebookPath = "/Shared/azure-databricks-demos/03-secrets-management/01-databricks-native-secrets"
      }
      linkedServiceName = {
        referenceName = azurerm_data_factory_linked_service_azure_databricks.main.name
        type          = "LinkedServiceReference"
      }
    },
    {
      name = "Step3_PowerBI_Gold_Tables"
      type = "DatabricksNotebook"
      dependsOn = [
        {
          activity = "Step2_Secrets_Management"
          dependencyConditions = ["Succeeded"]
        }
      ]
      policy = {
        timeout = "0.01:00:00"
        retry   = 0
        retryIntervalInSeconds = 30
        secureOutput = false
        secureInput  = false
      }
      userProperties = []
      typeProperties = {
        notebookPath = "/Shared/azure-databricks-demos/05-powerbi-integration/01-prepare-gold-tables"
      }
      linkedServiceName = {
        referenceName = azurerm_data_factory_linked_service_azure_databricks.main.name
        type          = "LinkedServiceReference"
      }
    }
  ])
}

# Pipeline 5: Data Engineering Pipeline with Parameters
resource "azurerm_data_factory_pipeline" "data_engineering" {
  name            = "pipeline_data_engineering_workflow"
  data_factory_id = azurerm_data_factory.main.id
  description     = "Data engineering pipeline with notebook parameters"

  parameters = {
    env           = "demo"
    run_timestamp = ""
  }

  activities_json = jsonencode([
    {
      name = "Set_Timestamp"
      type = "SetVariable"
      dependsOn = []
      userProperties = []
      typeProperties = {
        variableName = "run_timestamp"
        value = {
          value = "@utcnow()"
          type  = "Expression"
        }
      }
    },
    {
      name = "Run_Purview_Metadata_Push"
      type = "DatabricksNotebook"
      dependsOn = [
        {
          activity = "Set_Timestamp"
          dependencyConditions = ["Succeeded"]
        }
      ]
      policy = {
        timeout = "0.01:00:00"
        retry   = 1
        retryIntervalInSeconds = 30
        secureOutput = false
        secureInput  = false
      }
      userProperties = []
      typeProperties = {
        notebookPath = "/Shared/azure-databricks-demos/09-unity-catalog-purview/01-setup-purview-connection"
        baseParameters = {
          environment = {
            value = "@pipeline().parameters.env"
            type  = "Expression"
          }
        }
      }
      linkedServiceName = {
        referenceName = azurerm_data_factory_linked_service_azure_databricks.main.name
        type          = "LinkedServiceReference"
      }
    }
  ])

  variables = {
    run_timestamp = ""
  }
}

# Pipeline 6: Run Python Script Activity
resource "azurerm_data_factory_pipeline" "python_activity" {
  name            = "pipeline_python_script_activity"
  data_factory_id = azurerm_data_factory.main.id
  description     = "Pipeline demonstrating Databricks Python activity (runs .py file from DBFS)"

  activities_json = jsonencode([
    {
      name = "Run_Python_ETL_Script"
      type = "DatabricksPython"
      dependsOn = []
      policy = {
        timeout = "0.01:00:00"
        retry   = 0
        retryIntervalInSeconds = 30
        secureOutput = false
        secureInput  = false
      }
      userProperties = []
      typeProperties = {
        pythonFile = "dbfs:/demo-scripts/sample_etl.py"
        parameters = ["--env", "demo"]
      }
      linkedServiceName = {
        referenceName = azurerm_data_factory_linked_service_azure_databricks.main.name
        type          = "LinkedServiceReference"
      }
    }
  ])
}

# Pipeline 7: Run JAR Activity (example - requires JAR upload)
resource "azurerm_data_factory_pipeline" "jar_activity" {
  name            = "pipeline_jar_activity"
  data_factory_id = azurerm_data_factory.main.id
  description     = "Pipeline demonstrating Databricks JAR activity (runs JAR from DBFS)"

  activities_json = jsonencode([
    {
      name = "Run_Spark_JAR"
      type = "DatabricksSparkJar"
      dependsOn = []
      policy = {
        timeout = "0.01:00:00"
        retry   = 0
        retryIntervalInSeconds = 30
        secureOutput = false
        secureInput  = false
      }
      userProperties = []
      typeProperties = {
        mainClassName = "com.example.MainApp"
        parameters    = ["arg1", "arg2"]
        libraries = [
          {
            jar = "dbfs:/demo-jars/sample-app.jar"
          }
        ]
      }
      linkedServiceName = {
        referenceName = azurerm_data_factory_linked_service_azure_databricks.main.name
        type          = "LinkedServiceReference"
      }
    }
  ])
}

# Pipeline 8: Mixed Activities - Demonstrates all Databricks activity types
resource "azurerm_data_factory_pipeline" "mixed_activities" {
  name            = "pipeline_mixed_databricks_activities"
  data_factory_id = azurerm_data_factory.main.id
  description     = "Pipeline demonstrating multiple Databricks activity types in sequence"

  activities_json = jsonencode([
    {
      name = "Step1_Setup_Notebook"
      type = "DatabricksNotebook"
      dependsOn = []
      policy = {
        timeout = "0.01:00:00"
        retry   = 0
        retryIntervalInSeconds = 30
        secureOutput = false
        secureInput  = false
      }
      userProperties = []
      typeProperties = {
        notebookPath = "/Shared/azure-databricks-demos/01-adls-gen2-integration/01-setup-adls-connection"
      }
      linkedServiceName = {
        referenceName = azurerm_data_factory_linked_service_azure_databricks.main.name
        type          = "LinkedServiceReference"
      }
    },
    {
      name = "Step2_Python_ETL"
      type = "DatabricksPython"
      dependsOn = [
        {
          activity = "Step1_Setup_Notebook"
          dependencyConditions = ["Succeeded"]
        }
      ]
      policy = {
        timeout = "0.01:00:00"
        retry   = 0
        retryIntervalInSeconds = 30
        secureOutput = false
        secureInput  = false
      }
      userProperties = []
      typeProperties = {
        pythonFile = "dbfs:/demo-scripts/sample_etl.py"
        parameters = ["--mode", "production"]
      }
      linkedServiceName = {
        referenceName = azurerm_data_factory_linked_service_azure_databricks.main.name
        type          = "LinkedServiceReference"
      }
    },
    {
      name = "Step3_Final_Notebook"
      type = "DatabricksNotebook"
      dependsOn = [
        {
          activity = "Step2_Python_ETL"
          dependencyConditions = ["Succeeded"]
        }
      ]
      policy = {
        timeout = "0.01:00:00"
        retry   = 0
        retryIntervalInSeconds = 30
        secureOutput = false
        secureInput  = false
      }
      userProperties = []
      typeProperties = {
        notebookPath = "/Shared/azure-databricks-demos/05-powerbi-integration/01-prepare-gold-tables"
      }
      linkedServiceName = {
        referenceName = azurerm_data_factory_linked_service_azure_databricks.main.name
        type          = "LinkedServiceReference"
      }
    }
  ])
}

# Role assignment - Grant ADF MSI access to Databricks workspace
resource "azurerm_role_assignment" "adf_databricks_contributor" {
  scope                = var.databricks_workspace_id
  role_definition_name = "Contributor"
  principal_id         = azurerm_data_factory.main.identity[0].principal_id
}
