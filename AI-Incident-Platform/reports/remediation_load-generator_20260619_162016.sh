#!/bin/bash

echo "===== INCIDENT REMEDIATION ====="

echo "Inspecting container..."
docker inspect load-generator

echo ""
echo "Fetching recent logs..."
docker logs load-generator --tail 100

echo ""
echo "Restarting service..."
docker restart load-generator

echo ""
echo "Checking status..."
docker ps
