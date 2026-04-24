# Mini-Lab 混合云应用 — 阿里云部署操作手册

> 本文档记录将 Mini-Lab 项目部署到阿里云服务器的完整操作流程。
> 
> **实际部署信息**：
> - ECS 公网 IP：`120.26.245.86`
> - 访问地址：http://120.26.245.86:5000
> - 部署时间：2026-04-24
> - 试用到期：2026-07-24

---

## 目录

1. [环境准备](#1-环境准备)
2. [代码改造](#2-代码改造)
3. [创建 Dockerfile](#3-创建-dockerfile)
4. [Docker Compose 编排](#4-docker-compose-编排)
5. [阿里云 ECS 服务器配置](#5-阿里云-ecs-服务器配置)
6. [部署上线](#6-部署上线)
7. [Serverless 函数部署（函数计算 FC）](#7-serverless-函数部署函数计算-fc)
8. [验证与测试](#8-验证与测试)
9. [运维与监控](#9-运维与监控)
10. [常见问题排查](#10-常见问题排查)

---

## 1. 环境准备

### 1.1 本地环境要求

| 工具       | 版本要求   | 用途               |
|-----------|-----------|-------------------|
| Python    | >= 3.9    | 本地开发/测试       |
| Docker    | >= 20.10  | 构建镜像           |
| Git       | >= 2.x    | 代码管理           |
| SSH 客户端 | -         | 连接阿里云 ECS     |

### 1.2 阿里云资源要求（免费试用方案）

> **阿里云 ECS 免费试用**：个人认证用户可申请 3 个月免费试用，免费额度 **300 元**。
> 申请地址：https://free.aliyun.com/
> 超出免费额度部分按 **每小时最低扣上限 0.833 元** 自付。

#### 推荐选择（免费试用实例）

| 实例规格               | vCPU / 内存  | 系统盘          | 参考价格       | 推荐度  |
|-----------------------|-------------|----------------|--------------|--------|
| **经济型 e (2核2G)** ⭐ | 2vCPU / 2GiB | ESSD Entry 40GB | ¥0.129/小时  | ★★★★★ |
| 经济型 e (2核4G)       | 2vCPU / 4GiB | ESSD Entry 40GB | ¥0.254/小时  | ★★★★  |
| 经济型 e (2核8G)       | 2vCPU / 8GiB | ESSD Entry 40GB | ¥0.367/小时  | ★★★   |

> **推荐**：选择 **经济型 e (2核2G)** ，价格最低（¥0.129/小时），300 元额度可用约 **2430 小时（约100天）**，
> 完全覆盖 3 个月试用期，且 2核2G 足够运行本项目的 3 个 Docker 容器。

#### 完整资源清单

| 资源                  | 规格建议                             | 说明                     |
|----------------------|------------------------------------|-------------------------|
| ECS 实例              | 经济型 e, 2vCPU/2GiB (免费试用)       | 运行 3 个容器服务          |
| 操作系统               | Ubuntu 22.04 / CentOS 7.9          | 推荐 Ubuntu              |
| 系统盘                 | ESSD Entry 40GB (免费试用自带)        | 足够使用                  |
| 试用地域               | 华东1（杭州）等 7 个地域可选            | 推荐就近选择               |
| 公网带宽               | 免费流量：20GB（中国内地）/200GB（非内地）| 免费试用自带               |
| 安全组                 | 开放 80、5000-5002 端口               | Web 访问 + 服务端口       |
| 函数计算 FC (可选)      | Python 3.9 运行时                    | 部署 3 个 Serverless 函数 |
| 容器镜像服务 ACR (可选)  | 个人版免费                            | 存储 Docker 镜像         |

### 1.3 阿里云账号准备

```bash
# 1. 注册/登录阿里云控制台
#    https://www.aliyun.com/

# 2. 完成实名认证

# 3. 开通以下服务：
#    - 云服务器 ECS
#    - 函数计算 FC（如需部署 Serverless）
#    - 容器镜像服务 ACR（如需镜像仓库）
```

---

## 2. 代码改造

部署到云端前需要对代码做以下改造：

### 2.1 服务间 URL 改为环境变量

**改造前**（硬编码 localhost）：

```python
# presentation-service/app.py
WORKFLOW_SERVICE_URL = "http://localhost:5002"
DATA_SERVICE_URL = "http://localhost:5001"

# workflow-service/app.py
DATA_SERVICE_URL = "http://localhost:5001"
```

**改造后**（读取环境变量，兼容本地与云端）：

```python
# presentation-service/app.py
import os
WORKFLOW_SERVICE_URL = os.environ.get("WORKFLOW_SERVICE_URL", "http://localhost:5002")
DATA_SERVICE_URL = os.environ.get("DATA_SERVICE_URL", "http://localhost:5001")

# workflow-service/app.py
import os
DATA_SERVICE_URL = os.environ.get("DATA_SERVICE_URL", "http://localhost:5001")
```

### 2.2 关闭 Flask Debug 模式

将每个服务的启动代码改为：

```python
if __name__ == '__main__':
    import os
    debug = os.environ.get("FLASK_DEBUG", "false").lower() == "true"
    app.run(host='0.0.0.0', port=5000, debug=debug)  # 端口根据服务调整
```

### 2.3 添加 gunicorn 作为生产 WSGI 服务器

在每个服务的 `requirements.txt` 中添加：

```
gunicorn==21.2.0
```

---

## 3. 创建 Dockerfile

### 3.1 Presentation Service

在 `presentation-service/` 目录下创建 `Dockerfile`：

```dockerfile
FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install -i https://mirrors.aliyun.com/pypi/simple/ --trusted-host mirrors.aliyun.com --upgrade pip \
    && pip install -i https://mirrors.aliyun.com/pypi/simple/ --trusted-host mirrors.aliyun.com --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 5000

CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "2", "app:app"]
```

> **重要**：必须使用阿里云 pip 镜像源（`mirrors.aliyun.com`），否则 ECS 上构建时访问 PyPI 会超时。
> 同时需要先 `pip install --upgrade pip`，旧版 pip (21.x) 无法找到部分依赖包。

### 3.2 Workflow Service

在 `workflow-service/` 目录下创建 `Dockerfile`：

```dockerfile
FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install -i https://mirrors.aliyun.com/pypi/simple/ --trusted-host mirrors.aliyun.com --upgrade pip \
    && pip install -i https://mirrors.aliyun.com/pypi/simple/ --trusted-host mirrors.aliyun.com --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 5002

CMD ["gunicorn", "--bind", "0.0.0.0:5002", "--workers", "2", "app:app"]
```

### 3.3 Data Service

在 `data-service/` 目录下创建 `Dockerfile`：

```dockerfile
FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install -i https://mirrors.aliyun.com/pypi/simple/ --trusted-host mirrors.aliyun.com --upgrade pip \
    && pip install -i https://mirrors.aliyun.com/pypi/simple/ --trusted-host mirrors.aliyun.com --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 5001

CMD ["gunicorn", "--bind", "0.0.0.0:5001", "--workers", "2", "app:app"]
```

---

## 4. Docker Compose 编排

在项目根目录创建 `docker-compose.yml`：

```yaml
version: '3.8'

services:
  data-service:
    build: ./data-service
    container_name: data-service
    ports:
      - "5001:5001"
    volumes:
      - data-storage:/app
    networks:
      - mini-lab-network
    restart: always

  workflow-service:
    build: ./workflow-service
    container_name: workflow-service
    ports:
      - "5002:5002"
    depends_on:
      - data-service
    environment:
      - DATA_SERVICE_URL=http://data-service:5001
    networks:
      - mini-lab-network
    restart: always

  presentation-service:
    build: ./presentation-service
    container_name: presentation-service
    ports:
      - "5000:5000"
    depends_on:
      - workflow-service
    environment:
      - WORKFLOW_SERVICE_URL=http://workflow-service:5002
      - DATA_SERVICE_URL=http://data-service:5001
    networks:
      - mini-lab-network
    restart: always

volumes:
  data-storage:

networks:
  mini-lab-network:
    driver: bridge
```

### 4.1 本地验证 Docker Compose

```bash
# 构建并启动所有服务
docker-compose up --build -d

# 查看服务状态
docker-compose ps

# 查看日志
docker-compose logs -f

# 测试健康检查
curl http://localhost:5000/health
curl http://localhost:5001/health
curl http://localhost:5002/health

# 停止服务
docker-compose down
```

---

## 5. 阿里云 ECS 服务器配置

### 5.1 申请免费试用 ECS 实例

1. 访问 https://free.aliyun.com/ → 云服务器 ECS 免费试用（个人版）
2. 点击「立即试用」，选择以下配置：

| 配置项     | 推荐值                                        |
|-----------|----------------------------------------------|
| 地域       | 华东1（杭州）— 共 7 个地域可选                   |
| 实例规格    | **经济型 e, 2vCPU/2GiB**（¥0.129/小时，最划算） |
| 操作系统    | Ubuntu 22.04 64位（ESSD Entry 40GB）           |
| 预装应用    | **Docker**（省去手动安装步骤）                    |
| 试用时长    | 3 个月，免费额度 300 元                         |
| 公网带宽    | 免费试用自带流量（中国内地 20GB/月）              |
| 安全组     | 新建，开放所需端口                               |

> **注意**：免费试用仅限首次申请，需完成个人实名认证。试用期间 ECS 不支持备案。

#### 实际部署的 ECS 实例信息

| 项目       | 值                                            |
|-----------|----------------------------------------------|
| 实例 ID    | i-bp177xyvq9lmpr22gwl1                        |
| 公网 IP    | 120.26.245.86                                 |
| 内网 IP    | 172.24.6.203                                  |
| 地域       | 华东1（杭州）                                   |
| 规格       | ecs.e-c1m1.large, 2vCPU / 2GiB               |
| 系统       | Ubuntu 22.04 64位                              |
| 系统盘     | ESSD Entry 40GB                               |
| 预装应用    | Docker（含 docker-compose-plugin 5.1.3）       |
| 试用期     | 2026-04-24 ~ 2026-07-24                       |

### 5.2 配置安全组

在 ECS 控制台 → 实例详情 → 网络与安全组 → 安全组 → 添加入方向规则：

| 授权策略 | 协议类型    | 端口范围     | 访问源         | 描述              |
|--------|-----------|------------|---------------|------------------|
| 允许    | 自定义 TCP | 22/22      | 0.0.0.0/0     | SSH 远程登录       |
| 允许    | 自定义 TCP | 80/80      | 0.0.0.0/0     | HTTP 访问（Nginx） |
| 允许    | 自定义 TCP | 5000/5002  | 0.0.0.0/0     | Mini-Lab服务端口   |

> **生产环境建议**：仅开放 80/443，通过 Nginx 反向代理转发到内部服务端口。

### 5.3 重置 ECS 登录密码

免费试用创建的 ECS 默认只允许密钥登录，需要手动开启密码登录：

1. 阿里云控制台 → ECS 实例 → 点击「重置密码」→ 设置 root 密码
2. **重启实例**（重置密码后必须重启才生效）
3. 如重启后仍报 `Permission denied (publickey)`，通过控制台「远程连接 → VNC」进入系统：
   ```bash
   vim /etc/ssh/sshd_config
   # 修改为：PasswordAuthentication yes
   systemctl restart sshd
   ```

### 5.4 SSH 连接服务器

```bash
# 在本地 PowerShell 执行
ssh root@120.26.245.86
# 输入密码登录
```

### 5.5 服务器初始化

> 如果创建 ECS 时预装应用选了 **Docker**，则 Docker 和 docker-compose-plugin 已预装，无需手动安装。

```bash
# 验证 Docker 已安装
docker --version
docker compose version

# 如未预装 Docker，手动安装：
# apt update && apt install -y docker.io docker-compose-plugin
```

---

## 6. 部署上线

### 6.1 方式一：直接上传代码部署（推荐，本项目实际使用此方式）

```powershell
# ===== 在本地 PowerShell 执行 =====

# 1. 打包项目（排除不需要的文件）
cd d:\mini-lab-hybrid-cloud-main
tar -czf mini-lab.tar.gz --exclude='.git' --exclude='__pycache__' --exclude='*.pyc' --exclude='data_store.json' *

# 2. 上传到 ECS
scp mini-lab.tar.gz root@120.26.245.86:/root/
```

```bash
# ===== SSH 到 ECS 后执行 =====
ssh root@120.26.245.86

# 3. 解压
mkdir -p /opt/mini-lab
tar -xzf /root/mini-lab.tar.gz -C /opt/mini-lab
cd /opt/mini-lab

# 4. 构建并启动
docker compose up --build -d

# 5. 检查状态
docker compose ps
curl http://localhost:5000/health
curl http://localhost:5001/health
curl http://localhost:5002/health
```

#### 增量更新（仅上传修改过的文件）

无需每次重传整个项目，只需用 `scp` 上传改动的文件：

```powershell
# 在本地 PowerShell 执行，示例：只更新 Dockerfile
scp d:\mini-lab-hybrid-cloud-main\presentation-service\Dockerfile root@120.26.245.86:/opt/mini-lab/presentation-service/
scp d:\mini-lab-hybrid-cloud-main\workflow-service\Dockerfile root@120.26.245.86:/opt/mini-lab/workflow-service/
scp d:\mini-lab-hybrid-cloud-main\data-service\Dockerfile root@120.26.245.86:/opt/mini-lab/data-service/
```

```bash
# 然后在 ECS 上重新构建
cd /opt/mini-lab
docker compose up --build -d
```

> **注意**：`scp` 命令必须在**本地 PowerShell** 执行，不要在 ECS SSH 会话中执行。

### 6.2 方式二：通过 Git 拉取部署

```bash
# ===== 在 ECS 上执行 =====

# 1. 克隆代码仓库
cd /opt
git clone <你的仓库地址> mini-lab
cd mini-lab

# 2. 构建并启动
docker compose up --build -d
```

### 6.3 方式三：通过 ACR 镜像仓库部署

```bash
# ===== 在本地执行 =====

# 1. 登录阿里云 ACR
docker login --username=<阿里云账号> registry.cn-hangzhou.aliyuncs.com

# 2. 构建并打标签
docker build -t registry.cn-hangzhou.aliyuncs.com/<命名空间>/presentation-service:v1 ./presentation-service
docker build -t registry.cn-hangzhou.aliyuncs.com/<命名空间>/workflow-service:v1 ./workflow-service
docker build -t registry.cn-hangzhou.aliyuncs.com/<命名空间>/data-service:v1 ./data-service

# 3. 推送镜像
docker push registry.cn-hangzhou.aliyuncs.com/<命名空间>/presentation-service:v1
docker push registry.cn-hangzhou.aliyuncs.com/<命名空间>/workflow-service:v1
docker push registry.cn-hangzhou.aliyuncs.com/<命名空间>/data-service:v1

# ===== 在 ECS 上执行 =====

# 4. 拉取并运行（修改 docker-compose.yml 中 image 字段指向 ACR 地址）
docker compose pull
docker compose up -d
```

### 6.4 配置 Nginx 反向代理（推荐）

```bash
# 安装 Nginx
apt install -y nginx

# 创建配置文件
cat > /etc/nginx/sites-available/mini-lab << 'EOF'
server {
    listen 80;
    server_name <ECS公网IP>;  # 或绑定域名

    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }

    location /api/data/ {
        proxy_pass http://127.0.0.1:5001/;
    }

    location /api/workflow/ {
        proxy_pass http://127.0.0.1:5002/;
    }
}
EOF

# 启用配置
ln -sf /etc/nginx/sites-available/mini-lab /etc/nginx/sites-enabled/
rm -f /etc/nginx/sites-enabled/default
nginx -t && systemctl reload nginx
```

---

## 7. Serverless 函数部署（函数计算 FC）

### 7.1 安装 Serverless Devs 工具

```bash
# 安装 s 命令行工具
npm install -g @serverless-devs/s

# 配置阿里云密钥
s config add --AccessKeyID <你的AK> --AccessKeySecret <你的SK> -a default
```

### 7.2 创建函数计算服务

在阿里云控制台 → 函数计算 FC → 创建服务：

- 服务名称：`mini-lab-functions`
- 地域：与 ECS 同地域

### 7.3 部署 3 个函数

```bash
# 部署 submission-event-function
cd submission-event-function
zip function.zip index.py
aliyun fc CreateFunction \
  --serviceName mini-lab-functions \
  --functionName submission-event \
  --handler index.handler \
  --runtime python3.9 \
  --code '{"zipFile":"'$(base64 -w 0 function.zip)'"}'

# 部署 processing-function
cd ../processing-function
zip function.zip index.py
aliyun fc CreateFunction \
  --serviceName mini-lab-functions \
  --functionName processing \
  --handler index.handler \
  --runtime python3.9 \
  --code '{"zipFile":"'$(base64 -w 0 function.zip)'"}'

# 部署 result-update-function
cd ../result-update-function
zip function.zip index.py
aliyun fc CreateFunction \
  --serviceName mini-lab-functions \
  --functionName result-update \
  --handler index.handler \
  --runtime python3.9 \
  --code '{"zipFile":"'$(base64 -w 0 function.zip)'"}'
```

### 7.4 创建 HTTP 触发器（可选）

```bash
aliyun fc CreateTrigger \
  --serviceName mini-lab-functions \
  --functionName processing \
  --triggerName http-trigger \
  --triggerType http \
  --triggerConfig '{"authType":"anonymous","methods":["POST"]}'
```

---

## 8. 验证与测试

### 8.1 健康检查

```bash
ECS_IP=120.26.245.86

# 检查 3 个服务
curl http://$ECS_IP:5000/health
curl http://$ECS_IP:5001/health
curl http://$ECS_IP:5002/health

# 如果配置了 Nginx 反向代理
curl http://$ECS_IP/health
```

预期返回：

```json
{"port": 5000, "status": "Presentation Service is healthy"}
{"port": 5001, "status": "Data Service is healthy"}
{"port": 5002, "status": "Workflow Service is healthy"}
```

### 8.2 业务流程测试

```bash
ECS_IP=120.26.245.86

# 测试1：有效提交 → 预期 READY
curl -X POST http://$ECS_IP:5000/submit \
  -H "Content-Type: application/json" \
  -d '{"title":"Spring Hackathon","description":"Annual programming competition for university students","image_filename":"poster.jpg"}'

# 测试2：描述太短 → 预期 NEEDS REVISION
curl -X POST http://$ECS_IP:5000/submit \
  -H "Content-Type: application/json" \
  -d '{"title":"Test Event","description":"Short","image_filename":"event.jpg"}'

# 测试3：缺少字段 → 预期 INCOMPLETE
curl -X POST http://$ECS_IP:5000/submit \
  -H "Content-Type: application/json" \
  -d '{"title":"","description":"Some description text here","image_filename":"poster.jpg"}'

# 测试4：无效文件格式 → 预期 NEEDS REVISION
curl -X POST http://$ECS_IP:5000/submit \
  -H "Content-Type: application/json" \
  -d '{"title":"Test","description":"A description that is long enough for testing","image_filename":"poster.gif"}'
```

### 8.3 浏览器访问验证

打开浏览器访问：http://120.26.245.86:5000

在页面上手动提交表单，验证完整工作流。

---

## 9. 运维与监控

### 9.1 日常运维命令

```bash
cd /opt/mini-lab

# 查看服务状态
docker compose ps

# 查看实时日志
docker compose logs -f

# 查看单个服务日志
docker compose logs -f presentation-service

# 重启所有服务
docker compose restart

# 重启单个服务
docker compose restart workflow-service

# 更新代码后重新部署
git pull  # 或重新上传代码
docker compose up --build -d

# 停止所有服务
docker compose down

# 停止并清除数据卷
docker compose down -v
```

### 9.2 阿里云监控

1. **ECS 监控**：控制台 → 云监控 → 主机监控
   - CPU 使用率
   - 内存使用率
   - 磁盘 IO
   - 网络流量

2. **函数计算监控**：控制台 → 函数计算 → 监控
   - 调用次数
   - 错误率
   - 执行时长

### 9.3 日志持久化（可选）

```yaml
# 在 docker-compose.yml 中为每个服务添加日志配置
services:
  presentation-service:
    logging:
      driver: json-file
      options:
        max-size: "10m"
        max-file: "3"
```

---

## 10. 常见问题排查

### Q1: 服务无法访问

```bash
# 检查容器是否运行
docker compose ps

# 检查端口是否监听
netstat -tlnp | grep -E '5000|5001|5002'

# 检查安全组是否开放端口
# 阿里云控制台 → ECS → 安全组 → 检查入方向规则

# 检查防火墙
ufw status
```

### Q2: 服务间调用失败

```bash
# 进入容器检查网络
docker exec -it workflow-service sh
curl http://data-service:5001/health

# 检查环境变量
docker exec workflow-service env | grep SERVICE_URL
```

### Q3: Data Service 数据丢失

```bash
# 检查数据卷
docker volume ls
docker volume inspect mini-lab_data-storage

# 备份数据
docker cp data-service:/app/data_store.json ./backup/
```

### Q4: 内存不足

```bash
# 查看容器资源占用
docker stats

# 考虑在 docker-compose.yml 中限制资源
# deploy:
#   resources:
#     limits:
#       memory: 256M
```

---

## 附录A：完整部署检查清单

- [x] 阿里云账号已注册并实名认证
- [x] ECS 实例已创建并可 SSH 连接（120.26.245.86）
- [x] 安全组已开放所需端口（22, 5000-5002）
- [x] ECS 上已安装 Docker 和 Docker Compose（预装应用）
- [x] 代码已改造（环境变量、关闭 debug）
- [x] 3 个服务已创建 Dockerfile（含阿里云 pip 镜像源）
- [x] docker-compose.yml 已创建
- [x] 代码已上传到 ECS（/opt/mini-lab）
- [x] ECS 上 `docker compose up --build -d` 执行成功
- [x] 3 个 health 接口返回正常
- [x] 业务测试用例通过（READY 状态验证成功）
- [ ] Nginx 反向代理已配置（可选）
- [ ] 函数计算 FC 已部署（可选）
- [ ] 监控告警已配置（可选）

## 附录B：部署过程中遇到的问题及解决方案

### 问题 1：SCP 上传报 Permission denied (publickey)

**原因**：免费试用 ECS 默认仅允许密钥认证，未开启密码登录。

**解决**：在阿里云控制台「重置密码」→ 重启实例，开启密码认证后即可用密码 SSH/SCP 登录。

### 问题 2：pip install 报 No matching distribution found for requests==2.31.0

**原因**：python:3.9-slim 镜像自带的 pip 版本过旧（21.2.4），无法解析部分依赖包。

**解决**：在 Dockerfile 中先升级 pip：
```dockerfile
RUN pip install --upgrade pip && pip install -r requirements.txt
```

### 问题 3：pip install --upgrade pip 超时（ReadTimeoutError）

**原因**：ECS 访问境外 PyPI（files.pythonhosted.org）网络不稳定。

**解决**：使用阿里云 pip 镜像源：
```dockerfile
RUN pip install -i https://mirrors.aliyun.com/pypi/simple/ --trusted-host mirrors.aliyun.com --upgrade pip \
    && pip install -i https://mirrors.aliyun.com/pypi/simple/ --trusted-host mirrors.aliyun.com --no-cache-dir -r requirements.txt
```

### 问题 4：docker-compose.yml 警告 version 属性过时

**现象**：`WARN: the attribute 'version' is obsolete`

**影响**：仅警告，不影响运行。可删除 `version: '3.8'` 行消除警告。
