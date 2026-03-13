#!/bin/bash
set -e

# 智慢康 - 日常部署脚本
# 使用方式: bash deploy/deploy.sh [--create-doctor]
#
# 选项:
#   --create-doctor    部署后交互式创建医生账号（首次升级到 v2.0 时使用）

# 配置变量
APP_DIR="/opt/app/dev/wenzheng-app"
VENV_DIR="/opt/app/dev/venv"
BACKUP_DIR="/opt/app/dev/backups"
TIMESTAMP=$(date +%Y%m%d_%H%M%S)
CREATE_DOCTOR=false

# 解析参数
for arg in "$@"; do
    case $arg in
        --create-doctor)
            CREATE_DOCTOR=true
            ;;
    esac
done

echo "=== 智慢康 - 部署脚本 ==="
echo "时间: $(date)"

# 1. 备份当前版本
echo "[1/6] 备份当前版本..."
if [ -d "$APP_DIR" ]; then
    mkdir -p "$BACKUP_DIR"
    cp -r "$APP_DIR" "$BACKUP_DIR/wenzheng-app_$TIMESTAMP"
    # 只保留最近 3 个备份
    ls -dt "$BACKUP_DIR"/wenzheng-app_* | tail -n +4 | xargs rm -rf 2>/dev/null || true
fi

# 2. 拉取最新代码
echo "[2/6] 拉取最新代码..."
cd "$APP_DIR"
git pull origin main

# 3. 安装 Python 依赖
echo "[3/6] 安装 Python 依赖..."
source "$VENV_DIR/bin/activate"
pip install -r backend/requirements.txt -q

# 4. 执行数据库迁移
echo "[4/6] 执行数据库迁移..."
cd backend
alembic upgrade head
cd ..

# 5. 重启后端服务
echo "[5/6] 重启后端服务..."
supervisorctl restart wenzheng-backend

# 6. 重载 Nginx
echo "[6/6] 重载 Nginx..."
nginx -t && nginx -s reload

# 健康检查
echo ""
echo "=== 健康检查 ==="
sleep 3
if curl -sf http://localhost:8080/api/health > /dev/null 2>&1; then
    echo "✓ 后端服务正常运行"
else
    echo "✗ 后端服务异常，正在回滚..."
    # 回滚
    rm -rf "$APP_DIR"
    cp -r "$BACKUP_DIR/wenzheng-app_$TIMESTAMP" "$APP_DIR"
    source "$VENV_DIR/bin/activate"
    cd "$APP_DIR/backend"
    alembic upgrade head
    cd ..
    supervisorctl restart wenzheng-backend
    echo "已回滚到上一版本，请检查日志:"
    echo "  tail -f /var/log/wenzheng/backend-error.log"
    exit 1
fi

# 可选：创建医生账号
if [ "$CREATE_DOCTOR" = true ]; then
    echo ""
    echo "=== 创建医生账号 ==="
    source "$VENV_DIR/bin/activate"
    cd "$APP_DIR/backend"
    read -p "请输入医生用户名 (默认: admin): " DOCTOR_USER
    DOCTOR_USER=${DOCTOR_USER:-admin}
    read -s -p "请输入医生密码: " DOCTOR_PASS
    echo ""
    if [ -n "$DOCTOR_PASS" ]; then
        python -m scripts.create_doctor --username "$DOCTOR_USER" --password "$DOCTOR_PASS"
    else
        echo "密码为空，跳过创建"
    fi
fi

echo ""
echo "=== 部署完成 ==="
echo ""
echo "提示:"
echo "  - 查看日志: tail -f /var/log/wenzheng/backend-access.log"
echo "  - 创建医生账号: bash deploy/deploy.sh --create-doctor"
echo "  - 如需更新前端，请在本地构建后上传到微信开发者工具"
