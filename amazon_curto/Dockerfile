# Contêiner do link curto da Amazon no servidor (13/12/2026). Monta: docker build -t suzuki-amazon-curto:1 amazon_curto/
FROM python:3.12-slim-bookworm
ENV PLAYWRIGHT_BROWSERS_PATH=/ms-playwright
RUN apt-get update && apt-get install -y --no-install-recommends libatomic1 \
 && pip install --no-cache-dir playwright==1.65.3 \
 && python -m playwright install --with-deps chromium \
 && chmod -R a+rX /ms-playwright \
 && rm -rf /var/lib/apt/lists/*
WORKDIR /dados
