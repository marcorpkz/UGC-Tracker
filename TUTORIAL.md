# Tutorial — UGC Tracker 45s

Guia completo para acompanhar as vendas dos seus itens UGC do Roblox em tempo real.

---

## 1. O que é

O painel do Roblox só atualiza as vendas **uma vez por dia**. O UGC Tracker lê o seu
próprio histórico de vendas e mostra **quando você quiser**, com gráfico, ranking de itens
e aviso a cada venda nova.

## 2. Abrir o app

Baixe o `UGC Tracker 45s.exe` na página de [Releases](https://github.com/marcorpkz/UGC-Tracker/releases)
e abra. Não precisa instalar nada.

Se o Windows mostrar "O Windows protegeu o computador", clique em **Mais informações →
Executar assim mesmo**. O aviso é por o `.exe` não ter assinatura digital (comum em apps
feitos com PyInstaller); o código está todo no GitHub.

## 3. Conectar a conta

Na primeira vez, clique em **Conectar conta** e informe o código de sessão da sua conta
(o cookie `.ROBLOSECURITY`). Esse código é o que prova que você está logado — por isso só
ele consegue ler as **suas** vendas.

Como pegar:

1. Abra o **roblox.com** no navegador, logado na conta dos seus itens.
2. Aperte **F12** (Ferramentas de Desenvolvedor).
3. Vá em **Application** → **Cookies** → `https://www.roblox.com`.
4. Copie o **valor** do cookie **`.ROBLOSECURITY`** (o texto longo).
5. Cole no app e clique em **Conectar**.

> 🔒 **Segurança.** Esse código dá acesso à sua conta. O app guarda ele **só no seu
> computador**, criptografado pela proteção do Windows, e usa só para ler as suas vendas no
> site do Roblox. Ele **nunca** é enviado para mim nem para ninguém. **Não cole esse código
> em nenhum outro site ou programa** e não mande para ninguém. Se desconfiar, troque sua
> senha no Roblox — isso invalida o código na hora.

## 4. O painel

- **Vendas** — quantas vendas no período.
- **Receita (Robux)** — o quanto você recebeu, **líquido** (já sem a taxa do Roblox).
- **A liberar** — Robux de vendas que o Roblox ainda está segurando (liberam em alguns dias).
- **Itens vendidos** — quantos itens diferentes venderam.

Embaixo de cada número, a comparação com o período anterior (verde = subiu, vermelho = caiu).

- **Receita por dia** — o gráfico da tendência dos últimos 14 dias.
- **Itens mais vendidos** — ranking por receita, com a barra e a quantidade de vendas.
- **Vendas recentes** — cada venda com item, comprador, horário e, se for o caso, a marca
  **a liberar**.

## 5. Períodos

Os botões **Hoje · 7 dias · 30 dias** mudam os números e o ranking. Trocar o período é
instantâneo (não busca de novo). "Hoje" conta desde a meia-noite, então de madrugada ele
começa quase zerado — isso é normal.

## 6. Atualização automática

Em **Ajustes → Atualizar sozinho**, o app checa as vendas de tempos em tempos (padrão: a
cada 5 minutos). Você também pode clicar em **Atualizar** a qualquer momento. Deixe o app
aberto (pode minimizar) para acompanhar ao vivo.

## 7. Avisos de venda

A cada venda nova, o app pode:

- mostrar um **aviso na tela** (canto inferior);
- tocar um **som**;
- mandar uma mensagem no seu **webhook do Discord**.

Para o webhook: crie um webhook no seu servidor (Configurações do canal → Integrações →
Webhooks), cole o link em **Ajustes → Webhook do Discord** e clique em **Testar**.

## 8. Conta ou grupo

Se os itens estão na **sua conta**, deixe em **Minha conta** (padrão). Se estão num
**grupo**, vá em **Ajustes → Origem das vendas → Grupo**, coloque o **ID do grupo** (o número
no link do grupo) e use uma conta que tenha permissão de ver as finanças dele.

## 9. Exportar CSV

Em **Vendas recentes → Exportar CSV**, você salva as vendas do período buscado em uma
planilha (data, item, Robux, comprador, se está a liberar).

## 10. Em qual monitor o app abre

O app abre no monitor de cima (quando você tem mais de um) e **lembra onde você deixou**:
mova a janela para onde quiser e feche; da próxima vez ele volta no mesmo lugar.

## 11. Problemas comuns

- **"Código inválido ou expirado"** — você saiu da conta ou trocou a senha. Pegue o
  `.ROBLOSECURITY` de novo (seção 3) e conecte outra vez.
- **"Esta conta não tem permissão para ver as finanças do grupo"** — use uma conta com
  permissão de finanças no grupo, ou confira o ID do grupo nos ajustes.
- **"Sem conexão com o Roblox"** — verifique a internet. Se insistir, o Roblox pode estar
  limitando as consultas; espere um pouco e clique em Atualizar.
- **Vendas antigas não aparecem** — o app mostra os últimos ~30 dias. Para histórico
  completo, use o Creator Dashboard do Roblox.

## 12. Privacidade

Tudo fica no seu computador: o código da conta (criptografado) e as configurações, no
`config.json` ao lado do `.exe`. O app só conversa com o site oficial do Roblox e, se você
configurar, com o seu webhook do Discord. Nada é enviado para mais ninguém.

---

Feito por **45s** · [@desnorte](https://www.roblox.com/users/10941553896/profile)
