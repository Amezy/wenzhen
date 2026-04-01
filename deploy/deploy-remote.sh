#!/bin/bash
set -e

# ============================================================
# 智慢康 - 远程部署脚本（本地执行）
#
# 使用方式: bash deploy/deploy-remote.sh [选项]
#
# 选项:
#   --skip-build     跳过前端构建（已构建过时使用）
#   --backend-only   仅部署后端（前端无改动时使用）
#   --frontend-only  仅部署前端（后端无改动时使用）
#
# 前置条件:
#   - 本地已安装 sshpass、rsync、node/npm
#   - 服务器已完成初始化（setup-ecs.sh）
# ============================================================

# ── 配置 ──────────────────────────────────────────────────────
SERVER_HOST="121.40.80.98"
SERVER_PORT="22"
SERVER_USER="root"
SERVER_PASS="Passw0rd@_98"
REMOTE_APP_DIR="/opt/app/wenzheng-app"
REMOTE_VENV="/opt/app/wenzheng-app/venv"
LOCAL_PROJECT_DIR="$(cd "$(dirname "$0")/.." && pwd)"

SSH_CMD="sshpass -p '${SERVER_PASS}' ssh -o StrictHostKeyChecking=no -p ${SERVER_PORT} ${SERVER_USER}@${SERVER_HOST}"
SCP_CMD="sshpass -p '${SERVER_PASS}' scp -o StrictHostKeyChecking=no -P ${SERVER_PORT}"
RSYNC_CMD="sshpass -p '${SERVER_PASS}' rsync -az --delete -e 'ssh -o StrictHostKeyChecking=no -p ${SERVER_PORT}'"

# ── 参数解析 ──────────────────────────────────────────────────
SKIP_BUILD=false
BACKEND_ONLY=false
FRONTEND_ONLY=false

for arg in "$@"; do
    case $arg in
        --skip-build)    SKIP_BUILD=true ;;
        --backend-only)  BACKEND_ONLY=true ;;
        --frontend-only) FRONTEND_ONLY=true ;;
        -h|--help)
            echo "用法: bash deploy/deploy-remote.sh [--skip-build] [--backend-only] [--frontend-only]"
            exit 0
            ;;
    esac
done

echo "╔══════════════════════════════════════╗"
echo "║      智慢康 - 远程部署               ║"
echo "╚══════════════════════════════════════╝"
echo "时间: $(date '+%Y-%m-%d %H:%M:%S')"
echo "服务器: ${SERVER_USER}@${SERVER_HOST}"
echo ""

STEP=0
TOTAL=5
[ "$FRONTEND_ONLY" = true ] && TOTAL=3
[ "$BACKEND_ONLY" = true ] && TOTAL=3

# ── Step 1: 构建前端 ─────────────────────────────────────────
if [ "$BACKEND_ONLY" != true ]; then
    STEP=$((STEP + 1))
    if [ "$SKIP_BUILD" = true ]; then
        echo "[${STEP}/${TOTAL}] 跳过前端构建（使用已有构建产物）"
    else
        echo "[${STEP}/${TOTAL}] 构建前端 H5..."
        cd "${LOCAL_PROJECT_DIR}/frontend"
        npm run build:h5 2>&1 | tail -3
        echo "  ✓ 前端构建完成"
    fi
fi

# ── Step 2: 同步文件到服务器 ─────────────────────────────────
STEP=$((STEP + 1))
echo "[${STEP}/${TOTAL}] 同步文件到服务器..."

if [ "$FRONTEND_ONLY" = true ]; then
    # 仅同步前端构建产物
    eval ${RSYNC_CMD} \
        "${LOCAL_PROJECT_DIR}/frontend/dist/build/h5/" \
        "${SERVER_USER}@${SERVER_HOST}:${REMOTE_APP_DIR}/frontend/dist/build/h5/"
    echo "  ✓ 前端文件同步完成"

elif [ "$BACKEND_ONLY" = true ]; then
    # 仅同步后端代码
    eval ${RSYNC_CMD} \
        --exclude='__pycache__' --exclude='*.pyc' --exclude='.env' \
        "${LOCAL_PROJECT_DIR}/backend/" \
        "${SERVER_USER}@${SERVER_HOST}:${REMOTE_APP_DIR}/backend/"
    echo "  ✓ 后端文件同步完成"

else
    # 全量同步（排除不必要的文件）
    eval ${RSYNC_CMD} \
        --exclude='node_modules' \
        --exclude='.git' \
        --exclude='__pycache__' \
        --exclude='*.pyc' \
        --exclude='frontend/dist/dev' \
        --exclude='frontend/dist/build/mp-weixin' \
        --exclude='backend/.env' \
        --exclude='uploads' \
        --exclude='venv' \
        "${LOCAL_PROJECT_DIR}/" \
        "${SERVER_USER}@${SERVER_HOST}:${REMOTE_APP_DIR}/"
    echo "  ✓ 全量文件同步完成"
fi

# ── Step 3: 数据库迁移 ───────────────────────────────────────
if [ "$FRONTEND_ONLY" != true ]; then
    STEP=$((STEP + 1))
    echo "[${STEP}/${TOTAL}] 执行数据库迁移..."
    eval ${SSH_CMD} "cd ${REMOTE_APP_DIR}/backend && source ${REMOTE_VENV}/bin/activate && PYTHONPATH=${REMOTE_APP_DIR}/backend alembic upgrade head 2>&1"
    echo "  ✓ 数据库迁移完成"
fi

# ── Step 4: 重启后端服务 ─────────────────────────────────────
if [ "$FRONTEND_ONLY" != true ]; then
    STEP=$((STEP + 1))
    echo "[${STEP}/${TOTAL}] 重启后端服务..."
    eval ${SSH_CMD} "supervisorctl restart wenzheng-backend"
    echo "  ✓ 后端已重启"
fi

# ── Step 5: 同步 Nginx 配置 + 重载 + 健康检查 ────────────────
STEP=$((STEP + 1))
echo "[${STEP}/${TOTAL}] 同步 Nginx 配置 & 健康检查..."
eval ${SCP_CMD} "${LOCAL_PROJECT_DIR}/deploy/nginx.conf" "${SERVER_USER}@${SERVER_HOST}:/etc/nginx/conf.d/wenzheng.conf"
eval ${SSH_CMD} "nginx -t && nginx -s reload"
sleep 3
HEALTH=$(eval ${SSH_CMD} "curl -sf http://127.0.0.1:8080/api/health 2>/dev/null" || echo "FAIL")

echo ""
if echo "$HEALTH" | grep -q '"ok"'; then
    echo "╔══════════════════════════════════════╗"
    echo "║  ✓ 部署成功！服务运行正常            ║"
    echo "╚══════════════════════════════════════╝"
else
    echo "╔══════════════════════════════════════╗"
    echo "║  ✗ 健康检查失败，请检查日志          ║"
    echo "╚══════════════════════════════════════╝"
    echo "  查看日志: ${SSH_CMD} 'tail -50 /var/log/wenzheng/backend-error.log'"
    exit 1
fi

echo ""
echo "提示:"
echo "  查看日志: ssh root@${SERVER_HOST} 'tail -f /var/log/wenzheng/backend-error.log'"
echo "  服务状态: ssh root@${SERVER_HOST} 'supervisorctl status'"
