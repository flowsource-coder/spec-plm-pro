#!/bin/bash
PRODUCT_ID=$1
URL="http://127.0.0.1:8000"

if [ -z "$PRODUCT_ID" ]; then
  echo "Usage: ./test_generate.sh <PRODUCT_ID>"
  exit 1
fi

echo "Generating Spec for Product: $PRODUCT_ID"
curl -X POST "$URL/products/$PRODUCT_ID/generate"
echo -e "\n"
