#!/usr/bin/env bash
set -euo pipefail
PROJECT_DIR="$HOME/localseo-ai"
if [ -e "$PROJECT_DIR" ]; then
  echo "ERROR: $PROJECT_DIR already exists; refusing to overwrite."
  exit 1
fi
mkdir -p "$PROJECT_DIR"/{docs,scripts}
cp -R "$(dirname "$0")/../docs/." "$PROJECT_DIR/docs/"
cp "$(dirname "$0")/../README.md" "$PROJECT_DIR/README.md"
cat > "$PROJECT_DIR/.gitignore" <<'EOF'
.env
.env.*
!.env.example
.venv/
__pycache__/
*.py[cod]
node_modules/
dist/
build/
coverage/
*.log
EOF
cat > "$PROJECT_DIR/.env.example" <<'EOF'
APP_ENV=local
APP_NAME=LocalSEO AI
APP_URL=http://localhost:5173
API_URL=http://localhost:8000
DATABASE_URL=postgresql+psycopg://localseo:change_me@localhost:5432/localseo_ai
REDIS_URL=redis://localhost:6379/0
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=qwen3:4b
CLOUD_AI_PROVIDER=
CLOUD_AI_API_KEY=
GOOGLE_CLIENT_ID=
GOOGLE_CLIENT_SECRET=
GOOGLE_REDIRECT_URI=http://localhost:8000/api/v1/google/callback
EOF
cd "$PROJECT_DIR"
git init
git branch -M main
git add README.md docs .gitignore .env.example
git commit -m "chore: establish LocalSEO AI Phase 0 foundation"
echo "Created $PROJECT_DIR"
