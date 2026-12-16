"""
Gerador Automatizado do Relatório Técnico Oficial VETEX (HTML + PDF ABNT).
Preserva a capa institucional oficial (SENAI São Paulo), gera Sumário com paginação
dinamicamente calibrada via pypdf e embute todas as capturas de tela da IHM Web em Base64.
"""

import base64
import os
import subprocess
import pypdf

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ORIGINAL_PDF_PATH = r"c:\Users\SPACEzin\Downloads\vetex_relatorio3.1.pdf"
SCREENS_DIR = os.path.join(BASE_DIR, "static", "img", "screens")
HTML_PATH = os.path.join(BASE_DIR, "relatorio_tecnico_completo.html")
TEMP_INNER_PDF = os.path.join(BASE_DIR, "temp_inner.pdf")
FINAL_PDF_PATH = os.path.join(BASE_DIR, "RELATORIO_TECNICO_DETALHADO_VETEX.pdf")
EDGE_EXE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"

# Estrutura oficial do Sumário: (rótulo_toc, id_secao, termo_busca_unico, nivel_hierarquia)
SECTIONS_META = [
    ("RESUMO EXECUTIVO", "sec_resumo", "RESUMO EXECUTIVO", 1),
    ("1 INTRODUÇÃO, PROBLEMÁTICA E PROPOSTA DE VALOR", "sec_1", "1 INTRODUÇÃO, PROBLEMÁTICA", 1),
    ("1.1 Gargalos das Luvas Hápticas Vestíveis", "sec_1_1", "1.1 Gargalos das Luvas", 2),
    ("1.2 A Proposta VETEX: Teleoperação Contactless & Hardware-Agnostic", "sec_1_2", "1.2 A Proposta VETEX", 2),
    ("2 OBJETIVOS E ESCOPO DE ENGENHARIA", "sec_2", "2 OBJETIVOS E ESCOPO", 1),
    ("2.1 Objetivo Geral", "sec_2_1", "2.1 Objetivo Geral", 2),
    ("2.2 Objetivos Específicos e Requisitos Consolidados", "sec_2_2", "2.2 Objetivos Específicos", 2),
    ("3 ARQUITETURA DE SOFTWARE, THREADING E ORQUESTRAÇÃO", "sec_3", "3 ARQUITETURA DE SOFTWARE", 1),
    ("3.1 Topologia de 7 Fluxos Concorrentes e SystemManager (RLock)", "sec_3_1", "3.1 Topologia de 7 Fluxos", 2),
    ("3.2 Stack Tecnológica, Estrutura Modular e Convenção de Identificadores", "sec_3_2", "3.2 Stack Tecnológica", 2),
    ("4 VISÃO COMPUTACIONAL 3D, SOLVER BIOMECÂNICO E VOZ", "sec_4", "4 VISÃO COMPUTACIONAL 3D", 1),
    ("4.1 Aquisição UltraFastCamera, NMS Anatômico e Fail-Safe de 10 Frames", "sec_4_1", "4.1 Aquisição UltraFastCamera", 2),
    ("4.2 Malha MANO (89V), Kalman 16D e Solver Multi-Critério 0..1000", "sec_4_2", "4.2 Malha MANO", 2),
    ("4.3 Desacoplamento de Pulso, Polegar Ocluído e Anti-Jitter DZ(t)", "sec_4_3", "4.3 Desacoplamento de Pulso", 2),
    ("4.4 AsyncArmTracker (6-DoF), Classificador Gestual, SVG e Voz FFT/TTS", "sec_4_4", "4.4 AsyncArmTracker", 2),
    ("5 BANCADA DE TESTES INMOOV, FIRMWARE ESP32 E MULTI-PROTOCOLO", "sec_5", "5 BANCADA DE TESTES INMOOV", 1),
    ("5.1 Tecnologia Robótica InMoov (Testes), Bridge CH9102 e GPIO ESP32", "sec_5_1", "5.1 Tecnologia Robótica InMoov", 2),
    ("5.2 Protocolo MAOROBO_PROP_V3, Slew Rate e Keepalive de Watchdog", "sec_5_2", "5.2 Protocolo MAOROBO_PROP_V3", 2),
    ("5.3 Gateway UART/TCP/ROS2, Simulador, Watchdog RTT e Haptic V2", "sec_5_3", "5.3 Gateway UART/TCP/ROS2", 2),
    ("6 SEGURANÇA LOCAL, AUTH SQLITE E LICENCIAMENTO B2B", "sec_6", "6 SEGURANÇA LOCAL, AUTH SQLITE", 1),
    ("6.1 Autenticação Local, Middleware HTTP e Persistência SQLite", "sec_6_1", "6.1 Autenticação Local", 2),
    ("6.2 Arquitetura Cloud + Local (FastAPI, PostgreSQL e 5 KPIs Admin)", "sec_6_2", "6.2 Arquitetura Cloud", 2),
    ("6.3 Ed25519, HWID Multiplataforma, Guards Flask e Anti-Rollback AES-GCM", "sec_6_3", "6.3 Ed25519, HWID", 2),
    ("7 INTERFACE HMI/SCADA (8 ABAS), LAUNCHER, BATCH E API", "sec_7", "7 INTERFACE HMI/SCADA", 1),
    ("7.1 As 8 Abas Operacionais, Sparklines SVG, Launcher e Scripts .BAT", "sec_7_1", "7.1 As 8 Abas Operacionais", 2),
    ("7.2 Especificação de Endpoints REST e Canal WebSocket (/ws)", "sec_7_2", "7.2 Especificação de Endpoints", 2),
    ("8 RESULTADOS EXPERIMENTAIS E VALIDAÇÃO DE BANCADA", "sec_8", "8 RESULTADOS EXPERIMENTAIS", 1),
    ("8.1 Desempenho Temporal, FPS Real e Latência Ponta a Ponta", "sec_8_1", "8.1 Desempenho Temporal", 2),
    ("8.2 Bateria de Testes Cinemáticos, Hardware Serial e Suíte E2E", "sec_8_2", "8.2 Bateria de Testes", 2),
    ("9 PROPOSTA COMERCIAL, CUSTOS E ANÁLISE DE GANHOS (ROI)", "sec_9", "9 PROPOSTA COMERCIAL", 1),
    ("9.1 Estrutura de Custos: BOM Óptica, Bancada InMoov, P&D e OPEX Cloud", "sec_9_1", "9.1 Estrutura de Custos", 2),
    ("9.2 Modelos Comerciais e Quadro Comparativo vs. Luvas Hápticas", "sec_9_2", "9.2 Modelos Comerciais", 2),
    ("9.3 TCO (24/36m), Produtividade (+195,9 h/ano), Payback e Receita B2B", "sec_9_3", "9.3 TCO (24/36m)", 2),
    ("10 ROADMAP, GLOSSÁRIO, REFERÊNCIAS E CONCLUSÃO", "sec_10", "10 ROADMAP, GLOSSÁRIO", 1),
    ("10.1 Roadmap de Evolução Tecnológica", "sec_10_1", "10.1 Roadmap de Evolução", 2),
    ("10.2 Glossário Técnico e Referências Normativas", "sec_10_2", "10.2 Glossário Técnico", 2),
    ("CONCLUSÃO TÉCNICA E CONSIDERAÇÕES FINAIS", "sec_conc", "CONCLUSÃO TÉCNICA E CONSIDERAÇÕES FINAIS", 1),
]


def load_screens_b64():
    """Carrega todas as capturas PNG da pasta static/img/screens em Base64."""
    screens = {}
    if os.path.isdir(SCREENS_DIR):
        for fname in sorted(os.listdir(SCREENS_DIR)):
            if fname.lower().endswith(".png"):
                fpath = os.path.join(SCREENS_DIR, fname)
                with open(fpath, "rb") as f:
                    screens[fname] = base64.b64encode(f.read()).decode("ascii")
    return screens


def img_tag(screens, fname, alt, caption, width_pct=84):
    """Retorna HTML de figura numerada/legendada com imagem embutida em Base64."""
    b64 = screens.get(fname, "")
    if not b64:
        return (
            f'<div class="highlight-box"><strong>Imagem ausente:</strong> '
            f'<code>{fname}</code> ({caption})</div>'
        )
    return f"""
    <div class="figure-container">
      <img src="data:image/png;base64,{b64}" alt="{alt}" style="max-width: {width_pct}%; height: auto;" />
      <div class="figure-caption">{caption}</div>
    </div>
    """


