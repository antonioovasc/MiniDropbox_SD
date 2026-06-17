# Mini Dropbox Distribuído com Replicação, Heartbeat e Failover

## Disciplina
Sistemas Distribuídos

## Curso
Ciência da Computação

## Instituição
Instituto Federal de Educação, Ciência e Tecnologia do Ceará (IFCE) – Campus Maracanaú

## Professor
Corneli Gomes Furtado Junior

## Aluno
Antonio Aldeni Alves Vasconcelos Filho

---

# Objetivo

Desenvolver um sistema distribuído de armazenamento de arquivos inspirado em serviços como Dropbox e Google Drive.

O sistema utiliza uma arquitetura cliente-servidor composta por um servidor principal e um servidor réplica. Os arquivos enviados ao servidor principal são automaticamente replicados para o servidor secundário, aumentando a disponibilidade dos dados.

Além disso, foram implementados mecanismos de heartbeat, logs e failover para monitoramento e tolerância a falhas.

---

# Conceitos Utilizados

- Comunicação entre processos (Sockets TCP)
- Arquitetura Cliente-Servidor
- Replicação de Dados
- Heartbeat
- Tolerância a Falhas
- Failover
- Concorrência com Threads

---

# Arquitetura

```text
Cliente
   ↓
Servidor Principal
   ↓
Servidor Réplica
```

Fluxo de funcionamento:

1. O cliente realiza upload de um arquivo.
2. O servidor principal recebe e armazena o arquivo.
3. O arquivo é replicado automaticamente para o servidor réplica.
4. O servidor principal monitora a réplica através do heartbeat.
5. Em caso de falha do principal, o cliente pode utilizar a réplica para acessar os arquivos.

---

# Estrutura do Projeto

```text
MiniDropbox_SD
│
├── cliente.py
├── servidor_principal.py
├── servidor_replica.py
├── README.md
│
├── arquivos_principal/
├── arquivos_replica/
├── downloads/
└── logs/
```

---

# Funcionalidades

- Upload de arquivos
- Download de arquivos
- Listagem de arquivos
- Replicação automática
- Heartbeat
- Failover
- Logs de operação

---

# Tecnologias Utilizadas

- Python 3
- Socket TCP
- Threads
- Visual Studio Code
- Git
- GitHub

---

# Como Executar

### 1. Iniciar o Servidor Réplica

```bash
python servidor_replica.py
```

### 2. Iniciar o Servidor Principal

```bash
python servidor_principal.py
```

### 3. Iniciar o Cliente

```bash
python cliente.py
```

---

# Menu do Cliente

```text
1 - Enviar arquivo
2 - Listar arquivos
3 - Baixar arquivo
4 - Status do sistema
5 - Sair
```

---

# Testes Realizados

## Replicação

Após o upload, o arquivo é armazenado em:

```text
arquivos_principal/
arquivos_replica/
```

## Heartbeat

O servidor principal monitora continuamente a disponibilidade da réplica.

Exemplo:

```text
Heartbeat: réplica online.
Heartbeat: réplica offline ou indisponível.
```

## Failover

Caso o servidor principal fique indisponível, o cliente tenta acessar automaticamente a réplica.

Exemplo:

```text
Servidor principal indisponível.
Tentando acessar a réplica...
Arquivo baixado com sucesso pela réplica.
```

---

# Conclusão

O projeto permitiu aplicar conceitos fundamentais de Sistemas Distribuídos, como comunicação entre processos, replicação de dados, heartbeat, tolerância a falhas e failover.

A solução desenvolvida demonstra como mecanismos de redundância podem aumentar a disponibilidade e a confiabilidade de sistemas distribuídos.
