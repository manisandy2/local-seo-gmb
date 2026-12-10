# Phase 0 setup commands — WSL Ubuntu

1. Check prerequisites:

```bash
git --version
docker --version
docker compose version
```

Docker Desktop must be installed on Windows with WSL 2 integration enabled for your Ubuntu distribution.

2. Extract the ZIP in Windows or WSL. If downloaded to Windows Downloads:

```bash
mkdir -p ~/Downloads/localseo-ai-phase0
cd ~/Downloads/localseo-ai-phase0
unzip /mnt/c/Users/<WINDOWS_USER>/Downloads/localseo_ai_phase0_docs.zip
```

Replace `<WINDOWS_USER>` with your Windows profile directory.

3. Bootstrap (run from the extracted `localseo_ai_phase0` folder):

```bash
bash scripts/bootstrap_phase0.sh
cd ~/localseo-ai
```

The script stops if `~/localseo-ai` already exists, to protect existing files.

4. Validate:

```bash
pwd
find . -maxdepth 2 -type f | sort
git status
git log -1 --oneline
test -f docs/02_PRODUCT_REQUIREMENTS.md && echo "PRD exists"
test -f docs/03_TECHNICAL_ARCHITECTURE.md && echo "Architecture exists"
git check-ignore .env
```

Expected: project path is `~/localseo-ai`, docs exist, one initial commit exists, and `.env` is ignored.

5. Optional local checks:

```bash
docker info
curl -sS http://127.0.0.1:11434/api/version
```

Do not start application containers in Phase 0; application code and Compose services arrive in later phases. Never commit real credentials.
