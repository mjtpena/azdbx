# Sample Python Script for ADF Python Activity
# This script runs directly on the Databricks cluster via spark-submit
# Upload to: dbfs:/demo-scripts/sample_etl.py

import sys
from pyspark.sql import SparkSession

def main():
    print("=" * 50)
    print("ADF Python Activity - Sample ETL Script")
    print("=" * 50)
    
    # Get Spark session
    spark = SparkSession.builder.getOrCreate()
    
    # Get parameters passed from ADF (if any)
    args = sys.argv[1:] if len(sys.argv) > 1 else []
    print(f"Arguments received: {args}")
    
    # Sample ETL: Create sample data
    data = [
        ("Product_A", 100, 29.99),
        ("Product_B", 250, 49.99),
        ("Product_C", 75, 19.99),
        ("Product_D", 500, 9.99),
        ("Product_E", 150, 39.99)
    ]
    
    columns = ["product_name", "quantity", "price"]
    df = spark.createDataFrame(data, columns)
    
    # Transform: Calculate total value
    from pyspark.sql.functions import col, lit, current_timestamp
    df_transformed = df.withColumn("total_value", col("quantity") * col("price")) \
                       .withColumn("processed_at", current_timestamp()) \
                       .withColumn("source", lit("ADF_Python_Activity"))
    
    print("\nTransformed Data:")
    df_transformed.show()
    
    # Write to temp location
    output_path = "dbfs:/tmp/adf_python_output"
    df_transformed.write.mode("overwrite").parquet(output_path)
    print(f"\nData written to: {output_path}")
    
    # Summary stats
    total_products = df_transformed.count()
    total_value = df_transformed.agg({"total_value": "sum"}).collect()[0][0]
    print(f"\nSummary:")
    print(f"  Total Products: {total_products}")
    print(f"  Total Value: ${total_value:.2f}")
    
    print("\n" + "=" * 50)
    print("ETL Script Completed Successfully!")
    print("=" * 50)

if __name__ == "__main__":
    main()
