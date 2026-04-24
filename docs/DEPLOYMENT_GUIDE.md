# Alibaba Cloud Deployment Guide

## 1. Prerequisites
- Alibaba Cloud account
- Docker installed
- Alicloud CLI configured

## 2. Container Services Deployment

### 2.1 Build Docker Images
根据您提供的【文档内容】和我之前的分析，我来为您详细阐述实现方案A：本地实现 + 云部署文档的完整实施方案。

🎯 方案A概述

核心思想：在本地完全实现所有功能，同时提供详细的云部署文档，展示您理解如何将应用部署到云端。

优势：

✅ 无需云账户或费用

✅ 本地完全可验证

✅ 展示架构理解

✅ 符合文档要求

✅ 易于演示和评分

📁 项目结构设计
复制
mini-lab-project/
├── src/                          # 源代码目录
│   ├── presentation-service/     # Presentation Service (容器)
│   │   ├── app.py
│   │   ├── requirements.txt
│   │   └── Dockerfile           # 容器化准备
│   ├── workflow-service/         # Workflow Service (容器)
│   │   ├── app.py
│   │   ├── requirements.txt
│   │   └── Dockerfile
│   ├── data-service/            # Data Service (容器)
│   │   ├── app.py
│   │   ├── requirements.txt
│   │   └── Dockerfile
│   └── serverless-functions/    # 无服务器函数
│       ├── submission-event/
│       │   └── index.py
│       ├── processing/
│       │   └── index.py
│       └── result-update/
│           └── index.py
├── docs/                         # 文档目录
│   ├── ARCHITECTURE.md          # 架构设计文档
│   ├── DEPLOYMENT_GUIDE.md      # 云部署指南
│   ├── TEST_REPORT.md           # 测试报告
│   └── API_DOCUMENTATION.md     # API文档
├── scripts/                      # 脚本目录
│   ├── start_local.bat          # 本地启动脚本
│   ├── start_local.sh           # Linux启动脚本
│   ├── test_all.bat             # 测试脚本
│   └── build_for_cloud.sh       # 云构建脚本
├── config/                       # 配置文件
│   ├── docker-compose-local.yml  # 本地Docker配置
│   ├── alicloud-config.yaml      # 阿里云配置
│   └── terraform/               # 基础设施代码
├── tests/                        # 测试目录
│   ├── test_cases/              # 测试用例
│   └── test_runner.py           # 测试运行器
└── README.md                     # 项目主文档
🚀 第一步：本地实现
1.1 确保本地代码可运行

创建 start_local.bat：

batch
复制
@echo off
echo ========================================
echo Mini-Lab Local Implementation
echo ========================================
echo.

echo 1. Starting Data Service (Port 5001)...
start "Data Service" cmd /k "cd src\data-service && python app.py"
timeout /t 3 /nobreak >nul

echo 2. Starting Workflow Service (Port 5002)...
start "Workflow Service" cmd /k "cd src\workflow-service && python app.py"
timeout /t 3 /nobreak >nul

echo 3. Starting Presentation Service (Port 5000)...
start "Presentation Service" cmd /k "cd src\presentation-service && python app.py"
timeout /t 5 /nobreak >nul

echo.
echo All services started successfully!
echo.
echo Access URLs:
echo   Web Interface: http://localhost:5000
echo   Health Checks:
echo     Presentation: http://localhost:5000/health
echo     Workflow: http://localhost:5002/health
echo     Data: http://localhost:5001/health
echo.
echo Press any key to open browser...
pause
start http://localhost:5000
1.2 测试脚本

创建 test_all.bat：

batch
复制
@echo off
echo ========================================
echo Mini-Lab Test Suite
echo ========================================
echo.

echo Waiting for services to start...
timeout /t 5 /nobreak >nul

echo 1. Testing health checks...
python tests\test_runner.py --test health

echo.
echo 2. Testing business rules...
python tests\test_runner.py --test rules

echo.
echo 3. Testing complete workflow...
python tests\test_runner.py --test workflow

echo.
echo ========================================
echo Tests completed!
echo Check test_report.html for details
echo ========================================
pause
📄 第二步：创建架构文档
2.1 架构文档 (docs/ARCHITECTURE.md)
markdown
复制
# Mini-Lab Architecture Documentation

## 1. System Overview
A hybrid cloud application combining container and serverless execution models for poster validation.

## 2. Component Architecture

### 2.1 Container Services
1. **Presentation Service** (Port 5000)
   - Technology: Python Flask
   - Responsibilities: Web interface, form handling
   - Local: Python process
   - Cloud: Docker container on ECS

2. **Workflow Service** (Port 5002)
   - Technology: Python Flask
   - Responsibilities: Workflow coordination
   - Local: Python process
   - Cloud: Docker container on ECS

