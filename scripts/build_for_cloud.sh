#!/bin/bash
# Build and prepare for cloud deployment

echo "Building Mini-Lab for Cloud Deployment"
echo "======================================"

# Create build directory
BUILD_DIR="build/cloud"
mkdir -p $BUILD_DIR

# Copy source code
echo "1. Copying source code..."
cp -r src $BUILD_DIR/
cp -r config $BUILD_DIR/
cp -r docs $BUILD_DIR/
cp README.md $BUILD_DIR/

# Create deployment package
echo "2. Creating deployment package..."
tar -czf mini-lab-cloud-ready.tar.gz -C $BUILD_DIR .

# Create checksum
echo "3. Creating checksum..."
sha256sum mini-lab-cloud-ready.tar.gz > mini-lab-cloud-ready.sha256

echo "======================================"
echo "Build completed!"
echo "Files created:"
echo "  - mini-lab-cloud-ready.tar.gz"
echo "  - mini-lab-cloud-ready.sha256"
echo ""
echo "Ready for cloud deployment."