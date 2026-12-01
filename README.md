# MSG Auto

Sistema para agilizar o atendimento via WhatsApp Web (ou qualquer campo de
texto) através de **comandos de atalho** digitados pelo teclado. Ao digitar
um comando cadastrado (ex.: `//0`), o sistema apaga automaticamente o que
foi digitado e envia a mensagem correspondente no campo em foco - sem
precisar copiar e colar manualmente.

---

## Sumário

1. [Requisitos](#1-requisitos)
2. [Instalação](#2-instalação)
3. [Como executar](#3-como-executar)
4. [Como usar no dia a dia](#4-como-usar-no-dia-a-dia)
5. [Tela principal: Mensagens](#5-tela-principal-mensagens)
6. [Comandos padrão de fábrica](#6-comandos-padrão-de-fábrica)
7. [Saudação, assinatura e limpeza de números](#7-saudação-assinatura-e-limpeza-de-números)
8. [Como os dados são armazenados](#8-como-os-dados-são-armazenados)
9. [Sobre a área de transferência (clipboard)](#9-sobre-a-área-de-transferência-clipboard)
10. [Arquitetura do projeto](#10-arquitetura-do-projeto)
11. [Solução de problemas](#11-solução-de-problemas)
12. [Evoluções futuras](#12-evoluções-futuras)

---

## Novidades desta versão

- **Verificação de atualizações pelo GitHub Releases**: ao abrir, o programa
  consulta (em segundo plano) a última release do repositório; se houver versão
  nova, aparece um aviso com as novidades e um botão no menu lateral. Veja a
  seção 3.2. O rodapé do menu lateral mostra a versão em uso.

- **Novo visual e novo nome: MSG Auto.** Menu lateral à esquerda e lista de
  mensagens com busca. Dois temas, **claro** e **escuro**, que podem ser
  trocados a qualquer momento no item **4 - Tema** do menu (a escolha fica
  salva). Os botões são retos.
- **Tela principal = lista de mensagens.** O antigo menu "Configurações"
  deixou de existir: nova, editar, excluir, listar e restaurar padrões agora
  ficam na própria tela principal (veja a seção 5).
- **Prévia na lista**: ao lado de cada comando aparece a prévia da mensagem
  (como será enviada) e o tipo (Padrão, Saudação, Assinatura).
- **Duplo clique edita**: na lista da tela principal e em **Listar todas**
  (duplo clique no bloco da mensagem).
- **Comando só com assinatura e/ou saudação**: a mensagem pode ficar vazia
  se uma das opções estiver marcada; nada precisa ser digitado.
- **Setas na caixa de mensagem**: ↑ ↓ ← → percorrem todo o texto sem sair
  da caixa. Para ir a outro campo use **Ctrl+↑ / Ctrl+↓**.
- **Limpeza de números de nota fiscal** (Pause/Break ligada): remove `NF`,
  `nf`, `nº`, `Nº`, `n°`, `N°`, pontos e espaços; fica só o número
  (`NF123.313` → `123313`, `123 ` → `123`). Veja a seção 7.3.
- A limpeza também pode ser ligada/desligada pelo item **3 - Limpeza** do menu
  (útil em notebooks sem a tecla Pause/Break).

*Histórico resumido das versões anteriores:* dados em `%APPDATA%` com gravação
confirmada; posição da janela lembrada; assinatura em negrito; limpeza de
CNPJ/CPF/CEP/telefone/chaves de nota; ícone e geração do `.exe`.

## 1. Requisitos

- Windows, macOS ou Linux com interface gráfica.
- Python 3.9 ou superior.
- No Linux, a biblioteca `keyboard` normalmente exige execução como
  `root` (ou configuração de permissões) para capturar teclas globalmente.

## 2. Instalação

```bash
# 1. Extraia/clonar o projeto em uma pasta de sua preferência
cd msg-auto

# 2. (Recomendado) crie um ambiente virtual
python -m venv .venv
.venv\Scripts\activate        # Windows
source .venv/bin/activate     # Linux/macOS

# 3. Instale as dependências
pip install -r requirements.txt
```

## 3. Como executar

```bash
python main.py
```

Uma pequena janela "Sistema ativo" será exibida. **Deixe essa janela aberta**
em segundo plano enquanto usa o WhatsApp Web (ou outro aplicativo) - é ela
que mantém o monitoramento do teclado ativo.

> No Windows pode ser necessário executar como Administrador para que a
> captura global de teclado funcione corretamente em algumas janelas.

### 3.1 Gerando o executável (.exe) com ícone

O ícone do programa está em `assets/icone.ico` (e `assets/icone.png`).
Para gerar um `.exe` que não precisa de Python instalado, abra o terminal
(Prompt de Comando ou PowerShell) **na pasta do projeto** (a que contém o
`main.py`) e execute:

```bat
pip install -r requirements.txt
pip install -U pyinstaller
pyinstaller --noconfirm --clean --onefile --windowed --name MSGAuto --icon assets\icone.ico --add-data "assets\icone.ico;assets" main.py
```

O executável será criado em `dist\MSGAuto.exe`. O que cada opção faz:

| Opção | Função |
|---|---|
| `--onefile` | gera um único arquivo `.exe` |
| `--windowed` | não abre a janela preta do terminal |
| `--name MSGAuto` | nome do executável (MSGAuto.exe) |
| `--icon assets\icone.ico` | ícone do arquivo `.exe` no Windows |
| `--add-data "assets\icone.ico;assets"` | inclui o ícone dentro do `.exe` para as janelas do programa o usarem |

Observações:

- Suas mensagens, assinatura e configurações ficam em
  `%APPDATA%\MensagensAutoSAC`, **fora** do `.exe`: atualizar ou trocar o
  executável de lugar não apaga nada.
- Se o Windows Defender/antivírus bloquear ou apagar o `.exe` (programas que
  monitoram o teclado às vezes são marcados por engano), gere a versão em
  pasta, trocando `--onefile` por `--onedir`: o programa fica em
  `dist\MSGAuto\MSGAuto.exe` (mantenha a pasta inteira).
- Se o ícone antigo continuar aparecendo no Explorador, o Windows guardou
  o ícone em cache: renomeie o `.exe` ou reinicie o Explorador de Arquivos.
- As pastas `build\` e `dist\` e o arquivo `MSGAuto.spec` são
  gerados pelo PyInstaller e podem ser apagados depois de copiar o `.exe`.

### 3.2 Atualizações e publicação de versões (GitHub Releases)

**Configuração (uma vez):** em `msg_auto/version.py`, informe o repositório
**público** do GitHub:

```python
__version__ = "1.0.0"
REPOSITORIO_GITHUB = "seu-usuario/seu-repositorio"
```

Enquanto `REPOSITORIO_GITHUB` estiver vazio, a verificação fica desativada.

**Como funciona:** ao iniciar, o programa consulta a API pública do GitHub
(`releases/latest`, sem login) em segundo plano e compara a tag da release com
`__version__` (comparação numérica: `v1.10.0` é maior que `v1.9.0`). Se houver
versão nova, abre uma janela com as novidades e o botão **Baixar atualização**
(abre o `.exe` da release no navegador) e mostra um botão "Nova versão
disponível" no menu lateral. A atualização **não é instalada sozinha**: feche o
MSG Auto e substitua o arquivo; suas mensagens e configurações ficam em
`%APPDATA%` e são mantidas. Sem internet, sem releases publicadas, limite da
API do GitHub ou repositório privado: nada aparece e o programa funciona
normalmente (o motivo fica no `sac11.log`).

**Para publicar uma nova versão:**

1. Aumente `__version__` em `msg_auto/version.py` (ex.: `"1.1.0"`).
2. Gere o executável (seção 3.1).
3. No GitHub: **Releases > Draft a new release**, crie a tag **`v1.1.0`** (maior
   que a versão atual), anexe `MSGAuto.exe` (ou um `.zip`), escreva as notas
   (aparecem no aviso) e clique em **Publish release** (não marque
   "pre-release"; rascunhos e pré-releases são ignorados). Pelo terminal, com a
   GitHub CLI:

```bat
gh release create v1.1.0 dist\MSGAuto.exe --title "MSG Auto 1.1.0" --notes "- Novidades desta versão"
```

Observações: a tag precisa começar com número (`v1.1.0` ou `1.1.0`); se houver
mais de um arquivo, o `.exe` é preferido ao `.zip`; a API sem login permite
60 consultas por hora por rede.

## 4. Como usar no dia a dia

1. Deixe o **MSG Auto** aberto (pode ficar minimizado).
2. Abra o WhatsApp Web (ou o campo de texto desejado) e clique na caixa de
   digitação da conversa.
3. Digite um dos comandos cadastrados, por exemplo `//0`.
4. Assim que o comando é reconhecido, o sistema apaga os caracteres digitados
   e cola a mensagem correspondente (com assinatura e/ou saudação, se
   configuradas) no campo de texto.
5. Revise a mensagem e pressione Enter para enviar: o sistema **não envia
   sozinho**, apenas preenche o campo.

> Enquanto uma janela do MSG Auto está em foco (por exemplo ao digitar na
> busca ou em um formulário), os comandos ficam pausados para não dispararem
> sem querer. Ao voltar para o WhatsApp eles funcionam normalmente.

## 5. Tela principal: Mensagens

**Menu lateral** (clique, ou pressione o número, exceto enquanto digita na busca):

| Item | O que faz |
|---|---|
| **1 - Mensagens** | Vai para a lista de mensagens. |
| **2 - Assinatura** | Define o nome que sai em negrito (seção 7.2). |
| **3 - Limpeza** | Liga/desliga a limpeza de números, igual à tecla Pause/Break (seção 7.3). |
| **4 - Tema** | Alterna entre tema claro e escuro. |
| **5 - Sair** | Fecha o programa. (O ESC **não** fecha.) |

**Lista de mensagens**: mostra todos os comandos (padrão e personalizados),
com a prévia da mensagem e o tipo. Use a caixa **Buscar** (Ctrl+F) para filtrar
por comando ou texto.

| Ação | Como fazer |
|---|---|
| Nova mensagem | Botão **Nova mensagem** ou **Ctrl+N** |
| Editar | **Duplo clique** na linha, ou selecione e pressione **Enter** / botão **Editar** |
| Excluir | Selecione e pressione **Delete** / botão **Excluir** (pede confirmação) |
| Listar todas | Botão **Listar todas**: mostra cada mensagem em um bloco; **duplo clique no bloco** edita |
| Restaurar padrões de fábrica | Botão **Restaurar padrões** (pede confirmação; não afeta mensagens personalizadas) |
| Percorrer a lista | **↑ / ↓** |

Nas confirmações (Sim/Não): **1** = Sim, **2** = Não, **↑/↓** + **Enter**, **ESC** cancela.

### Cadastrando uma nova mensagem

1. **Comando**: texto que irá disparar o envio (ex.: `//9`, `**z`, `--a`).
   Evite reaproveitar um comando já existente - o sistema avisa em caso de
   conflito.
2. **Mensagem**: o texto que será enviado, exatamente como digitado. Use as
   setas para percorrer o texto; **Ctrl+↑ / Ctrl+↓** passam para outro campo.
3. **Saudação**: marque "Iniciar com saudação" para inserir "Bom dia.",
   "Boa tarde." ou "Boa noite." antes da mensagem, conforme o horário.
4. **Assinatura**: marque "Iniciar com assinatura (em negrito)" para que o
   seu nome (definido em **2 - Assinatura**) saia em negrito antes da saudação.
   A caixa de mensagem mostra, destacado, o início exato da mensagem
   (assinatura e/ou saudação), que não pode ser editado.
5. Clique em **Salvar**.

**Comando só com assinatura e/ou saudação:** deixe a mensagem em branco e
marque a saudação e/ou a assinatura. Nenhum caractere extra é necessário.

### Editando ou renomeando um comando

Dê **duplo clique** no comando (ou selecione e pressione Enter). É possível
alterar o texto do comando (ex.: trocar `//9` por `//ok`), a mensagem e as
opções de saudação e assinatura. Isso vale tanto para mensagens personalizadas
quanto para as **padrão de fábrica**.

### Excluindo um comando

Selecione o comando e pressione **Delete** (ou clique em **Excluir**). A
exclusão pede confirmação.

## 6. Comandos padrão de fábrica

O sistema já vem com os comandos abaixo pré-cadastrados (idênticos aos do
script original). Todos podem ser editados ou excluídos livremente pela
tela de configurações:

| Comando | Descrição resumida | Saudação |
|---|---|---|
| `//0` | Tudo bem? Como posso ajudar você? | Sim |
| `//1` | Tudo bem por aqui. E você? Verificando... | Sim |
| `//2` | Verificando, só um momento. | Sim |
| `//3` | Preciso de auxílio com a NF | Sim |
| `//4` | Segue e-mail referente à NF | Sim |
| `//5` | Como posso ajudar você hoje? | Sim |
| `//6` | Poderia enviar o PDF/número da NF? | Sim |
| `//+` | Agradecimento (por nada) | Não |
| `//.` | Muito obrigado! | Não |
| `**.` | Previsão de entrega para o dia... | Sim |
| `**0` | Vou verificar e já retorno. | Não |
| `**1` | E-mail do SAC (sac2.blu@arletetransportes.com.br) | Não |
| `**2` | Mercadoria entregue, segue comprovante. | Não |
| `**3` | Mercadoria em rota de entrega hoje. | Não |
| `**5` | Cliente acionado, aguardando retorno. | Não |
| `**6` | Verificando / Cobrando retorno. | Não |
| `**7` | Base acionada, aguardando retorno. | Não |
| `--1` | Reentrega em sistema, nova previsão. | Sim |
| `--2` | Reentrega e CC-e em sistema. | Sim |
| `--3` | Gentileza verificar (menção @). | Sim |
| `--4` | Estamos conversando sobre a NF... | Não |
| `//d` | Solicita dados de quem irá retirar a mercadoria. | Não |
| `//b` | Endereço completo da filial Blumenau. | Não |

Use **Listar todas** para ver o texto completo de cada mensagem.

## 7. Saudação, assinatura e limpeza de números

### 7.1 Saudação automática

Quando a opção "saudação" está marcada em um comando, o sistema insere
automaticamente, antes da mensagem, o texto conforme o horário do
computador no momento do envio:

- Antes das 12h → **"Bom dia."**
- Das 12h às 17h59 → **"Boa tarde."**
- A partir das 18h → **"Boa noite."**

### 7.2 Assinatura em negrito

1. Clique em **2 - Assinatura** no menu lateral, digite seu nome
   (ex.: `Maria Silva`) e salve. Não precisa digitar asteriscos nem
   dois-pontos: o sistema acrescenta (se você digitar, eles são ignorados).
2. Em **Nova mensagem** ou **Editar mensagem**, marque **"Iniciar com
   assinatura (em negrito)"** e/ou **"Iniciar com saudação"**.
3. A própria caixa de mensagem mostra, em azul, como o início da mensagem
   vai sair. Esse trecho em azul **não pode ser editado**; o texto que você
   digita começa logo depois dele, na mesma linha. Para pular linha, comece
   o texto com Enter.

| Marcado | O que é enviado |
|---|---|
| Assinatura e saudação | `*Maria Silva:* Bom dia.` + seu texto |
| Só assinatura | `*Maria Silva:*` + seu texto |
| Só saudação | `Bom dia.` + seu texto |
| Nenhum | somente o seu texto |

Exemplo: com assinatura e saudação marcadas e o texto
`Enter, Enter, Favor priorizar para *SIGLA*, *NF .*`, sai:

```
*Maria Silva:* Boa tarde.

Favor priorizar para *SIGLA*, *NF .*
```

Observações: a assinatura é a mesma para todas as mensagens (é do
usuário do computador); se você marcar a opção sem ter definido a
assinatura, o sistema avisa onde configurar. Os espaços, quebras de linha
e símbolos que você digita são enviados exatamente como estão.

### 7.3 Limpeza de CNPJ, CPF, CEP, telefone, chaves e número de nota

Remove os caracteres especiais de números copiados, para colar direto em
sistemas e buscas.

- **Ligar/desligar**: tecla **Pause/Break** (uma vez liga, outra vez desliga)
  ou o item **3 - Limpeza** do menu. Começa sempre **desligada**.
- **Como saber se está ligada**: **bipe agudo** = ligada, **grave** = desligada
  (só ao usar a tecla/menu); o menu lateral mostra "Limpeza: ligada/desligada".
- **Como usar**: com a função ligada, copie normalmente (Ctrl+C). Em até cerca
  de 1/4 de segundo o conteúdo copiado é trocado pela versão limpa. Só vale
  para o que for copiado **depois** de ligar.

| Dado | Copiado como | Fica |
|---|---|---|
| CNPJ (inclusive o alfanumérico) | `12.345.678/0001-90` | `12345678000190` |
| CPF | `123.456.789-09` | `12345678909` |
| CEP | `89116-755` ou `89.116-755` | `89116755` |
| Telefone (com DDD; `+55` opcional) | `(47) 3318-0980` | `4733180980` |
| Chave de NF-e / DACTE (44 dígitos) | `3519 0612 3456 ...` | os 44 dígitos juntos |
| **Número de nota fiscal** | `111.111` · `123.133.132` · `123 ` · `123.456` | `111111` · `123133132` · `123` · `123456` |
| **Nota com prefixo** | `NF123.313` · `NF123456` · `nf456.789` · `Nº 123.456` · `n° 123` | `123313` · `123456` · `456789` · `123456` · `123` |
| Várias notas com prefixo na mesma linha | `NF123 nf456879` | `123 456879` |

Regras da nota fiscal: saem os prefixos `NF`/`nf`, `nº`, `Nº`, `n°`, `N°`, os
pontos de milhar (grupos de 3 dígitos: `123.456`), e os espaços e quebras de
linha antes/depois do número. Vários números, um por linha, também são
limpos.

Segurança: o texto só é alterado quando **tudo** o que foi copiado é um desses
dados. Frases, datas, valores com vírgula (`1.234,56`), decimais (`3.14`),
endereços e trechos como `CNPJ: 12.345...` ou `Nota nº 123` (com outras
palavras) não são modificados. Selecione só o número. Atenção: com a função
ligada, qualquer número com pontos de milhar (ex.: `12.345`) perde os pontos.

## 8. Como os dados são armazenados

Todos os comandos (padrão e personalizados) ficam salvos localmente em:

```
%APPDATA%\MensagensAutoSAC\comandos.json
```

Não é necessário instalar ou configurar nenhum servidor de banco de dados
(o sistema **não usa MySQL nem qualquer servidor externo**) - tudo funciona
em arquivo local, de forma simples e portátil. Basta copiar essa pasta
(`MensagensAutoSAC`, nome mantido para não afetar suas mensagens já salvas) para levar suas mensagens para outro computador.

Na mesma pasta ficam também: `configuracoes.json` (sua assinatura e o tema),
`janela.json` (posição da janela principal) e `sac11.log` (registro de
execução).

> **Extensibilidade**: internamente existe uma interface `CommandRepository`
> (em `msg_auto/repository.py`). Hoje só há a implementação em JSON, mas se
> no futuro for necessário migrar para SQLite ou outro banco, basta criar
> uma nova classe implementando essa interface - o restante do sistema não
> precisa ser alterado.

## 9. Sobre a área de transferência (clipboard)

O envio das mensagens utiliza a área de transferência do sistema (Ctrl+C /
Ctrl+V) por ser o método mais confiável para textos com acentuação e
caracteres especiais. Para **não deixar rastro** do que foi enviado:

1. O sistema salva o conteúdo que já estava na sua área de transferência
   **antes** de colar a mensagem.
2. Copia e cola a mensagem do comando.
3. Assim que a colagem é processada, **restaura automaticamente** o
   conteúdo original que você tinha copiado antes.

Ou seja, ao pressionar Ctrl+V logo depois de usar um comando, você
recupera o que você mesmo havia copiado - não o texto do sistema.

> **Limpeza de números (Pause/Break)**: quando ligada, esta é a única
> situação em que o programa altera o que você copiou - e somente se for
> CNPJ, CPF, CEP, telefone ou chave de nota (seção 7.3). Durante o envio
> de uma mensagem a limpeza espera terminar, para nunca interferir na
> colagem.

## 10. Arquitetura do projeto

O projeto segue separação de responsabilidades (cada camada com uma única
função), facilitando manutenção e testes:

```
main.py                        # ponto de entrada
msg_auto/
├── app.py                     # composition root: liga todas as camadas
├── config.py                  # constantes e caminhos
├── models.py                  # entidade Command
├── greeting.py                # regra da saudação por horário
├── repository.py              # interface + implementação JSON de persistência
├── seed_data.py                # mensagens padrão de fábrica
├── sender.py                  # envio via clipboard com salvar/restaurar
├── composer.py                # monta o cabeçalho: *assinatura:* + saudação
├── settings.py                # configurações do usuário (assinatura e tema)
├── fileio.py                  # gravação atômica de JSON
├── preview.py                 # prévia de uma linha das mensagens
├── version.py                 # versão do programa e repositório do GitHub
├── updater.py                 # verificação de atualizações (GitHub Releases, em thread)
├── palette.py                 # paletas clara/escura e cores por tipo de widget
├── data_cleaner.py            # reconhece/limpa CNPJ, CPF, CEP, telefone, chaves, nº de nota
├── clipboard_cleaner.py       # monitor da área de transferência (limpeza de números)
├── toggle_listener.py         # tecla Pause/Break liga/desliga a limpeza
├── feedback.py                # bipe de confirmação (ligada/desligada)
├── command_service.py         # regras de negócio (CRUD + execução)
├── listener.py                # captura global de teclado
├── data/
│   ├── comandos.json          # dados persistidos
│   └── sac11.log              # log de execução
└── gui/
    ├── main_window.py         # janela principal: menu lateral + lista de mensagens com busca
    ├── theme.py               # ThemeManager: troca claro/escuro em todas as janelas
    ├── message_form.py        # formulário de cadastro/edição (com prévia do cabeçalho)
    ├── header_text.py         # caixa de mensagem com cabeçalho somente leitura
    ├── register_window.py     # tela de nova mensagem
    ├── edit_window.py         # tela de edição de uma mensagem
    ├── list_window.py         # "Listar todas": blocos, duplo clique edita
    ├── signature_window.py    # tela "Assinatura"
    ├── update_window.py       # aviso de nova versão (novidades + download)
    ├── confirm_dialog.py      # confirmação Sim/Não (teclado: 1, 2, ↑↓, Enter, ESC)
    ├── keyboard_menu.py       # opções numeradas navegáveis por teclado (usado na confirmação)
    ├── focus_navigation.py    # ↑/↓ entre campos; Ctrl+↑/↓ saem da caixa de mensagem
    ├── text_shortcuts.py      # Ctrl+Z / Ctrl+Backspace / Ctrl+Delete nos campos de texto
    ├── window_utils.py        # ESC e foco inicial das janelas secundárias
    ├── window_placement.py    # posição das janelas
    └── app_icon.py            # ícone nas janelas (assets/icone.ico)
```

**Fluxo de execução de um comando:**

1. `HotkeyListener` observa as teclas digitadas em qualquer aplicativo.
2. Ao reconhecer um comando cadastrado, apaga o texto digitado e coloca o
   comando em uma fila (`Queue`).
3. Uma thread `worker` (em `app.py`) retira o comando da fila e chama
   `CommandService.executar()`.
4. `CommandService` monta a mensagem (com ou sem saudação, via
   `GreetingService`) e delega o envio ao `ClipboardSender`.
5. `ClipboardSender` cola o texto e restaura o clipboard original.

Cada camada tem uma responsabilidade única (Princípio da Responsabilidade
Única) e depende apenas de interfaces/abstrações necessárias, o que
facilita testar `CommandService` isoladamente, sem depender de Tkinter,
teclado ou clipboard reais.

**Comandos pausados enquanto o programa está em foco:** o `HotkeyListener`
usa um hook *global* de teclado, que recebe também o que é digitado nas
janelas do próprio MSG Auto. Para que um trecho como `//` ou `**` digitado em
um campo não dispare uma mensagem (e apague/cole texto no próprio campo), o
`MainWindow` verifica a cada 150 ms se alguma janela do programa está em foco
e pausa/retoma o listener (contador reentrante em `HotkeyListener`).

## 11. Solução de problemas

**O comando não é reconhecido.**
Verifique se o campo de texto do aplicativo está realmente em foco e se o
comando não colide com outro maior (ex.: `//` sozinho nunca deve ser
cadastrado como comando, pois qualquer comando começando com `//`
"vazaria" para ele - prefira sempre comandos com pelo menos 2-3
caracteres além do prefixo).

**Nada acontece ao digitar (Linux).**
Rode o programa com permissões elevadas (`sudo python main.py`) ou
configure as permissões de acesso a `/dev/input` exigidas pela biblioteca
`keyboard`.

**A mensagem colada veio com acentos estranhos.**
Isso geralmente indica um problema de configuração de encoding do
aplicativo de destino; o sistema já tenta corrigir automaticamente
encodings mal interpretados, mas alguns aplicativos legados podem exigir
ajustes manuais.

**Perdi mensagens depois de desligar/reiniciar o computador.**
A partir desta versão, isso não deve mais ocorrer: a gravação é atômica
e há um backup automático (`comandos.json.bak`) com recuperação
automática. Se ainda assim acontecer, verifique o arquivo
`%APPDATA%\MensagensAutoSAC\sac11.log` logo após reabrir o programa - ele registra
se o arquivo principal foi encontrado corrompido e se a recuperação a
partir do backup foi usada. Guarde esse trecho do log para diagnóstico.

**Apareceu "A gravação não foi confirmada no disco" ou "Acesso negado".**
Algo está impedindo o programa de gravar em
`%APPDATA%\MensagensAutoSAC`. Verifique o antivírus e o Windows
Defender (Segurança do Windows > Proteção contra vírus e ameaças >
Proteção contra ransomware > Acesso controlado a pastas) e permita o
Python (`python.exe`/`pythonw.exe`) ou desative o recurso para essa
pasta. Para abrir a pasta de dados, digite `%APPDATA%\MensagensAutoSAC`
na barra de endereço do Explorador de Arquivos.

**A tecla Pause/Break não liga a limpeza de números.**
Alguns notebooks não têm essa tecla (ou exigem Fn + outra tecla). Use o item
**3 - Limpeza** do menu lateral, que faz o mesmo. Teste também Ctrl+Pause. A limpeza só age em dados completos e isolados (seção 7.3).

**Quero apagar tudo e recomeçar do zero.**
Feche o programa e apague o arquivo `%APPDATA%\MensagensAutoSAC\comandos.json`. Ele
será recriado automaticamente com as mensagens padrão de fábrica na
próxima execução.

## 12. Evoluções futuras

Algumas ideias que se encaixam naturalmente na arquitetura atual, caso o
projeto cresça:

- Criar uma `SQLiteCommandRepository` para bancos de dados mais robustos,
  mantendo a mesma interface `CommandRepository`.
- Adicionar atalho de teclado para pausar/retomar o sistema sem precisar
  fechar a janela.
- Categorizar comandos (ex.: "Entrega", "Financeiro", "Saudação") na tela
  de listagem.
- Suporte a múltiplos perfis de atendente, cada um com seu próprio
  conjunto de comandos.
