#!/usr/bin/env python3
"""
代码分析器 - 扫描代码库并进行智能issue归属分析
"""

import os
import re
import json
import subprocess
import logging
from typing import Dict, List, Tuple, Optional
from pathlib import Path

logger = logging.getLogger(__name__)

class CodebaseAnalyzer:
    """代码库分析器 - 智能判断issue归属"""
    
    def __init__(self, project_paths: Dict[str, str]):
        self.project_paths = project_paths
        self.component_map = {}    # 组件名 -> 文件路径映射
        self.api_map = {}         # API端点 -> 文件路径映射 
        self.function_map = {}    # 函数名 -> 文件路径映射
        
        logger.info("初始化代码分析器...")
        self._scan_codebase()
        
    def _scan_codebase(self):
        """扫描代码库，建立映射关系"""
        logger.info("🔄 开始扫描代码库...")
        
        # 首先更新所有项目
        self._update_all_projects()
        
        # 然后扫描代码
        for project_type, path in self.project_paths.items():
            if not os.path.exists(path):
                logger.warning(f"路径不存在: {path}")
                continue
                
            logger.info(f"📂 扫描 {project_type}: {path}")
            
            if project_type == "frontend":
                self._scan_frontend(path)
            elif project_type in ["backend", "donut_backend"]:
                self._scan_backend(path)
            elif project_type == "mobile":
                self._scan_mobile(path)
        
        logger.info(f"✅ 扫描完成: {len(self.component_map)}个组件, {len(self.api_map)}个API")
    
    def _update_all_projects(self):
        """启动前更新所有Git项目"""
        logger.info("🔄 开始更新所有项目...")
        
        for project_type, path in self.project_paths.items():
            if not os.path.exists(path):
                logger.warning(f"跳过不存在的路径: {path}")
                continue
                
            # 检查是否是Git仓库
            git_dir = os.path.join(path, '.git')
            if not os.path.exists(git_dir):
                logger.info(f"⏭️ 跳过非Git项目: {project_type}")
                continue
            
            try:
                logger.info(f"🔄 更新 {project_type}: {path}")
                
                # 检查当前状态并强制更新
                subprocess.run(['git', 'fetch', 'origin'], cwd=path, capture_output=True, timeout=30)
                
                # 获取当前分支
                branch_result = subprocess.run(
                    ['git', 'branch', '--show-current'],
                    cwd=path, capture_output=True, text=True, timeout=5
                )
                current_branch = branch_result.stdout.strip() or "main"
                
                # 强制重置到远程状态
                subprocess.run(
                    ['git', 'reset', '--hard', f'origin/{current_branch}'],
                    cwd=path, capture_output=True, timeout=30
                )
                
                logger.info(f"✅ {project_type}: 更新完成")
                
            except subprocess.TimeoutExpired:
                logger.error(f"❌ {project_type}: Git操作超时")
            except Exception as e:
                logger.error(f"❌ {project_type}: 更新异常 - {str(e)}")
        
        logger.info("🔄 所有项目更新完成\\n")
    
    def _scan_frontend(self, path):
        """扫描前端项目 (React/Vue)"""
        try:
            for root, dirs, files in os.walk(path):
                # 跳过node_modules等目录
                dirs[:] = [d for d in dirs if not d.startswith('.') and d != 'node_modules']
                
                for file in files:
                    if file.endswith(('.js', '.jsx', '.ts', '.tsx', '.vue')):
                        file_path = os.path.join(root, file)
                        self._analyze_frontend_file(file_path)
                        
        except Exception as e:
            logger.debug(f"扫描前端失败 {path}: {e}")
    
    def _scan_backend(self, path):
        """扫描后端项目"""
        try:
            for root, dirs, files in os.walk(path):
                # 跳过常见无关目录
                dirs[:] = [d for d in dirs if not d.startswith('.') and d not in ['__pycache__', 'node_modules']]
                
                for file in files:
                    if file.endswith(('.py', '.js', '.ts')):
                        file_path = os.path.join(root, file)
                        self._analyze_backend_file(file_path)
                        
        except Exception as e:
            logger.debug(f"扫描后端失败 {path}: {e}")
    
    def _scan_mobile(self, path):
        """扫描移动端项目"""
        try:
            for root, dirs, files in os.walk(path):
                dirs[:] = [d for d in dirs if not d.startswith('.') and d != 'node_modules']
                
                for file in files:
                    if file.endswith(('.swift', '.kt', '.java', '.dart', '.js', '.tsx')):
                        file_path = os.path.join(root, file)
                        self._analyze_mobile_file(file_path)
                        
        except Exception as e:
            logger.debug(f"扫描移动端失败 {path}: {e}")
    
    def _analyze_frontend_file(self, file_path):
        """分析前端文件"""
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
            
            # 提取组件名
            component_patterns = [
                r'(?:export\\s+)?(?:default\\s+)?(?:function|const|class)\\s+([A-Z][\\w]*)',
                r'<([A-Z][\\w]*)(?:\\s|>)',
                r'(?:import|export).*{([^}]*)}.*from'
            ]
            
            for pattern in component_patterns:
                matches = re.findall(pattern, content)
                for match in matches:
                    if isinstance(match, str) and match:
                        self.component_map[match] = {"file": file_path, "type": "frontend"}
            
            # 提取API调用
            api_patterns = [
                r'[\'"](/api/[^\\s\'"]*)[\'"]',
                r'fetch\\([\'"]([^\\s\'"]*)[\'"]',
                r'axios\\.[get|post|put|delete]*\\([\'"]([^\\s\'"]*)[\'"]'
            ]
            
            for pattern in api_patterns:
                matches = re.findall(pattern, content)
                for match in matches:
                    if match.startswith('/api/'):
                        self.api_map[match] = {"file": file_path, "type": "frontend"}
                        
        except Exception as e:
            logger.debug(f"分析前端文件失败 {file_path}: {e}")
    
    def _analyze_backend_file(self, file_path):
        """分析后端文件"""
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
            
            # 提取API端点定义
            api_patterns = [
                r'@app\\.route\\([\'"]([^\\s\'"]*)[\'"]',
                r'router\\.[get|post|put|delete]*\\([\'"]([^\\s\'"]*)[\'"]',
                r'app\\.[get|post|put|delete]*\\([\'"]([^\\s\'"]*)[\'"]'
            ]
            
            for pattern in api_patterns:
                matches = re.findall(pattern, content)
                for match in matches:
                    self.api_map[match] = {"file": file_path, "type": "backend"}
            
            # 提取函数名
            function_patterns = [
                r'def\\s+([\\w]+)\\s*\\(',
                r'function\\s+([\\w]+)\\s*\\(',
                r'const\\s+([\\w]+)\\s*=\\s*\\('
            ]
            
            for pattern in function_patterns:
                matches = re.findall(pattern, content)
                for match in matches:
                    if not match.startswith('_'):  # 跳过私有函数
                        self.function_map[match] = {"file": file_path, "type": "backend"}
                        
        except Exception as e:
            logger.debug(f"分析后端文件失败 {file_path}: {e}")
    
    def _analyze_mobile_file(self, file_path):
        """分析移动端文件"""
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
            
            # 提取类名和组件名
            mobile_patterns = [
                r'class\\s+([A-Z][\\w]*)(?:\\s|:|\\()',
                r'struct\\s+([A-Z][\\w]*)(?:\\s|:|\\{)',
                r'const\\s+([A-Z][\\w]*)\\s*=',
                r'function\\s+([A-Z][\\w]*)\\s*\\('
            ]
            
            for pattern in mobile_patterns:
                matches = re.findall(pattern, content)
                for match in matches:
                    if isinstance(match, str):
                        self.component_map[match] = {"file": file_path, "type": "mobile"}
                        
        except Exception as e:
            logger.debug(f"分析移动端文件失败 {file_path}: {e}")
    
    def analyze_issue_location(self, issue_title: str, issue_description: str) -> Dict:
        """分析issue归属"""
        
        content = f"{issue_title} {issue_description}".lower()
        
        # 检查各类型的匹配
        matches = {
            "frontend": [],
            "backend": [],
            "mobile": []
        }
        
        # 组件匹配
        for component, info in self.component_map.items():
            if component.lower() in content:
                matches[info["type"]].append(f"组件:{component}")
        
        # API匹配  
        for api, info in self.api_map.items():
            if api in content:
                matches[info["type"]].append(f"API:{api}")
        
        # 函数匹配
        for func, info in self.function_map.items():
            if func.lower() in content:
                matches[info["type"]].append(f"函数:{func}")
        
        # 关键词评分
        keyword_scores = self._calculate_keyword_scores(content)
        
        # 计算最终置信度
        confidence_scores = {}
        for team in ["frontend", "backend", "mobile"]:
            match_count = len(matches[team])
            keyword_score = keyword_scores.get(team, 0)
            confidence_scores[team] = (match_count * 0.7) + (keyword_score * 0.3)
        
        # 确定最可能的团队
        most_likely_team = max(confidence_scores, key=confidence_scores.get)
        max_confidence = confidence_scores[most_likely_team]
        
        # 归一化置信度 (0-1)
        normalized_confidence = min(max_confidence / 10.0, 1.0)
        
        reasoning = f"找到{len(matches[most_likely_team])}个{most_likely_team}代码匹配"
        if keyword_scores.get(most_likely_team, 0) > 0:
            reasoning += f"; 关键词评分: {keyword_scores[most_likely_team]}"
        
        return {
            "most_likely_team": most_likely_team,
            "confidence": normalized_confidence,
            "matches": matches,
            "reasoning": reasoning
        }
    
    def _calculate_keyword_scores(self, content: str) -> Dict[str, int]:
        """基于关键词计算评分"""
        
        keywords = {
            "frontend": ["ui", "界面", "按钮", "页面", "组件", "react", "vue", "显示", "样式"],
            "backend": ["api", "服务器", "数据库", "接口", "后端", "服务", "认证", "权限"],
            "mobile": ["app", "移动", "手机", "ios", "android", "原生", "客户端"]
        }
        
        scores = {}
        for team, words in keywords.items():
            score = sum(1 for word in words if word in content)
            scores[team] = score
        
        return scores