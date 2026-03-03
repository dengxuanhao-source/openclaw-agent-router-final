<<<<<<< HEAD
# OpenClaw Agent Router - Final

TES-541 Issue Processor for Pro-Lite unlock gamification bugs.

## Features
- Intelligent issue analysis and categorization  
- Component identification (achievement_system)
- Smart assignment (Jin Xu for frontend issues)
- Detailed action plan generation
- Converts TES-541 to enhancement TES-542

## Usage
```bash
export LINEAR_API_KEY='your_api_key_here'
python3 process_tes541.py
```

=======
# 🤖 OpenClaw Agent Router

智能issue路由系统 - 完整的n8n集成、AI代码分析、智能分配工作流

## 🔧 核心功能

- ✅ **n8n集成** - webhook endpoint + 智能路由
- ✅ **AI代码分析** - 964组件映射，5项目扫描  
- ✅ **自动Git更新** - 强制拉取最新代码
- ✅ **完整issue生命周期** - 创建+分配+关闭
- ✅ **Linear API分页修复** - 完整数据获取
- ✅ **Testing团队专用工作流**

## 🧠 智能特性

- **前端/后端/移动端精准识别**
- **置信度评分系统** (可追溯分析)
- **自动负责人分配** (基于代码分析)
- **智能标签分类** (Bug/Feature/UI等)
- **原issue自动关闭**

## 📊 技术架构

- **Agent Router Service** (localhost:5001)
- **Linear GraphQL API** (完整分页查询)
- **Code Analysis Engine** (React/Vue组件识别)
- **Slack Integration** (日报+实时通知)
- **Git Auto-Update** (5项目同步)

## 🚀 快速开始

### 1. 环境配置
```bash
# 设置环境变量（推荐方式）
export LINEAR_API_KEY="your_linear_api_key_here"
export GOOGLE_CLIENT_ID="your_google_client_id" 
export GOOGLE_CLIENT_SECRET="your_google_client_secret"
```

### 2. 启动Agent Router
```bash
cd agent-router
python3 src/n8n_integration.py
```

### 3. 测试webhook
```bash
curl -X POST http://localhost:5001/webhook/n8n \
  -H "Content-Type: application/json" \
  -d '{"title": "Test issue", "description": "Test description"}'
```

## 📂 项目结构

```
agent-router/
├── src/                    # 核心代码
│   ├── n8n_integration.py  # n8n webhook服务
│   ├── code_analyzer.py    # 代码分析引擎
│   ├── testing_handler.py  # Testing团队处理器
│   └── ...
├── config/                 # 配置文件
├── docs/                   # 文档
└── scripts/               # 工具脚本

skills/                     # OpenClaw技能包
├── linear-tester/         # Linear集成技能
├── d0-*/                  # d0-cli技能集合
└── ...
```

## 🔄 工作流程

1. **用户反馈** → n8n接收
2. **代码分析** → 确定归属(前端/后端/移动端)  
3. **创建新issue** → 直接分配给负责人
4. **关闭原issue** → 自动将Triage状态改为Done
5. **完整记录** → 包含分析推理和置信度

## 📈 实际效果

**输入**: "LoginButton组件点击无响应"
**输出**: 
- ✅ 创建智能分析后的issue
- ✅ 分配给前端负责人
- ✅ 添加相应标签  
- ✅ 关闭原始Triage issue

## 🔐 安全说明

⚠️ **重要**: 本项目使用环境变量管理敏感信息
- 从不在代码中硬编码API密钥
- 所有示例都使用占位符
- 完整的.gitignore保护

## 📊 统计数据

- **代码分析**: 964个组件映射
- **项目覆盖**: 5个代码库扫描
- **处理能力**: 完整分页数据获取
- **成功率**: 批量处理高成功率
- **响应时间**: 每个issue约5秒

## 🛠️ 部署说明

1. **配置API密钥**: 使用环境变量而非硬编码
2. **启动服务**: 确保端口5001可用
3. **配置n8n**: 设置webhook指向服务地址
4. **测试连通性**: 验证与Linear API的连接

---

**从用户反馈到精准开发分配的全自动化平台**

🎯 **核心价值**: 智能化、自动化、可追溯的issue处理流程
>>>>>>> b9a65c9048dc2df1b0ae75b23b319188b199e6be
