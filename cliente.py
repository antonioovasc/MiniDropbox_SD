import socket
import os

HOST_PRINCIPAL = "127.0.0.1"
PORTA_PRINCIPAL = 5000

HOST_REPLICA = "127.0.0.1"
PORTA_REPLICA = 6000

PASTA_DOWNLOADS = "downloads"

os.makedirs(PASTA_DOWNLOADS, exist_ok=True)


def conectar(host, porta):
    conexao = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    conexao.settimeout(5)
    conexao.connect((host, porta))
    return conexao


def conectar_principal():
    return conectar(HOST_PRINCIPAL, PORTA_PRINCIPAL)


def conectar_replica():
    return conectar(HOST_REPLICA, PORTA_REPLICA)


def upload():
    try:
        cliente = conectar_principal()
    except Exception:
        print("Servidor principal indisponível. Upload não permitido pela réplica.")
        return

    caminho = input("Digite o caminho do arquivo: ")

    if not os.path.exists(caminho):
        print("Arquivo não encontrado.")
        cliente.close()
        return

    nome_arquivo = os.path.basename(caminho)
    tamanho = os.path.getsize(caminho)

    cliente.sendall(f"UPLOAD {nome_arquivo}".encode())
    cliente.sendall(str(tamanho).encode())
    cliente.recv(1024)

    with open(caminho, "rb") as arquivo:
        while True:
            dados = arquivo.read(4096)
            if not dados:
                break
            cliente.sendall(dados)

    resposta = cliente.recv(1024).decode()
    print(f"Resposta do servidor: {resposta}")

    cliente.close()


def listar():
    origem = "principal"

    try:
        cliente = conectar_principal()
    except Exception:
        print("Servidor principal indisponível. Tentando listar pela réplica...")
        try:
            cliente = conectar_replica()
            origem = "réplica"
        except Exception:
            print("Servidor principal e réplica indisponíveis.")
            return

    cliente.sendall(b"LISTAR")
    resposta = cliente.recv(4096).decode()

    print(f"\nArquivos disponíveis no servidor {origem}:")
    print(resposta)

    cliente.close()


def receber_arquivo(conexao, nome_arquivo, origem):
    resposta = conexao.recv(1024).decode()

    if resposta == "ARQUIVO_NAO_ENCONTRADO":
        print(f"Arquivo não encontrado no servidor {origem}.")
        return

    tamanho = int(resposta)
    conexao.sendall(b"OK")

    caminho = os.path.join(PASTA_DOWNLOADS, nome_arquivo)

    recebidos = 0
    with open(caminho, "wb") as arquivo:
        while recebidos < tamanho:
            dados = conexao.recv(4096)
            if not dados:
                break
            arquivo.write(dados)
            recebidos += len(dados)

    print(f"Arquivo baixado com sucesso pela {origem} em: {caminho}")


def download():
    nome_arquivo = input("Digite o nome do arquivo para baixar: ")

    try:
        cliente = conectar_principal()
        cliente.sendall(f"DOWNLOAD {nome_arquivo}".encode())
        receber_arquivo(cliente, nome_arquivo, "principal")
        cliente.close()
        return

    except Exception:
        print("Servidor principal indisponível. Tentando baixar pela réplica...")

    try:
        cliente = conectar_replica()
        cliente.sendall(f"DOWNLOAD {nome_arquivo}".encode())
        receber_arquivo(cliente, nome_arquivo, "réplica")
        cliente.close()

    except Exception:
        print("Servidor principal e réplica indisponíveis. Não foi possível baixar o arquivo.")


def status_sistema():
    print("\n===== STATUS DO SISTEMA =====")

    try:
        principal = conectar_principal()
        print("Servidor Principal: ONLINE")
        principal.close()
    except Exception:
        print("Servidor Principal: OFFLINE")

    try:
        replica = conectar_replica()
        replica.sendall(b"PING")
        resposta = replica.recv(1024).decode()

        if resposta == "PONG":
            print("Servidor Réplica: ONLINE")
        else:
            print("Servidor Réplica: INDEFINIDO")

        replica.close()
    except Exception:
        print("Servidor Réplica: OFFLINE")


def menu():
    while True:
        print("\n===== MINI DROPBOX DISTRIBUÍDO =====")
        print("1 - Enviar arquivo")
        print("2 - Listar arquivos")
        print("3 - Baixar arquivo")
        print("4 - Status do sistema")
        print("5 - Sair")

        opcao = input("Escolha uma opção: ")

        if opcao == "1":
            upload()
        elif opcao == "2":
            listar()
        elif opcao == "3":
            download()
        elif opcao == "4":
            status_sistema()
        elif opcao == "5":
            print("Encerrando cliente.")
            break
        else:
            print("Opção inválida.")


if __name__ == "__main__":
    menu()