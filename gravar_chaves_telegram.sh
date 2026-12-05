#!/usr/bin/env bash
# Grava TG_API_ID e TG_API_HASH (my.telegram.org) no ~/.suzuki.env do servidor. Quem digita é o dono; nada fica no histórico nem na tela.
read -rs -p "api_id (so numeros): " A; echo
read -rs -p "api_hash: " H; echo
case "$A" in ''|*[!0-9]*) echo "api_id invalido (tem que ser so numeros). Nada foi gravado."; exit 1;; esac
[ "${#H}" -ge 20 ] || { echo "api_hash curto demais. Nada foi gravado."; exit 1; }
sed -i '/^TG_API_ID=/d;/^TG_API_HASH=/d' ~/.suzuki.env
printf 'TG_API_ID="%s"\nTG_API_HASH="%s"\n' "$A" "$H" >> ~/.suzuki.env
unset A H
echo "ok: chaves gravadas ($(grep -c '^TG_API_' ~/.suzuki.env) linhas)"
