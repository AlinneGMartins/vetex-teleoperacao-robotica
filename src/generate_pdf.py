# -*- coding: utf-8 -*-
"""
Gerador de PDF de Alta Fidelidade para o Estudo de Mercado e ROI:
Luvas de Dados Hápticas vs. Software InMoov Vetex 2.0
"""
import os
import subprocess
import sys

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
HTML_PATH = os.path.join(BASE_DIR, "relatorio_roi_print.html")
PDF_PATH = os.path.join(BASE_DIR, "ESTUDO_MERCADO_ROI_LUVAS_VS_SOFTWARE.pdf")
EDGE_EXE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"

html_content = """<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="UTF-8">
  <title>Estudo de Mercado e Análise de ROI — InMoov Vetex 2.0</title>
  <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&family=JetBrains+Mono:wght@400;600;700&family=Outfit:wght@600;700;800&display=swap');

    @page {
      size: A4;
      margin: 14mm 14mm 14mm 14mm;
    }

    * {
      box-sizing: border-box;
      margin: 0;
      padding: 0;
    }

    body {
      font-family: 'Inter', -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      color: #1e293b;
      background: #ffffff;
      line-height: 1.5;
      font-size: 9.5pt;
    }

    .page-break {
      page-break-after: always;
    }

    /* Header Institucional */
    .doc-header {
      border-bottom: 2px solid #0284c7;
      padding-bottom: 12px;
      margin-bottom: 18px;
      display: flex;
      justify-content: space-between;
      align-items: flex-start;
    }

    .doc-header-left h1 {
      font-family: 'Outfit', sans-serif;
      font-size: 14pt;
      color: #0f172a;
      letter-spacing: -0.02em;
      text-transform: uppercase;
      font-weight: 800;
      margin-bottom: 3px;
    }

    .doc-header-left h2 {
      font-size: 10.5pt;
      color: #0284c7;
      font-weight: 600;
    }

    .doc-header-right {
      text-align: right;
      font-size: 8pt;
      color: #64748b;
      font-family: 'JetBrains Mono', monospace;
    }

    .doc-tag {
      display: inline-block;
      background: #e0f2fe;
      color: #0369a1;
      padding: 2px 7px;
      border-radius: 4px;
      font-size: 7.5pt;
      font-weight: 700;
      text-transform: uppercase;
      margin-bottom: 4px;
    }

    /* KPI Highlights Cards */
    .kpi-grid {
      display: grid;
      grid-template-columns: repeat(4, 1fr);
      gap: 10px;
      margin-bottom: 18px;
    }

    .kpi-card {
      background: #f8fafc;
      border: 1px solid #e2e8f0;
      border-radius: 6px;
      padding: 10px;
      border-left: 4px solid #0284c7;
    }

    .kpi-card.emerald { border-left-color: #059669; }
    .kpi-card.amber { border-left-color: #d97706; }
    .kpi-card.purple { border-left-color: #7c3aed; }

    .kpi-label {
      font-size: 7.5pt;
      color: #64748b;
      text-transform: uppercase;
      font-weight: 700;
      margin-bottom: 4px;
    }

    .kpi-value {
      font-family: 'Outfit', sans-serif;
      font-size: 17pt;
      font-weight: 800;
      color: #0f172a;
      line-height: 1.1;
    }

    .kpi-value.emerald { color: #059669; }
    .kpi-value.cyan { color: #0284c7; }
    .kpi-value.purple { color: #7c3aed; }

    .kpi-sub {
      font-size: 7pt;
      color: #64748b;
      margin-top: 3px;
    }

    /* Seções */
    h2.section-title {
      font-family: 'Outfit', sans-serif;
      font-size: 11pt;
      color: #0f172a;
      border-bottom: 1px solid #cbd5e1;
      padding-bottom: 4px;
      margin: 14px 0 8px 0;
      display: flex;
      align-items: center;
      gap: 6px;
      text-transform: uppercase;
      font-weight: 700;
    }

    h3.subsection-title {
      font-size: 9.5pt;
      color: #0369a1;
      margin: 10px 0 4px 0;
      font-weight: 700;
    }

    p {
      margin-bottom: 8px;
      text-align: justify;
    }

    /* Tabelas */
    table {
      width: 100%;
      border-collapse: collapse;
      margin: 10px 0 14px 0;
      font-size: 8.5pt;
    }

    th, td {
      padding: 6px 8px;
      border: 1px solid #cbd5e1;
      text-align: left;
    }

    th {
      background: #f1f5f9;
      color: #0f172a;
      font-weight: 700;
      text-transform: uppercase;
      font-size: 7.5pt;
      letter-spacing: 0.02em;
    }

    tr:nth-child(even) td {
      background: #f8fafc;
    }

    .text-right { text-align: right; }
    .text-center { text-align: center; }

    .badge-win {
      background: #dcfce7;
      color: #15803d;
      padding: 1px 6px;
      border-radius: 4px;
      font-weight: 700;
      font-size: 7.5pt;
      display: inline-block;
    }

    .badge-loss {
      background: #fee2e2;
      color: #b91c1c;
      padding: 1px 6px;
      border-radius: 4px;
      font-weight: 700;
      font-size: 7.5pt;
      display: inline-block;
    }

    /* Box de Destaque / Conclusão */
    .callout-box {
      background: #f0fdf4;
      border: 1px solid #86efac;
      border-radius: 6px;
      padding: 10px 14px;
      margin: 12px 0;
      border-left: 4px solid #16a34a;
    }

    .callout-title {
      font-weight: 700;
      color: #15803d;
      font-size: 9pt;
      margin-bottom: 4px;
    }

    .callout-box p {
      margin-bottom: 0;
      color: #166534;
      font-size: 8.5pt;
    }

    /* Rodapé da Página */
    .doc-footer {
      border-top: 1px solid #e2e8f0;
      padding-top: 8px;
      margin-top: 20px;
      display: flex;
      justify-content: space-between;
      font-size: 7.5pt;
      color: #94a3b8;
      font-family: 'JetBrains Mono', monospace;
    }
  </style>
</head>
<body>

  <!-- PÁGINA 1: CABEÇALHO, KPIS E ESTUDO DE MERCADO -->
  <div class="doc-header">
    <div class="doc-header-left">
      <div class="doc-tag">SENAI — Serviço Nacional de Aprendizagem Industrial • São Paulo (2026)</div>
      <h1>Estudo de Viabilidade Econômica & ROI</h1>
      <h2>Substituição de Luvas Hápticas por Visão Computacional 3D (InMoov Vetex 2.0)</h2>
    </div>
    <div class="doc-header-right">
      <div>Projeto VETEX 2.0</div>
      <div>Data: Novembro/2026</div>
      <div>Ref: ROI-VETEX-01</div>
    </div>
  </div>

  <!-- KPI SUMMARY CARDS -->
  <div class="kpi-grid">
    <div class="kpi-card emerald">
      <div class="kpi-label">Economia CAPEX</div>
      <div class="kpi-value emerald">▼ 99,6%</div>
      <div class="kpi-sub">De R$ 109k p/ R$ 350</div>
    </div>
    <div class="kpi-card cyan">
      <div class="kpi-label">Economia OPEX (2 anos)</div>
      <div class="kpi-value cyan">▼ 100%</div>
      <div class="kpi-sub">Eliminação de licenças anuais</div>
    </div>
    <div class="kpi-card purple">
      <div class="kpi-label">Tempo de Setup & Troca</div>
      <div class="kpi-value purple">▼ 97,9%</div>
      <div class="kpi-sub">De 24 min p/ < 30 seg</div>
    </div>
    <div class="kpi-card">
      <div class="kpi-label">Horas Produtivas / Ano</div>
      <div class="kpi-value">+196 h</div>
      <div class="kpi-sub">Devolvidas à bancada</div>
    </div>
  </div>

  <h2 class="section-title">1. Contexto e Problema Industrial Resolvido</h2>
  <p>
    O projeto <strong>InMoov Vetex 2.0</strong> atua na vanguarda da <strong>Teleoperação Robótica Diestra, Manipulação Remota e Aprendizado por Demonstração (Teach & Repeat)</strong>. A teleoperação convencional na indústria e laboratórios depende historicamente de luvas de dados hápticas vestíveis. Esses equipamentos apresentam restrições críticas: custo unitário proibitivo, alta quebra por fadiga mecânica de sensores têxteis e perda crônica de tempo com calibração de drift e adaptação a diferentes tamanhos de mão (P, M, G).
  </p>
  <p>
    <strong>Setores Beneficiados:</strong> (1) <em>Manufatura & Salas Limpas (Clean Rooms ISO 5-8)</em>: montagem de semicondutores e microeletrônica estéril; (2) <em>Ambientes Perigosos & Defesa (HazMat / EOD)</em>: manipulação segura de compostos químicos, radioativos e desativação de explosivos; (3) <em>Robótica Médica e Farmacêutica</em>: pipetagem de agentes infecciosos sem risco de contaminação cruzada; (4) <em>Treinamento de Robôs Humanoides</em>: coleta contínua de datasets cinemáticos de alta precisão.
  </p>

  <h2 class="section-title">2. Mapeamento de Mercado: Luvas de Dados Convencionais</h2>
  <p>
    Levantamento de preços das principais soluções corporativas homologadas para teleoperação e captura de movimento (valores convertidos considerando taxa cambial de R$ 5,80/USD e alíquotas médias de importação brasileiras consolidadas):
  </p>

  <table>
    <thead>
      <tr>
        <th>Fabricante & Modelo</th>
        <th>Tecnologia Embarcada</th>
        <th class="text-right">Preço Hardware (USD)</th>
        <th class="text-right">Licença Anual (USD)</th>
        <th class="text-right">Custo Brasil Estimado*</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td><strong>SenseGlove Nova 2</strong></td>
        <td>Force Feedback ativo + vibração háptica + IMUs</td>
        <td class="text-right">$5.999 a $8.390</td>
        <td class="text-right">$1.200 / ano</td>
        <td class="text-right">R$ 38.000 a R$ 54.000</td>
      </tr>
      <tr>
        <td><strong>Manus Quantum Metagloves</strong></td>
        <td>Sensores magnéticos sub-milimétricos nos dedos</td>
        <td class="text-right">$6.000 a $9.000</td>
        <td class="text-right">$1.500 / ano</td>
        <td class="text-right">R$ 40.000 a R$ 58.000</td>
      </tr>
      <tr>
        <td><strong>HaptX Gloves G1</strong></td>
        <td>Microfluídica pneumática + compressor Airpack</td>
        <td class="text-right">$5.495 (Base)</td>
        <td class="text-right">$5.940 / ano ($495/mês)</td>
        <td class="text-right">R$ 72.000 a R$ 90.000</td>
      </tr>
      <tr>
        <td><strong>CyberGlove III</strong></td>
        <td>18 a 22 sensores de dobra piezorresistivos</td>
        <td class="text-right">$12.995 a $15.000</td>
        <td class="text-right">Sob cotação</td>
        <td class="text-right">R$ 80.000 a R$ 100.000</td>
      </tr>
      <tr>
        <td><strong>StretchSense / Rokoko</strong></td>
        <td>Sensores capacitivos de estiramento têxtil</td>
        <td class="text-right">$2.500 a $4.000</td>
        <td class="text-right">$500 a $1.000 / ano</td>
        <td class="text-right">R$ 18.000 a R$ 28.000</td>
      </tr>
    </tbody>
  </table>

  <div class="doc-footer">
    <div>SENAI SP • InMoov Vetex 2.0 • Relatório de Viabilidade & ROI</div>
    <div>Página 1 de 2</div>
  </div>

  <div class="page-break"></div>

  <!-- PÁGINA 2: COMPARATIVOS FINANCEIROS, TEMPORAIS E CONCLUSÃO -->
  <div class="doc-header">
    <div class="doc-header-left">
      <div class="doc-tag">Análise Comparativa de Desempenho e ROI</div>
      <h1>Demonstrativo de Redução de Custos e Tempo</h1>
      <h2>Horizonte Operacional de 24 Meses (Bancada Industrial em 2 Turnos Diários)</h2>
    </div>
    <div class="doc-header-right">
      <div>Documento Executivo</div>
      <div>Página 2 de 2</div>
    </div>
  </div>

  <h2 class="section-title">3. Comparativo Financeiro & TCO (Custo Total de Posse em 2 Anos)</h2>
  <p>
    Premissa: bancada operando 16 horas/dia em 2 turnos de trabalho, exigindo pares de diferentes tamanhos (P/M/G) para operadores distintos no caso de luvas físicas. No InMoov Vetex 2.0, utiliza-se apenas uma câmera USB monocular de 60 FPS:
  </p>

  <table>
    <thead>
      <tr>
        <th>Item Orçamentário (Período de 24 Meses)</th>
        <th class="text-right">Luvas Físicas Corporativas</th>
        <th class="text-right">InMoov Vetex 2.0</th>
        <th class="text-right">Economia Bruta (R$)</th>
        <th class="text-center">Redução (%)</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td><strong>Aquisição Inicial de Hardware (CAPEX)</strong></td>
        <td class="text-right">R$ 109.620</td>
        <td class="text-right">R$ 350</td>
        <td class="text-right">R$ 109.270</td>
        <td class="text-center"><span class="badge-win">▼ 99,68%</span></td>
      </tr>
      <tr>
        <td><strong>Assinaturas e Licenciamento de SDK (OPEX)</strong></td>
        <td class="text-right">R$ 17.400</td>
        <td class="text-right">R$ 0</td>
        <td class="text-right">R$ 17.400</td>
        <td class="text-center"><span class="badge-win">▼ 100,00%</span></td>
      </tr>
      <tr>
        <td><strong>Manutenção e Recompra por Fadiga Mecânica</strong></td>
        <td class="text-right">R$ 14.500</td>
        <td class="text-right">R$ 0</td>
        <td class="text-right">R$ 14.500</td>
        <td class="text-center"><span class="badge-win">▼ 100,00%</span></td>
      </tr>
      <tr style="font-weight: 700; background: #e0f2fe;">
        <td><strong>CUSTO TOTAL DE POSSE (TCO — 24 MESES)</strong></td>
        <td class="text-right" style="color: #b91c1c;">R$ 141.520</td>
        <td class="text-right" style="color: #0369a1;">R$ 350</td>
        <td class="text-right" style="color: #15803d;">R$ 141.170</td>
        <td class="text-center"><span class="badge-win" style="font-size: 8.5pt;">▼ 99,75%</span></td>
      </tr>
    </tbody>
  </table>

  <h2 class="section-title">4. Comparativo de Tempo Operacional e Produtividade</h2>
  <p>
    A abordagem <em>Zero-Wear / Touchless</em> do InMoov Vetex 2.0 elimina o tempo ocioso (<em>idle time</em>) com ajuste de correias, higienização com álcool e calibração de sensores entre trocas de turnos:
  </p>

  <table>
    <thead>
      <tr>
        <th>Etapa da Rotina Operacional</th>
        <th>Luva de Dados Física</th>
        <th>InMoov Vetex 2.0</th>
        <th>Tempo Resgatado</th>
        <th class="text-center">Redução (%)</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td><strong>Vestir e Ajustar Correias (Donning)</strong></td>
        <td>3 a 5 minutos</td>
        <td>0 segundos</td>
        <td>~4 minutos</td>
        <td class="text-center"><span class="badge-win">▼ 100%</span></td>
      </tr>
      <tr>
        <td><strong>Calibração de IMUs / Drift Magnético</strong></td>
        <td>2 a 4 minutos</td>
        <td>< 0,1 segundos</td>
        <td>~3 minutos</td>
        <td class="text-center"><span class="badge-win">▼ 97,5%</span></td>
      </tr>
      <tr>
        <td><strong>Higienização Sanitária entre Operadores</strong></td>
        <td>4 a 6 minutos</td>
        <td>0 segundos</td>
        <td>~5 minutos</td>
        <td class="text-center"><span class="badge-win">▼ 100%</span></td>
      </tr>
      <tr>
        <td><strong>Retirada e Armazenamento (Doffing)</strong></td>
        <td>2 a 3 minutos</td>
        <td>0 segundos</td>
        <td>~2,5 minutos</td>
        <td class="text-center"><span class="badge-win">▼ 100%</span></td>
      </tr>
      <tr style="font-weight: 700; background: #f1f5f9;">
        <td><strong>Tempo Total Perdido por Turno de 8 Horas</strong></td>
        <td><strong>~24 minutos / turno</strong></td>
        <td><strong>< 30 segundos</strong></td>
        <td><strong>~23,5 minutos</strong></td>
        <td class="text-center"><span class="badge-win">▼ 97,9%</span></td>
      </tr>
    </tbody>
  </table>

  <div class="callout-box">
    <div class="callout-title">Impacto em Horas Produtivas Anuais (2 turnos/dia, 250 dias úteis):</div>
    <p>
      Com luvas físicas, perdem-se <strong>200 horas/ano por bancada</strong> apenas em calibração e paradas técnicas. Com o InMoov Vetex 2.0, esse tempo cai para menos de <strong>4,1 horas/ano</strong>, gerando um ganho líquido de <strong>195,9 horas de produção real devolvidas à fábrica (+97,95% de eficiência temporal)</strong>.
    </p>
  </div>

  <h2 class="section-title">5. Conclusão Técnica e Recomendação</h2>
  <p>
    A substituição de luvas físicas pela plataforma de software <strong>InMoov Vetex 2.0</strong> entrega um salto de maturidade tecnológica:
    (1) <strong>Econômica:</strong> economia líquida superior a <strong>R$ 141.000,00 por estação</strong> em 24 meses;
    (2) <strong>Operacional:</strong> disponibilidade instantânea com mãos livres e calibração contínua em tempo real;
    (3) <strong>Sanitária e Ergonômica:</strong> operação 100% estéril, sem fadiga muscular no operador e imune a desgastes físicos.
  </p>

  <div class="doc-footer">
    <div>SENAI SP • Autores: Danilo Silva, Carolina Batimarco, Equipe VETEX • Orientador: Prof. Alex Monteiro</div>
    <div>São Paulo — 2026</div>
  </div>

</body>
</html>
"""

