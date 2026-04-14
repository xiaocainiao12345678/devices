from flask import Flask, request, jsonify, render_template_string, Response
import requests
from collections import defaultdict
from tabulate import tabulate
import pandas as pd
import datetime

app = Flask(__name__)

# 设备查询函数
def query_devices():
    """查询所有设备的在线状态"""
    unique_codes = [
        '87150504', '12212444', '12212609','92000660','83708005','87153249','77321800','12212614',
        '83991003','83951901','83951902','83910702',
        '83918180','83918157','83918187','83918167','83918177',
        '87150496','92001630','87150499',
        '12212637','87150461',
        '12212687','91440000',
        '87150505','77100692',
        '94000029',
        '87153225',
        '13127180101136','13127181000011',
        '13127310000003',
        '90910000',
        '77100690',
        '77013434','12212610','87279079'
    ]

    device_to_note = {
        '87150504': '电川-超兰工位旁-负载1/2',
        '87150505':'模拟设备-蓄久快充-先接负载',
        '77100692':'模拟设备-正林慢充-先选端口',
        '12212444': '帅君旁工位-负载3',
        '12212609':'电川不支持电量，1号设备架',
        '92000660':'电川4.5-超兰工位旁，负载1',
        '83708005':'电川5.8集成板-1号设备架1层-负载5',
        '87153249':'5.8？',
        '77321800':'电川5.8-服务端计费-特殊固件615',
        '12212614':'电川网关06/277-2号负载',
        '83991003':'柏来-独立版-12路-负载3',
        '83951901':'柏来-独立版-6路-长期预发，无法停止-负载3',
        '83951902':'柏来-独立版-6路-长期生产-大测试房，无法停止-负载3',
        '83910702':'柏来-独立版-2路(3500W)-负载2',
        '83918180':'柏来网关，长期测试，负载2',
        '83918157':'柏来网关，长期测试，负载2',
        '83918187':'柏来网关，长期预发，负载2',
        '83918167':'柏来网关，长期生产，负载2',
        '83918177':'柏来网关，长期生产，负载2',
        '87150496':'久恒，负载1/3',
        '92001630':'久恒，负载5，李愉工位旁',
        '87150499':'久恒，负载5，李愉工位旁',
        '87150499':'接了1630板-久恒，负载5',
        '12212637':'和动-开发环境专用，负载1，账号15527781780-987654',
        '87150461':'和动-负载2，帅君旁工位',
        '12212687':'烁飞12路，负载1/2',
        '91440000':'烁飞新2路单机-盘古-预发/生产',
        '94000029':'飞宇-LMQ设备-测试不会上线了',
        '12212610':'脉冲设备',
        '87153225':'昌原-负载10',
        '80100101':'诚马网关(13127180100101只能测试/预发)-负载2',
        '81000011':'诚马新10路13127181000011，负载未接',
        '10000003':'妥充网关13127310000003，负载2',
        '80101136':'诚马网关13127180101136，长期生产，负载2',
        '90910000':'兴科网关，负载2',
        '77100690':'帝能云，负载2/3',
        '77013434':'脉冲设备',
        '87279079':'脉冲设备-生产'
    }

    online_devices = defaultdict(list)
    base_url = 'https://dmicrofrontend.leyaoyao.com/apiTestTool/Device/SearchDeviceContrast'

    params_template = {
        'ize': '10',
        'environments': 'all',
        'current': '1',
        'imeiValue': '',
        'equipmentID': '',
        'uniqueCode': ''
    }

    headers = {
        'User-Agent': 'Mozilla/5.0'
    }

    count = 0
    index = 1

    for unique_code in unique_codes:
        params = params_template.copy()
        params['uniqueCode'] = unique_code
        try:
            response = requests.get(base_url, params=params, headers=headers, timeout=10)
            count += 1
            if response.status_code == 200:
                data = response.json()
                if data['code'] == '0000000':
                    for record in data['body']['records']:
                        if record['isOnline'] == '在线':
                            environment = record['environment']
                            unique_code_equipment_id = record['uniqueCodeEquipmentId'][8:16]
                            org_value = record['orgValueOrgNameMerchantId']
                            note = device_to_note.get(unique_code_equipment_id, '无备注')
                            online_devices[environment].append((index, unique_code_equipment_id, note, org_value))
                            index += 1
        except Exception as e:
            print(f"查询设备 {unique_code} 时出错: {e}")

    return {
        'total_queried': count,
        'total_online': index - 1,
        'online_devices': online_devices
    }


