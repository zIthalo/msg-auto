# -*- coding: utf-8 -*-
"""Paletas de cores (tema claro e escuro) e o mapeamento "papel do widget ->
opções de cor do Tk". Tudo aqui é puro (sem Tkinter): fácil de testar.

Visual: painel lateral azul-marinho, destaque âmbar (a cor do raio do ícone),
botões retos.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class Paleta:
    nome: str
    win: str              # fundo das janelas e painéis
    borda: str
    texto: str
    mutado: str           # texto secundário
    campo: str            # fundo de campos de texto e listas
    acento: str           # destaque (foco, seleção)
    texto_acento: str     # texto sobre o acento
    sidebar: str
    sidebar_texto: str
    sidebar_ativo: str
    sidebar_mutado: str
    linha_sel_bg: str     # linha selecionada nas listas / botão em foco
    linha_sel_texto: str
    chip_texto: str       # destaque do comando nas listas
    cab_bg: str           # fundo do cabeçalho (assinatura/saudação)
    cab_texto: str
    primario_bg: str      # botão principal
    primario_texto: str
    ok: str               # "ativado"


CLARO = Paleta(
    nome="claro", win="#FFFFFF", borda="#C9CFDA", texto="#1A2233", mutado="#4A566B", campo="#FFFFFF",
    acento="#FFB300", texto_acento="#14213D", sidebar="#14213D", sidebar_texto="#E6EAF2",
    sidebar_ativo="#22345C", sidebar_mutado="#B7C0D3", linha_sel_bg="#FFF4D6", linha_sel_texto="#1A2233",
    chip_texto="#14213D", cab_bg="#FFF1C2", cab_texto="#5A3B00", primario_bg="#14213D",
    primario_texto="#FFFFFF", ok="#0A7D2C",
)

ESCURO = Paleta(
    nome="escuro", win="#161B26", borda="#2A3347", texto="#E6EAF2", mutado="#9AA6BD", campo="#0F141D",
    acento="#FFB300", texto_acento="#0B1220", sidebar="#0B1220", sidebar_texto="#E6EAF2",
    sidebar_ativo="#1B2A4A", sidebar_mutado="#9AA6BD", linha_sel_bg="#2A2412", linha_sel_texto="#E6EAF2",
    chip_texto="#FFD866", cab_bg="#3A2E0A", cab_texto="#FFD866", primario_bg="#FFB300",
    primario_texto="#0B1220", ok="#4ADE80",
)

FONTE = ("Segoe UI", 10)
FONTE_NEGRITO = ("Segoe UI", 10, "bold")
FONTE_PEQUENA = ("Segoe UI", 9)
FONTE_TITULO = ("Segoe UI", 16, "bold")
FONTE_SIDEBAR = ("Segoe UI", 15, "bold")


def paleta_por_nome(nome: str) -> Paleta:
    return ESCURO if nome == "escuro" else CLARO


def configuracao_widget(classe: str, papel: str, p: Paleta) -> dict:
    """Opções de cor/borda do Tk para um widget da `classe` Tk com o `papel`.

    Papéis: janela, painel, sidebar, texto, titulo, mutado, sidebar_titulo,
    sidebar_mutado, previa, botao, primario, nav, nav_ativo, caixa, check.
    """
    if classe in ("Tk", "Toplevel"):
        return {"bg": p.win}

    if classe == "Frame":
        return {"bg": {"sidebar": p.sidebar, "borda": p.borda, "campo": p.campo}.get(papel, p.win)}

    if classe == "Label":
        cores = {
            "texto": (p.win, p.texto),
            "titulo": (p.win, p.texto),
            "mutado": (p.win, p.mutado),
            "sidebar_titulo": (p.sidebar, p.acento),
            "sidebar_mutado": (p.sidebar, p.sidebar_mutado),
            "previa": (p.cab_bg, p.cab_texto),
        }
        bg, fg = cores.get(papel, (p.win, p.texto))
        return {"bg": bg, "fg": fg}

    if classe == "Button":
        botoes = {
            "botao": dict(bg=p.win, fg=p.texto, activebackground=p.linha_sel_bg,
                          activeforeground=p.texto, highlightbackground=p.borda, highlightcolor=p.acento),
            "primario": dict(bg=p.primario_bg, fg=p.primario_texto, activebackground=p.primario_bg,
                             activeforeground=p.primario_texto, highlightbackground=p.primario_bg,
                             highlightcolor=p.primario_texto),
            "nav": dict(bg=p.sidebar, fg=p.sidebar_texto, activebackground=p.sidebar_ativo,
                        activeforeground=p.sidebar_texto, highlightbackground=p.sidebar,
                        highlightcolor=p.acento),
            "nav_ativo": dict(bg=p.sidebar_ativo, fg=p.acento, activebackground=p.sidebar_ativo,
                              activeforeground=p.acento, highlightbackground=p.sidebar_ativo,
                              highlightcolor=p.acento),
        }
        cfg = dict(botoes.get(papel, botoes["botao"]))
        cfg.update(relief="flat", bd=0, highlightthickness=1)
        return cfg

    if classe in ("Entry", "Text"):
        cfg = dict(bg=p.campo, fg=p.texto, insertbackground=p.texto, selectbackground=p.acento,
                   selectforeground=p.texto_acento, relief="flat", bd=0, highlightthickness=1,
                   highlightbackground=p.borda, highlightcolor=p.acento)
        if classe == "Text":
            cfg.update(padx=8, pady=6)
        return cfg

    if classe == "Checkbutton":
        return dict(bg=p.win, fg=p.texto, activebackground=p.win, activeforeground=p.texto,
                    selectcolor=p.campo, highlightbackground=p.win, bd=0)

    return {}
