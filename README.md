# Automação do Desafio RPA - Havan

Este projeto automatiza o preenchimento do formulário no site [RPA Challenge](https://rpachallenge.com/) utilizando o framework BotCity, conforme especificações do Desafio Técnico Havan.

## Descrição
O script realiza as seguintes etapas:
1. Acessa o site `https://rpachallenge.com/` e baixa o arquivo `challenge.xlsx`.
2. Clica no botão "Start" para iniciar o desafio.
3. Lê os dados do arquivo Excel e preenche o formulário dinamicamente.
4. Registra logs de eventos (nível INFO) e erros, salvando capturas de tela em caso de falha no diretório `log_erro/`.
5. Executa em modo headless (sem interface gráfica).
6. Remove arquivos temporários (ex: `downloads_temp/`) após a execução.

## Requisitos
- Python 3.8 ou superior
- Google Chrome instalado
- ChromeDriver compatível com a versão do Chrome (baixe em https://chromedriver.chromium.org/)
- Dependências listadas em `requirements.txt`

## Instalação
1. Clone o repositório:
   ```bash
   git clone https://github.com/Gustavo-dev01/DesafioTecnicoHavan01.git
   cd DesafioTecnicoHavan01# Adiciona comentário para teste