@app.route('/', methods=['GET'])
def home():
    """首页说明"""
    html = """
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <title>设备在线状态查询服务</title>
        <style>
            body {
                font-family: Arial, sans-serif;
                max-width: 800px;
                margin: 50px auto;
                padding: 20px;
                background-color: #f5f5f5;
            }
            .container {
                background-color: white;
                padding: 30px;
                border-radius: 10px;
                box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            }
            h1 {
                color: #333;
                border-bottom: 3px solid #4CAF50;
                padding-bottom: 10px;
            }
            .endpoint {
                background-color: #e7f3fe;
                border-left: 5px solid #2196F3;
                padding: 15px;
                margin: 15px 0;
            }
            .endpoint h3 {
                margin-top: 0;
                color: #2196F3;
            }
            code {
                background-color: #f4f4f4;
                padding: 2px 6px;
                border-radius: 3px;
                font-family: 'Courier New', monospace;
            }
            .btn {
                display: inline-block;
                padding: 10px 20px;
                background-color: #4CAF50;
                color: white;
                text-decoration: none;
                border-radius: 5px;
                margin: 10px 5px;
            }
            .btn:hover {
                background-color: #45a049;
            }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>🔍 设备在线状态查询服务</h1>
            <p>欢迎使用设备在线状态查询API服务！</p>

            <div class="endpoint">
                <h3>📡 API 接口</h3>
                <p><strong>接口地址:</strong> <code>/api/devices</code></p>
                <p><strong>请求方法:</strong> GET</p>
                <p><strong>参数:</strong></p>
                <ul>
                    <li><code>format</code> - 返回格式 (可选):</li>
                    <ul>
                        <li><code>html</code> - 返回HTML格式 (默认)</li>
                        <li><code>json</code> - 返回JSON格式</li>
                    </ul>
                </ul>
            </div>

            <div class="endpoint">
                <h3>🚀 快速测试</h3>
                <a href="/api/devices" class="btn">查看HTML格式</a>
                <a href="/api/devices?format=json" class="btn">查看JSON格式</a>
            </div>

            <div class="endpoint">
                <h3>📖 使用示例</h3>
                <p><strong>1. 浏览器直接访问:</strong></p>
                <code>http://localhost:5000/api/devices</code>

                <p><strong>2. 获取JSON数据:</strong></p>
                <code>http://localhost:5000/api/devices?format=json</code>

                <p><strong>3. 使用curl命令:</strong></p>
                <code>curl http://localhost:5000/api/devices</code>
            </div>
        </div>
    </body>
    </html>
    """
    return html


