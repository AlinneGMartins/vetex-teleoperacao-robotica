# 💻 Código-Fonte — Sistema Vetex

Esta pasta contém os scripts em **Python**, a interface web e os arquivos de automação responsáveis pelo rastreamento óptico, controle da mão robótica **InMoov** e geração de relatórios técnicos.

## 📁 Estrutura e Arquivos

* **`mao.py`**: Módulo principal de visão computacional e biomecânica. Realiza a captura via webcam (**OpenCV**), detecção dos 21 pontos articulares da mão (**MediaPipe**), cálculo angular 3D, estabilização com **Filtro de Kalman** e rotina de segurança **Watchdog**.
* **`server.py`**: Servidor local responsável pela integração entre o processamento de visão computacional, a interface web e a comunicação serial com o hardware.
* **`index.html`**: Interface web de apresentação e visualização do sistema Vetex.
* **`INICIAR_INMOOV.bat` & `PARAR_INMOOV.bat`**: Scripts de automação em lote (Windows) para inicialização e encerramento rápido e seguro dos processos do sistema e da comunicação com o robô.
* **`build_full_report.py`, `generate_pdf.py` & `generate_report_pdf.py`**: Scripts auxiliares em Python para geração automatizada de relatórios e exportação da documentação técnica em PDF.
* **`requirements.txt`**: Lista de dependências e bibliotecas Python necessárias para executar o projeto.

---

## ▶️ Como Executar o Projeto

1. **Instale as dependências:**
   ```bash
   pip install -r requirements.txt