CSS_STYLE = """
<style>
  @page {
    size: A4;
    margin: 15mm 15mm 15mm 15mm;
  }

  * {
    box-sizing: border-box;
  }

  body {
    font-family: "Segoe UI", Arial, Helvetica, sans-serif;
    font-size: 9.5pt;
    line-height: 1.44;
    color: #1e293b;
    margin: 0;
    padding: 0;
    background: #ffffff;
    -webkit-print-color-adjust: exact;
    print-color-adjust: exact;
  }

  .running-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-size: 7.4pt;
    color: #64748b;
    border-bottom: 1px solid #cbd5e1;
    padding-bottom: 4px;
    margin-bottom: 10px;
    text-transform: uppercase;
    letter-spacing: 0.4px;
  }

  /* Sumário (Página 2) */
  .toc-page {
    page-break-after: always;
    break-after: page;
  }

  .toc-title {
    text-align: center;
    font-size: 13.5pt;
    font-weight: 800;
    color: #0f172a;
    letter-spacing: 1px;
    margin: 2px 0 8px 0;
    padding-bottom: 5px;
    border-bottom: 2px solid #0284c7;
  }

  .toc-list {
    list-style: none;
    padding: 0;
    margin: 0;
  }

  .toc-item-1 {
    display: flex;
    align-items: baseline;
    font-size: 7.9pt;
    font-weight: 700;
    color: #0f172a;
    margin-top: 4px;
    margin-bottom: 1px;
  }

  .toc-item-2 {
    display: flex;
    align-items: baseline;
    font-size: 7.2pt;
    font-weight: 400;
    color: #334155;
    padding-left: 14px;
    margin-bottom: 1px;
  }

  .toc-label {
    white-space: nowrap;
  }

  .toc-dots {
    flex: 1;
    border-bottom: 1px dotted #94a3b8;
    margin: 0 6px;
  }

  .toc-page-num {
    font-weight: 700;
    color: #0369a1;
    min-width: 18px;
    text-align: right;
  }

  /* Estrutura de Capítulos */
  .chapter-break {
    page-break-before: always;
    break-before: page;
  }

  .section-block {
    break-inside: auto;
    margin-bottom: 10px;
  }

  h1.chapter-title {
    font-size: 12.6pt;
    font-weight: 800;
    color: #0f172a;
    border-left: 5px solid #0284c7;
    border-bottom: 1.5px solid #e2e8f0;
    padding: 4px 0 5px 10px;
    margin: 14px 0 9px 0;
    background: #f8fafc;
    break-after: avoid;
    page-break-after: avoid;
  }

  h2.sub-title {
    font-size: 10.4pt;
    font-weight: 700;
    color: #0369a1;
    margin: 11px 0 5px 0;
    border-bottom: 1px solid #e2e8f0;
    padding-bottom: 2px;
    break-after: avoid;
    page-break-after: avoid;
  }

  h3.minor-title {
    font-size: 9.5pt;
    font-weight: 700;
    color: #1e293b;
    margin: 8px 0 4px 0;
    break-after: avoid;
    page-break-after: avoid;
  }

  p {
    text-align: justify;
    margin: 0 0 6px 0;
  }

  ul, ol {
    margin: 3px 0 7px 18px;
    padding: 0;
  }

  li {
    margin-bottom: 3px;
    text-align: justify;
  }

  code {
    font-family: Consolas, "Cascadia Code", "Courier New", monospace;
    font-size: 8.3pt;
    background: #f1f5f9;
    color: #0f172a;
    padding: 1px 3.5px;
    border-radius: 3px;
    border: 1px solid #e2e8f0;
  }

  /* Blocos Especiais */
  .kpi-grid {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 8px;
    margin: 9px 0;
    break-inside: avoid;
    page-break-inside: avoid;
  }

  .kpi-card {
    background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%);
    color: #f8fafc;
    border-radius: 6px;
    padding: 7px 9px;
    border-top: 3px solid #38bdf8;
  }

  .kpi-label {
    font-size: 7pt;
    text-transform: uppercase;
    color: #94a3b8;
    letter-spacing: 0.4px;
  }

  .kpi-value {
    font-size: 12pt;
    font-weight: 800;
    color: #38bdf8;
    margin: 2px 0;
  }

  .kpi-sub {
    font-size: 7.1pt;
    color: #cbd5e1;
  }

  .highlight-box {
    background: #f0f9ff;
    border-left: 4px solid #0284c7;
    padding: 7px 10px;
    margin: 7px 0;
    border-radius: 0 4px 4px 0;
    font-size: 8.9pt;
    break-inside: avoid;
    page-break-inside: avoid;
  }

  .success-box {
    background: #ecfdf5;
    border-left: 4px solid #059669;
    padding: 7px 10px;
    margin: 7px 0;
    border-radius: 0 4px 4px 0;
    font-size: 8.9pt;
    break-inside: avoid;
    page-break-inside: avoid;
  }

  .math-block {
    background: #f8fafc;
    border: 1px solid #cbd5e1;
    border-radius: 5px;
    padding: 6px 11px;
    margin: 7px 0;
    font-family: "Cambria Math", "Segoe UI", Georgia, serif;
    font-size: 9.1pt;
    color: #0f172a;
    text-align: center;
    break-inside: avoid;
    page-break-inside: avoid;
  }

  .code-block {
    background: #0f172a;
    color: #e2e8f0;
    font-family: Consolas, "Cascadia Code", "Courier New", monospace;
    font-size: 7.6pt;
    line-height: 1.35;
    padding: 8px 10px;
    border-radius: 5px;
    margin: 7px 0;
    white-space: pre-wrap;
    word-break: break-word;
    border-left: 4px solid #38bdf8;
    break-inside: avoid;
    page-break-inside: avoid;
  }

  .diagram-box {
    background: #f8fafc;
    border: 1px solid #cbd5e1;
    border-radius: 6px;
    padding: 8px 10px;
    margin: 8px 0;
    font-family: Consolas, "Courier New", monospace;
    font-size: 7.4pt;
    line-height: 1.32;
    white-space: pre;
    overflow-x: hidden;
    color: #0f172a;
    break-inside: avoid;
    page-break-inside: avoid;
  }

  table {
    width: 100%;
    border-collapse: collapse;
    margin: 7px 0 9px 0;
    font-size: 8pt;
    break-inside: avoid;
    page-break-inside: avoid;
  }

  th {
    background: #0f172a;
    color: #ffffff;
    font-weight: 700;
    text-align: left;
    padding: 4.5px 6px;
    border: 1px solid #1e293b;
  }

  td {
    padding: 4px 6px;
    border: 1px solid #cbd5e1;
    vertical-align: top;
  }

  tr:nth-child(even) td {
    background: #f8fafc;
  }

  .num {
    text-align: right;
    font-variant-numeric: tabular-nums;
    white-space: nowrap;
  }

  .badge-ok {
    display: inline-block;
    background: #dcfce7;
    color: #166534;
    font-weight: 700;
    padding: 1px 5px;
    border-radius: 3px;
    font-size: 7.3pt;
  }

  .badge-save {
    display: inline-block;
    background: #e0f2fe;
    color: #0369a1;
    font-weight: 700;
    padding: 1px 5px;
    border-radius: 3px;
    font-size: 7.3pt;
  }

  .figure-container {
    text-align: center;
    margin: 8px 0;
    padding: 5px;
    border: 1px solid #e2e8f0;
    border-radius: 6px;
    background: #ffffff;
    break-inside: avoid;
    page-break-inside: avoid;
  }

  .figure-container img {
    border-radius: 4px;
    border: 1px solid #cbd5e1;
  }

  .figure-caption {
    font-size: 7.8pt;
    color: #475569;
    font-weight: 600;
    margin-top: 4px;
  }
</style>
"""


def build_toc_html(page_map):
    """Constrói o bloco HTML do Sumário (Página 2) com números de página calibrados."""
    items = []
    for label, sec_id, _, level in SECTIONS_META:
        cls = "toc-item-1" if level == 1 else "toc-item-2"
        pnum = page_map.get(sec_id, "--")
        items.append(
            f'<li class="{cls}">'
            f'<span class="toc-label">{label}</span>'
            f'<span class="toc-dots"></span>'
            f'<span class="toc-page-num">{pnum}</span>'
            f'</li>'
        )
    return f"""
    <div class="toc-page">
      <div class="running-header">
        <span>SENAI São Paulo — Documentação Técnica de Engenharia</span>
        <span>Plataforma VETEX</span>
      </div>
      <div class="toc-title">SUMÁRIO</div>
      <ul class="toc-list">
        {''.join(items)}
      </ul>
      <div style="margin-top: 8px; font-size: 7.2pt; color: #64748b; text-align: center; border-top: 1px solid #e2e8f0; padding-top: 4px;">
        Plataforma VETEX de Teleoperação Óptica 3D Contactless · Arquitetura Hardware-Agnostic Validada na Bancada InMoov · Ed25519 / AES-256-GCM / MediaPipe 3D
      </div>
    </div>
    """


