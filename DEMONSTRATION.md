# Mini-Lab Demonstration Script

## Part 1: Introduction (2 minutes)
1. Explain project purpose: Hybrid cloud application
2. Show 6 required components
3. Explain business rules and priority

## Part 2: Local Demonstration (3 minutes)
1. Start all services: `start_local.bat`
2. Show health checks
3. Demonstrate 4 test cases
4. Show component interaction

## Part 3: Architecture Explanation (3 minutes)
1. Show architecture diagram
2. Explain container vs serverless
3. Show code structure
4. Explain data flow

## Part 4: Cloud Deployment Readiness (2 minutes)
1. Show Dockerfiles
2. Show cloud configuration
3. Explain deployment steps
4. Show monitoring setup

## Part 5: Q&A Preparation
### Expected Questions:
1. Q: Why hybrid architecture?
   A: Combines benefits of both models

2. Q: How are rules prioritized?
   A: INCOMPLETE > NEEDS REVISION > READY

3. Q: How to scale in cloud?
   A: ECS auto-scaling + Function Compute

### Technical Details:
- Services: Python Flask
- Storage: JSON files (local), could be RDS in cloud
- Communication: HTTP REST APIs