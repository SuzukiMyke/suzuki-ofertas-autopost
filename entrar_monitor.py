"""Login da conta do monitor de canais (uma vez só, no servidor, com o dono presente).

Uso:  cd ~/suzuki-ofertas-autopost && .venv/bin/python entrar_monitor.py
Pede o número da conta do monitor, o código que o Telegram manda para ela e a senha da verificação em duas etapas.
Quem digita é o dono, no terminal; nada disso fica no código, no git ou no log. A sessão fica em ~/.suzuki-monitor.session
(permissão 600). Depois confere os canais de monitor_canais.json e diz se a conta consegue ler cada um.
"""
import os

import monitor
from ofertas import encaminhar


def main():
    monitor.carregar_env()
    if not (os.environ.get("TG_API_ID") and os.environ.get("TG_API_HASH")):
        print("Faltam TG_API_ID e TG_API_HASH no ~/.suzuki.env (pegue em my.telegram.org com a conta do monitor).")
        return
    from telethon.sync import TelegramClient
    with TelegramClient(str(monitor.SESSAO), int(os.environ["TG_API_ID"]), os.environ["TG_API_HASH"]) as cliente:
        eu = cliente.get_me()
        print(f"\nLogado como: {eu.first_name} (conta do monitor)")
        canais = encaminhar._config_monitor()["canais"]
        if not canais:
            print("Nenhum canal em monitor_canais.json ainda.")
        for c in canais:
            try:
                print("  ok:", cliente.get_entity(c).title)
            except Exception as e:
                print(f"  NÃO consegui ler {c} ({type(e).__name__}): confira o nome e se a conta entrou no canal")
    monitor.SESSAO.with_suffix(".session").chmod(0o600)
    print("\nPronto. Reinicie o serviço: sudo systemctl restart suzuki-autopost")


if __name__ == "__main__":
    main()
