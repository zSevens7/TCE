# DOESC - Bot Extrator TCE-SC 🤖📄

Uma ferramenta de automação e web scraping desenvolvida em Python para extrair, processar e validar dados de publicações do Diário Oficial do Tribunal de Contas do Estado de Santa Catarina (TCE-SC).

O objetivo principal deste robô é varrer uma base de dados pré-existente, cruzar informações com o portal do TCE-SC e extrair ocorrências de termos específicos (como "VPNI" e "Paridade") diretamente dos documentos oficiais, gerando uma base de dados enriquecida.

## 🚀 Desafios Técnicos e Soluções

* **Evasão e Gestão de CAPTCHA:** O portal do TCE-SC utiliza o reCAPTCHA do Google. Para evitar o banimento do IP por requisições em massa, o script foi arquitetado com pausas estratégicas. Quando a intervenção humana é estritamente necessária, o sistema emite um alerta sonoro (bips), pausa a execução e aguarda a resolução manual antes de retomar o trabalho do ponto exato onde parou.
* **Processamento de PDFs em Alta Performance:** Em vez de realizar o download físico dos arquivos do Diário Oficial para o disco local, o robô utiliza a biblioteca **PyMuPDF**. O script intercepta o PDF na rede e processa o texto diretamente na memória RAM, encontrando as palavras-chave alvo em milissegundos, o que compensa o tempo gasto com as validações de segurança do site.
* **Resiliência e Salvamento Contínuo:** O sistema foi projetado para não perder dados. Se a execução for interrompida (via `Ctrl + C`), o progresso atual é salvo imediatamente na planilha. Na próxima execução, o robô lê a base de dados e continua o processamento de onde parou.

## 🛠️ Tecnologias Utilizadas

* **Python** (Linguagem principal)
* **PyMuPDF / fitz** (Extração de texto de PDFs em memória)
* **[Inserir bibliotecas adicionais aqui, ex: Selenium, Requests, Pandas, openpyxl]**

## ⚙️ Como Executar

Este projeto foi empacotado para facilitar a execução em ambientes Windows via arquivo Batch (`.bat`), automatizando a instalação de dependências.

1. Clone o repositório.
2. Certifique-se de ter o Python instalado (com a opção *Add Python to PATH* marcada).
3. Execute o arquivo `executar.bat`.
4. O script instalará automaticamente as dependências do `requirements.txt` e iniciará o bot.

### ⚠️ Avisos de Operação

* **Áudio Ativado:** Mantenha o volume do sistema ligado. O robô emitirá 4 bips sonoros quando encontrar um CAPTCHA que exige resolução manual no navegador. Após resolver, pressione `ENTER` no terminal para continuar.
* **Bloqueio de Arquivos:** A planilha de saída de dados (`professores_enriquecidos.xlsx`) não deve estar aberta durante a execução do robô para evitar erros de permissão de escrita do Windows.

---
*Desenvolvido por Gabriel*