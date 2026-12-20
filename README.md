<div align="center">

<img src="assets/logo.png" width="120" alt="UGC Tracker 45s">

# UGC Tracker 45s

**Acompanhe as vendas dos seus itens UGC do Roblox em tempo real.**
by 45s · [@desnorte](https://www.roblox.com/users/10941553896/profile)

[⬇ Baixar para Windows](https://github.com/marcorpkz/UGC-Tracker/releases) · [📖 Tutorial](TUTORIAL.md) · [🔌 Como conectar](#como-conectar)

</div>

---

O painel do Roblox só atualiza as vendas uma vez por dia. O **UGC Tracker 45s** lê o
seu próprio histórico de vendas direto do Roblox e mostra tudo **na hora que você quiser**,
com gráfico, ranking de itens e aviso a cada venda nova.

## Recursos

- **Atualização quando você quiser** — botão de atualizar e atualização automática a cada X minutos.
- **Indicadores do período** — vendas, receita líquida (Robux), valor a liberar e itens vendidos, com comparação com o período anterior. Alterne entre **Hoje**, **7 dias** e **30 dias**.
- **Gráfico de receita por dia** — a tendência dos últimos 14 dias.
- **Itens mais vendidos** — ranking por receita, com quantidade de vendas.
- **Vendas recentes** — feed com item, comprador, horário e se está a liberar.
- **Avisos a cada venda** — aviso na tela, som e, se quiser, mensagem no seu **webhook do Discord**.
- **Conta ou grupo** — lê as vendas da sua conta ou de um grupo em que você tem acesso às finanças.
- **Exportar CSV** — leve suas vendas para uma planilha.
- **Português e inglês.**

## Como funciona

O Roblox não tem uma API pública que mostre as vendas de UGC em tempo real. A contagem
pública dos itens foi escondida e costuma vir zerada ou atrasada. Os dados confiáveis são os
do **seu próprio histórico de transações** — o mesmo que aparece em
*Robux → Minhas transações → Vendas*, que só você vê quando está logado.

Por isso o app usa o código de sessão da **sua** conta (o cookie `.ROBLOSECURITY`) para
ler **as suas próprias vendas**. Esse código:

- é colado por você uma única vez;
- fica guardado **só neste computador**, criptografado pela proteção do Windows (DPAPI);
- é usado apenas para ler as suas transações no site oficial do Roblox (`economy.roblox.com`);
- **nunca** é enviado para mim, para o 45s nem para nenhum outro servidor.

> ⚠️ **Nunca compartilhe o seu `.ROBLOSECURITY` com ninguém.** Ele dá acesso à sua conta.
> O app guarda só no seu PC. Se desconfiar, troque sua senha no Roblox (isso invalida o código).

## Como conectar

1. Abra o **[roblox.com](https://www.roblox.com)** no navegador e faça login na conta dos seus itens.
2. Aperte **F12** para abrir as Ferramentas de Desenvolvedor.
3. Vá na aba **Application** (ou *Aplicativo*) → **Cookies** → `https://www.roblox.com`.
4. Encontre o cookie **`.ROBLOSECURITY`** e copie o **valor** inteiro dele.
5. No app, clique em **Conectar conta**, cole o valor e clique em **Conectar**.

Pronto. O app vai mostrar as suas vendas e atualizar sozinho. Se o código expirar (ao sair
da conta ou trocar a senha), é só conectar de novo.

> Se os itens estão em um **grupo**, vá em **Ajustes → Origem das vendas → Grupo**, informe o
> **ID do grupo** e use uma conta que tenha permissão de ver as finanças do grupo.

## Baixar

Vá em **[Releases](https://github.com/marcorpkz/UGC-Tracker/releases)**. Há duas opções:

- **`UGC Tracker 45s Setup.exe`** (recomendado) — instalador: cria a pasta do programa, um
  atalho na área de trabalho e no menu Iniciar, e um desinstalador (aparece em
  *Adicionar/remover programas*). Instala só para o seu usuário, sem precisar de admin.
- **`UGC Tracker 45s.exe`** — versão portátil: abre direto, sem instalar.

O Windows pode avisar sobre o `.exe` por ele não ter assinatura digital — é comum em apps
feitos com PyInstaller. Clique em **Mais informações → Executar assim mesmo**. O código
completo está neste repositório.

## Rodar pelo código

```bash
git clone https://github.com/marcorpkz/UGC-Tracker.git
cd UGC-Tracker
pip install -r requirements.txt
python ugc_tracker.py
```

Para gerar o `.exe`: `pip install pyinstaller` e rode `build.bat` (o arquivo sai em `dist/`).

## Aviso

Ferramenta não oficial, sem relação com a Roblox Corporation. As rotas usadas não são
documentadas oficialmente e podem mudar. Use com a sua própria conta e respeite os
Termos de Uso do Roblox.

## Licença

MIT · © 2026 45s
