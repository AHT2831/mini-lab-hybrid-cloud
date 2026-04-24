# Mini-Lab 混合云应用 — 用户操作指南

> 本指南面向最终用户，帮助您快速上手使用 Creator Cloud Studio 海报验证系统。

---

## 1. 访问应用

打开浏览器，输入以下地址：

```
http://120.26.245.86:5000
```

您将看到 **Creator Cloud Studio** 海报提交页面。

---

## 2. 提交海报

### 2.1 填写表单

页面包含 3 个必填字段：

| 字段 | 说明 | 要求 |
|------|------|------|
| **Poster Title** | 海报标题 | 不能为空 |
| **Description** | 海报描述 | 不能为空，至少 30 个字符 |
| **Image Filename** | 图片文件名 | 不能为空，必须以 `.jpg`、`.jpeg` 或 `.png` 结尾 |

### 2.2 点击提交

填写完成后，点击 **「Submit Poster」** 按钮。

系统将自动校验您的提交，并在页面下方显示结果。

---

## 3. 查看结果

提交后页面会显示：

- **Submission ID** — 提交编号（每次提交自动递增）
- **Status** — 校验状态（见下方说明）
- **Check Detailed Status** 按钮 — 点击查看详细状态和备注信息

---

## 4. 状态说明

系统会根据以下规则（按优先级从高到低）自动判定状态：

### INCOMPLETE（不完整）

**含义**：有必填字段为空。

**触发条件**：标题、描述、图片文件名中任意一项未填写。

**处理方式**：请检查并补全所有字段后重新提交。

### NEEDS REVISION（需要修改）

**含义**：内容不符合要求。

**触发条件**（满足任一即触发）：
- 描述少于 30 个字符
- 图片文件名不是 `.jpg`、`.jpeg` 或 `.png` 格式

**处理方式**：
- 如果是描述太短，请补充更详细的描述（至少 30 个字符）
- 如果是图片格式不对，请使用 `.jpg`、`.jpeg` 或 `.png` 格式的文件名

### READY（通过）

**含义**：所有校验通过，海报已准备就绪。

**触发条件**：标题不为空 + 描述≥30字符 + 图片格式正确。

**无需额外操作。**

---

## 5. 使用示例

### 示例 1：成功提交

| 字段 | 输入内容 |
|------|---------|
| Poster Title | Spring Hackathon |
| Description | Annual programming competition for university students |
| Image Filename | poster.jpg |

**结果**：Status = **READY**，Note = All checks passed. The poster is ready for use.

### 示例 2：描述太短

| 字段 | 输入内容 |
|------|---------|
| Poster Title | Test Event |
| Description | Short |
| Image Filename | event.jpg |

**结果**：Status = **NEEDS REVISION**，Note = Description must be at least 30 characters long

### 示例 3：缺少字段

| 字段 | 输入内容 |
|------|---------|
| Poster Title | *(留空)* |
| Description | Some description text here |
| Image Filename | poster.jpg |

**结果**：Status = **INCOMPLETE**，Note = One or more required fields are missing

### 示例 4：图片格式不正确

| 字段 | 输入内容 |
|------|---------|
| Poster Title | Music Festival |
| Description | A grand outdoor music festival with live performances |
| Image Filename | poster.gif |

**结果**：Status = **NEEDS REVISION**，Note = Image filename must end with .jpg, .jpeg, or .png

---

## 6. 常见问题

### Q1：页面打不开怎么办？

- 请确认地址输入正确：`http://120.26.245.86:5000`
- 检查网络连接是否正常
- 如问题持续，请联系管理员检查服务器状态

### Q2：提交后一直显示"Submitting..."？

- 可能是网络延迟，请稍等几秒
- 如超过 10 秒无响应，刷新页面重试
- 如问题持续，请联系管理员

### Q3：能否修改已提交的内容？

当前版本暂不支持修改已提交的记录，请重新提交一份新的海报信息。

### Q4：支持哪些图片格式？

仅支持以下 3 种格式（根据文件名后缀判断）：
- `.jpg`
- `.jpeg`
- `.png`

其他格式（如 `.gif`、`.bmp`、`.webp`）会被判定为 **NEEDS REVISION**。

### Q5：描述最少需要多少字？

至少 **30 个字符**（含空格）。建议写一段完整的活动描述以确保通过校验。

---

## 7. 联系支持

如遇到无法解决的问题，请通过以下方式联系技术支持：

- 提供您的 **Submission ID**
- 描述您遇到的问题和操作步骤
- 附上页面截图（如有）