def build_body_html(screens):
    """Constrói todo o corpo técnico, comercial e econômico do relatório em HTML limpo."""
    fig_como_funciona = img_tag(
        screens,
        "screen_como_funciona.png",
        "Fluxo Arquitetural VETEX",
        "Figura 1 — Interface HMI Web VETEX: Arquitetura Funcional e Pipeline Integrado de Visão 3D.",
        82,
    )
    fig_visao = img_tag(
        screens,
        "screen_visao.png",
        "Visão Computacional 3D e MANO 89V",
        "Figura 2 — Módulo de Visão Computacional 3D da Plataforma VETEX: Landmarks MediaPipe, Malha MANO (89V) e Telemetria.",
        82,
    )
    fig_conexao = img_tag(
        screens,
        "screen_conexao.png",
        "Painel Multi-Protocolo UART TCP ROS2",
        "Figura 3 — Painel de Comunicação Multi-Protocolo VETEX (UART CH9102, TCP TLSv1.3+HMAC, ROS 2 Bridge e WebRTC).",
        82,
    )
    fig_dashboard = img_tag(
        screens,
        "screen_dashboard.png",
        "Dashboard Principal VETEX",
        "Figura 4 — Dashboard HMI Principal VETEX: Indicadores de Latência, Taxa FPS, Sparklines SVG, Estado do Watchdog e Comandos Rápidos.",
        82,
    )
    fig_controle = img_tag(
        screens,
        "screen_controle.png",
        "Controle Manual Proporcional 0..1000",
        "Figura 5 — Interface de Controle Manual VETEX: Sliders Contínuos (0–100% / 0..1000), Catálogo de 12 Gestos e Teach &amp; Repeat.",
        82,
    )
    fig_config = img_tag(
        screens,
        "screen_configuracoes.png",
        "Configurações de Segurança e Pipeline",
        "Figura 6 — Painel de Configurações VETEX: Parâmetros MediaPipe/Kalman, Perfis RGB-D, Fail-Safe e Espaço de Trabalho 3D.",
        82,
    )
    fig_historico = img_tag(
        screens,
        "screen_historico.png",
        "Histórico e Auditoria Operacional",
        "Figura 7 — Módulo de Auditoria Operacional VETEX: Log Cronológico de Sessões, Watchdog, Fail-Safe e Háptica.",
        82,
    )

    return f"""
    <!-- RESUMO EXECUTIVO -->
    <div class="section-block">
      <div class="running-header">
        <span>SENAI São Paulo — Projeto Integrador VETEX</span>
        <span>Orientador: Prof. Alex Monteiro · 2026</span>
      </div>
      <h1 class="chapter-title" id="sec_resumo">RESUMO EXECUTIVO</h1>
      <p>
        A <strong>Plataforma VETEX</strong> é um sistema industrial de <strong>teleoperação robótica tridimensional
        sem vestíveis (<em>contactless</em>)</strong>, arquitetura multi-protocolo em tempo real e licenciamento
        corporativo B2B protegido por criptografia assimétrica. Concebida de forma <em>hardware-agnostic</em> para
        comandar manipuladores e garras industriais (KUKA, FANUC, ABB, Universal Robots, Robotiq, Shadow Hand e
        plataformas ROS 2), a solução utilizou a mão antropomórfica <em>open-source</em> <strong>InMoov</strong>
        (Gaël Langevin, impressa em 3D com atuadores PWM e microcontrolador ESP32) como <strong>bancada física de
        testes e validação experimental</strong>.
      </p>
      <p>
        Em substituição às luvas datamétricas e exoesqueletos hápticos importados (R$ 38.000 a R$ 100.000+ por par),
        o VETEX emprega câmera RGB padrão (ou sensores RGB-D opcionais), malha biomecânica <strong>MANO de 89
        vértices</strong>, Filtro de <strong>Kalman 16D</strong> e solver proporcional contínuo (<code>0..1000</code>),
        mantendo taxa medida de <strong>27,6–31,7 FPS</strong> e latência ponta a ponta <strong>&lt; 35 ms</strong>.
        Para comercialização B2B a <strong>R$ 75.000,00 por licença</strong>, incorpora autenticação local
        (<code>VetexAuthManager</code> SQLite/PBKDF2-SHA256) e infraestrutura híbrida Cloud + Local
        (<code>vetex_licensing</code> em FastAPI + PostgreSQL/Supabase) com assinaturas <strong>Ed25519</strong>,
        vínculo <strong>HWID SHA-256</strong>, tolerância offline de <strong>15 dias</strong> e proteção
        <em>anti-rollback</em> em <strong>AES-256-GCM</strong>.
      </p>

      <div class="kpi-grid">
        <div class="kpi-card">
          <div class="kpi-label">Latência Ponta a Ponta</div>
          <div class="kpi-value">&lt; 35 ms</div>
          <div class="kpi-sub">~32,4 ms medidos · 27,6–31,7 FPS</div>
        </div>
        <div class="kpi-card">
          <div class="kpi-label">Resolução Proporcional</div>
          <div class="kpi-value">0..1000</div>
          <div class="kpi-sub">PWM 700–2200 µs (calibrável 2400 µs)</div>
        </div>
        <div class="kpi-card">
          <div class="kpi-label">Economia TCO (24m)</div>
          <div class="kpi-value">▼ 46,76%</div>
          <div class="kpi-sub">R$ 66.170 vs luvas (ou ▼ 99,75% expansão)</div>
        </div>
        <div class="kpi-card">
          <div class="kpi-label">Produtividade Anual</div>
          <div class="kpi-value">+195,9 h</div>
          <div class="kpi-sub">▼ 97,9% downtime · Payback 10,7–17,6m</div>
        </div>
      </div>

      <div class="highlight-box">
        <strong>Síntese Técnico-Econômica:</strong> Cada posto óptico VETEX demanda apenas uma webcam USB de
        <strong>R$ 350,00</strong> (bancada física InMoov de validação completa em <strong>~R$ 1.480,00</strong>),
        zerando manutenção têxtil e higienização entre turnos. Em <strong>5 células industriais ao longo de 24 meses</strong>,
        o Pacote Enterprise VETEX (<strong>R$ 100.000,00</strong> + R$ 350,00 por célula) reduz o TCO de
        R$ 707.600,00 para R$ 101.750,00 — economia líquida de <strong>R$ 605.850,00 (▼ 85,62%)</strong>.
      </div>
    </div>

    <!-- CAPÍTULO 1 -->
    <div class="chapter-break"></div>
    <div class="section-block">
      <h1 class="chapter-title" id="sec_1">1 INTRODUÇÃO, PROBLEMÁTICA E PROPOSTA DE VALOR</h1>

      <h2 class="sub-title" id="sec_1_1">1.1 Gargalos das Luvas Hápticas Vestíveis</h2>
      <p>
        Operações industriais de manipulação sensível — incluindo manufatura flexível, salas limpas farmacêuticas
        (ISO 5–8), contenção biológica/química/radiológica (<strong>DQBRN / NB4</strong>) e desativação de artefatos
        (EOD) — enfrentam cinco gargalos ao dependerem de luvas hápticas vestíveis (*SenseGlove*, *Manus*, *HaptX*, *CyberGlove*):
        (i) <strong>CAPEX unitário elevado</strong> (R$ 38 mil a R$ 100 mil+ + SDKs anuais); (ii) <strong>OPEX recorrente</strong>
        por desgaste de velcros, cabos e *drift* magnético fabril (~R$ 15.950/ano); (iii) <strong>tempo morto de
        <em>donning/doffing</em> e higienização</strong> (~24 min/turno, somando 200 h/ano improdutivas);
        (iv) <strong>risco de contaminação cruzada</strong> em tecidos porosos; e (v) <strong>fadiga ergonômica (NR-17)</strong>
        por peso agregado de 250–800 g nas mãos do operador.
      </p>

      <h2 class="sub-title" id="sec_1_2">1.2 A Proposta VETEX: Teleoperação Contactless &amp; Hardware-Agnostic</h2>
      <p>
        A plataforma <strong>VETEX</strong> transfere toda a inteligência de captura para um ativo permanente de software
        independente de fabricante robótico. A partir de uma câmera óptica padrão, reconstrói a cinemática 3D da mão
        e do braço (6-DoF) sem contato físico, enviando comandos determinísticos via Serial UART, Sockets TCP/IP
        (TLSv1.3 + HMAC-SHA256) ou ROS 2. Durante o ciclo de engenharia no SENAI, a tecnologia robótica aberta
        <strong>InMoov</strong> serviu como bancada física de prova de conceito para validar precisão angular,
        imunidade à oclusão e resposta elétrica em tempo real.
      </p>
      <ul>
        <li><strong>Setup Zero e Biossegurança:</strong> Troca de operador em <code>0 s</code> sem contato físico, devolvendo <strong>+195,9 h/ano</strong> por célula (▼ 97,9% downtime).</li>
        <li><strong>Proporcionalidade Contínua Sem Inversão:</strong> Escala nativa <code>0..1000</code> (<code>0</code> fechado 100% até <code>1000</code> estendido), com desacoplamento do pulso e retenção de estado do polegar sob oclusão lateral.</li>
        <li><strong>Blindagem B2B:</strong> Autenticação local exclusiva PBKDF2-SHA256 + ecossistema comercial <code>vetex_licensing</code> com chaves Ed25519 e proteção <em>anti-rollback</em> AES-256-GCM.</li>
      </ul>
    </div>

    <!-- CAPÍTULO 2 -->
    <div class="section-block">
      <h1 class="chapter-title" id="sec_2">2 OBJETIVOS E ESCOPO DE ENGENHARIA</h1>

      <h2 class="sub-title" id="sec_2_1">2.1 Objetivo Geral</h2>
      <p>
        Desenvolver, integrar e validar na bancada física InMoov uma plataforma <em>hardware-agnostic</em> de
        teleoperação robótica 3D sem vestíveis dotada de visão computacional de baixa latência, controle multi-protocolo
        industrial, interface web HMI/SCADA de 8 abas e infraestrutura B2B completa para licenciamento corporativo.
      </p>

      <h2 class="sub-title" id="sec_2_2">2.2 Objetivos Específicos e Requisitos Consolidados</h2>
      <table>
        <thead>
          <tr>
            <th style="width: 16%;">Eixo Técnico</th>
            <th style="width: 34%;">Requisito Especificado</th>
            <th style="width: 50%;">Implementação Realizada no Repositório</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td><strong>Visão &amp; Braço 6-DoF</strong></td>
            <td>Captura estável &ge; 25 FPS, anti-tremor e rastreio de braço sem bloquear a mão</td>
            <td><code>UltraFastCamera</code> (<code>480x360</code>), NMS bimanual, <code>MANOBiomechanicalSolver</code> (89V), <code>PoseKalmanFilter16D</code>, <code>CartesianAntiJitterFilter</code> e <code>AsyncArmTracker</code>.</td>
          </tr>
          <tr>
            <td><strong>Fidelidade 0..1000</strong></td>
            <td>Fechamento 100%, pulso imóvel em flexão e polegar imune a giro lateral</td>
            <td>Solver multi-critério sem singularidade, <code>compute_decoupled_wrist_rotation</code> (trava 300 ms / 4°) e guarda <code>thumb_occluded</code> (<code>_thumb_clean_history</code>).</td>
          </tr>
          <tr>
            <td><strong>Voz, Gestos &amp; SVG</strong></td>
            <td>Reconhecimento gestual invariante à distância, comando de voz e gêmeo SVG</td>
            <td><code>gesture_classifier.py</code> (12 gestos + <code>palm_scale</code>), <code>voice_controller.js</code> (Web Speech/Audio FFT/TTS) e <code>hand_visualizer.js</code> (SVG 400&times;460 a 60 FPS).</td>
          </tr>
          <tr>
            <td><strong>Gateway &amp; Testbench</strong></td>
            <td>Suporte Serial, TCP seguro, ROS 2 e testes físicos na mão InMoov</td>
            <td><code>SerialController</code> (CH9102, <code>MAOROBO_PROP_V3</code>, Simulador, <code>TCP_SOCKET</code> TLSv1.3+HMAC, <code>ROS2_BRIDGE</code>, Watchdog RTT e <code>INMOOV_HAPTIC_V2</code>).</td>
          </tr>
          <tr>
            <td><strong>Segurança &amp; B2B</strong></td>
            <td>Auth local restrita, logout explícito e licenciamento offline 15 dias</td>
            <td><code>VetexAuthManager</code> (SQLite PBKDF2, usuário exclusivo <code>desenvolvedor</code>) + <code>vetex_licensing/</code> (Ed25519, <code>hwid.py</code>, <code>HardwareAccessGuard</code>, <code>LocalAuditStore</code>, AES-256-GCM).</td>
          </tr>
        </tbody>
      </table>
    </div>

    <!-- CAPÍTULO 3 -->
    <div class="section-block">
      <h1 class="chapter-title" id="sec_3">3 ARQUITETURA DE SOFTWARE, THREADING E ORQUESTRAÇÃO</h1>

      <h2 class="sub-title" id="sec_3_1">3.1 Topologia de 7 Fluxos Concorrentes e SystemManager (RLock)</h2>
      <p>
        Para eliminar contenção de I/O entre driver USB da câmera, redes neurais MediaPipe, transporte UART/TCP/ROS 2
        e servidor ASGI, o VETEX instancia <strong>7 fluxos concorrentes</strong> desacoplados além do Event Loop
        assíncrono do Uvicorn, arbitrados pelo coordenador central <strong><code>SystemManager</code></strong>
        (<code>core/system_state.py</code>) sob proteção de <code>threading.RLock()</code>:
      </p>
      <table>
        <thead>
          <tr>
            <th style="width: 26%;">Thread / Loop</th>
            <th style="width: 18%;">Módulo</th>
            <th style="width: 16%;">Cadência</th>
            <th style="width: 40%;">Responsabilidade e Sincronismo</th>
          </tr>
        </thead>
        <tbody>
          <tr><td><code>UltraFastCamera._update</code></td><td><code>vision_engine.py</code></td><td>30–60 Hz</td><td>Captura MSMF/DSHOW (<code>BUFFERSIZE=1</code>) + modo standby sintético sob <code>RLock</code>.</td></tr>
          <tr><td><code>VisionEngine._hand_worker_loop</code></td><td><code>vision_engine.py</code></td><td>Sob demanda</td><td>Inferência MediaPipe Hands (<code>complexity=1</code>) em <code>480x360</code> via <code>Event</code>.</td></tr>
          <tr><td><code>AsyncArmTracker._worker_loop</code></td><td><code>vision_engine.py</code></td><td>&le; 12,5 Hz (80 ms)</td><td>MediaPipe Pose <code>320x240</code> com impacto <code>0 ms</code> sobre o rastreamento da mão.</td></tr>
          <tr><td><code>SystemManager._vision_loop</code></td><td><code>system_state.py</code></td><td>~50–80 Hz</td><td>Arbitra <code>VISION</code>/<code>VOICE</code>/<code>MANUAL</code>, Teach &amp; Repeat, háptica e Fail-Safe; histórico de 60 eventos (20 no WS).</td></tr>
          <tr><td><code>SerialController._haptic_rx_loop</code></td><td><code>serial_controller.py</code></td><td>25 Hz (40 ms)</td><td>Lê ACKs/<code>STATUS</code>/<code>INMOOV_HAPTIC_V2</code> e envia keepalive UART a cada <code>&ge; 0,35 s</code>.</td></tr>
          <tr><td><code>SerialController._reconnect_loop</code></td><td><code>serial_controller.py</code></td><td>0,4 Hz (2,5 s)</td><td>Monitora remoção/inserção USB (<em>hot-plug</em>) e executa auto-reconexão.</td></tr>
          <tr><td><code>SerialController._heartbeat_loop</code></td><td><code>serial_controller.py</code></td><td>2 Hz (0,5 s)</td><td>Mede RTT (média móvel de 30 amostras) e aciona <code>_on_watchdog_trip()</code> se exceder limite.</td></tr>
          <tr><td>Event Loop Uvicorn / FastAPI</td><td><code>server.py</code></td><td>WS ~30 Hz / REST</td><td>Auth middleware, MJPEG <code>/api/video_feed</code>, <code>/ws</code> (código 4401 sem sessão) e rotas <code>/api/*</code>.</td></tr>
        </tbody>
      </table>
      <p>
        No <code>SystemManager</code>, comandos vindos de sliders ou presets chaveiam automaticamente o modo para
        <code>MANUAL</code> a fim de evitar sobrescrita pela câmera; também centraliza <code>emergency_stop()</code>
        (dispara <code>STOP\n</code> e trava atuadores), <code>reset_emergency_stop()</code>,
        <code>dispatch_teach_waypoint()</code> e o parser NLP de voz em português (<code>execute_voice_command()</code>,
        incluindo E-Stop por voz: <em>parar/stop/pare/bloquear</em>, troca de modo e reset).
      </p>

      <h2 class="sub-title" id="sec_3_2">3.2 Stack Tecnológica, Estrutura Modular e Convenção de Identificadores</h2>
      <div class="highlight-box">
        <strong>Convenção de Código vs. Marca do Projeto:</strong> O nome oficial do sistema é estritamente
        <strong>VETEX</strong>. Como a mão robótica aberta <strong>InMoov</strong> foi utilizada como bancada física de
        validação, identificadores legados no código-fonte — <code>_map_pose_to_inmoov_servos</code>,
        <code>INMOOV_HAPTIC_V2</code>, <code>INMOOV_IND_TCP_V2_TLS</code>, <code>/inmoov/teleop/cartesian_cmd</code>,
        <code>InMoovHandVisualizer</code>, <code>InMoovVoiceController</code>, <code>InMoovApp</code>,
        <code>INICIAR_INMOOV.bat</code> e <code>PARAR_INMOOV.bat</code> — foram preservados para manter compatibilidade
        interna sem restringir o caráter <em>hardware-agnostic</em> do VETEX.
      </div>
      <table>
        <thead>
          <tr>
            <th style="width: 30%;">Arquivo / Camada</th>
            <th style="width: 24%;">Stack / Bibliotecas</th>
            <th style="width: 46%;">Função Arquitetural Consolidada</th>
          </tr>
        </thead>
        <tbody>
          <tr><td><code>server.py</code> &amp; <code>core/auth_manager.py</code></td><td>FastAPI, Uvicorn, WebSockets, SQLite3, PBKDF2-SHA256</td><td>Gateway REST/WS, middleware de segurança/cache, <code>/documentacao</code>, <code>VetexAuthManager</code> (120k iterações, sessão <code>vetex_session</code>).</td></tr>
          <tr><td><code>core/vision_engine.py</code> &amp; <code>hand_mesh_recovery.py</code></td><td><code>mediapipe==0.10.35</code>, <code>opencv-contrib-python==4.11.0.86</code>, NumPy</td><td>Captura MSMF/DSHOW, NMS bimanual, malha MANO 89V, Kalman 16D, <code>0..1000</code>, pulso desacoplado, polegar anti-oclusão e braço 6-DoF.</td></tr>
          <tr><td><code>core/gesture_classifier.py</code> &amp; <code>industrial_advanced.py</code></td><td>NumPy / Math / HMAC-SHA256 / WebRTC</td><td>12 gestos invariantes por <code>palm_scale</code>, perfis RGB-D, <code>TeachAndRepeatEngine</code>, <code>ForceFeedbackSimulator</code>, <code>WebRTCSignalingManager</code> e HUD FLIR/NVG.</td></tr>
          <tr><td><code>core/serial_controller.py</code> &amp; <code>mao.py</code></td><td><code>pyserial</code>, <code>ssl</code> (TLSv1.3), Sockets, JSON</td><td>Gateway multi-protocolo (UART <code>MAOROBO_PROP_V3</code>, TCP TLS+HMAC, ROS 2 Bridge), Simulador, auto-detecção USB e Watchdog RTT.</td></tr>
          <tr><td><code>index.html</code>, <code>static/js/*.js</code> &amp; <code>*.bat</code></td><td>HTML5, CSS3, ES6, SVG, Web Speech/Audio API, PowerShell CIM</td><td>Launcher raiz auto-polling, HMI de 8 abas, gêmeo SVG 60 FPS (<code>hand_visualizer.js</code>), voz+FFT+TTS (<code>voice_controller.js</code>), <code>INICIAR_INMOOV.bat</code> e <code>PARAR_INMOOV.bat</code>.</td></tr>
          <tr><td><code>vetex_licensing/</code></td><td>FastAPI, PostgreSQL, SQLAlchemy, Psycopg2, Cryptography, Flask, HTTPX</td><td>Servidor Cloud B2B + Admin UI (5 KPIs), Ed25519, <code>hwid.py</code>, <code>flask_middleware.py</code>, <code>hardware_guard.py</code>, <code>audit_store.py</code> e <code>anti_rollback.py</code>.</td></tr>
          <tr><td><code>build_full_report.py</code>, <code>generate_report_pdf.py</code>, <code>generate_pdf.py</code></td><td>Python, Edge Headless, <code>pypdf</code>, Base64</td><td>Toolchain automatizada de geração de documentação técnica e dossiê de ROI em HTML/PDF ABNT.</td></tr>
        </tbody>
      </table>
      {fig_como_funciona}
    </div>

    <!-- CAPÍTULO 4 -->
    <div class="section-block">
      <h1 class="chapter-title" id="sec_4">4 VISÃO COMPUTACIONAL 3D, SOLVER BIOMECÂNICO E VOZ</h1>

      <h2 class="sub-title" id="sec_4_1">4.1 Aquisição UltraFastCamera, NMS Anatômico e Fail-Safe de 10 Frames</h2>
      <p>
        A <code>UltraFastCamera</code> desabilita transformações de hardware MSMF problemáticas no Windows e tenta em
        cascata <code>CAP_MSMF</code>, <code>CAP_DSHOW</code> (MJPG) e fallback padrão com <code>BUFFERSIZE = 1</code>,
        espelhando o quadro horizontalmente e redimensionando para <strong>480&times;360 (<code>INTER_LINEAR</code>)</strong>.
        O detector <code>MediaPipe Hands</code> (<code>max_num_hands=2</code>, <code>model_complexity=1</code>) passa por
        <strong>Supressão Não-Máxima (NMS) Anatômica</strong>: esqueletos sobrepostos pertencentes à mesma mão física são
        eliminados por <code>IoU &gt; 0,20</code>, interseção relativa <code>&gt; 0,38</code> e distâncias normalizadas entre
        centróides, pulsos e metacarpos médios, realizando desambiguação Esquerda/Direita quando há duas mãos separadas.
      </p>
      <p>
        Em perda total de rastreamento superior a <strong>10 quadros consecutivos</strong> (após carência de 120 ms
        contra <em>motion blur</em>), o <strong>Fail-Safe</strong> trava a postura segura (<code>HOLD_LAST</code> ou
        <code>NEUTRAL</code>) e alimenta o monitor de estresse mecânico (<code>NORMAL</code>, <code>WARNING</code>,
        <code>OVERLOAD</code>) considerando compressão de punho, pinça sustentada, torção nos batentes e oscilações rápidas.
      </p>

      <h2 class="sub-title" id="sec_4_2">4.2 Malha MANO (89V), Kalman 16D e Solver Multi-Critério 0..1000</h2>
      <p>
        O <code>MANOBiomechanicalSolver</code> reconstrói <strong>89 vértices volumétricos</strong> (21 juntas + 15 anéis
        ortonormais de 4 vértices + 4 cantos dorsais/palmares) sem distorcer os landmarks em visão frontal, aplicando o
        filtro isolado por mão <strong><code>PoseKalmanFilter16D</code></strong> (<code>process_noise=6.5</code>,
        <code>measurement_noise=2.2</code>, deadzone <code>0.6°</code>). O método legado
        <code>_map_pose_to_inmoov_servos()</code> calcula a abertura proporcional <code>0..1000</code> combinando ângulos
        3D com <code>z_weight = 0.85</code>, razões radiais normalizadas livres de singularidade no punho fechado
        (<code>rad_ratio</code> e <code>mcp_ratio</code> em vez de <code>d_pip_m</code>), corda 3D
        (<code>chord_ratio</code>) e gating <em>soft-min</em> para fechamento real em <code>0</code> exato, somado a EMA
        adaptativo (<code>&alpha; = 0,62..0,82</code>) e <em>snap</em> nos extremos (<code>&le; 0,08 &rarr; 0</code>;
        <code>&ge; 0,93 &rarr; 1000</code>).
      </p>

      <h2 class="sub-title" id="sec_4_3">4.3 Desacoplamento de Pulso, Polegar Ocluído e Anti-Jitter DZ(t)</h2>
      <ul>
        <li><strong>Desacoplamento de Pulso (<code>compute_decoupled_wrist_rotation</code>):</strong> Calcula o centroide ponderado <code>mcp_mid = 0.60·lm[9] + 0.20·lm[5] + 0.20·lm[13]</code>, aplica zonas mortas de <code>±7,0°</code> (2D) e <code>±13,0°</code> (deriva em Z enquanto <code>aspect_2d &ge; 0.48</code>) e ativa uma trava de <strong>300 ms</strong> quando a velocidade de flexão dos dedos é alta (somada à banda mínima de <code>4,0°</code>), mantendo o pulso travado em <code>90°</code> ao fechar o punho.</li>
        <li><strong>Retenção Anti-Oclusão do Polegar (<code>thumb_occluded</code>):</strong> Ao girar a mão entre <code>70°</code> e <code>75°</code> ocultando o polegar atrás da palma, o algoritmo recupera o último estado limpo em <code>_thumb_clean_history</code> (deque de 6 frames frontais) e bloqueia sobrescrita pelo classificador 2D até o retorno frontal.</li>
        <li><strong>Filtro Cartesiano Adaptativo (<code>CartesianAntiJitterFilter</code>):</strong> Combina WMA (5 frames) + EMA com zona morta dinâmica <em>DZ</em>(<em>t</em>) entre <code>1,8 mm</code> (repouso) e <code>0,4 mm</code> (movimento rápido ou pinça fina <code>&delta;<sub>pinch</sub></code>), mapeando perfis <code>MONOCULAR_METRIC</code> (4,5 mm), <code>REALSENSE_D435</code> (0,8 mm) e <code>OAK_D_STEREO</code> (1,1 mm).</li>
      </ul>

      <h2 class="sub-title" id="sec_4_4">4.4 AsyncArmTracker (6-DoF), Classificador Gestual, SVG e Voz FFT/TTS</h2>
      <p>
        O <strong><code>AsyncArmTracker</code></strong> combina <strong>65% MediaPipe Pose 3D + 35% Cinemática Inversa
        Analítica</strong> (EMA <code>&alpha; = 0,38</code>, fallback 100% IK se o cotovelo sair de quadro) gerando os 6 canais do
        braço (<code>j1..j6</code>) sem impacto temporal na mão.
      </p>
      <ul>
        <li><strong>Classificador Invariante (<code>core/gesture_classifier.py</code>):</strong> Catálogo <code>GESTURE_DEFINITIONS</code> com <strong>12 gestos nomeados</strong> + <code>CUSTOM</code> e posições <code>0..1000</code> (ex.: <code>OK = [350,350,1000,1000,1000]</code>, <code>PINCH = [360,380,0,0,0]</code>). Normaliza distâncias pela escala da palma <code>palm_scale = max(palm_len, palm_wid, 0.05)</code> com limiares <code>norm_pinch &lt; 0.42</code> (OK) e <code>&lt; 0.30</code> (PINCH) protegidos por <code>is_index_folded_in_fist</code> contra confusão com punho fechado.</li>
        <li><strong>Visualizador Vetorial SVG 60 FPS (<code>static/js/hand_visualizer.js</code>):</strong> Classe legada <code>InMoovHandVisualizer</code> renderiza a mão em <strong>SVG (<code>400&times;460</code>)</strong> via <code>requestAnimationFrame</code> (interpolação <code>0,2</code>, pulso <code>(wrist-90)*0.75</code>, filtro <code>feGaussianBlur</code>).</li>
        <li><strong>Voz + Analisador FFT + TTS (<code>static/js/voice_controller.js</code>):</strong> Classe legada <code>InMoovVoiceController</code> une <strong>Web Speech API</strong> (<code>pt-BR</code> contínua com auto-reinício), <strong>Web Audio API</strong> (<code>AudioContext</code> + <code>AnalyserNode</code>, <code>fftSize = 64</code>) desenhando barras espectrais em <code>&lt;canvas width="480" height="60"&gt;</code> e <strong>SpeechSynthesis API (TTS <code>pt-BR</code>, <code>rate = 1.1</code>)</strong>.</li>
      </ul>
      {fig_visao}
    </div>

    <!-- CAPÍTULO 5 -->
    <div class="section-block">
      <h1 class="chapter-title" id="sec_5">5 BANCADA DE TESTES INMOOV, FIRMWARE ESP32 E MULTI-PROTOCOLO</h1>

      <h2 class="sub-title" id="sec_5_1">5.1 Tecnologia Robótica InMoov (Testes), Bridge CH9102 e GPIO ESP32</h2>
      <p>
        Como bancada física experimental para validar a plataforma VETEX em bancada, utilizou-se a tecnologia
        robótica <em>open-source</em> <strong>InMoov</strong> (impressa em ABS/PETG com tendões de Dyneema/náilon e
        6 servos <strong>MG996R</strong> de alto torque alimentados por fonte chaveada isolada <strong>5 V / 10 A</strong>
        em estrela GND). Enquanto o script legado <code>mao.py</code> (porta <code>COM8</code>) atendeu ao protótipo em
        Arduino Nano, a bancada principal opera com microcontrolador <strong>ESP32</strong> via ponte
        <code>USB-Enhanced-SERIAL CH9102</code> (<code>VID:PID 1A86:55D4</code>, <code>115.200 bps</code>, validada em
        <code>COM5</code>). Ao abrir a porta no Windows, <code>SerialController.connect()</code> aplica
        <strong><code>dtr=False, rts=False</code> + pulso RTS de <code>80 ms</code></strong> para evitar travamento do
        auto-reset no pino <code>EN/BOOT</code>, lendo <code>READY,MAOROBO_PROP_V3</code> e enviando handshake
        <code>STATUS\n</code>.
      </p>
      <table>
        <thead>
          <tr>
            <th>Canal</th>
            <th>Atuador na Bancada InMoov</th>
            <th>GPIO ESP32</th>
            <th>Escala Entrada</th>
            <th>Pulso PWM Padrão (calibrável via <code>C</code>)</th>
          </tr>
        </thead>
        <tbody>
          <tr><td><code>f0</code>..<code>f4</code></td><td>Polegar, Indicador, Médio, Anelar, Mínimo</td><td><code>13, 12, 14, 27, 26</code></td><td><code>0 .. 1000</code></td><td><code>700 .. 2200 µs</code> (extensível até <code>2400 µs</code>)</td></tr>
          <tr><td><code>pulso</code></td><td>Servo Rotação do Punho</td><td><code>GPIO 25</code></td><td><code>0 .. 180°</code></td><td>Centro neutro <code>90°</code></td></tr>
        </tbody>
      </table>

      <h2 class="sub-title" id="sec_5_2">5.2 Protocolo MAOROBO_PROP_V3, Slew Rate e Keepalive de Watchdog</h2>
      <div class="code-block"># Sondagem validada em COM5 (ESP32 MAOROBO_PROP_V3 @ 115.200 bps)
P,&lt;f0&gt;,&lt;f1&gt;,&lt;f2&gt;,&lt;f3&gt;,&lt;f4&gt;,&lt;pulso&gt;\n  -> OK,P / ERR,FORMATO  (0..1000 dedos; 0..180 pulso; 1001/181 -> ERR)
STATUS\n                           -> STATUS,ID=MAOROBO_PROP_V3,mapping=13,12,14,27,26,25,config=1,pwm=1,...
LIMITS\n                           -> LIMITS,700,2200,...,700,2200
C,&lt;ch&gt;,&lt;min_us&gt;,&lt;max_us&gt;\n         -> OK,C,... (canal 0..4 entre 700..2400 us; &lt;700 -> ERR,LIMITES; canal 5 fixo)
U,&lt;ch&gt;,&lt;us&gt;\n                      -> OK,U     (teste direto em microssegundos 700..2400 us)
STOP\n                             -> OK,STOP  (desenergiza PWM imediatamente: pwm=0)</div>
      <p>
        O firmware desliga o PWM automaticamente após <strong><code>1,51 s</code></strong> sem novos pacotes
        (<em>Watchdog Embarcado</em>). Para sustentar gestos estáticos, o host reenvia automaticamente o último payload
        com período <strong>&ge; 0,35 s</strong> (<code>_haptic_rx_loop</code>) e <strong>&ge; 0,25 s</strong> em
        <code>send_command()</code>, respeitando <strong>40 Hz</strong> máximos (<code>25 ms</code>), <em>Slew Rate Limiter</em>
        e zona morta diferencial de <code>10</code> unidades (<code>2°</code> pulso) com <strong>bypass <code>hit_extreme</code></strong>
        nos pontos extremos <code>0</code> e <code>1000</code>.
      </p>

      <h2 class="sub-title" id="sec_5_3">5.3 Gateway UART/TCP/ROS2, Simulador, Watchdog RTT e Haptic V2</h2>
      <p>
        Em <code>core/serial_controller.py</code>, o <code>SerialController</code> suporta deduplicação
        (<code>_last_dedup_key</code>), modo <strong>Simulador transparente (<code>is_simulated=True</code>)</strong>
        quando desconectado de hardware físico, <strong>Watchdog Bidirecional RTT</strong> (<code>_heartbeat_loop</code> a
        cada <code>0,5 s</code>, 30 amostras, disparo em <code>RTT &gt; 250 ms</code> padrão configurável de
        <code>30..2000 ms</code> com injeção de latência para testes) e troca dinâmica entre 3 transportes:
      </p>
      <ul>
        <li><strong><code>SERIAL_UART</code>:</strong> Filtra VIDs/PIDs USB (<code>1A86</code>, <code>10C4</code>, <code>0403</code>, <code>303A</code>), descarta portas Bluetooth virtuais (<code>bluetooth</code>/<code>bthenum</code>), aplica cache <code>1,5 s</code> e reconecta automaticamente via <em>hot-plug</em> (<code>2,5 s</code>).</li>
        <li><strong><code>TCP_SOCKET</code>:</strong> Conecta a controladores industriais (<code>192.168.1.100:30002</code>, protocolos <code>INMOOV_IND_TCP_V2_TLS</code> / <code>INMOOV_IND_TCP_V2</code>) com <strong>TLSv1.3 (<code>TLS_AES_256_GCM_SHA384</code>)</strong> + <strong>HMAC-SHA256</strong> (chave <code>VETEX-DQBRN-2026-SEC</code>) em <code>JSON</code> ou <code>STRING</code>.</li>
        <li><strong><code>ROS2_BRIDGE</code>:</strong> Publica via <strong><code>rosbridge_suite v2.0</code></strong> (<code>127.0.0.1:9090</code>) mensagens <code>geometry_msgs/msg/PoseStamped</code> (<code>frame_id: base_link</code>) nos tópicos <code>/inmoov/teleop/cartesian_cmd</code> e <code>/inmoov/haptic_feedback</code>.</li>
        <li><strong>Telemetria Háptica &amp; Extensões (<code>INMOOV_HAPTIC_V2</code> / <code>industrial_advanced.py</code>):</strong> Lê correntes (mA) e pressão tátil FSR (N) comparando <code>&Delta;I &ge; 220 mA</code> ou <code>F &ge; 4,2 N</code> para alerta de colisão, somando ainda sinalização <strong>WebRTC</strong> (<code>H.264/VP8</code>, SCTP 30 Hz), <code>TeachAndRepeatEngine</code> e pós-processamento tático OpenCV (FLIR / NVG / Anti-Fumaça).</li>
      </ul>
      {fig_conexao}
    </div>

    <!-- CAPÍTULO 6 -->
    <div class="section-block">
      <h1 class="chapter-title" id="sec_6">6 SEGURANÇA LOCAL, AUTH SQLITE E LICENCIAMENTO B2B</h1>

      <h2 class="sub-title" id="sec_6_1">6.1 Autenticação Local, Middleware HTTP e Persistência SQLite</h2>
      <p>
        Todas as rotas operacionais e o canal <code>/ws</code> (encerrado com código <code>4401</code> se não autenticado)
        são blindados por <code>security_and_cache_middleware</code> em <code>server.py</code> e pelo gerenciador
        <code>VetexAuthManager</code> (<code>core/auth_manager.py</code>) sobre SQLite (<code>data/vetex_auth.db</code>,
        tabelas <code>operadores</code> e <code>sessoes_auditoria</code>). As senhas utilizam
        <strong>PBKDF2-HMAC-SHA256 (120.000 iterações + salt 16 bytes)</strong>. O acesso local aceita exclusivamente a
        conta homologada <code>desenvolvedor</code> / <code>1234</code> (sem dicas visuais de credencial no login e com
        botão explícito de <strong>Sair da Conta</strong> disparando <code>POST /api/auth/logout</code>, invalidação de
        token e desligamento da webcam).
      </p>

      <h2 class="sub-title" id="sec_6_2">6.2 Arquitetura Cloud + Local (FastAPI, PostgreSQL e 5 KPIs Admin)</h2>
      <p>
        Para viabilizar o modelo B2B a <strong>R$ 75.000,00 por licença</strong>, o ecossistema
        <code>vetex_licensing/</code> (stack <code>fastapi</code>, <code>uvicorn</code>, <code>sqlalchemy</code>,
        <code>psycopg2-binary</code>, <code>cryptography</code>, <code>flask</code>, <code>requests</code>,
        <code>httpx</code>, <code>python-dotenv</code>) divide-se em Cloud Server + Painel Web Admin + Cliente Local:
      </p>
      <div class="diagram-box">[CLIENTE LOCAL VETEX (Flask + HardwareGuard)]    [CLOUD SERVER (FastAPI + PostgreSQL/Supabase)]
  ├─ Cascata Online (timeout 3,0s) ───────────────▶ POST /api/ativar    (HWID lock + .lic Ed25519)
  ├─ Fallback Offline (até 15 dias)                POST /api/heartbeat (renova .lic / revoga remota)
  │   └─ Anti-Rollback AES-256-GCM (skew &le; 300s)    GET  /admin         (5 KPIs, busca, reset HWID)</div>
      <p>
        O banco relacional (<code>database/schema.sql</code>) define <code>clientes</code>, <code>licencas</code>
        (<code>valor_contrato DEFAULT 75000.00</code>, <code>dias_offline_permitidos DEFAULT 15</code>),
        <code>maquinas</code> e <code>logs_uso</code>, somados à view <code>vw_kpi_financeiro_operacional</code>. O
        Painel Admin Web (<code>cloud_server/admin_ui/</code>) apresenta <strong>5 cards KPI em tempo real</strong>:
        Faturamento Total Ativo, Receita Paga vs. Pendente, Próximas do Vencimento (&le; 30d), Estações <em>"Online Agora"</em>
        (&lt; 5 min) e Horas Operadas Totais — com busca por empresa/CNPJ/chave, filtro por status e botões de gerar
        licença, resetar HWID e revogação remota instantânea.
      </p>

      <h2 class="sub-title" id="sec_6_3">6.3 Ed25519, HWID Multiplataforma, Guards Flask e Anti-Rollback AES-GCM</h2>
      <ul>
        <li><strong>Ed25519 (<code>shared/crypto_ed25519.py</code>):</strong> O cliente embarca somente a chave pública Base64/PEM; adulteração de 1 byte no arquivo <code>.lic</code> gera <code>LicenseSignatureError</code>.</li>
        <li><strong>HWID Multiplataforma (<code>shared/hwid.py</code>):</strong> Gera <code>VETEX-HWID-&lt;32 hex SHA-256&gt;</code> combinando no Windows o <code>MachineGuid</code> (<code>HKLM\SOFTWARE\Microsoft\Cryptography</code>) + Serial do Volume (<code>vol C:</code>), ou <code>/etc/machine-id</code> no Linux, além de MAC (<code>uuid.getnode()</code>), arquitetura e CPU.</li>
        <li><strong>Middleware &amp; Guardião Físico (<code>flask_middleware.py</code> + <code>hardware_guard.py</code>):</strong> <code>install_vetex_middleware</code> protege rotas fora de <code>EXEMPT_PATHS</code> retornando HTTP <code>403 LICENCA_INVALIDA</code> ou <code>401 OPERADOR_NAO_AUTENTICADO</code>; já <code>HardwareAccessGuard</code> lança <code>HardwareBlockedError</code> em <code>open_camera()</code>/<code>open_serial()</code> e aciona <code>force_release_all()</code> na revogação.</li>
        <li><strong>Auditoria Offline &amp; Anti-Rollback (<code>audit_store.py</code> + <code>anti_rollback.py</code> + <code>app_vetex_flask.py</code>):</strong> <code>LocalAuditStore</code> registra operadores (PBKDF2 100k) e sessões com fila <code>synced = 0/1</code> para upload no próximo heartbeat; <code>anti_rollback.py</code> cifra em dupla cópia (<code>.anchor</code>/.<code>bak</code>) o maior timestamp com <strong>AES-256-GCM + HKDF-SHA256</strong> bloqueando atraso de relógio superior a <code>300 s</code>.</li>
      </ul>
    </div>

    <!-- CAPÍTULO 7 -->
    <div class="section-block">
      <h1 class="chapter-title" id="sec_7">7 INTERFACE HMI/SCADA (8 ABAS), LAUNCHER, BATCH E API</h1>

      <h2 class="sub-title" id="sec_7_1">7.1 As 8 Abas Operacionais, Sparklines SVG, Launcher e Scripts .BAT</h2>
      <p>
        A interface web em <code>static/index.html</code> (classe legada <code>InMoovApp</code> em <code>static/js/app.js</code>,
        fontes <code>Inter</code>, <code>Outfit</code>, <code>JetBrains Mono</code> e <code>Font Awesome 6.5.1</code>)
        organiza a operação em <strong>8 abas laterais</strong>: <em>Dashboard</em>, <em>Visão</em>, <em>Controle</em>,
        <em>Voz</em>, <em>Conexão</em>, <em>Configurações</em>, <em>Como Funciona</em> e <em>Histórico</em> — somadas a
        <strong>3 sparklines SVG</strong> em tempo real (FPS, Latência, Jitter), exibição do HWID no login, opção
        <em>Lembrar sessão</em>, alternar visibilidade da senha e modais de confirmação de Logout e E-Stop. Na raiz,
        <code>index.html</code> realiza <em>auto-polling</em> em <code>http://127.0.0.1:8000/api/status</code> para
        redirecionamento automático, enquanto os scripts Windows <code>INICIAR_INMOOV.bat</code> e
        <code>PARAR_INMOOV.bat</code> (via PowerShell CIM <code>Get-CimInstance Win32_Process</code>) automatizam partida e
        encerramento limpo liberando câmera e serial.
      </p>
      {fig_dashboard}
      {fig_controle}
      {fig_config}
      {fig_historico}

      <h2 class="sub-title" id="sec_7_2">7.2 Especificação de Endpoints REST e Canal WebSocket (/ws)</h2>
      <table>
        <thead>
          <tr>
            <th style="width: 14%;">Método</th>
            <th style="width: 34%;">Rota / Endpoint</th>
            <th style="width: 52%;">Finalidade Técnica</th>
          </tr>
        </thead>
        <tbody>
          <tr><td><code>POST/GET</code></td><td><code>/api/auth/login</code>, <code>/logout</code>, <code>/me</code>, <code>/sessions</code></td><td>Autenticação exclusiva <code>desenvolvedor</code>, HWID da estação, cookie <code>vetex_session</code> e auditoria SQLite.</td></tr>
          <tr><td><code>WS / GET</code></td><td><code>/ws</code> · <code>/api/status</code> · <code>/api/video_feed</code></td><td>Telemetria 30 Hz (mão/braço 6-DoF, 20 últimos eventos, háptica) e stream MJPEG HUD.</td></tr>
          <tr><td><code>POST</code></td><td><code>/api/mode</code>, <code>/manual</code>, <code>/preset</code>, <code>/voice</code>, <code>/emergency_stop</code></td><td>Arbitragem de modo, sliders <code>0..1000</code>, 12 gestos, NLP voz PT-BR e parada PWM <code>STOP\n</code>.</td></tr>
          <tr><td><code>GET/POST</code></td><td><code>/api/serial/*</code> · <code>/api/comm/mode</code></td><td>Auto-detecção USB, handshake <code>STATUS</code> ESP32 e troca UART / TCP TLS / ROS 2.</td></tr>
          <tr><td><code>POST/GET</code></td><td><code>/api/vision/*</code> · <code>/webrtc/*</code> · <code>/teach_repeat</code> · <code>/documentacao</code></td><td>Controles MediaPipe/HUD/RGB-D, sinalização WebRTC, trajetórias e entrega dinâmica deste manual Markdown.</td></tr>
        </tbody>
      </table>
    </div>

    <!-- CAPÍTULO 8 -->
    <div class="section-block">
      <h1 class="chapter-title" id="sec_8">8 RESULTADOS EXPERIMENTAIS E VALIDAÇÃO DE BANCADA</h1>

      <h2 class="sub-title" id="sec_8_1">8.1 Desempenho Temporal, FPS Real e Latência Ponta a Ponta</h2>
      <p>
        Nos ensaios instrumentados sobre webcam USB padrão (<code>480x360</code> bilinear, MediaPipe
        <code>model_complexity=1</code>), o sistema sustentou <strong>27,6 a 31,7 FPS</strong> com tempo de inferência
        do solver biomecânico + Kalman 16D em <strong>~0,83 ms/quadro</strong> e latência total ponta a ponta
        (captura USB até despacho serial UART) inferior a <strong>35 ms (~32,4 ms medidos)</strong>.
      </p>

      <h2 class="sub-title" id="sec_8_2">8.2 Bateria de Testes Cinemáticos, Hardware Serial e Suíte E2E</h2>
      <table>
        <thead>
          <tr>
            <th style="width: 28%;">Caso de Teste Validado</th>
            <th style="width: 34%;">Estímulo / Condição Aplicada</th>
            <th style="width: 28%;">Resultado Observado</th>
            <th style="width: 10%;">Status</th>
          </tr>
        </thead>
        <tbody>
          <tr><td>Mapeamento Aberto / Punho Fechado</td><td>Extensão máxima e punho 3D achatado (<code>z_scale=0.35</code>)</td><td><code>[1000]*5</code> e fechamento integral <code>[0]*5</code> sem travamento</td><td><span class="badge-ok">PASS</span></td></tr>
          <tr><td>Desacoplamento de Pulso</td><td>Flexão rápida com deriva induzida <code>z_drift=0.04</code></td><td>Pulso mantido em <code>90°</code> (trava 300 ms / limiar 4°)</td><td><span class="badge-ok">PASS</span></td></tr>
          <tr><td>Oclusão Lateral do Polegar</td><td>Giro lateral <code>70°–75°</code> (<code>thumb_occluded=True</code>)</td><td>Polegar retido fielmente em <code>1000</code>, <code>0</code> ou <code>234</code></td><td><span class="badge-ok">PASS</span></td></tr>
          <tr><td>Bancada Física InMoov (<code>COM5</code>)</td><td>CH9102 <code>115.200 bps</code>, keepalive <code>&ge; 0,35 s</code> vs. watchdog <code>1,51 s</code></td><td>Banner <code>READY,MAOROBO_PROP_V3</code>; <code>pwm=1, erros=0, timeouts=0</code></td><td><span class="badge-ok">PASS</span></td></tr>
          <tr><td>Segurança Local &amp; Suíte B2B E2E</td><td>Auth PBKDF2 + <code>tests/test_end_to_end.py</code></td><td>Login/Logout auditado; <strong>8/8 cenários B2B aprovados</strong> (Ed25519/AES-GCM)</td><td><span class="badge-ok">PASS</span></td></tr>
        </tbody>
      </table>
    </div>

    <!-- CAPÍTULO 9 -->
    <div class="section-block">
      <h1 class="chapter-title" id="sec_9">9 PROPOSTA COMERCIAL, CUSTOS E ANÁLISE DE GANHOS (ROI)</h1>

      <h2 class="sub-title" id="sec_9_1">9.1 Estrutura de Custos: BOM Óptica, Bancada InMoov, P&amp;D e OPEX Cloud</h2>
      <table>
        <thead>
          <tr>
            <th style="width: 32%;">Camada de Custo</th>
            <th style="width: 46%;">Detalhamento Técnico-Financeiro</th>
            <th style="width: 22%;" class="num">Valor Estimado (BRL)</th>
          </tr>
        </thead>
        <tbody>
          <tr><td><strong>Estação Óptica Base (Cliente Final)</strong></td><td>Webcam USB Full HD 60 FPS (opcionais: RGB-D R$ 1.800–2.500, LED R$ 120, PC dedicado R$ 4.000)</td><td class="num"><strong>R$ 350,00</strong></td></tr>
          <tr><td><strong>Bancada de Testes InMoov Completa</strong></td><td>Impressão 3D (R$ 180) + 6x MG996R (R$ 330) + ESP32 CH9102 (R$ 55) + Fonte 5V/10A (R$ 95) + Tendões (R$ 80) + Háptica INA219/FSR opcional (R$ 390) + Webcam (R$ 350)</td><td class="num"><strong>~R$ 1.480,00</strong><br><span style="font-size:7pt;color:#64748b;">(R$ 1.090 s/ Háptica V2)</span></td></tr>
          <tr><td><strong>Engenharia P&amp;D Equivalente (5 Frentes)</strong></td><td>~1.360 horas sênior acumuladas (Visão/MANO 420h, Embarcado/Multi-protocolo 260h, FastAPI/HMI/WebRTC 360h, Segurança/B2B 220h, QA/Bancada InMoov 100h)</td><td class="num"><strong>R$ 176.700 – R$ 218.400</strong></td></tr>
          <tr><td><strong>OPEX Cloud Servidor B2B</strong></td><td>PostgreSQL gerenciado (Supabase/RDS) + VPS FastAPI + Backups/DNS</td><td class="num"><strong>R$ 220 – R$ 370 / mês</strong><br><span style="font-size:7pt;color:#64748b;">(R$ 2.640 – R$ 4.440/ano)</span></td></tr>
        </tbody>
      </table>

      <h2 class="sub-title" id="sec_9_2">9.2 Modelos Comerciais e Quadro Comparativo vs. Luvas Hápticas</h2>
      <p>
        O VETEX posiciona-se comercialmente em três faixas: <strong>Licença B2B Standard</strong>
        (<strong>R$ 75.000,00</strong> + R$ 350 webcam), <strong>Pacote Enterprise Multi-Célula</strong>
        (<strong>R$ 100.000,00</strong> + R$ 350/célula) e <strong>Expansão Marginal em Software Próprio</strong>
        (<strong>R$ 350,00/posto</strong>), superando drasticamente o custo das luvas hápticas comerciais (câmbio
        R$ 5,80/USD + importação):
      </p>
      <table>
        <thead>
          <tr>
            <th style="width: 24%;">Solução / Concorrente</th>
            <th style="width: 30%;">Tecnologia de Captura</th>
            <th style="width: 22%;" class="num">Custo Estimado no Brasil</th>
            <th style="width: 24%;">Manutenção / Fragilidade</th>
          </tr>
        </thead>
        <tbody>
          <tr><td><strong>SenseGlove Nova 2 / R1</strong></td><td>Force Feedback ativo + IMUs / Exoesqueleto</td><td class="num">R$ 38.000 – R$ 100.000 (+US$ 1.2k/ano)</td><td>Cabos, velcros, calibração IMU e têxtil</td></tr>
          <tr><td><strong>Manus Quantum Metagloves</strong></td><td>Sensores magnéticos nos dedos</td><td class="num">R$ 40.000 – R$ 58.000 (+US$ 1.5k/ano)</td><td>Sensível a interferência ferromagnética</td></tr>
          <tr><td><strong>HaptX Gloves G1</strong></td><td>Microfluídica pneumática + Airpack</td><td class="num">R$ 72.000 – R$ 90.000 (+US$ 5.94k/ano)</td><td>Mangueiras, compressor e SDK caro</td></tr>
          <tr><td><strong>CyberGlove III</strong></td><td>18–22 sensores piezorresistivos</td><td class="num">R$ 80.000 – R$ 100.000</td><td>Degradação por suor e drift angular</td></tr>
          <tr><td><strong>Plataforma VETEX</strong></td><td><strong>Visão 3D Contactless + Kalman 16D</strong></td><td class="num"><strong>R$ 350 (Expansão) / R$ 75.350 (B2B)</strong></td><td><strong>Zero desgaste físico e zero higienização</strong></td></tr>
        </tbody>
      </table>

      <h2 class="sub-title" id="sec_9_3">9.3 TCO (24/36m), Produtividade (+195,9 h/ano), Payback e Receita B2B</h2>
      <table>
        <thead>
          <tr>
            <th style="width: 34%;">Cenário Comparativo (2 Turnos/Dia · 250 Dias/Ano)</th>
            <th style="width: 20%;" class="num">Luvas Físicas</th>
            <th style="width: 22%;" class="num">Plataforma VETEX</th>
            <th style="width: 24%;" class="num">Economia Líquida</th>
          </tr>
        </thead>
        <tbody>
          <tr><td><strong>1 Bancada — TCO 24 Meses (B2B R$ 75k)</strong></td><td class="num">R$ 141.520,00</td><td class="num"><strong>R$ 75.350,00</strong></td><td class="num"><span class="badge-save">R$ 66.170 (▼ 46,76%)</span></td></tr>
          <tr><td><strong>1 Bancada — TCO 24 Meses (Expansão Marginal)</strong></td><td class="num">R$ 141.520,00</td><td class="num"><strong>R$ 350,00</strong></td><td class="num"><span class="badge-save">R$ 141.170 (▼ 99,75%)</span></td></tr>
          <tr><td><strong>1 Bancada — TCO 36 Meses (B2B vs. +3º Ano OPEX)</strong></td><td class="num">R$ 157.470,00</td><td class="num"><strong>R$ 75.350,00</strong></td><td class="num"><span class="badge-save">R$ 82.120 (▼ 52,15%)</span></td></tr>
          <tr><td><strong>5 Bancadas — TCO 24 Meses (Enterprise R$ 100k)</strong></td><td class="num">R$ 707.600,00</td><td class="num"><strong>R$ 101.750,00</strong></td><td class="num"><span class="badge-save">R$ 605.850 (▼ 85,62%)</span></td></tr>
        </tbody>
      </table>

      <div class="success-box">
        <strong>Produtividade Monetizada (+195,9 h/ano) &amp; Payback:</strong> Eliminando <strong>97,9%</strong> do tempo de
        vestimenta/higienização entre turnos (de 24 min para &lt; 30 s por turno), o VETEX recupera <strong>195,9 horas
        produtivas anuais</strong> por célula (<strong>R$ 35.262 a R$ 68.565/ano</strong> a R$ 180–350/h) somadas a
        <strong>R$ 15.950/ano</strong> em OPEX evitado (total de R$ 51.212 a R$ 84.515/ano). O <strong>Payback sobre a
        licença B2B de R$ 75.350 ocorre em 10,7 a 17,6 meses</strong> (ou imediato no Mês 0 frente ao CAPEX de luvas).
        Para a fornecedora B2B, considerando OPEX Cloud médio de R$ 3.600–6.000/ano: <strong>3 licenças</strong> já
        quitam integralmente o P&amp;D (R$ 225.000 brutos, margem 98,4%); <strong>10 licenças</strong> atingem
        <strong>R$ 750.000</strong> e <strong>20 licenças</strong> alcançam <strong>R$ 1.500.000,00</strong> (margem 99,6%).
      </div>
    </div>

    <!-- CAPÍTULO 10 -->
    <div class="section-block">
      <h1 class="chapter-title" id="sec_10">10 ROADMAP, GLOSSÁRIO, REFERÊNCIAS E CONCLUSÃO</h1>

      <h2 class="sub-title" id="sec_10_1">10.1 Roadmap de Evolução Tecnológica</h2>
      <ul>
        <li><strong>Curto Prazo:</strong> PCB SMD dedicada com ESP32-S3 e INA219 integrados por canal para telemetria háptica contínua e expansão bimanual simultânea em hardware.</li>
        <li><strong>Médio Prazo:</strong> Ativação em produção das SDKs <code>pyrealsense2</code> / <code>depthai</code> já mapeadas em <code>DEPTH_SENSOR_PROFILES</code> e runtime ONNX/TensorRT abaixo de 18 ms.</li>
        <li><strong>Longo Prazo:</strong> Ponte ROS 2 DDS direta para células industriais multi-robô e exportação de trajetórias <code>Teach &amp; Repeat</code> para treinamento de políticas visuo-motoras (<em>Imitation Learning</em>).</li>
      </ul>

      <h2 class="sub-title" id="sec_10_2">10.2 Glossário Técnico e Referências Normativas</h2>
      <ul>
        <li><strong>Tecnologia InMoov &amp; <code>MAOROBO_PROP_V3</code>:</strong> Plataforma robótica impressa em 3D (Gaël Langevin) adotada como bancada de testes com firmware ESP32 proporcional <code>0..1000</code> e watchdog <code>1,51 s</code>.</li>
        <li><strong><code>MANOBiomechanicalSolver</code> / <code>PoseKalmanFilter16D</code> / <code>AsyncArmTracker</code>:</strong> Solucionador com malha de 89 vértices, filtro Kalman 16D e fusão de braço 65% Pose 3D + 35% IK Analítica.</li>
        <li><strong>Ed25519 / HWID / AES-256-GCM / PBKDF2-SHA256:</strong> Pilares criptográficos de assinatura de licenças, vínculo de estação (<code>MachineGuid</code> + Volume), proteção <em>anti-rollback</em> e hash de credenciais.</li>
        <li><strong>Referências:</strong> MediaPipe (Google Research); Romero et al. — <em>Embodied Hands (MANO)</em>; Gaël Langevin — <em>InMoov Open-Source Robot</em>; RFC 8032 (Ed25519); NIST SP 800-38D (AES-GCM); RFC 5869 (HKDF); ABNT NBR 14724 / NR-17 / DQBRN NB4.</li>
      </ul>

      <h1 class="chapter-title" id="sec_conc">CONCLUSÃO TÉCNICA E CONSIDERAÇÕES FINAIS</h1>
      <p>
        A <strong>Plataforma VETEX</strong> comprova técnica, operacional e financeiramente que a teleoperação robótica
        por visão computacional 3D <em>contactless</em> substitui com vantagem absoluta as luvas hápticas vestíveis.
        Validado experimentalmente na bancada aberta <strong>InMoov</strong> (<code>COM5</code>, firmware
        <code>MAOROBO_PROP_V3</code> com keepalive preventivo), o sistema entregou operação fluida entre
        <strong>27,6 e 31,7 FPS</strong> com latência <strong>&lt; 35 ms</strong>, controle contínuo <code>0..1000</code>,
        pulso desacoplado, retenção do polegar sob oclusão lateral, arquitetura multi-protocolo
        <em>hardware-agnostic</em> e blindagem comercial B2B completa (<strong>Ed25519 + HWID + Anti-Rollback AES-256-GCM</strong>)
        aprovada em <strong>8/8 cenários E2E</strong> — viabilizando economias de até <strong>85,62% em 5 células
        (R$ 605.850,00)</strong> e <strong>+195,9 h/ano</strong> de produtividade por estação.
      </p>
    </div>
    """


