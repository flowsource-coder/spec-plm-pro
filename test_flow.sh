#!/bin/bash

# Base URL
URL="http://127.0.0.1:8000"

# 1. Create a Category
echo "Creating Category..."
curl -X POST "$URL/categories" \
     -H "Content-Type: application/json" \
     -d '{"name": "IGBT Module", "schema_def": {"vces": "number", "ic": "number"}}'
echo -e "\n"

# 2. Get Categories (to verify)
echo "Listing Categories..."
curl -X GET "$URL/categories"
echo -e "\n"

# 3. Create a Product (Assuming ID=1 for the category just created)
echo "Creating Product..."
# We need to capture the product ID from the response, but for now just create it and I'll manually check or assume I can get it.
# Actually, I'll use a fixed UUID for testing or parse it if I had jq installed. I'll just rely on the output.
curl -X POST "$URL/products?category_id=1" \
     -H "Content-Type: application/json" \
     -d '{"model_name": "TEST-IGBT-001", "data": {"vces": 1200, "ic": 100, "package": "M1"}}'
echo -e "\n"

# 4. We need the product ID to generate. I'll have to get it from the previous response in a real script.
# For this simple test script, I will list products first to see the ID.
# But I haven't implemented list products endpoint in main.py yet!
# I should add list products endpoint.