@app.route('/api/devices', methods=['GET'])
def get_devices():
    """获取设备在线状态"""
    format_type = request.args.get('format', 'html').lower()

    # 查询设备
    result = query_devices()
    online_devices = result['online_devices']

    # 准备表格数据
    table_data = []
    env_stats = {}

    for environment, devices in online_devices.items():
        env_stats[environment] = len(devices)
        for idx, eq_id, note, org_info in devices:
            table_data.append([idx, environment, eq_id, note, org_info])

    # 返回JSON格式
    if format_type == 'json':
        json_data = {
            'query_time': datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'total_queried': result['total_queried'],
            'total_online': result['total_online'],
            'environment_stats': env_stats,
            'devices': [
                {
                    'index': row[0],
                    'environment': row[1],
                    'device_id': row[2],
                    'note': row[3],
                    'merchant_info': row[4]
                }
                for row in table_data
            ]
        }
        return jsonify(json_data)

    # 返回HTML格式
    html_template = """
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <title>设备在线状态查询结果</title>
        <style>
            body {
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                margin: 0;
                padding: 20px;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                min-height: 100vh;
            }
            .container {
                max-width: 1400px;
                margin: 0 auto;
                background-color: white;
                padding: 30px;
                border-radius: 15px;
                box-shadow: 0 10px 40px rgba(0,0,0,0.2);
            }
            h1 {
                color: #333;
                text-align: center;
                margin-bottom: 10px;
                font-size: 2.5em;
            }
            .stats {
                display: flex;
                justify-content: space-around;
                margin: 20px 0;
                padding: 20px;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                border-radius: 10px;
                color: white;
            }
            .stat-item {
                text-align: center;
            }
            .stat-number {
                font-size: 2.5em;
                font-weight: bold;
                margin-bottom: 5px;
            }
            .stat-label {
                font-size: 1.1em;
                opacity: 0.9;
            }
            table {
                width: 100%;
                border-collapse: collapse;
                margin-top: 20px;
                box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            }
            th {
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
                padding: 15px;
                text-align: left;
                font-weight: 600;
            }
            td {
                padding: 12px 15px;
                border-bottom: 1px solid #ddd;
            }
            tr:nth-child(even) {
                background-color: #f8f9fa;
            }
            tr:hover {
                background-color: #e3f2fd;
                transition: background-color 0.3s;
            }
            .env-badge {
                display: inline-block;
                padding: 5px 12px;
                border-radius: 20px;
                font-size: 0.9em;
                font-weight: 600;
            }
            .env-production {
                background-color: #ff6b6b;
                color: white;
            }
            .env-pre {
                background-color: #ffd93d;
                color: #333;
            }
            .env-test {
                background-color: #6bcb77;
                color: white;
            }
            .query-time {
                text-align: center;
                color: #666;
                margin-top: 20px;
                font-size: 0.9em;
            }
            .refresh-btn {
                display: block;
                margin: 20px auto;
                padding: 12px 30px;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
                text-decoration: none;
                border-radius: 25px;
                font-weight: 600;
                text-align: center;
                border: none;
                cursor: pointer;
                font-size: 1em;
            }
            .refresh-btn:hover {
                transform: translateY(-2px);
                box-shadow: 0 5px 15px rgba(0,0,0,0.3);
            }
            .env-stats {
                margin-top: 20px;
                padding: 15px;
                background-color: #f8f9fa;
                border-radius: 10px;
            }
            .env-stat-item {
                display: inline-block;
                margin: 10px 20px;
                padding: 10px 20px;
                border-radius: 8px;
                font-weight: 600;
            }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>🔍 设备在线状态查询结果</h1>

            <div class="stats">
                <div class="stat-item">
                    <div class="stat-number">{{ total_queried }}</div>
                    <div class="stat-label">总查询设备数</div>
                </div>
                <div class="stat-item">
                    <div class="stat-number">{{ total_online }}</div>
                    <div class="stat-label">在线设备数</div>
                </div>
            </div>

            <div class="env-stats">
                <h3 style="text-align: center; color: #333;">📊 环境统计</h3>
                <div style="text-align: center;">
                    {% for env, count in env_stats.items() %}
                    <span class="env-stat-item
                        {% if '生产' in env %}env-production
                        {% elif '预发' in env %}env-pre
                        {% else %}env-test{% endif %}">
                        {{ env }}: {{ count }} 个在线
                    </span>
                    {% endfor %}
                </div>
            </div>

            <button class="refresh-btn" onclick="location.reload()">🔄 刷新数据</button>

            <table>
                <thead>
                    <tr>
                        <th>序号</th>
                        <th>在线环境</th>
                        <th>设备编号</th>
                        <th>设备信息备注</th>
                        <th>绑定商户信息</th>
                    </tr>
                </thead>
                <tbody>
                    {% for row in table_data %}
                    <tr>
                        <td>{{ row[0] }}</td>
                        <td>
                            <span class="env-badge
                                {% if '生产' in row[1] %}env-production
                                {% elif '预发' in row[1] %}env-pre
                                {% else %}env-test{% endif %}">
                                {{ row[1] }}
                            </span>
                        </td>
                        <td style="font-family: monospace; font-weight: 600;">{{ row[2] }}</td>
                        <td>{{ row[3] }}</td>
                        <td>{{ row[4] }}</td>
                    </tr>
                    {% endfor %}
                </tbody>
            </table>

            <div class="query-time">
                <p>查询时间: {{ query_time }}</p>
                <p>💡 提示：点击"刷新数据"按钮可重新查询设备状态</p>
                <p>📡 API: <a href="/api/devices?format=json" style="color: #667eea;">查看JSON格式</a></p>
            </div>
        </div>
    </body>
    </html>
    """

    return render_template_string(
        html_template,
        table_data=table_data,
        total_queried=result['total_queried'],
        total_online=result['total_online'],
        env_stats=env_stats,
        query_time=datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    )


if __name__ == '__main__':
    import sys
    import io
    import os

    # 设置UTF-8编码输出
    if sys.platform == 'win32':
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
        sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

    port = int(os.environ.get('PORT', 5000))

    print("=" * 60)
    print("设备在线状态查询服务启动中...")
    print("=" * 60)
    print(f"服务地址: http://localhost:{port}")
    print(f"API文档: http://localhost:{port}")
    print(f"查询接口: http://localhost:{port}/api/devices")
    print("=" * 60)
    print("服务已启动，按 Ctrl+C 停止服务")
    print("=" * 60)

    app.run(host='0.0.0.0', port=port, debug=False)
