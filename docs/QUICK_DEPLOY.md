# Mini-Lab Quick Deployment Guide (Customer Environment)

> For deploying this project from scratch on a customer’s Windows PC using their own Alibaba Cloud account.

Estimated time: 15–20 minutes.

---

## Prerequisite
Prerequisites

[x] Customer’s PC runs Windows (using PowerShell)

[ ] Customer already has an Alibaba Cloud account and completed real-name verification

[ ] Project code has been copied to the customer’s PC
---

Step 1: Obtain the Project Code (2 minutes)

Copy the project folder to the customer’s PC, for example, to:

D:\mini-lab-hybrid-cloud-main

Choose one of the following methods:

Copy via USB drive

Clone via Git: git clone <repository-url>

Transfer as a compressed package

Confirm the directory structure is as follows:
```
mini-lab-hybrid-cloud-main/
├── data-service/          (includes app.py, Dockerfile, requirements.txt)
├── workflow-service/      (includes app.py, Dockerfile, requirements.txt)
├── presentation-service/  (includes app.py, Dockerfile, requirements.txt)
├── docker-compose.yml
└── ...

---

Step 2: Apply for Alibaba Cloud ECS Free Trial (5 minutes)
2.1 Visit the Free Trial Page

Open a browser and go to: https://free.aliyun.com/

2.2 Find the ECS Free Trial

Click "Free Trial for Elastic Compute Service (Personal Edition)"​ → "Try Now"

2.3 Select Configuration

Configuration Item            Selection




Instance Type                 Economy Type e, 2 vCPU / 2 GiB​




Operating System              Ubuntu 22.04 64-bit​




Pre-installed Apps            Docker​




Trial Region                 East China 1 (Hangzhou) or nearest region

2.4 Agree to Terms

Check both boxes and click "Try Now".

2.5 Record Instance Information

After successful creation, go to the ECS console and record:

Public IP: ____________ (replace <ECS_IP>in commands below)

Instance ID: ____________

Step 3: Configure the ECS (3 minutes)
3.1 Reset the Login Password

ECS Console → Click on the instance → "Reset Password"

Set a root password (e.g., MiniLab@2026), and remember it

Click "Restart"​ for the instance (password takes effect only after reboot)

Wait for the instance status to change to "Running"

3.2 Configure the Security Group

ECS Console → Instance details → "Network & Security"​ → Security Group → "Configure Rules"

Click "Add Inbound Rule", fill in:

Field                                 Value




Authorization Policy                  Allow




Priority                              1




Protocol Type                         Custom TCP




Port Range                            5000/5002​




Access Source                         0.0.0.0/0​




Description                           Mini-Lab Service Ports

Click "Confirm"

Step 4: Upload Code to the ECS (2 minutes)

Open PowerShell​ (as Administrator) and run:

```powershell
# Navigate to the project directory
cd D:\mini-lab-hybrid-cloud-main

# Package the project
tar -czf mini-lab.tar.gz --exclude='.git' --exclude='__pycache__' --exclude='*.pyc' --exclude='data_store.json' *

# Upload to ECS (replace <ECS_IP> with the actual public IP)
scp mini-lab.tar.gz root@<ECS_IP>:/root/
```

On first connection, it will prompt for fingerprint verification. Type yesand press Enter.

Enter the root password set in Step 3.

Wait for the upload to complete (shows 100%).
---

## Step 5: Log in to the ECS and Deploy 

### 5.1 SSH Login
```powershell
ssh root@<ECS_IP>
```
Enter the root password

### 5.2 Extract the project

```bash
mkdir -p /opt/mini-lab
tar -xzf /root/mini-lab.tar.gz -C /opt/mini-lab
```

### 5.3 Verify Docker is Installed

```bash
docker --version
docker compose version
```

> If it says docker compose is not found, run:
> ```bash
> apt update && apt install -y docker-compose-plugin
> ```

### 5.4 Build and Start Services

```bash
cd /opt/mini-lab
docker compose up --build -d
```

Wait for the build to finish (about 1–2 minutes). Success is indicated by:
```
✔ Container data-service          Started
✔ Container workflow-service      Started
✔ Container presentation-service  Started
```

### 5.5 Verify Service Status

```bash
docker compose ps
curl http://localhost:5000/health
curl http://localhost:5001/health
curl http://localhost:5002/health
```

All three services should respond with "healthy".

---

## Step 6: Browser Access Verification (1 minute)

Open a browser and enter:

```
http://<ECS_IP>:5000
```

You should see the Creator Cloud Studio​ page, indicating successful deployment!

### 快速验证测试

Submit the following on the webpage:

| Field | Input |
|------|------|
| Poster Title | Spring Hackathon |
| Description | Annual programming competition for university students |
| Image Filename | poster.jpg |

Click Submit → Should return Status: READY

---

## Quick Troubleshooting Table

| 问题 | 原因 | 解决方法 |
|------|------|---------|
| SCP 报 `Permission denied` | 密码未生效 | 确认 ECS 已重启，重新输入密码 |
| 构建时 pip 超时 | 访问 PyPI 网络不通 | Dockerfile 已配置阿里云镜像源，正常无需处理 |
| 构建时找不到依赖包 | pip 版本过旧 | Dockerfile 已配置自动升级 pip |
| 浏览器打不开页面 | 安全组未开放端口 | 检查安全组是否添加了 5000/5002 入方向规则 |
| docker compose 命令不存在 | 未安装 compose 插件 | 执行 `apt install -y docker-compose-plugin` |
| 容器未运行 | 构建失败 | 执行 `docker compose logs` 查看错误日志 |

---

## After Deployment

Access URL: http://<ECS_IP>:5000

Project Location: ECS server /opt/mini-lab/

Service Management:
  ssh root@<ECS_IP>
  cd /opt/mini-lab
  docker compose ps       # Check status
  docker compose logs -f   # View logs
  docker compose restart   # Resart services
  docker compose down      # Stop services
  ```

---

## Updating code

To update a specific file, run in PowerShell on the customer’s PC:

```powershell
# Example：update presentation-service code
scp D:\mini-lab-hybrid-cloud-main\presentation-service\app.py root@<ECS_IP>:/opt/mini-lab/presentation-service/
```

Then SSH to the ECS and rebuild:

```bash
cd /opt/mini-lab
docker compose up --build -d
```
