#!/bin/bash
set -e

# 智益康 - ECS 服务器一次性初始化脚本
# 使用方式: bash deploy/setup-ecs.sh
# 注意: 该脚本仅需在新服务器上执行一次

echo "=== 智益康 - ECS 环境初始化 ==="

# 1. 安装系统依赖
echo "[1/8] 安装系统依赖..."
apt-get update
apt-get install -y python3.11 python3.11-venv python3-pip \
    nginx supervisor mysql-server mysql-client \
    git curl wget sshpass

# 2. 创建目录结构
echo "[2/8] 创建目录结构..."
mkdir -p /opt/app/dev
mkdir -p /var/log/wenzheng
mkdir -p /opt/app/dev/backups

# 3. 创建 Python 虚拟环境
echo "[3/8] 创建 Python 虚拟环境..."
python3.11 -m venv /opt/app/dev/venv
source /opt/app/dev/venv/bin/activate
pip install --upgrade pip

# 4. 克隆代码仓库
echo "[4/8] 克隆代码仓库..."
cd /opt/app/dev
if [ ! -d "wenzheng-app" ]; then
    git clone https://github.com/prety16/AI-BOX.git wenzheng-app
fi
cd wenzheng-app

# 5. 安装 Python 依赖
echo "[5/8] 安装 Python 依赖..."
pip install -r backend/requirements.txt
pip install gunicorn

# 6. 初始化数据库
echo "[6/8] 初始化数据库..."
mysql -u root -e "CREATE DATABASE IF NOT EXISTS wenzheng CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"

# 7. 部署配置文件
echo "[7/8] 部署配置文件..."
cp deploy/nginx.conf /etc/nginx/sites-available/wenzheng
ln -sf /etc/nginx/sites-available/wenzheng /etc/nginx/sites-enabled/wenzheng
rm -f /etc/nginx/sites-enabled/default
cp deploy/supervisor.conf /etc/supervisor/conf.d/wenzheng.conf

# 初始化后端环境变量配置
if [ ! -f "backend/.env" ]; then
    cp backend/.env.example backend/.env
    echo ""
    echo "=================================================="
    echo "  请先编辑 backend/.env 配置文件填入实际参数！"
    echo "  vi /opt/app/dev/wenzheng-app/backend/.env"
    echo "=================================================="
    echo ""
    read -p "编辑完成后按回车继续..." _
fi

# 执行数据库迁移
cd backend
alembic upgrade head

# 8. 创建医生账号
echo "[8/8] 创建医生管理员账号..."
echo ""
read -p "请输入医生用户名 (默认: admin): " DOCTOR_USER
DOCTOR_USER=${DOCTOR_USER:-admin}
read -s -p "请输入医生密码: " DOCTOR_PASS
echo ""

if [ -z "$DOCTOR_PASS" ]; then
    echo "密码不能为空，跳过医生账号创建"
    echo "  稍后手动创建: python -m scripts.create_doctor --username admin --password <密码>"
else
    python -m scripts.create_doctor --username "$DOCTOR_USER" --password "$DOCTOR_PASS" || true
fi

cd ..

# 启动服务
supervisorctl reread
supervisorctl update
nginx -t && systemctl restart nginx

echo ""
echo "=== 初始化完成 ==="
echo ""
echo "服务状态:"
supervisorctl status wenzheng-backend
echo ""
echo "健康检查:"
sleep 3
if curl -sf http://localhost:8080/api/health > /dev/null 2>&1; then
    echo "  ✓ 后端服务正常运行"
else
    echo "  ✗ 后端服务异常，请检查日志:"
    echo "    tail -f /var/log/wenzheng/backend-error.log"
fi
echo ""
echo "接下来请:"
echo "  1. 构建前端小程序: cd frontend && npm install && npm run build:mp-weixin"
echo "  2. 用微信开发者工具上传 dist/build/mp-weixin/ 目录"
echo "  3. 登录页点击 Logo 5 次可进入医生登录（用户名: $DOCTOR_USER）"
