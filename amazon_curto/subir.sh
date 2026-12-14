#!/usr/bin/env bash
# Sobe (ou recria) o serviço do link curto da Amazon no servidor. Dados em ~/.suzuki-amazon-srv (perfil com o login, token.txt
# e a cópia do pc/amazon_curto_pc.py). Só escuta em 127.0.0.1: nada fica aberto para a rede.
# Login novo: no PC, `python pc/amazon_curto_pc.py login` e depois `exportar login.json`; copie para ~/.suzuki-amazon-srv/ e rode
# `docker run --rm ... python /dados/amazon_curto_pc.py importar /dados/login.json` (mesmas opções abaixo, sem -d/-p); apague o login.json.
set -eu
D=~/.suzuki-amazon-srv
cp "$(dirname "$0")/../pc/amazon_curto_pc.py" "$D/amazon_curto_pc.py"
docker rm -f suzuki-amazon-curto >/dev/null 2>&1 || true
docker run -d --name suzuki-amazon-curto --restart unless-stopped -u "$(id -u):$(id -g)" \
  -e HOME=/tmp -e TZ='<-03>3' -e AMAZON_PC_CANAL= -e AMAZON_PC_PERFIL=/dados/perfil -e AMAZON_PC_PERMITIR= -e PYTHONUNBUFFERED=1 \
  -p 127.0.0.1:8765:8765 -v "$D":/dados --ipc=host --memory 1g \
  suzuki-amazon-curto:1 python /dados/amazon_curto_pc.py servir