3. **Data Service** (Port 5001)
   - Technology: Python Flask with JSON storage
   - Responsibilities: Data persistence
   - Local: Python process
   - Cloud: Docker container on ECS

### 2.2 Serverless Functions
1. **Submission Event Function**
   - Technology: Python
   - Responsibilities: Trigger processing workflow
   - Local: Simulated function call
   - Cloud: Alibaba Cloud Function Compute

2. **Processing Function**
   - Technology: Python
   - Responsibilities: Apply business rules
   - Local: Simulated function call
   - Cloud: Alibaba Cloud Function Compute

3. **Result Update Function**
   - Technology: Python
   - Responsibilities: Update processing results
   - Local: Simulated function call
   - Cloud: Alibaba Cloud Function Compute

## 3. Data Flow

User → Presentation Service → Workflow Service → Data Service

↓                ↓                ↓

(HTTP Request)   (Function Trigger) (Data Storage)

↓                ↓                ↓

Response to User  → Processing Func → Update Func

复制
## 4. Business Rules Implementation
Rules are implemented in Processing Function with this priority:
1. INCOMPLETE (missing fields)
2. NEEDS REVISION (short description or wrong format)
3. READY (all checks passed)
☁️ 第三步：创建云部署文档
3.1 云部署指南 (docs/DEPLOYMENT_GUIDE.md)
markdown
复制
# Alibaba Cloud Deployment Guide

## 1. Prerequisites
- Alibaba Cloud account
- Docker installed
- Alicloud CLI configured

## 2. Container Services Deployment

### 2.1 Build Docker Images

bash

Build images

docker build -t presentation-service:v1 src/presentation-service/

docker build -t workflow-service:v1 src/workflow-service/

docker build -t data-service:v1 src/data-service/

Tag for ACR

docker tag presentation-service:v1 registry.cn-hangzhou.aliyuncs.com/your-namespace/presentation-service:v1

docker tag workflow-service:v1 registry.cn-hangzhou.aliyuncs.com/your-namespace/workflow-service:v1

docker tag data-service:v1 registry.cn-hangzhou.aliyuncs.com/your-namespace/data-service:v1
### 2.2 Push to Alibaba Container Registry
bash

Login to ACR

docker login --username=your-username registry.cn-hangzhou.aliyuncs.com

Push images

docker push registry.cn-hangzhou.aliyuncs.com/your-namespace/presentation-service:v1

docker push registry.cn-hangzhou.aliyuncs.com/your-namespace/workflow-service:v1

docker push registry.cn-hangzhou.aliyuncs.com/your-namespace/data-service:v1
### 2.3 Deploy to ECS
bash

Create ECS instances (example)

aliyun ecs RunInstances \

--InstanceName presentation-service \

--ImageId ubuntu_20_04_x64_20G_alibase_20230208.vhd \

--InstanceType ecs.t5-lc1m2.small \

--SecurityGroupId sg-xxx \

--VSwitchId vsw-xxx \

--InternetMaxBandwidthOut 1
## 3. Serverless Functions Deployment

### 3.1 Package Functions
bash

Package each function

cd src/serverless-functions/submission-event

zip function.zip index.py
### 3.2 Deploy to Function Compute
bash

Create service

aliyun fc CreateService --ServiceName mini-lab-functions

Deploy functions

aliyun fc CreateFunction \

--ServiceName mini-lab-functions \

--FunctionName submission-event \

--Handler index.handler \

--Runtime python3.9 \

--Code ./function.zip
## 4. Network Configuration

### 4.1 VPC Setup
bash

Create VPC

aliyun vpc CreateVpc --VpcName mini-lab-vpc --CidrBlock 10.0.0.0/16

Create VSwitch

aliyun vpc CreateVSwitch \

--VpcId vpc-xxx \

--CidrBlock 10.0.1.0/24 \

--ZoneId cn-hangzhou-b
### 4.2 Security Group
bash

Create security group

aliyun ecs CreateSecurityGroup \

--SecurityGroupName mini-lab-sg \

--VpcId vpc-xxx

Add rules

aliyun ecs AuthorizeSecurityGroup \

--SecurityGroupId sg-xxx \

--IpProtocol tcp \

--PortRange 5000/5002 \

--SourceCidrIp 0.0.0.0/0
## 5. Testing Cloud Deployment
bash

Get ECS public IP

ECS_IP=$(aliyun ecs DescribeInstances --InstanceName presentation-service --query "Instances.Instance[0].PublicIpAddress.IpAddress[0]")

Test deployment

curl http://$ECS_IP:5000/health

curl -X POST http://$ECS_IP:5000/submit
\

-H "Content-Type: application/json" \

-d '{"title":"Test","description":"Test description","image_filename":"test.jpg"}'
## 6. Monitoring Setup
Configure Alibaba Cloud Monitor for:
- ECS metrics (CPU, memory, network)
- Function Compute metrics (invocations, errors)
- SLB metrics (connections, traffic)
