$ROOT_DIR = Split-Path -Parent $MyInvocation.MyCommand.Definition
$OUTPUT_DIR = Join-Path $ROOT_DIR "deploy"
$ZIP_PATH = Join-Path $ROOT_DIR "deploy.zip"

Write-Host "========================================"
Write-Host "   收题本 - 构建部署包"
Write-Host "========================================"
Write-Host ""

# ---- 1. 创建部署目录 ----
Write-Host "[1/2] 整理部署文件..."
if (Test-Path $OUTPUT_DIR) {
    Remove-Item -Recurse -Force $OUTPUT_DIR
}

New-Item -ItemType Directory -Path $OUTPUT_DIR -Force | Out-Null
New-Item -ItemType Directory -Path (Join-Path $OUTPUT_DIR "backend\app") -Force | Out-Null
New-Item -ItemType Directory -Path (Join-Path $OUTPUT_DIR "backend\alembic\versions") -Force | Out-Null
New-Item -ItemType Directory -Path (Join-Path $OUTPUT_DIR "backend\uploads") -Force | Out-Null
New-Item -ItemType Directory -Path (Join-Path $OUTPUT_DIR "frontend") -Force | Out-Null
New-Item -ItemType Directory -Path (Join-Path $OUTPUT_DIR "frontend\src") -Force | Out-Null

# ---- 后端 ----
Copy-Item -Recurse (Join-Path $ROOT_DIR "backend\app\*") (Join-Path $OUTPUT_DIR "backend\app\")

Copy-Item -Recurse (Join-Path $ROOT_DIR "backend\alembic\versions\*") (Join-Path $OUTPUT_DIR "backend\alembic\versions\")
Copy-Item (Join-Path $ROOT_DIR "backend\alembic\env.py") (Join-Path $OUTPUT_DIR "backend\alembic\")
Copy-Item (Join-Path $ROOT_DIR "backend\alembic\script.py.mako") (Join-Path $OUTPUT_DIR "backend\alembic\")

Copy-Item (Join-Path $ROOT_DIR "backend\Dockerfile") (Join-Path $OUTPUT_DIR "backend\")
Copy-Item (Join-Path $ROOT_DIR "backend\.dockerignore") (Join-Path $OUTPUT_DIR "backend\")
Copy-Item (Join-Path $ROOT_DIR "backend\requirements.txt") (Join-Path $OUTPUT_DIR "backend\")
Copy-Item (Join-Path $ROOT_DIR "backend\alembic.ini") (Join-Path $OUTPUT_DIR "backend\")
Copy-Item (Join-Path $ROOT_DIR "backend\.env") (Join-Path $OUTPUT_DIR "backend\")
Copy-Item (Join-Path $ROOT_DIR "backend\.env.example") (Join-Path $OUTPUT_DIR "backend\")
Copy-Item (Join-Path $ROOT_DIR "backend\pyproject.toml") (Join-Path $OUTPUT_DIR "backend\")

Get-ChildItem -Path (Join-Path $OUTPUT_DIR "backend") -Directory -Recurse -Filter "__pycache__" | Remove-Item -Recurse -Force

# ---- 前端（Docker多阶段构建，需要全部源码）----
Copy-Item (Join-Path $ROOT_DIR "frontend\package.json") (Join-Path $OUTPUT_DIR "frontend\")
Copy-Item (Join-Path $ROOT_DIR "frontend\package-lock.json") (Join-Path $OUTPUT_DIR "frontend\")
Copy-Item (Join-Path $ROOT_DIR "frontend\index.html") (Join-Path $OUTPUT_DIR "frontend\")
Copy-Item -Recurse (Join-Path $ROOT_DIR "frontend\src\*") (Join-Path $OUTPUT_DIR "frontend\src\")
Copy-Item -Recurse (Join-Path $ROOT_DIR "frontend\public") (Join-Path $OUTPUT_DIR "frontend\public") -ErrorAction SilentlyContinue
Copy-Item (Join-Path $ROOT_DIR "frontend\tsconfig.json") (Join-Path $OUTPUT_DIR "frontend\") -ErrorAction SilentlyContinue
Copy-Item (Join-Path $ROOT_DIR "frontend\vite.config.ts") (Join-Path $OUTPUT_DIR "frontend\")
Copy-Item (Join-Path $ROOT_DIR "frontend\Dockerfile") (Join-Path $OUTPUT_DIR "frontend\")
Copy-Item (Join-Path $ROOT_DIR "frontend\.dockerignore") (Join-Path $OUTPUT_DIR "frontend\")

# ---- 根目录 ----
Copy-Item (Join-Path $ROOT_DIR "docker-compose.yml") $OUTPUT_DIR
Copy-Item (Join-Path $ROOT_DIR ".env.example") $OUTPUT_DIR

Write-Host "  - 完成"
Write-Host ""

# ---- 2. 打包 ----
Write-Host "[2/2] 打包部署包..."
if (Test-Path $ZIP_PATH) {
    Remove-Item -Force $ZIP_PATH
}
Compress-Archive -Path "$OUTPUT_DIR\*" -DestinationPath $ZIP_PATH -Force
Write-Host "  - 完成"
Write-Host ""

Write-Host "========================================" -ForegroundColor Green
Write-Host " 部署包已生成：" -ForegroundColor Green
Write-Host "   $ZIP_PATH" -ForegroundColor Green
Write-Host ""
Write-Host " 部署目录：" -ForegroundColor Green
Write-Host "   $OUTPUT_DIR" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green
Write-Host ""

Write-Host "上传 deploy.zip 到服务器后执行：" -ForegroundColor Cyan
Write-Host "  unzip deploy.zip -d /opt/question-bank" -ForegroundColor Cyan
Write-Host "  cd /opt/question-bank" -ForegroundColor Cyan
Write-Host "  docker compose up -d" -ForegroundColor Cyan
Write-Host ""

Read-Host "按回车退出"
