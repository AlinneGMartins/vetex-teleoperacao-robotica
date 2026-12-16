"""
Wrapper de compatibilidade para execução do gerador oficial do Relatório Técnico.
Redireciona para build_full_report.py eliminando duplicação de código.
"""
import runpy

if __name__ == "__main__":
    runpy.run_module("build_full_report", run_name="__main__")
