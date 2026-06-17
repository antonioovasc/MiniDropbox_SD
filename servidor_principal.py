import socket
import threading
import os
import time
from datetime import datetime

HOST = "127.0.0.1"
PORTA = 5000

HOST_REPLICA = "127.0.0.1"
PORTA_REPLICA = 6000

PASTA_PRINCIPAL = "arquivos_principal"
PASTA_LOGS = "logs"

os.makedirs(PASTA_PRINCIPAL, exist_ok=True)
os.makedirs(PASTA_LOGS, exist_ok=True)


def registrar_log(mensagem):
    data_hora = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
    linha = f"[{data_hora}] {mensagem}"
    print(linha)

    with open(os.path.join(PASTA_LOGS, "principal.log"), "a", encoding="utf-8") as log:
        log.write(linha + "\n")


def verificar_replica():
    while True:
        try:
            conexao = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            conexao.settimeout(3)
            conexao.connect((HOST_REPLICA, PORTA_REPLICA))
            conexao.sendall(b"PING")

            resposta = conexao.recv(1024).decode()

            if resposta == "PONG":
                registrar_log("Heartbeat: réplica online.")

            conexao.close()

        except Exception:
            registrar_log("Heartbeat: réplica offline ou indisponível.")

        time.sleep(5)


def replicar_arquivo(nome_arquivo):
    caminho = os.path.join(PASTA_PRINCIPAL, nome_arquivo)

    try:
        replica = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        replica.connect((HOST_REPLICA, PORTA_REPLICA))

        replica.sendall(b"REPLICAR")
        replica.recv(1024)

        replica.sendall(nome_arquivo.encode())
        replica.recv(1024)

        tamanho = os.path.getsize(caminho)
        replica.sendall(str(tamanho).encode())
        replica.recv(1024)

        with open(caminho, "rb") as arquivo:
            while True:
                dados = arquivo.read(4096)
                if not dados:
                    break
                replica.sendall(dados)

        resposta = replica.recv(1024).decode()
        replica.close()

        registrar_log(f"{resposta}: {nome_arquivo}")
        return True

    except Exception as erro:
        registrar_log(f"Falha ao replicar arquivo {nome_arquivo}: {erro}")
        return False


def receber_upload(conexao, nome_arquivo):
    tamanho = int(conexao.recv(1024).decode())
    conexao.sendall(b"OK_TAMANHO")

    caminho = os.path.join(PASTA_PRINCIPAL, nome_arquivo)

    recebidos = 0
    with open(caminho, "wb") as arquivo:
        while recebidos < tamanho:
            dados = conexao.recv(4096)
            if not dados:
                break
            arquivo.write(dados)
            recebidos += len(dados)

    registrar_log(f"Upload recebido: {nome_arquivo}")

    replicado = replicar_arquivo(nome_arquivo)

    if replicado:
        conexao.sendall(b"UPLOAD_E_REPLICACAO_CONCLUIDOS")
    else:
        conexao.sendall(b"UPLOAD_CONCLUIDO_MAS_REPLICA_FALHOU")


def listar_arquivos(conexao):
    arquivos = os.listdir(PASTA_PRINCIPAL)

    if not arquivos:
        resposta = "Nenhum arquivo no servidor principal."
    else:
        resposta = "\n".join(arquivos)

    registrar_log("Cliente solicitou listagem de arquivos.")
    conexao.sendall(resposta.encode())


def enviar_download(conexao, nome_arquivo):
    caminho = os.path.join(PASTA_PRINCIPAL, nome_arquivo)

    if not os.path.exists(caminho):
        conexao.sendall(b"ARQUIVO_NAO_ENCONTRADO")
        registrar_log(f"Tentativa de download de arquivo inexistente: {nome_arquivo}")
        return

    tamanho = os.path.getsize(caminho)
    conexao.sendall(str(tamanho).encode())
    conexao.recv(1024)

    with open(caminho, "rb") as arquivo:
        while True:
            dados = arquivo.read(4096)
            if not dados:
                break
            conexao.sendall(dados)

    registrar_log(f"Download enviado: {nome_arquivo}")


def atender_cliente(conexao, endereco):
    registrar_log(f"Cliente conectado: {endereco}")

    try:
        while True:
            mensagem = conexao.recv(1024).decode()

            if not mensagem:
                break

            partes = mensagem.split(" ", 1)
            comando = partes[0].upper()

            if comando == "UPLOAD":
                nome_arquivo = partes[1]
                receber_upload(conexao, nome_arquivo)

            elif comando == "LISTAR":
                listar_arquivos(conexao)

            elif comando == "DOWNLOAD":
                nome_arquivo = partes[1]
                enviar_download(conexao, nome_arquivo)

            elif comando == "SAIR":
                break

            else:
                conexao.sendall(b"COMANDO_INVALIDO")

    except Exception as erro:
        registrar_log(f"Erro com cliente {endereco}: {erro}")

    finally:
        conexao.close()
        registrar_log(f"Cliente desconectado: {endereco}")


def iniciar_servidor():
    servidor = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    servidor.bind((HOST, PORTA))
    servidor.listen()

    registrar_log(f"Servidor principal iniciado em {HOST}:{PORTA}")

    thread_heartbeat = threading.Thread(target=verificar_replica, daemon=True)
    thread_heartbeat.start()

    while True:
        conexao, endereco = servidor.accept()
        thread = threading.Thread(target=atender_cliente, args=(conexao, endereco))
        thread.start()


if __name__ == "__main__":
    iniciar_servidor()