def generate_pdf():
    with open(HTML_PATH, "w", encoding="utf-8") as f:
        f.write(html_content)
    print(f"[HTML]: Gerado em {HTML_PATH}")

    # Executa o Microsoft Edge em modo headless para gerar o PDF
    file_url = f"file:///{HTML_PATH.replace(os.sep, '/')}"
    cmd = [
        EDGE_EXE,
        "--headless=new",
        "--disable-gpu",
        "--no-pdf-header-footer",
        f"--print-to-pdf={PDF_PATH}",
        file_url
    ]

    print(f"[Edge]: Executando conversao para PDF...")
    result = subprocess.run(cmd, capture_output=True, text=True)
    
    if os.path.exists(PDF_PATH) and os.path.getsize(PDF_PATH) > 1000:
        print(f"[Sucesso]: PDF gerado com exito! Tamanho: {os.path.getsize(PDF_PATH)} bytes")
        print(f"Caminho do PDF: {PDF_PATH}")
        return True
    else:
        print(f"[Erro]: Falha ao gerar PDF. Retorno: {result.returncode}")
        print(f"Stdout: {result.stdout}")
        print(f"Stderr: {result.stderr}")
        return False

if __name__ == "__main__":
    success = generate_pdf()
    sys.exit(0 if success else 1)

