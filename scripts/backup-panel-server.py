#!/usr/bin/env python3
"""
Backup Panel Web Server
Simple web interface for backup/restore operations
"""

from http.server import HTTPServer, BaseHTTPRequestHandler
import subprocess
import json
import os
from urllib.parse import parse_qs

class BackupHandler(BaseHTTPRequestHandler):
    
    def do_GET(self):
        if self.path == '/' or self.path == '/index.html':
            self.send_response(200)
            self.send_header('Content-type', 'text/html')
            self.end_headers()
            self.wfile.write(self.get_html().encode())
        else:
            self.send_error(404)
    
    def do_POST(self):
        content_length = int(self.headers['Content-Length'])
        post_data = self.rfile.read(content_length)
        params = parse_qs(post_data.decode())
        
        action = params.get('action', [''])[0]
        
        result = {'success': False, 'message': 'Unknown action'}
        
        try:
            if action == 'backup_local':
                result = self.backup_local()
            elif action == 'backup_github':
                result = self.backup_github()
            elif action == 'backup_ftp':
                result = self.backup_ftp()
            elif action == 'restore_local':
                result = self.restore_local()
            elif action == 'restore_github':
                result = self.restore_github()
        except Exception as e:
            result = {'success': False, 'message': str(e)}
        
        self.send_response(200)
        self.send_header('Content-type', 'application/json')
        self.end_headers()
        self.wfile.write(json.dumps(result).encode())
    
    def backup_local(self):
        proc = subprocess.run(['/app/scripts/backup.sh'], 
                            capture_output=True, text=True)
        return {
            'success': proc.returncode == 0,
            'message': proc.stdout if proc.returncode == 0 else proc.stderr
        }
    
    def backup_github(self):
        proc = subprocess.run(['/app/scripts/backup-to-github.sh'], 
                            capture_output=True, text=True)
        return {
            'success': proc.returncode == 0,
            'message': proc.stdout if proc.returncode == 0 else proc.stderr
        }
    
    def backup_ftp(self):
        proc = subprocess.run(['/app/scripts/backup-to-ftp.sh'], 
                            capture_output=True, text=True)
        return {
            'success': proc.returncode == 0,
            'message': proc.stdout if proc.returncode == 0 else proc.stderr
        }
    
    def restore_local(self):
        proc = subprocess.run(['/app/scripts/restore.sh'], 
                            capture_output=True, text=True)
        return {
            'success': proc.returncode == 0,
            'message': proc.stdout if proc.returncode == 0 else proc.stderr
        }
    
    def restore_github(self):
        proc = subprocess.run(['/app/scripts/restore-from-github.sh'], 
                            capture_output=True, text=True)
        return {
            'success': proc.returncode == 0,
            'message': proc.stdout if proc.returncode == 0 else proc.stderr
        }
    
    def get_html(self):
        return '''<!DOCTYPE html>
<html lang="fa" dir="rtl">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>پنل مدیریت Backup</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: Tahoma, Arial, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            display: flex;
            align-items: center;
            justify-content: center;
            padding: 20px;
        }
        .container {
            background: white;
            border-radius: 20px;
            box-shadow: 0 20px 60px rgba(0,0,0,0.3);
            max-width: 800px;
            width: 100%;
            padding: 40px;
        }
        h1 {
            text-align: center;
            color: #667eea;
            margin-bottom: 10px;
            font-size: 32px;
        }
        .subtitle {
            text-align: center;
            color: #666;
            margin-bottom: 40px;
            font-size: 14px;
        }
        .section {
            margin-bottom: 30px;
            padding: 25px;
            background: #f8f9fa;
            border-radius: 15px;
            border-right: 4px solid #667eea;
        }
        .section h2 {
            color: #333;
            margin-bottom: 20px;
            font-size: 20px;
        }
        .buttons {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 15px;
        }
        button {
            padding: 15px 25px;
            border: none;
            border-radius: 10px;
            font-size: 16px;
            font-weight: bold;
            cursor: pointer;
            transition: all 0.3s;
            color: white;
        }
        .btn-local { background: #4CAF50; }
        .btn-local:hover { background: #45a049; transform: translateY(-2px); }
        .btn-github { background: #24292e; }
        .btn-github:hover { background: #1a1e22; transform: translateY(-2px); }
        .btn-ftp { background: #ff9800; }
        .btn-ftp:hover { background: #e68900; transform: translateY(-2px); }
        .btn-restore { background: #2196F3; }
        .btn-restore:hover { background: #0b7dda; transform: translateY(-2px); }
        button:disabled {
            opacity: 0.6;
            cursor: not-allowed;
        }
        #status {
            margin-top: 30px;
            padding: 20px;
            border-radius: 10px;
            display: none;
        }
        .status-success {
            background: #d4edda;
            color: #155724;
            border: 1px solid #c3e6cb;
        }
        .status-error {
            background: #f8d7da;
            color: #721c24;
            border: 1px solid #f5c6cb;
        }
        .status-loading {
            background: #fff3cd;
            color: #856404;
            border: 1px solid #ffeaa7;
        }
        .spinner {
            display: inline-block;
            width: 20px;
            height: 20px;
            border: 3px solid rgba(0,0,0,.1);
            border-radius: 50%;
            border-top-color: #667eea;
            animation: spin 1s linear infinite;
        }
        @keyframes spin {
            to { transform: rotate(360deg); }
        }
        .info {
            background: #e3f2fd;
            padding: 15px;
            border-radius: 10px;
            margin-top: 20px;
            font-size: 13px;
            color: #0d47a1;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>🔧 پنل مدیریت Backup</h1>
        <p class="subtitle">مدیریت پشتیبان‌گیری و بازیابی محیط دسکتاپ</p>
        
        <div class="section">
            <h2>📦 ایجاد Backup</h2>
            <div class="buttons">
                <button class="btn-local" onclick="backup('backup_local')">
                    💾 Backup محلی
                </button>
                <button class="btn-github" onclick="backup('backup_github')">
                    📁 Backup به GitHub
                </button>
                <button class="btn-ftp" onclick="backup('backup_ftp')">
                    🌐 Backup به FTP
                </button>
            </div>
        </div>
        
        <div class="section">
            <h2>♻️ بازیابی Backup</h2>
            <div class="buttons">
                <button class="btn-restore" onclick="backup('restore_local')">
                    📥 بازیابی محلی
                </button>
                <button class="btn-restore btn-github" onclick="backup('restore_github')">
                    📥 بازیابی از GitHub
                </button>
            </div>
        </div>
        
        <div id="status"></div>
        
        <div class="info">
            <strong>راهنما:</strong><br>
            • برای استفاده از GitHub، متغیرهای GITHUB_TOKEN و GITHUB_REPO را در Railway تنظیم کنید<br>
            • برای استفاده از FTP، متغیرهای FTP_HOST, FTP_USER, FTP_PASS را تنظیم کنید<br>
            • Backup محلی در پوشه /data/backup ذخیره می‌شود
        </div>
    </div>
    
    <script>
        function backup(action) {
            const statusDiv = document.getElementById('status');
            const buttons = document.querySelectorAll('button');
            
            // Disable all buttons
            buttons.forEach(btn => btn.disabled = true);
            
            // Show loading
            statusDiv.className = 'status-loading';
            statusDiv.style.display = 'block';
            statusDiv.innerHTML = '<span class="spinner"></span> در حال انجام عملیات...';
            
            // Send request
            fetch('/', {
                method: 'POST',
                headers: {'Content-Type': 'application/x-www-form-urlencoded'},
                body: 'action=' + action
            })
            .then(response => response.json())
            .then(data => {
                if (data.success) {
                    statusDiv.className = 'status-success';
                    statusDiv.innerHTML = '✅ ' + (data.message || 'عملیات با موفقیت انجام شد!');
                } else {
                    statusDiv.className = 'status-error';
                    statusDiv.innerHTML = '❌ خطا: ' + (data.message || 'عملیات ناموفق بود');
                }
            })
            .catch(error => {
                statusDiv.className = 'status-error';
                statusDiv.innerHTML = '❌ خطا: ' + error.message;
            })
            .finally(() => {
                // Re-enable buttons
                buttons.forEach(btn => btn.disabled = false);
            });
        }
    </script>
</body>
</html>'''

    def log_message(self, format, *args):
        pass  # Suppress logs

if __name__ == '__main__':
    PORT = 8080
    server = HTTPServer(('0.0.0.0', PORT), BackupHandler)
    print(f'Backup Panel Server running on port {PORT}')
    server.serve_forever()
