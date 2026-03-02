# 🚀 OpenClaw Agent Router - 快速开始

## 📋 前置要求

- Python 3.8+
- Linear API 访问权限
- Git (用于代码分析)

## ⚙️ 环境配置

### 1. 设置环境变量

```bash
# 必需的环境变量
export LINEAR_API_KEY="your_linear_api_key_here"

# 可选的环境变量  
export GOOGLE_CLIENT_ID="your_google_client_id"
export GOOGLE_CLIENT_SECRET="your_google_client_secret"
export SLACK_WEBHOOK_URL="your_slack_webhook_url"
```

### 2. 安装依赖

```bash
pip install flask requests pyyaml
```

## 🔧 配置文件

复制示例配置并修改：

```bash
cd agent-router/config
cp example_config.yaml config.yaml
# 编辑 config.yaml 中的路径和配置
```

## 🚀 启动服务

```bash
cd agent-router
python3 src/n8n_integration.py
```

服务将在 `http://localhost:5001` 启动

## 🧪 测试连接

### 健康检查
```bash
curl http://localhost:5001/health
```

### 测试webhook
```bash
curl -X POST http://localhost:5001/webhook/n8n \
  -H "Content-Type: application/json" \
  -d '{
    "title": "测试LoginButton组件问题",
    "description": "用户点击登录按钮无反应",
    "user_feedback": "我点击登录按钮但是没有任何反应",
    "source": "test"
  }'
```

## 📊 预期结果

成功的响应示例：
```json
{
  "success": true,
  "issue": {
    "identifier": "TES-XXX",
    "title": "测试LoginButton组件问题",
    "assignee": {"name": "Jin Xu"}
  },
  "analysis": {
    "assignee": "Jin Xu",
    "confidence": 0.85,
    "reasoning": "找到1个frontend代码匹配; 关键词评分: 5",
    "labels": ["Bug", "Frontend"]
  },
  "created_at": "2026-03-02T23:59:59"
}
```

## 🔗 n8n集成

在n8n中创建webhook节点：
- **URL**: `http://your-server:5001/webhook/n8n`
- **方法**: POST
- **数据格式**: JSON

## 🛠️ 故障排除

### 常见问题

1. **Linear API错误**: 检查 `LINEAR_API_KEY` 环境变量
2. **代码扫描失败**: 确认代码库路径存在且可访问
3. **端口占用**: 修改配置中的端口号

### 日志查看

服务启动后会显示详细日志，包括：
- 代码扫描进度
- API调用结果  
- 错误信息

## 📈 监控

- **健康检查**: `GET /health`
- **服务状态**: `GET /status`
- **日志输出**: 控制台实时显示

---

🎯 **核心价值**: 智能化、自动化、可追溯的issue处理流程