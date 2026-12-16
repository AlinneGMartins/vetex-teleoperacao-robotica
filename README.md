# 🦾 Vetex — Teleoperação Robótica por Visão Computacional

Projeto de Conclusão de Curso (TCC) desenvolvido no curso Técnico em Desenvolvimento de Sistemas do **SENAI Roberto Simonsen** (2025–2026).

## 📌 Sobre o Projeto
O **Vetex** é um sistema de controle sem contato que permite replicar movimentos da mão humana em uma mão robótica (**modelo InMoov**) utilizando apenas uma webcam convencional.

### O Problema
Luvas hápticas tradicionais utilizadas na teleoperação robótica apresentam alto custo de aquisição, exigem ajustes físicos individuais para cada operador, demandam manutenção e higienização constantes e atrasam o uso rápido do equipamento.

### A Solução
Substituição do hardware vestível por um software de visão computacional em **Python** capaz de capturar, estabilizar e traduzir gestos em tempo real para comandos digitais enviados ao robô.

---

## ⚙️ Arquitetura e Funcionamento
1. **Captura Óptica:** Leitura de vídeo em tempo real via webcam utilizando **OpenCV**.
2. **Detecção de Articulação:** Mapeamento de **21 pontos anatômicos (landmarks)** da mão com **MediaPipe**.
3. **Modelagem Biomecânica 3D:** Cálculo dos ângulos de flexão e extensão dos dedos.
4. **Estabilização (Anti-Jitter):** Aplicação de **Filtro de Kalman** para reduzir ruídos e oscilações no rastreamento.
5. **Atuação Robótica:** Conversão dos ângulos em comandos digitais para movimentação da mão robótica **InMoov**.

---

## 🛠️ Tecnologias Utilizadas
* **Core & Visão Computacional:** Python, OpenCV, MediaPipe, NumPy
* **Interface Web Institucional:** HTML5, CSS3, JavaScript
* **Hardware de Testes:** Mão Robótica InMoov (impressão 3D e servomotores)

---

## 👩‍💻 Minha Atuação no Projeto
* Elaboração completa da **documentação técnica** do sistema (levantamento de requisitos, arquitetura, fluxogramas e manuais).
* Apoio no desenvolvimento e nos testes da aplicação de rastreamento em **Python** e na estruturação da página web de apresentação.

---

## 📂 Estrutura do Repositório
* `/docs` — Documentação técnica, especificações e apresentação do TCC.
* `/src` — Códigos-fonte do módulo de visão computacional e envio de comandos.
