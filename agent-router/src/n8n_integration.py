#!/usr/bin/env python3
"""
OpenClaw Agent Router - n8n Integration Service
智能issue路由系统的核心webhook服务
"""

import os
from flask import Flask, request, jsonify
import logging
from testing_handler import TestingHandler

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

app = Flask(__name__)

# 初始化Testing团队处理器
testing_handler = TestingHandler()

@app.route('/health', methods=['GET'])
def health_check():
    """健康检查端点"""
    return jsonify({"status": "healthy", "service": "Agent Router"})

@app.route('/webhook/n8n', methods=['POST'])
def n8n_webhook():
    """n8n webhook端点 - 处理用户反馈并智能路由"""
    
    try:
        # 获取webhook数据
        webhook_data = request.get_json()
        
        if not webhook_data:
            return jsonify({"error": "No data provided"}), 400
        
        logger.info(f"收到n8n webhook数据: {webhook_data.get('title', 'No title')}")
        
        # 使用Testing团队处理器处理
        result = testing_handler.process_webhook(webhook_data)
        
        if result:
            logger.info(f"处理成功: {result.get('issue', {}).get('identifier')}")
            return jsonify(result), 200
        else:
            logger.error("处理失败")
            return jsonify({"error": "Processing failed"}), 500
            
    except Exception as e:
        logger.error(f"Webhook处理异常: {str(e)}")
        return jsonify({"error": f"Internal error: {str(e)}"}), 500

@app.route('/status', methods=['GET'])
def status():
    """服务状态信息"""
    return jsonify({
        "service": "OpenClaw Agent Router",
        "version": "1.0.0",
        "endpoints": [
            "/health - 健康检查",
            "/webhook/n8n - n8n webhook处理",
            "/status - 服务状态"
        ],
        "features": [
            "智能代码分析",
            "自动分配负责人", 
            "完整issue生命周期管理",
            "Git自动更新",
            "分页查询修复"
        ]
    })

if __name__ == "__main__":
    logger.info("🚀 启动OpenClaw Agent Router...")
    logger.info("📡 Webhook端点: http://localhost:5001/webhook/n8n")
    logger.info("💊 健康检查: http://localhost:5001/health")
    
    # 生产环境使用
    app.run(host='0.0.0.0', port=5001, debug=False)