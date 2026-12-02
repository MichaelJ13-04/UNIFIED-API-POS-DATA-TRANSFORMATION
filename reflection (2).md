# ETL Data Transformation Reflection

For this assignment, I recreated the Fake Trillionaire source API and built a unified API to combine product and order data. The source API provides product information through a REST endpoint and order information through a SOAP service. I kept the source system unchanged, including its integer SKU identifiers, and performed the required transformation in the ETL layer.

During normalization, I converted each SKU identifier into a string with the `SPTBG-` prefix. I also changed the unified database model so `sku_id` is stored as a string. The pipeline retrieves the source records, normalizes their fields, calculates a SHA-256 hash of each raw payload, and stores the records in SQLite.

One important lesson was that data types must be consistent between transformation logic and the database schema. After running the source and unified APIs, I used curl to trigger the ETL and inspect the item and order records. Confirm the curl test output before submitting this reflection: both record types should contain prefixed SKU values such as `SPTBG-1`, rather than integer SKU values. I learned how REST, SOAP, normalization, and persistence work together in an ETL process.
