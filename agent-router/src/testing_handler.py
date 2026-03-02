#!/usr/bin/env python3
"""
Testing团队专用处理器
处理用户反馈，进行智能代码分析，创建issue并分配负责人
"""

import os
import requests
import json
import logging
from datetime import datetime
from code_analyzer import CodebaseAnalyzer

logger = logging.getLogger(__name__)

class TestingHandler:
    """Testing团队专用issue处理器"""
    
    def __init__(self):
        self.base_url = "https://api.linear.app/graphql"
        # 从环境变量获取API密钥 - 安全做法
        self.linear_api_key = os.environ.get('LINEAR_API_KEY')
        if not self.linear_api_key:
            logger.error("❌ LINEAR_API_KEY环境变量未设置")
            raise ValueError("Missing LINEAR_API_KEY environment variable")
        
        self.testing_team_id = "870ea54c-76cf-4403-ae3c-44cc7230bc20"  # Testing团队ID
        
        # 代码分析器配置
        codebase_paths = {
            "frontend": "/Users/dengxuanhao/donut-agents-frontend",
            "backend": "/Users/dengxuanhao/donut-devops", 
            "mobile": "/Users/dengxuanhao/app",
            "donut_main": "/Users/dengxuanhao/donut",
            "donut_backend": "/Users/dengxuanhao/donut-backend"
        }
        
        logger.info("初始化Testing团队处理器...")
        self.code_analyzer = CodebaseAnalyzer(codebase_paths)
        
    def process_webhook(self, webhook_data):
        """处理n8n webhook数据"""
        
        try:
            # 提取基本信息
            title = webhook_data.get('title', '')
            description = webhook_data.get('description', '')
            user_feedback = webhook_data.get('user_feedback', '')
            source = webhook_data.get('source', 'n8n')
            
            logger.info(f"处理issue: {title}")
            
            # 进行智能代码分析
            analysis_result = self.code_analyzer.analyze_issue_location(title, description)
            
            # 提取分析结果
            assignee = analysis_result.get('most_likely_team')
            confidence = analysis_result.get('confidence', 0)
            reasoning = analysis_result.get('reasoning', '')
            
            # 映射团队到具体负责人
            assignee_mapping = {
                'frontend': 'Jin Xu',
                'backend': 'Ethan', 
                'mobile': 'Gary Zhou'
            }
            
            assigned_person = assignee_mapping.get(assignee, 'Jin Xu')  # 默认前端
            
            # 生成智能标签
            labels = self._generate_labels(title, description, assignee)
            
            # 确定优先级
            priority = self._determine_priority(title, description)
            
            logger.info(f"智能分析结果: {assigned_person} (置信度: {confidence:.2f})")
            
            # 创建Linear issue
            issue_result = self._create_linear_issue(
                title, 
                self._format_description(title, description, user_feedback, source, assigned_person, labels, reasoning),
                assigned_person,
                priority
            )
            
            if issue_result:
                logger.info(f"✅ 成功创建issue {issue_result.get('identifier')}")
                
                # 处理原始issue关闭
                original_issue_id = webhook_data.get('original_issue_id')
                closed_original = False
                if original_issue_id:
                    closed_original = self._handle_original_issue(original_issue_id)
                
                return {
                    "success": True,
                    "issue": issue_result,
                    "analysis": {
                        "assignee": assigned_person,
                        "confidence": confidence,
                        "reasoning": reasoning,
                        "labels": labels,
                        "priority": priority
                    },
                    "original_issue_closed": closed_original,
                    "created_at": datetime.now().isoformat()
                }
            else:
                logger.error("创建issue失败")
                return None
                
        except Exception as e:
            logger.error(f"处理webhook异常: {str(e)}")
            return None
    
    def _generate_labels(self, title, description, team):
        """根据内容生成智能标签"""
        labels = []
        
        content = f"{title} {description}".lower()
        
        # 问题类型标签
        if any(keyword in content for keyword in ['bug', '错误', '问题', '失败', '异常']):
            labels.append('Bug')
        elif any(keyword in content for keyword in ['功能', 'feature', '需求', '建议']):
            labels.append('Feature Request') 
        elif any(keyword in content for keyword in ['界面', 'ui', '显示', '样式']):
            labels.append('UI/UX')
        elif any(keyword in content for keyword in ['性能', 'performance', '慢', '卡顿']):
            labels.append('Performance')
        else:
            labels.append('General')
        
        # 团队标签
        if team:
            labels.append(team.capitalize())
        
        return labels
    
    def _determine_priority(self, title, description):
        """根据内容确定优先级"""
        content = f"{title} {description}".lower()
        
        # P0 - 严重问题
        if any(keyword in content for keyword in ['崩溃', 'crash', '无法', '失败', '错误', '异常']):
            return 0
        # P1 - 重要功能
        elif any(keyword in content for keyword in ['重要', '紧急', '阻塞']):
            return 1
        # P2 - 一般问题
        else:
            return 2
    
    def _format_description(self, title, description, user_feedback, source, assignee, labels, reasoning):
        """格式化issue描述"""
        return f"""**用户反馈**: {user_feedback}

**来源**: {source}
**产品**: web App

**🤖 智能分析结果**:
- **建议分配**: {assignee}
- **推理过程**: {reasoning}
- **建议标签**: {', '.join(labels) if labels else '无'}

**原始描述**: {description}

---

*由n8n → Agent Router智能分析创建*
*处理时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*"""
    
    def _create_linear_issue(self, title, description, assignee=None, priority=1):
        """在Testing团队中创建issue"""
        
        # GraphQL mutation
        mutation = """
        mutation CreateTestingIssue($input: IssueCreateInput!) {
            issueCreate(input: $input) {
                success
                issue {
                    id
                    identifier
                    title
                    url
                    state { name }
                    assignee { name }
                }
            }
        }
        """
        
        # 获取assignee的用户ID
        assignee_id = None
        if assignee:
            assignee_id = self._get_user_id_by_name(assignee)
        
        # 构建input
        input_data = {
            "title": title,
            "description": description,
            "teamId": self.testing_team_id,
            "priority": priority
        }
        
        if assignee_id:
            input_data["assigneeId"] = assignee_id
        
        variables = {"input": input_data}
        
        try:
            response = requests.post(
                self.base_url,
                headers={
                    "Authorization": self.linear_api_key,
                    "Content-Type": "application/json"
                },
                json={"query": mutation, "variables": variables}
            )
            
            if response.status_code == 200:
                data = response.json()
                if data.get('data', {}).get('issueCreate', {}).get('success'):
                    return data['data']['issueCreate']['issue']
            
            logger.error(f"创建issue失败: {response.status_code}")
            return None
            
        except Exception as e:
            logger.error(f"创建issue异常: {str(e)}")
            return None
    
    def _get_user_id_by_name(self, name):
        """根据用户名获取Linear用户ID"""
        
        query = """
        query GetUsers {
            users {
                nodes {
                    id
                    name
                    email
                }
            }
        }
        """
        
        try:
            response = requests.post(
                self.base_url,
                headers={
                    "Authorization": self.linear_api_key,
                    "Content-Type": "application/json"
                },
                json={"query": query}
            )
            
            if response.status_code == 200:
                data = response.json()
                users = data.get('data', {}).get('users', {}).get('nodes', [])
                
                for user in users:
                    if user.get('name') == name:
                        logger.info(f"找到用户 {name}: {user['id']}")
                        return user['id']
                
                logger.warning(f"未找到用户: {name}")
                return None
            
        except Exception as e:
            logger.error(f"获取用户ID异常: {str(e)}")
            return None
    
    def _handle_original_issue(self, original_issue_id):
        """处理原始issue的关闭"""
        # 这里可以实现原始issue的关闭逻辑
        # 为了安全起见，暂时只记录日志
        logger.info(f"标记原始issue {original_issue_id} 需要关闭")
        return True