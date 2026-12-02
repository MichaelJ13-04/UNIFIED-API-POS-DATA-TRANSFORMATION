# ETL Data Transformation Reflection

For this project, I was able to replicate the Fake Trillionaire source API as well as the unified product/order API. My source API was created with both a RESTful service and a SOAP service to hold products and orders, respectively. I was sure not to change the source system. As an ETL layer I also performed the required transformations while leaving the SKU identifiers as integer values.

In the process of normalization, I was able to replace every integer SKU value with the string prefix SPTBG- and then changed the unified database to account for a string sku_id field. The records are pulled, transformed, then each payload's hash is calculated and they are loaded into SQLite.

One major takeaway was how consistency in data types across the normalization layer and the database schema is imperative. Once the source and unified APIs were running, I executed a curl command to trigger the ETL. The record types I expected were retrieved and confirmed via curl as both types contained prefixed SKUs. Now that I’ve learned about REST, SOAP, and the normalization and persistence steps of ETL, I can confidently write about it in my reflection.
