<div align="center">
  <img src="logo-vetex.png.png" alt="Logo Vetex — Tecnologia que Conecta" width="420"/>
  <h1>VETEX — Teleoperação Robótica por Visão Computacional</h1>
  <p><strong>A inteligência por trás do movimento: controle sem contato de mãos robóticas em tempo real.</strong></p>

  ![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
  ![OpenCV](https://img.shields.io/badge/OpenCV-5C3EE8?style=for-the-badge&logo=opencv&logoColor=white)
  ![MediaPipe](https://img.shields.io/badge/MediaPipe-0097A7?style=for-the-badge&logo=google&logoColor=white)
  ![Arduino](https://img.shields.io/badge/Arduino_Nano-00979D?style=for-the-badge&logo=arduino&logoColor=white)
  ![HTML5](https://img.shields.io/badge/HTML5-E34F26?style=for-the-badge&logo=html5&logoColor=white)
  ![CSS3](https://img.shields.io/badge/CSS3-1572B6?style=for-the-badge&logo=css3&logoColor=white)
  ![JavaScript](https://img.shields.io/badge/JavaScript-F7DF1E?style=for-the-badge&logo=javascript&logoColor=black)
</div>

---

## 📌 Visão Geral do Projeto

O **Vetex** é um sistema de teleoperação robótica sem contato desenvolvido como Projeto de Conclusão de Curso (TCC) no curso Técnico em Desenvolvimento de Sistemas do **SENAI Roberto Simonsen** (2025–2026).

A solução substitui luvas hápticas convencionais — que podem ultrapassar **R$ 200.000,00** por par e exigem ajustes ergonômicos individuais, higienização constante e manutenção complexa — por uma **webcam comum (~R$ 250,00)** integrada a um pipeline de visão computacional, modelagem biomecânica e controle embarcado, gerando uma **economia estimada superior a 99%** no hardware de captura.

---

## ⚙️ Arquitetura e Fluxo de Funcionamento

O software processa o vídeo em tempo real e converte gestos humanos em comandos físicos seguindo 6 etapas:

1. **Captura Óptica sem Contato:** Leitura contínua de frames via webcam convencional utilizando **OpenCV**, sem sensores presos à mão do operador.
2. **Rastreamento de Articulações (3D):** Detecção de **21 pontos anatômicos (landmarks)** da mão em três dimensões com **MediaPipe**.
3. **Modelagem Biomecânica:** Cálculo geométrico dos ângulos de flexão e extensão de cada dedo.
4. **Estabilização (Filtro de Kalman):** Filtragem preditiva para reduzir ruídos ópticos e oscilações (*jitter*), garantindo movimentos fluidos.
5. **Segurança Operacional (Watchdog):** Rotina de supervisão ativa que monitora falhas de rastreamento e aciona respostas controladas para proteger os atuadores contra movimentos bruscos.
6. **Comunicação Serial & Atuação:** Envio dos ângulos convertidos em comandos digitais via comunicação serial para um **Arduino Nano**, que aciona os servomotores da mão robótica **InMoov**.

---

## 📊 Resultados dos Testes de Bancada

Nos testes experimentais realizados com o protótipo da mão robótica **InMoov**, foram validados três movimentos fundamentais (**abertura total**, **fechamento** e **movimento de pinça** entre polegar e indicador):

| Métrica Avaliada | Resultado Obtido |
| :--- | :--- |
| **Latência Média (Atraso de Resposta)** | **32,4 ms** |
| **Economia no Hardware de Captura** | **> 99%** (Webcam vs. Luva Háptica) |
| **Movimentos Validados em Bancada** | Abertura, Fechamento e Pinça |
| **Proteção de Hardware** | Rotina **Watchdog** integrada |

---

## 🛠️ Stack Tecnológica

* **Visão Computacional & Processamento:** Python, OpenCV, MediaPipe, NumPy, Filtro de Kalman
* **Sistemas Embarcados & Hardware:** Arduino Nano (Comunicação Serial), Servomotores, Protótipo Mão Robótica InMoov
* **Website Institucional:** HTML5, CSS3, JavaScript

---

## 👩‍💻 Minha Contribuição no Projeto

* **Documentação Técnica Completa:** Elaboração da monografia, levantamento de requisitos funcionais e não funcionais, diagramas de arquitetura, especificações de hardware/software e manuais operacionais.
* **Desenvolvimento & Testes:** Apoio na implementação do pipeline de visão computacional em **Python**, validação dos testes de bancada (latência e movimentos) e estruturação do portal web (**HTML, CSS e JavaScript**).

---

## 📂 Estrutura do Repositório

```text
vetex-teleoperacao-robotica/
├── docs/              # Documentação técnica, especificações e apresentação do TCC
├── src/               # Código-fonte em Python (rastreamento, Kalman, Watchdog e serial)
├── logo-vetex.png     # Identidade visual oficial do projeto
└── README.md          # Apresentação técnica do repositório
