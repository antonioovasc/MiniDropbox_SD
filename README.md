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

Este projeto implementa um sistema distribuído de armazenamento de arquivos inspirado em serviços como Dropbox, Google Drive e OneDrive.

O sistema é composto por um cliente, um servidor principal e um servidor réplica. Os arquivos enviados ao servidor principal são automaticamente replicados para o servidor secundário, garantindo maior disponibilidade dos dados.

Além disso, o sistema implementa mecanismos de heartbeat para monitoramento dos servidores, geração de logs para auditoria das operações e failover para recuperação em caso de falha do servidor principal.

---

# Motivação e Contextualização

O armazenamento de arquivos é uma necessidade presente em praticamente todos os sistemas modernos. Entretanto, em arquiteturas centralizadas, a indisponibilidade de um servidor pode causar interrupção completa do serviço.

Para reduzir esse problema, sistemas distribuídos utilizam técnicas como replicação de dados, monitoramento de nós e tolerância a falhas.

Este projeto demonstra a aplicação prática desses conceitos por meio da implementação de um Mini Dropbox Distribuído, capaz de armazenar arquivos, replicá-los automaticamente e manter a disponibilidade dos dados mesmo diante de falhas.

---

# Fundamentação Teórica

## Comunicação entre Processos

A comunicação entre cliente, servidor principal e servidor réplica é realizada utilizando sockets TCP. Essa abordagem permite a troca de mensagens entre processos executados em diferentes nós do sistema distribuído.

## Arquitetura Cliente-Servidor

O sistema segue o modelo cliente-servidor, onde o cliente realiza requisições e os servidores processam as operações solicitadas.

## Replicação de Dados

A replicação consiste em manter cópias dos mesmos dados em diferentes servidores. Sempre que um arquivo é enviado ao servidor principal, uma cópia é automaticamente enviada para o servidor réplica.

## Heartbeat

Heartbeat é um mecanismo utilizado para verificar periodicamente se um nó distribuído permanece ativo. O servidor principal envia mensagens de verificação para a réplica em intervalos regulares.

## Tolerância a Falhas

A tolerância a falhas é obtida por meio da replicação dos arquivos. Caso um dos servidores fique indisponível, os dados continuam armazenados em outro nó do sistema.

## Failover

O failover permite que o cliente utilize automaticamente o servidor réplica quando o servidor principal estiver indisponível, aumentando a disponibilidade do serviço.

---

# Arquitetura da Solução

O sistema é composto por três componentes principais:

- Cliente
- Servidor Principal
- Servidor Réplica

Fluxo de funcionamento:

1. O cliente realiza upload de um arquivo.
2. O servidor principal recebe e armazena o arquivo.
3. O servidor principal replica automaticamente o arquivo para o servidor réplica.
4. O servidor principal monitora continuamente a réplica através do heartbeat.
5. Em caso de falha do servidor principal, o cliente utiliza a réplica para realizar downloads e listagens.

---