def detect_section_pages(pdf_path):
    """Detecta em qual página do PDF final cada seção aparece, calibrando após o Sumário."""
    reader = pypdf.PdfReader(pdf_path)
    total_inner = len(reader.pages)

    norm_pages = []
    for idx in range(total_inner):
        raw_txt = reader.pages[idx].extract_text() or ""
        norm_pages.append(" ".join(raw_txt.split()).lower())

    body_start_idx = 1
    for idx in range(total_inner):
        if "resumo executivo" in norm_pages[idx] and "orientador: prof. alex monteiro" in norm_pages[idx]:
            body_start_idx = idx
            break

    page_map = {}
    for _, sec_id, search_term, _ in SECTIONS_META:
        term_norm = " ".join(search_term.split()).lower()
        found_page = None
        for idx in range(body_start_idx, total_inner):
            if term_norm in norm_pages[idx]:
                found_page = idx + 2
                break
        if found_page is None:
            found_page = body_start_idx + 2
        page_map[sec_id] = found_page
    return page_map


def render_edge(html_file, out_pdf):
    """Renderiza arquivo HTML para PDF A4 utilizando Microsoft Edge em modo headless."""
    if not os.path.exists(EDGE_EXE):
        raise FileNotFoundError(f"Microsoft Edge não encontrado em {EDGE_EXE}")
    file_url = "file:///" + html_file.replace("\\", "/")
    cmd = [
        EDGE_EXE,
        "--headless=new",
        "--disable-gpu",
        "--no-sandbox",
        "--no-pdf-header-footer",
        f"--print-to-pdf={out_pdf}",
        file_url,
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0 or not os.path.exists(out_pdf):
        raise RuntimeError(f"Falha ao gerar PDF via Edge: {res.stderr or res.stdout}")


def write_full_html(page_map, screens, body_html):
    """Grava HTML completo unindo CSS, Sumário calibrado e corpo técnico."""
    toc_html = build_toc_html(page_map)
    full_html = (
        "<!DOCTYPE html>\n"
        '<html lang="pt-BR">\n'
        "<head>\n"
        '<meta charset="UTF-8" />\n'
        "<title>Relatório Técnico Detalhado — Plataforma VETEX</title>\n"
        f"{CSS_STYLE}\n"
        "</head>\n"
        "<body>\n"
        f"{toc_html}\n"
        f"{body_html}\n"
        "</body>\n"
        "</html>\n"
    )
    with open(HTML_PATH, "w", encoding="utf-8") as f:
        f.write(full_html)


def generate_pdf():
    """Executa compilação em 2 passes para calibrar dinamicamente o Sumário e unir à Capa SENAI."""
    if not os.path.exists(ORIGINAL_PDF_PATH):
        raise FileNotFoundError(f"Capa institucional não encontrada: {ORIGINAL_PDF_PATH}")

    screens = load_screens_b64()
    body_html = build_body_html(screens)

    dummy_map = {sec_id: "--" for _, sec_id, _, _ in SECTIONS_META}
    write_full_html(dummy_map, screens, body_html)
    render_edge(HTML_PATH, TEMP_INNER_PDF)

    calibrated_map = detect_section_pages(TEMP_INNER_PDF)

    write_full_html(calibrated_map, screens, body_html)
    render_edge(HTML_PATH, TEMP_INNER_PDF)

    cover_reader = pypdf.PdfReader(ORIGINAL_PDF_PATH)
    inner_reader = pypdf.PdfReader(TEMP_INNER_PDF)

    writer = pypdf.PdfWriter()
    writer.add_page(cover_reader.pages[0])
    for page in inner_reader.pages:
        writer.add_page(page)

    with open(FINAL_PDF_PATH, "wb") as f:
        writer.write(f)

    if os.path.exists(TEMP_INNER_PDF):
        os.remove(TEMP_INNER_PDF)

    total_pages = len(writer.pages)
    print(f"PDF oficial gerado com sucesso: {FINAL_PDF_PATH} ({total_pages} páginas)")
    print(f"HTML completo salvo em: {HTML_PATH}")
    return total_pages, calibrated_map


if __name__ == "__main__":
    pages, pmap = generate_pdf()
    print("Mapa de páginas calibrado:")
    for label, sec_id, _, _ in SECTIONS_META:
        print(f"  p.{pmap[sec_id]:>2} - {label}")
