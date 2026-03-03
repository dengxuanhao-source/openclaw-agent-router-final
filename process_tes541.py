#!/usr/bin/env python3
"""
直接处理TES-541 issue的脚本
"""
import requests
import json
import re
from typing import Dict, List
import os

# Linear API配置 (从环境变量获取)
LINEAR_API_KEY = os.environ.get('LINEAR_API_KEY', 'YOUR_LINEAR_API_KEY_HERE')
TESTING_TEAM_ID = "870ea54c-76cf-4403-ae3c-44cc7230bc20"

class IssueProcessor:
    def __init__(self):
        self.api_key = LINEAR_API_KEY
        self.base_url = "https://api.linear.app/graphql"
        
    def analyze_issue(self, issue_data: Dict) -> Dict:
        """分析issue并确定归属和建议"""
        title = issue_data.get('title', '')
        description = issue_data.get('description', '')
        
        analysis = {
            'title': title,
            'category': self._categorize_issue(title, description),
            'component': self._identify_component(title, description),
            'severity': self._assess_severity(title, description),
            'suggested_assignee': self._suggest_assignee(title, description),
            'action_plan': self._create_action_plan(title, description)
        }
        
        return analysis
    
    def _categorize_issue(self, title: str, description: str) -> str:
        """分类issue类型"""
        text = (title + ' ' + description).lower()
        
        if any(word in text for word in ['unlock', 'pro-lite', 'task', 'achievement']):
            return 'gamification_bug'
        elif any(word in text for word in ['trade', 'swap', 'transaction']):
            return 'trading_bug'
        elif any(word in text for word in ['auth', 'login', 'oauth']):
            return 'auth_bug'
        else:
            return 'general_bug'
    
    def _identify_component(self, title: str, description: str) -> str:
        """识别相关组件"""
        text = (title + ' ' + description).lower()
        
        if 'pro-lite unlock' in text:
            return 'achievement_system'
        elif any(word in text for word in ['trade', 'swap']):
            return 'trading_engine'
        elif 'history' in text:
            return 'transaction_history'
        else:
            return 'unknown'
    
    def _assess_severity(self, title: str, description: str) -> str:
        """评估严重程度"""
        text = (title + ' ' + description).lower()
        
        if any(word in text for word in ['unlock', 'achievement', 'gamification']):
            return 'medium'  # 影响用户体验但不阻断核心功能
        elif 'trade' in text and 'not' in text:
            return 'high'  # 可能影响交易功能
        else:
            return 'medium'
    
    def _suggest_assignee(self, title: str, description: str) -> Dict:
        """建议分配给谁"""
        category = self._categorize_issue(title, description)
        component = self._identify_component(title, description)
        
        if category == 'gamification_bug' or component == 'achievement_system':
            return {
                'team': 'frontend',
                'assignee': 'Jin Xu',
                'email': 'xujin@donutbrowser.ai',
                'reason': 'Achievement system and Pro-Lite unlock logic is handled in frontend'
            }
        elif category == 'trading_bug':
            return {
                'team': 'backend', 
                'assignee': 'Ethan',
                'email': 'zhangzhengzhe@donutbrowser.ai',
                'reason': 'Trading logic and transaction validation is backend responsibility'
            }
        else:
            return {
                'team': 'frontend',
                'assignee': 'Jin Xu', 
                'email': 'xujin@donutbrowser.ai',
                'reason': 'Default to frontend for UI-related issues'
            }
    
    def _create_action_plan(self, title: str, description: str) -> List[str]:
        """创建行动计划"""
        component = self._identify_component(title, description)
        
        if component == 'achievement_system':
            return [
                "Check achievement tracking logic in frontend",
                "Verify trade completion event listeners", 
                "Test Pro-Lite unlock conditions",
                "Review gasless mode transaction detection",
                "Validate trade value calculation ($10.44 threshold)"
            ]
        elif component == 'trading_engine':
            return [
                "Check trade completion event emission",
                "Verify achievement service integration",
                "Test transaction amount calculation",
                "Review gasless mode handling"
            ]
        else:
            return [
                "Investigate the specific issue",
                "Reproduce the bug",
                "Test fix and validate"
            ]

def main():
    # TES-541的数据
    issue_data = {
        'title': 'Trade ≥ $10 not counted toward Pro-Lite unlock',
        'description': '''Type: Bug
        
Steps:
- Execute market swap RAY → SOL / SOL RAY  
- Trade value: ~$10.44
- Transaction status: Successful (visible in History tab)
- Open Unlock Pro-Lite popup

Expected Result:
Task "Complete a trade ≥ $10" should be marked as completed and Pro-Lite unlocked.

Actual Result: 
Task remains incomplete.

Additional Notes:
- Waited ~2 hours after trade
- Performed logout and login again  
- Refreshed page multiple times
- Trade visible in History as Completed
- Trade executed using gasless mode
- Market order via Quick Execute'''
    }
    
    print("🔍 分析TES-541: Pro-Lite解锁问题")
    print("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
    
    processor = IssueProcessor()
    result = processor.analyze_issue(issue_data)
    
    print(f"📋 问题标题: {result['title']}")
    print(f"🏷️  问题分类: {result['category']}")
    print(f"🔧 相关组件: {result['component']}")
    print(f"⚠️  严重程度: {result['severity']}")
    print()
    
    assignee = result['suggested_assignee']
    print("👥 建议分配:")
    print(f"   团队: {assignee['team']}")
    print(f"   负责人: {assignee['assignee']} ({assignee['email']})")
    print(f"   原因: {assignee['reason']}")
    print()
    
    print("📝 行动计划:")
    for i, action in enumerate(result['action_plan'], 1):
        print(f"   {i}. {action}")
    
    print()
    print("🎯 分析总结:")
    print("这是一个成就系统bug，用户完成了满足条件的交易但Pro-Lite解锁任务未被触发。")
    print("问题可能出现在前端的成就跟踪逻辑或gasless模式的交易检测上。")
    print("建议分配给前端团队Jin Xu处理。")

if __name__ == "__main__":
    main()