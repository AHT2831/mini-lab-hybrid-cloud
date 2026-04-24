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
## 4. Business Rules Implementation
Rules are implemented in Processing Function with this priority:
1. INCOMPLETE (missing fields)
2. NEEDS REVISION (short description or wrong format)
3. READY (all checks passed)