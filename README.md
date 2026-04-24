# Mini-Lab: 混合云应用 (容器 + Serverless)

## 项目概述
本项目完全按照 **Comp3006J Mini-Project 1.pdf** 文档要求实现，包含文档指定的6个必需组件。

## 文档要求摘要
1. **架构要求**：3个容器服务 + 3个无服务器函数
2. **工作流要求**：用户提交 → 创建记录 → 触发事件 → 处理规则 → 更新结果 → 用户查看
3. **业务规则**：严格按照优先级检查海报提交
4. **执行模型**：混合架构（容器 + Serverless）

## 6个必需组件

### 容器服务 (3个) - 本地Python进程替代
1. **Presentation Service** (端口: 5000) - 接收用户提交并展示结果
2. **Workflow Service** (端口: 5002) - 创建记录并启动后台处理
3. **Data Service** (端口: 5001) - 存储和检索提交记录

### 无服务器函数 (3个)
1. **Submission Event Function** - 将提交事件转为处理请求
2. **Processing Function** - 应用项目规则并计算结果
3. **Result Update Function** - 用计算结果更新存储的记录

## 快速开始

### 1. 安装依赖
### 2. 启动应用
### 3. 测试应用
### 4. 停止应用
## 访问应用
打开浏览器访问: http://localhost:5000

## 验证文档要求

### 验证1：6个必需组件
- ✅ Presentation Service (本地Python进程)
- ✅ Workflow Service (本地Python进程)
- ✅ Data Service (本地Python进程)
- ✅ Submission Event Function (`serverless/submission-event-function/`)
- ✅ Processing Function (`serverless/processing-function/`)
- ✅ Result Update Function (`serverless/result-update-function/`)

### 验证2：完整工作流
1. 用户提交 → Presentation Service
2. 创建记录 → Workflow Service → Data Service
3. 触发事件 → 模拟Submission Event Function
4. 处理规则 → 模拟Processing Function
5. 更新结果 → 模拟Result Update Function
6. 用户查看 → Presentation Service显示结果

### 验证3：业务规则优先级
1. **INCOMPLETE** (最高优先级)：字段缺失
2. **NEEDS REVISION**：描述<30字符 或 无效文件格式
3. **READY**：所有条件满足

## 项目结构
mini-lab/

├── data-service/                    # Data Service

│   ├── app.py

│   └── requirements.txt

├── workflow-service/                # Workflow Service

│   ├── app.py

│   └── requirements.txt

├── presentation-service/            # Presentation Service

│   ├── app.py

│   └── requirements.txt

├── submission-event-function/       # Serverless Function

│   └── index.py

├── processing-function/             # Serverless Function

│   └── index.py

├── result-update-function/          # Serverless Function

│   └── index.py

├── install.bat                      # 安装脚本

├── run.bat                          # 启动脚本

├── stop.bat                         # 停止脚本

├── test.bat                         # 测试脚本

└── README.md                        # 说明文档
