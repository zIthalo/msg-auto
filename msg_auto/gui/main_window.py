# -*- coding: utf-8 -*-
import logging
import traceback
import tkinter as tk
from tkinter import messagebox, ttk

from ..palette import FONTE_PEQUENA, FONTE_SIDEBAR, FONTE_TITULO
from ..version import __version__
from .app_icon import aplicar_icone
from .confirm_dialog import ConfirmDialog
from .edit_window import EditWindow
from .list_window import ListWindow
from .register_window import RegisterWindow
from .signature_window import SignatureWindow
from .update_window import UpdateWindow
from .window_placement import MainWindowPositionKeeper

NOME_APP = "MSG Auto"


class MainWindow(tk.Tk):
    """Janela principal: menu lateral (1 Mensagens, 2 Assinatura, 3 Limpeza,
    4 Tema, 5 Sair) e a lista de mensagens com busca.

    Teclado: números 1-5 acionam o menu (exceto digitando na busca); na lista,
    ↑/↓ navegam, Enter edita, Delete exclui; Ctrl+N cria, Ctrl+F busca.
    O ESC não fecha o programa.
    """

    LARGURA, ALTURA = 940, 580

    def __init__(self, app):
        super().__init__()
        self.app = app
        self.service = app.command_service
        self.tema = app.tema
        self._ids = {}          # id da linha da lista -> comando
        self._acoes = {}        # tecla do menu -> ação
        self._com_foco = False
        self._janela_update = None

        aplicar_icone(self)
        self.title(NOME_APP)
        self.minsize(820, 480)
        self.position_keeper = MainWindowPositionKeeper(self)
        self.geometry(self.position_keeper.geometry_for(self.LARGURA, self.ALTURA))
        self.position_keeper.start_tracking()
        self.tema.iniciar(self)

        self._construir_menu_lateral()
        self._construir_painel()
        self._ligar_atalhos()

        self.service.adicionar_observador(self.atualizar_lista)
        self.atualizar_lista()
        self._atualizar_estado()
        self._vigiar_foco()
        self._vigiar_atualizacao()
        self.after(100, self.focar_lista)
        self.protocol("WM_DELETE_WINDOW", self.sair)

    # -------------------- construção --------------------
    def _construir_menu_lateral(self) -> None:
        t = self.tema
        barra = t.frame(self, "sidebar", width=210)
        barra.pack(side="left", fill="y")
        barra.pack_propagate(False)

        t.label(barra, "sidebar_titulo", text=NOME_APP, font=FONTE_SIDEBAR).pack(
            anchor="w", padx=18, pady=(20, 16))

        itens = [
            ("mensagens", "Mensagens", self.focar_lista, "nav_ativo"),
            ("assinatura", "Assinatura", self.abrir_assinatura, "nav"),
            ("limpeza", "Limpeza", self.alternar_limpeza, "nav"),
            ("tema", "Tema", self.alternar_tema, "nav"),
            ("sair", "Sair", self.sair, "nav"),
        ]
        self.nav = {}
        for numero, (chave, rotulo, acao, papel) in enumerate(itens, start=1):
            botao = t.botao(barra, papel, text=f"{numero}   {rotulo}", anchor="w", command=acao,
                            padx=18, pady=9)
            botao.pack(fill="x")
            self.nav[chave] = botao
            self._acoes[str(numero)] = acao

        t.label(barra, "sidebar_mutado", text=f"Versão {__version__}", anchor="w", font=FONTE_PEQUENA).pack(
            side="bottom", anchor="w", padx=18, pady=(0, 14))
        self.rodape = t.label(barra, "sidebar_mutado", text="", justify="left", anchor="w",
                              wraplength=176, font=FONTE_PEQUENA)
        self.rodape.pack(side="bottom", anchor="w", padx=18, pady=(16, 10))
        # Aparece (acima do rodapé) só quando há uma versão nova no GitHub.
        self.update_btn = t.botao(barra, "nav_ativo", text="", anchor="w", justify="left",
                                  command=self.abrir_atualizacao, padx=18, pady=8)

    def _construir_painel(self) -> None:
        t = self.tema
        corpo = t.frame(self, "painel")
        corpo.pack(side="left", fill="both", expand=True, padx=22, pady=18)

        topo = t.frame(corpo, "painel")
        topo.pack(fill="x")
        self.titulo = t.label(topo, "titulo", text="Mensagens", font=FONTE_TITULO)
        self.titulo.pack(side="left")
        t.botao(topo, "primario", text="Nova mensagem (Ctrl+N)", command=self.nova, padx=14, pady=5).pack(
            side="right")

        busca = t.frame(corpo, "painel")
        busca.pack(fill="x", pady=(12, 10))
        t.label(busca, "mutado", text="Buscar:").pack(side="left", padx=(0, 8))
        self.busca_var = tk.StringVar()
        self.busca = t.entry(busca, textvariable=self.busca_var)
        self.busca.pack(side="left", fill="x", expand=True, ipady=4)
        self.busca_var.trace_add("write", lambda *args: self.atualizar_lista())

        quadro = t.frame(corpo, "painel")
        quadro.pack(fill="both", expand=True)
        self.tree = ttk.Treeview(quadro, columns=("cmd", "prev", "tipo"), show="headings",
                                 selectmode="browse", style="Msg.Treeview")
        self.tree.heading("cmd", text="Comando", anchor="w")
        self.tree.heading("prev", text="Mensagem", anchor="w")
        self.tree.heading("tipo", text="Tipo", anchor="w")
        self.tree.column("cmd", width=90, minwidth=60, stretch=False, anchor="w")
        self.tree.column("prev", width=360, minwidth=160, stretch=True, anchor="w")
        self.tree.column("tipo", width=170, minwidth=90, stretch=False, anchor="w")
        rolagem = ttk.Scrollbar(quadro, orient="vertical", command=self.tree.yview,
                                style="Msg.Vertical.TScrollbar")
        self.tree.configure(yscrollcommand=rolagem.set)
        rolagem.pack(side="right", fill="y")
        self.tree.pack(side="left", fill="both", expand=True)

        botoes = t.frame(corpo, "painel")
        botoes.pack(fill="x", pady=(12, 0))
        for texto, acao in (("Editar (Enter)", self.editar), ("Excluir (Del)", self.excluir),
                            ("Listar todas", self.listar), ("Restaurar padrões", self.restaurar)):
            t.botao(botoes, "botao", text=texto, command=acao, padx=12, pady=5).pack(side="left", padx=(0, 8))
        t.label(corpo, "mutado", font=FONTE_PEQUENA, anchor="w",
                text="Duplo clique ou Enter edita · Del exclui · Ctrl+F busca · números 1-5 acionam o menu").pack(
            fill="x", pady=(8, 0))

    def _ligar_atalhos(self) -> None:
        self.bind("<Key>", self._tecla_numerica)
        self.bind("<Control-n>", lambda e: self.nova())
        self.bind("<Control-N>", lambda e: self.nova())
        self.bind("<Control-f>", lambda e: self.focar_busca())
        self.bind("<Control-F>", lambda e: self.focar_busca())
        self.bind("<Escape>", self._esc)
        for tecla in ("<Return>", "<KP_Enter>"):
            self.tree.bind(tecla, lambda e: self.editar())
        self.tree.bind("<Delete>", lambda e: self.excluir())
        self.tree.bind("<Double-1>", self._duplo_clique)
        for tecla in ("<Down>", "<Return>"):
            self.busca.bind(tecla, lambda e: (self.focar_lista(), "break")[1])

    # -------------------- lista --------------------
    @staticmethod
    def _tipo(cmd) -> str:
        partes = []
        if cmd.is_default:
            partes.append("Padrão")
        if cmd.greeting:
            partes.append("Saudação")
        if cmd.signature:
            partes.append("Assinatura")
        return ", ".join(partes)

    def atualizar_lista(self) -> None:
        anterior = self._comando_selecionado()
        consulta = self.busca_var.get()
        comandos = self.service.buscar(consulta)

        self.tree.delete(*self.tree.get_children())
        self._ids = {}
        escolhido = None
        for i, cmd in enumerate(comandos):
            iid = f"c{i}"
            self._ids[iid] = cmd.trigger
            self.tree.insert("", "end", iid=iid,
                             values=(cmd.trigger, self.service.previa(cmd), self._tipo(cmd)))
            if cmd.trigger == anterior:
                escolhido = iid
        if escolhido is None and self._ids:
            escolhido = "c0"
        if escolhido:
            self.tree.selection_set(escolhido)
            self.tree.focus(escolhido)

        total = len(self.service.get_all())
        if consulta.strip():
            self.titulo.configure(text=f"Mensagens ({len(comandos)} de {total})")
        else:
            self.titulo.configure(text=f"Mensagens ({total})")

    def _comando_selecionado(self):
        selecao = self.tree.selection()
        return self._ids.get(selecao[0]) if selecao else None

    # -------------------- ações --------------------
    def focar_lista(self) -> None:
        self.tree.focus_set()
        if not self.tree.selection():
            filhos = self.tree.get_children()
            if filhos:
                self.tree.selection_set(filhos[0])
                self.tree.focus(filhos[0])

    def focar_busca(self) -> None:
        self.busca.focus_set()
        self.busca.selection_range(0, "end")

    def nova(self) -> None:
        RegisterWindow(self, self.service, self.tema)

    def editar(self, trigger=None) -> None:
        trigger = trigger or self._comando_selecionado()
        cmd = self.service.get(trigger) if trigger else None
        if cmd:
            EditWindow(self, self.service, self.tema, cmd)

    def excluir(self) -> None:
        trigger = self._comando_selecionado()
        if not trigger:
            return

        def ao_confirmar(sim: bool) -> None:
            if sim:
                self.service.excluir(trigger)

        ConfirmDialog(self, self.tema, f"Excluir o comando '{trigger}'?", ao_confirmar)

    def listar(self) -> None:
        ListWindow(self, self.service, self.tema)

    def restaurar(self) -> None:
        def ao_confirmar(sim: bool) -> None:
            if sim:
                self.service.restaurar_padrao()
                messagebox.showinfo("Pronto", "Mensagens padrão restauradas.")

        ConfirmDialog(self, self.tema, "Tem certeza que deseja restaurar os padrões de fábrica?",
                      ao_confirmar)

    def abrir_assinatura(self) -> None:
        SignatureWindow(self, self.app.settings, self.tema)

    def alternar_limpeza(self) -> None:
        self.app.alternar_limpeza()
        self._atualizar_estado(reagendar=False)

    def alternar_tema(self) -> None:
        self.tema.alternar()
        self._atualizar_estado(reagendar=False)

    def sair(self) -> None:
        self.service.remover_observador(self.atualizar_lista)
        self.position_keeper.save_now()
        self.app.shutdown()
        self.destroy()

    # -------------------- teclado --------------------
    def _tecla_numerica(self, event):
        ch = event.char
        if len(ch) != 1 or ch not in "12345":
            return None
        try:
            foco = self.focus_get()
        except KeyError:  # foco em uma lista suspensa do Tk
            foco = None
        if foco is not None and foco.winfo_class() in ("Entry", "Text"):
            return None  # está digitando (ex: na busca)
        self._acoes[ch]()
        return "break"

    def _duplo_clique(self, event) -> str:
        iid = self.tree.identify_row(event.y)
        if iid:  # ignora cliques no cabeçalho das colunas
            self.tree.selection_set(iid)
            self.editar(self._ids.get(iid))
        return "break"

    def _esc(self, event) -> None:
        """ESC limpa a busca e volta para a lista; nunca fecha o programa."""
        if self.busca_var.get():
            self.busca_var.set("")
        if self.focus_get() is self.busca:
            self.focar_lista()

    # -------------------- estado (atualizado em intervalos) --------------------
    def _atualizar_estado(self, reagendar: bool = True) -> None:
        """Mostra no menu se a limpeza está ligada e qual é o tema. A tecla
        Pause/Break é tratada em outra thread; o Tkinter só pode ser alterado
        por esta, por isso o estado é lido periodicamente."""
        limpeza = self.app.cleaner.enabled
        self.nav["limpeza"].configure(text=f"3   Limpeza: {'ligada' if limpeza else 'desligada'}")
        self.nav["tema"].configure(text=f"4   Tema: {self.tema.modo}")
        self.rodape.configure(
            text=("Limpeza de números ATIVA. Pause/Break desliga." if limpeza
                  else "Pause/Break liga a limpeza de CNPJ, CPF, CEP, telefone, chaves e nº de NF.")
        )
        if reagendar:
            self.after(300, self._atualizar_estado)

    # -------------------- atualizações --------------------
    def abrir_atualizacao(self) -> None:
        info = self.app.updater.atualizacao_disponivel
        if info is None:
            return
        if self._janela_update is not None and self._janela_update.winfo_exists():
            self._janela_update.lift()
            return
        self._janela_update = UpdateWindow(self, self.tema, info, __version__)

    def _vigiar_atualizacao(self) -> None:
        """Quando a consulta ao GitHub (em outra thread) termina e há versão
        nova, mostra o botão no menu lateral e abre o aviso uma vez."""
        resultado = self.app.updater.consumir_resultado()
        if resultado is not None:
            info = self.app.updater.atualizacao_disponivel
            if info is not None:
                self.update_btn.configure(text=f"Nova versão disponível\n{info.tag}")
                self.update_btn.pack(side="bottom", fill="x")
                self.abrir_atualizacao()
            else:
                self.update_btn.pack_forget()
        if resultado is None:  # a consulta ainda não terminou: confere de novo em 1 s
            self.after(1000, self._vigiar_atualizacao)

    def _vigiar_foco(self) -> None:
        """Enquanto QUALQUER janela do MSG Auto está em foco, os comandos
        digitados ficam pausados (senão o que você digita aqui, como nos
        campos e na busca, poderia disparar uma mensagem). Fora do programa
        (ex: no WhatsApp) os comandos funcionam normalmente."""
        tem_foco = self.focus_displayof() is not None
        if tem_foco != self._com_foco:
            self._com_foco = tem_foco
            if tem_foco:
                self.app.listener.pause()
            else:
                self.app.listener.resume()
        self.after(150, self._vigiar_foco)

    def report_callback_exception(self, exc_type, exc_value, exc_tb) -> None:
        """Rede de segurança: qualquer erro não tratado em qualquer tela é
        registrado no log e mostrado ao usuário, em vez de sumir
        silenciosamente. Assim, uma falha ao salvar nunca passa despercebida."""
        logging.getLogger("sac11").error(
            "Erro não tratado na interface", exc_info=(exc_type, exc_value, exc_tb)
        )
        detalhe = "".join(traceback.format_exception_only(exc_type, exc_value)).strip()
        messagebox.showerror(
            "Ocorreu um erro",
            "A ação NÃO foi concluída (nada foi alterado).\n\n"
            f"Detalhe: {detalhe}\n\n"
            "Mais informações no arquivo de log (sac11.log).",
        )
