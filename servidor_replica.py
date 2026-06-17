import socket
import threading
import os
from datetime import datetime

HOST = "127.0.0.1"
PORTA = 6000
PASTA_REPLICA = "arquivos_replica"
PASTA_LOGS = "logs"

os.makedirs(PASTA_REPLICA, exist_ok=True)
os.makedirs(PASTA_LOGS, exist_ok=True)


def registrar_log(mensagem):
    data_hora = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
    linha = f"[{data_hora}] {mensagem}"
    print(linha)

    with open(os.path.join(PASTA_LOGS, "replica.log"), "a", encoding="utf-8") as log:
        log.write(linha + "\n")


def receber_arquivo(conexao):
    nome_arquivo = conexao.recv(1024).decode()
    conexao.sendall(b"OK_NOME")

    tamanho = int(conexao.recv(1024).decode())
    conexao.sendall(b"OK_TAMANHO")

    caminho = os.path.join(PASTA_REPLICA, nome_arquivo)

    recebidos = 0
    with open(caminho, "wb") as arquivo:
        while recebidos < tamanho:
            dados = conexao.recv(4096)
            if not dados:
                break
            arquivo.write(dados)
            recebidos += len(dados)

    registrar_log(f"Arquivo replicado com sucesso: {nome_arquivo}")
    conexao.sendall(b"REPLICACAO_CONCLUIDA")


def listar_arquivos(conexao):
    arquivos = os.listdir(PASTA_REPLICA)

    if not arquivos:
        resposta = "Nenhum arquivo na réplica."
    else:
        resposta = "\n".join(arquivos)

    registrar_log("Listagem de arquivos solicitada na réplica.")
    conexao.sendall(resposta.encode())


def enviar_download(conexao, nome_arquivo):
    caminho = os.path.join(PASTA_REPLICA, nome_arquivo)

    if not os.path.exists(caminho):
        conexao.sendall(b"ARQUIVO_NAO_ENCONTRADO")
        registrar_log(f"Tentativa de download de arquivo inexistente na réplica: {nome_arquivo}")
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

    registrar_log(f"Download enviado pela réplica: {nome_arquivo}")


def atender_conexao(conexao, endereco):
    try:
        comando_recebido = conexao.recv(1024).decode()

        if not comando_recebido:
            return

        partes = comando_recebido.split(" ", 1)
        comando = partes[0].upper()

        if comando == "PING":
            conexao.sendall(b"PONG")
            registrar_log("Heartbeat recebido do servidor principal.")

        elif comando == "REPLICAR":
            conexao.sendall(b"OK")
            registrar_log(f"Solicitação de replicação recebida de {endereco}.")
            receber_arquivo(conexao)

        elif comando == "LISTAR":
            listar_arquivos(conexao)

        elif comando == "DOWNLOAD":
            if len(partes) < 2:
                conexao.sendall(b"COMANDO_INVALIDO")
                return

            nome_arquivo = partes[1]
            enviar_download(conexao, nome_arquivo)

        else:
            conexao.sendall(b"COMANDO_INVALIDO")

    except Exception as erro:
        registrar_log(f"Erro na réplica: {erro}")

    finally:
        conexao.close()


def iniciar_replica():
    servidor = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    servidor.bind((HOST, PORTA))
    servidor.listen()

    registrar_log(f"Servidor réplica iniciado em {HOST}:{PORTA}")

    while True:
        conexao, endereco = servidor.accept()
        thread = threading.Thread(target=atender_conexao, args=(conexao, endereco))
        thread.start()


if __name__ == "__main__":
    iniciar_replica()