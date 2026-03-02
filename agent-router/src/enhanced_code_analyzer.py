#!/usr/bin/env python3
"""
增强版代码分析器 - 深度分析bug根本原因
"""

import os
import re
import ast
import json
import subprocess
import logging
from typing import Dict, List, Tuple, Optional
from pathlib import Path

logger = logging.getLogger(__name__)

class EnhancedCodeAnalyzer:
    """增强版代码分析器 - 深度bug分析"""
    
    def __init__(self, project_paths: Dict[str, str]):
        self.project_paths = project_paths
        self.component_dependencies = {}  # 组件依赖关系
        self.api_mappings = {}           # API映射关系
        self.code_flows = {}             # 代码执行流
        self.error_patterns = {}         # 错误模式库
        
        logger.info("初始化增强版代码分析器...")
        self._build_comprehensive_maps()
        
    def _build_comprehensive_maps(self):
        """构建全面的代码映射"""
        logger.info("🔄 构建代码依赖图...")
        
        # 更新代码并扫描
        self._update_all_projects()
        
        for project_type, path in self.project_paths.items():
            if not os.path.exists(path):
                continue
                
            logger.info(f"🔍 深度分析 {project_type}: {path}")
            
            if project_type == "frontend":
                self._analyze_frontend_flow(path)
            elif project_type in ["backend", "donut_backend"]:
                self._analyze_backend_flow(path)
            elif project_type == "mobile":
                self._analyze_mobile_flow(path)
        
        logger.info("✅ 代码依赖图构建完成")
    
    def _analyze_frontend_flow(self, path):
        """分析前端代码流"""
        try:
            for root, dirs, files in os.walk(path):
                dirs[:] = [d for d in dirs if not d.startswith('.') and d != 'node_modules']
                
                for file in files:
                    if file.endswith(('.js', '.jsx', '.ts', '.tsx')):
                        file_path = os.path.join(root, file)
                        self._parse_frontend_dependencies(file_path)
                        
        except Exception as e:
            logger.debug(f"前端流分析失败 {path}: {e}")
    
    def _parse_frontend_dependencies(self, file_path):
        """解析前端依赖关系"""
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
            
            # 提取组件名
            component_name = self._extract_component_name(file_path, content)
            if not component_name:
                return
            
            # 分析API调用
            api_calls = self._extract_api_calls(content)
            
            # 分析组件依赖
            component_deps = self._extract_component_dependencies(content)
            
            # 分析事件处理
            event_handlers = self._extract_event_handlers(content)
            
            # 分析状态管理
            state_usage = self._extract_state_usage(content)
            
            # 构建完整的流分析
            self.component_dependencies[component_name] = {
                "file_path": file_path,
                "type": "frontend",
                "api_calls": api_calls,
                "component_deps": component_deps,
                "event_handlers": event_handlers,
                "state_usage": state_usage,
                "potential_failure_points": self._identify_failure_points(content)
            }
            
        except Exception as e:
            logger.debug(f"解析前端依赖失败 {file_path}: {e}")
    
    def _extract_api_calls(self, content):
        """提取API调用"""
        api_calls = []
        
        # 各种API调用模式
        patterns = [
            r'fetch\s*\(\s*[\'"`]([^\'"`]*)[\'"`]',
            r'axios\.\w+\s*\(\s*[\'"`]([^\'"`]*)[\'"`]',
            r'api\.\w+\s*\(\s*[\'"`]([^\'"`]*)[\'"`]',
            r'request\s*\(\s*[\'"`]([^\'"`]*)[\'"`]',
            r'post\s*\(\s*[\'"`]([^\'"`]*)[\'"`]',
            r'get\s*\(\s*[\'"`]([^\'"`]*)[\'"`]'
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, content, re.IGNORECASE)
            for match in matches:
                if match.startswith('/') or match.startswith('http'):
                    # 提取HTTP方法
                    method = self._extract_http_method(content, match)
                    api_calls.append({
                        "endpoint": match,
                        "method": method,
                        "context": self._get_api_context(content, match)
                    })
        
        return api_calls
    
    def _extract_component_dependencies(self, content):
        """提取组件依赖"""
        deps = []
        
        # Import语句
        import_patterns = [
            r'import\s+\{([^}]*)\}\s+from\s+[\'"`]([^\'"`]*)[\'"`]',
            r'import\s+(\w+)\s+from\s+[\'"`]([^\'"`]*)[\'"`]',
            r'const\s+\{([^}]*)\}\s*=\s*require\s*\([\'"`]([^\'"`]*)[\'"`]\)'
        ]
        
        for pattern in import_patterns:
            matches = re.findall(pattern, content)
            for match in matches:
                if isinstance(match, tuple) and len(match) >= 2:
                    deps.append({
                        "imported": match[0].strip(),
                        "from": match[1].strip()
                    })
        
        return deps
    
    def _extract_event_handlers(self, content):
        """提取事件处理器"""
        handlers = []
        
        # 事件处理模式
        patterns = [
            r'on(\w+)\s*=\s*\{([^}]*)\}',
            r'addEventListener\s*\(\s*[\'"`](\w+)[\'"`]\s*,\s*([^,)]*)',
            r'handle(\w+)\s*=\s*([^;]*);'
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, content)
            for match in matches:
                if isinstance(match, tuple):
                    handlers.append({
                        "event": match[0],
                        "handler": match[1].strip() if len(match) > 1 else ""
                    })
        
        return handlers
    
    def _extract_state_usage(self, content):
        """提取状态使用"""
        state_vars = []
        
        # React Hooks模式
        patterns = [
            r'const\s*\[\s*(\w+)\s*,\s*set\w+\s*\]\s*=\s*useState',
            r'const\s+(\w+)\s*=\s*useSelector',
            r'const\s+(\w+)\s*=\s*useContext'
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, content)
            state_vars.extend(matches)
        
        return state_vars
    
    def _identify_failure_points(self, content):
        """识别潜在故障点"""
        failure_points = []
        
        # 常见故障模式
        patterns = {
            "network_calls": r'fetch\s*\(',
            "async_operations": r'await\s+',
            "error_handling": r'try\s*\{',
            "null_checks": r'\.?\?\.',
            "array_access": r'\[\d+\]',
            "dom_manipulation": r'document\.',
            "local_storage": r'localStorage\.',
            "event_listeners": r'addEventListener'
        }
        
        for failure_type, pattern in patterns.items():
            if re.search(pattern, content):
                failure_points.append(failure_type)
        
        return failure_points
    
    def analyze_bug_root_cause(self, issue_title: str, issue_description: str, error_logs: str = "") -> Dict:
        """深度分析bug根本原因"""
        
        logger.info(f"🔍 深度分析bug: {issue_title}")
        
        content = f"{issue_title} {issue_description} {error_logs}".lower()
        
        # 1. 错误日志分析
        log_analysis = self._analyze_error_logs(error_logs)
        
        # 2. 组件流分析
        flow_analysis = self._analyze_component_flow(issue_title, issue_description)
        
        # 3. API依赖分析
        api_analysis = self._analyze_api_dependencies(content)
        
        # 4. 故障点分析
        failure_analysis = self._analyze_failure_points(content)
        
        # 5. 综合判断
        root_cause = self._determine_root_cause(
            log_analysis, flow_analysis, api_analysis, failure_analysis
        )
        
        return {
            "root_cause_team": root_cause["team"],
            "confidence": root_cause["confidence"], 
            "reasoning": root_cause["reasoning"],
            "failure_points": failure_analysis,
            "suggested_assignee": root_cause["assignee"],
            "analysis_details": {
                "error_logs": log_analysis,
                "component_flow": flow_analysis,
                "api_dependencies": api_analysis
            }
        }
    
    def _analyze_error_logs(self, error_logs: str) -> Dict:
        """分析错误日志"""
        if not error_logs:
            return {"type": "no_logs", "evidence": []}
        
        analysis = {"type": "unknown", "evidence": [], "stack_trace": []}
        
        # 解析堆栈跟踪
        stack_lines = []
        for line in error_logs.split('\n'):
            if any(keyword in line.lower() for keyword in ['at ', 'in ', 'error:', 'failed']):
                stack_lines.append(line.strip())
        
        analysis["stack_trace"] = stack_lines
        
        # 识别错误类型
        if any(keyword in error_logs.lower() for keyword in ['network', 'fetch', 'cors', 'timeout']):
            analysis["type"] = "network_error"
            analysis["evidence"].append("网络相关错误")
        elif any(keyword in error_logs.lower() for keyword in ['null', 'undefined', 'cannot read']):
            analysis["type"] = "null_reference"
            analysis["evidence"].append("空引用错误")
        elif any(keyword in error_logs.lower() for keyword in ['syntax', 'parse', 'unexpected']):
            analysis["type"] = "syntax_error"
            analysis["evidence"].append("语法错误")
        elif any(keyword in error_logs.lower() for keyword in ['401', '403', 'unauthorized']):
            analysis["type"] = "auth_error"
            analysis["evidence"].append("认证错误")
        elif any(keyword in error_logs.lower() for keyword in ['500', 'internal server']):
            analysis["type"] = "server_error"
            analysis["evidence"].append("服务器错误")
        
        return analysis
    
    def _analyze_component_flow(self, title: str, description: str) -> Dict:
        """分析组件执行流"""
        content = f"{title} {description}".lower()
        
        # 查找相关组件
        related_components = []
        for comp_name, comp_info in self.component_dependencies.items():
            if comp_name.lower() in content:
                related_components.append({
                    "name": comp_name,
                    "info": comp_info
                })
        
        if not related_components:
            return {"related_components": [], "flow_analysis": "无匹配组件"}
        
        # 分析执行流
        flow_analysis = []
        for comp in related_components:
            comp_info = comp["info"]
            
            # 分析可能的执行路径
            if "button" in comp["name"].lower() or "click" in content:
                if comp_info.get("event_handlers"):
                    flow_analysis.append(f"{comp['name']} → 事件处理 → {comp_info['event_handlers']}")
                if comp_info.get("api_calls"):
                    for api in comp_info["api_calls"]:
                        flow_analysis.append(f"{comp['name']} → API调用 → {api['endpoint']}")
        
        return {
            "related_components": related_components,
            "flow_analysis": flow_analysis
        }
    
    def _analyze_api_dependencies(self, content: str) -> Dict:
        """分析API依赖"""
        api_issues = []
        
        # 查找API相关的错误
        for comp_name, comp_info in self.component_dependencies.items():
            if comp_name.lower() in content and comp_info.get("api_calls"):
                for api_call in comp_info["api_calls"]:
                    endpoint = api_call["endpoint"]
                    
                    # 判断是否可能是API问题
                    if any(keyword in content for keyword in ['timeout', 'failed', 'error', '500', '404']):
                        api_issues.append({
                            "component": comp_name,
                            "endpoint": endpoint,
                            "method": api_call.get("method", "unknown"),
                            "likely_backend_issue": True
                        })
        
        return {"api_issues": api_issues}
    
    def _analyze_failure_points(self, content: str) -> List[str]:
        """分析故障点"""
        failure_points = []
        
        failure_keywords = {
            "网络问题": ["timeout", "network", "fetch", "cors", "connection"],
            "数据问题": ["null", "undefined", "empty", "missing"],
            "界面问题": ["display", "render", "ui", "button", "click"],
            "认证问题": ["login", "auth", "permission", "unauthorized"],
            "性能问题": ["slow", "lag", "performance", "memory"]
        }
        
        for failure_type, keywords in failure_keywords.items():
            if any(keyword in content for keyword in keywords):
                failure_points.append(failure_type)
        
        return failure_points
    
    def _determine_root_cause(self, log_analysis, flow_analysis, api_analysis, failure_analysis) -> Dict:
        """确定根本原因"""
        
        # 评分系统
        scores = {"frontend": 0, "backend": 0, "mobile": 0}
        reasoning_parts = []
        
        # 错误日志权重
        if log_analysis["type"] in ["network_error", "auth_error", "server_error"]:
            scores["backend"] += 3
            reasoning_parts.append(f"错误日志显示{log_analysis['type']}")
        elif log_analysis["type"] in ["null_reference", "syntax_error"]:
            scores["frontend"] += 2
            reasoning_parts.append(f"前端{log_analysis['type']}错误")
        
        # API依赖权重
        if api_analysis.get("api_issues"):
            scores["backend"] += 2
            reasoning_parts.append("发现API相关问题")
        
        # 组件流权重
        if flow_analysis.get("related_components"):
            scores["frontend"] += 1
            reasoning_parts.append("涉及前端组件")
        
        # 故障点权重
        for failure in failure_analysis:
            if failure in ["网络问题", "认证问题"]:
                scores["backend"] += 1
            elif failure in ["界面问题"]:
                scores["frontend"] += 1
        
        # 确定最可能的团队
        max_score = max(scores.values())
        if max_score == 0:
            # 默认分配
            most_likely_team = "frontend"
            confidence = 0.3
        else:
            most_likely_team = max(scores, key=scores.get)
            confidence = min(max_score / 10.0, 0.95)
        
        # 团队映射
        assignee_mapping = {
            "frontend": "Jin Xu",
            "backend": "Ethan", 
            "mobile": "Gary Zhou"
        }
        
        reasoning = "; ".join(reasoning_parts) if reasoning_parts else "基于关键词分析"
        
        return {
            "team": most_likely_team,
            "assignee": assignee_mapping.get(most_likely_team, "Jin Xu"),
            "confidence": confidence,
            "reasoning": f"深度分析: {reasoning}",
            "scores": scores
        }
    
    def _update_all_projects(self):
        """更新所有Git项目"""
        logger.info("🔄 更新所有项目以获取最新代码...")
        
        for project_type, path in self.project_paths.items():
            if not os.path.exists(path) or not os.path.exists(os.path.join(path, '.git')):
                continue
            
            try:
                # 强制更新到最新状态
                subprocess.run(['git', 'fetch', 'origin'], cwd=path, capture_output=True, timeout=30)
                branch_result = subprocess.run(
                    ['git', 'branch', '--show-current'],
                    cwd=path, capture_output=True, text=True, timeout=5
                )
                current_branch = branch_result.stdout.strip() or "main"
                subprocess.run(
                    ['git', 'reset', '--hard', f'origin/{current_branch}'],
                    cwd=path, capture_output=True, timeout=30
                )
                logger.info(f"✅ {project_type}: 更新完成")
                
            except Exception as e:
                logger.error(f"❌ {project_type}: 更新失败 - {str(e)}")
    
    # 辅助方法
    def _extract_component_name(self, file_path, content):
        """提取组件名"""
        # 从文件名提取
        filename = os.path.basename(file_path)
        if filename.endswith('.js') or filename.endswith('.jsx') or filename.endswith('.ts') or filename.endswith('.tsx'):
            return filename.split('.')[0]
        return None
    
    def _extract_http_method(self, content, endpoint):
        """提取HTTP方法"""
        endpoint_context = self._get_context_around_text(content, endpoint, 50)
        if any(method in endpoint_context.lower() for method in ['post', 'put', 'delete']):
            for method in ['post', 'put', 'delete', 'get']:
                if method in endpoint_context.lower():
                    return method.upper()
        return "GET"
    
    def _get_api_context(self, content, endpoint):
        """获取API调用上下文"""
        return self._get_context_around_text(content, endpoint, 100)
    
    def _get_context_around_text(self, content, text, context_length):
        """获取文本周围的上下文"""
        try:
            index = content.find(text)
            if index == -1:
                return ""
            start = max(0, index - context_length)
            end = min(len(content), index + len(text) + context_length)
            return content[start:end]
        except:
            return ""