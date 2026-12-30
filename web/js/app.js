"use strict";

/* ============================ ponte com o backend ========================== */
// Verifica a ponte NA HORA da chamada: o pywebview injeta window.pywebview.api
// de forma assíncrona (evento pywebviewready), então não dá pra cachear no load.
function api(method, ...args){
  const bridge = window.pywebview && window.pywebview.api;
  if (bridge && bridge[method]) return bridge[method](...args);
  return Promise.resolve(mock(method, args));   // preview no navegador
}

/* ================================ i18n ==================================== */
const STR = {
  pt:{tagline:"Acompanhe as vendas dos seus itens em tempo real",not_connected:"Conectar conta",
    refresh:"Atualizar",update:"Atualizar app",p_today:"Hoje",p_7d:"7 dias",p_30d:"30 dias",
    p_custom:"Personalizado",date_to:"até",date_apply:"Aplicar",
    chart_title:"Receita por dia",sales_title:"Vendas por dia",m_robux:"Robux",m_sales:"Vendas",
    chart_hint:"role p/ zoom · arraste p/ mover · clique num ponto p/ fixar e compartilhar · duplo clique numa legenda isola",
    chart_reset:"Resetar zoom",share_day:"Compartilhar dia",day_share_help:"Imagem com o desempenho do dia selecionado.",
    nav_overview:"Painel",nav_items:"Itens",nav_sales:"Vendas",nav_calendar:"Calendário",nav_ach:"Conquistas",nav_share:"Compartilhar",nav_currency:"Robux / R$",collapse:"Recolher",
    range_all:"Tudo",g_day:"Dia",g_week:"Semana",g_month:"Mês",week_of:"Semana de {d}",
    top_title:"Itens mais vendidos",item_col:"Item",col_type:"Tipo",
    col_category:"Categoria",col_created:"Criado",col_sales_h:"Vendas",col_revenue_h:"Receita",
    feed_title:"Vendas recentes",export:"Exportar CSV",connect_title:"Conectar conta Roblox",
    connect_do:"Conectar",cancel:"Cancelar",settings_title:"Configurações",
    sources_label:"Fontes de vendas",add_source:"+ Adicionar fonte",add_source_title:"Adicionar fonte",
    continue_btn:"Continuar",back:"Voltar",add_btn:"Adicionar",
    pick_sources:"Escolha o que rastrear com esta conta:",
    src_all:"Todas as fontes",src_all_sub:"somadas",src_personal:"conta pessoal",
    src_group:"grupo",src_added:"já adicionada",src_owner:"dono",src_remove:"Remover",
    src_color:"Clique pra mudar a cor",
    src_reconnect:"Reconectar (atualizar cookie)",
    reconnect_title:"Reconectar fonte",
    reconnect_help:"Cole um cookie novo pra <b>{n}</b>. Útil quando o cookie expira ou você troca de conta.",
    reconnect_btn:"Reconectar",
    err_mismatch:"Esse cookie é de outra conta/grupo — use o cookie certo pra essa fonte.",
    split_title:"Divisão por fonte",
    src_up:"Subir",src_down:"Descer",
    src_default:"Padrão",src_default_tip:"Abrir nesta fonte ao iniciar",
    compare_sources:"Comparar fontes",compare_title:"Comparar fontes",
    compare_help:"Lado a lado, no período selecionado.",
    compare_need2:"Adicione 2+ fontes pra comparar.",
    cal_title:"Calendário de ganhos",cal_sales:"vendas",cal_days:"dias com venda",
    cur_toggle:"Alternar Robux / Reais (R$)",
    cal_best:"Melhor dia",cal_streak_cur:"Streak atual",cal_streak_best:"Melhor streak no mês",
    cal_dword:"dias",
    cal_share:"Compartilhar mês",cal_share_locked:"Disponível quando o mês fechar",cal_share_help:"Uma imagem do calendário do mês.",
    cal_months:["Janeiro","Fevereiro","Março","Abril","Maio","Junho","Julho","Agosto",
      "Setembro","Outubro","Novembro","Dezembro"],
    cal_wd:["Seg","Ter","Qua","Qui","Sex","Sáb","Dom"],
    cal_wdfull:["Domingo","Segunda","Terça","Quarta","Quinta","Sexta","Sábado"],
    cal_items_word:"itens",cal_no_sales:"Sem vendas nesse dia",
    src_none_picked:"Selecione ao menos uma conta ou grupo",src_empty:"Nenhuma fonte ainda",
    interval:"Atualização automática (min)",auto_refresh:"Atualizar sozinho",
    sound:"Som em novas vendas",toast:"Notificações",test_notify:"Testar notificação",start_windows:"Abrir junto com o Windows",theme:"Tema",language:"Idioma",disconnect:"Desconectar",
    tab_sources:"Fontes",tab_notif:"Notificações",tab_appear:"Aparência",tab_general:"Geral",
    share_title:"Compartilhar card",share_heading:"Cartão para compartilhar",share_help:"Uma imagem com as suas stats do período e fonte selecionados.",
    share_copy:"Copiar imagem",share_save:"Salvar PNG",share_copied:"Imagem copiada!",share_saved:"Imagem salva",share_no_data:"Conecte uma conta primeiro",
    share_btn:"Compartilhar tudo",share_help_ach:"Uma imagem da conquista que você desbloqueou.",share_help_sum:"Uma imagem com o seu progresso de conquistas.",share_ach_none:"Nenhuma conquista desbloqueada ainda",
    sc_revenue:"Receita",sc_sales:"Vendas",sc_items:"Itens",sc_avg:"Ticket médio",sc_top:"Item campeão",
    ach_title:"Marcos e conquistas",ach_count:"{n} de {total} desbloqueadas",ach_unlocked:"Conquista desbloqueada!",
    ach_all:"Todas",ach_revenue:"Receita",ach_sales:"Vendas",ach_items:"Itens",ach_best_day:"Melhor dia",ach_buyers:"Compradores",ach_days:"Dias vendendo",ach_members:"Membros",
    daily_summary:"Resumo diário",summary_preview:"Ver resumo de hoje",summary_today:"Resumo de hoje",summary_none:"Nenhuma venda hoje ainda",
    notify_msg_label:"Mensagem da notificação",notify_msg_hint:"Use {item} e {amount} · vazio = padrão",
    notify_sound_label:"Som da notificação",sound_pick:"Escolher .wav…",sound_reset:"Padrão",sound_default:"(som padrão)",theme_custom:"Personalizada",
    connect_help:"Cole o seu cookie <b>.ROBLOSECURITY</b>. Ele é guardado criptografado só no seu PC (DPAPI) e enviado apenas ao Roblox oficial.",
    save:"Salvar",kpi_balance:"Saldo (Robux)",kpi_pending:"A liberar",kpi_revenue:"Receita (Robux)",
    kpi_sales:"Vendas",kpi_items:"Itens vendidos",funds_note:"saldo disponível",
    net_note:"saldo pendente de liberação",vs_prev:"vs. período anterior",
    top_selling:"Item mais vendido",top_grossing:"Item que mais faturou",sales_word:"vendas",
    connected_as:"Conectado como {n}",updated_at:"Atualizado {t}",never:"nunca",now:"agora",
    loading:"carregando…",loading_app:"Carregando suas vendas…",
    empty_top:"Sem vendas no período",empty_feed:"Nenhuma venda ainda",
    connect_prompt:"Conecte a sua conta para ver as vendas",new_sale:"Nova venda!",
    d_roblox:"Ver no Roblox",d_close:"Fechar",d_avg:"Ticket médio",
    d_first:"Primeira venda",d_last:"Última venda",
    m_ticket:"Ticket médio",m_ticket_sub:"por venda",m_gross:"Receita bruta",
    m_fee:"taxa Roblox",m_keep:"você fica com {p}%",m_best:"Melhor dia",
    m_best_empty:"sem vendas no período",m_stale:"Itens parados",
    m_stale_sub:"sem vender há 30+ dias",m_stale_none:"nenhum",
    kp_available:"Saldo disponível",kp_pending:"A liberar",kp_total:"Total",kp_equiv:"Equivale a",
    kp_pct_total:"Do total",kp_net:"Receita líquida",kp_gross:"Receita bruta",kp_fee:"Taxa Roblox",
    kp_vs_prev:"vs. período anterior",kp_best_day:"Melhor dia",kp_total_sales:"Total de vendas",
    kp_diff_items:"Itens diferentes",kp_stale:"Parados (30+ dias)",kp_hint:"Clique num card para ver mais",
    err_cookie:"Cookie inválido ou expirado",err_group:"Sem acesso ao grupo (precisa de permissão)",
    err_network:"Sem conexão",err_nogroup:"Defina o ID do grupo nas configurações"},
  en:{tagline:"Track your item sales in real time",not_connected:"Connect account",
    refresh:"Refresh",update:"Update app",p_today:"Today",p_7d:"7 days",p_30d:"30 days",
    p_custom:"Custom",date_to:"to",date_apply:"Apply",
    chart_title:"Revenue per day",sales_title:"Sales per day",m_robux:"Robux",m_sales:"Sales",
    chart_hint:"scroll to zoom · drag to pan · click a point to pin & share · double-click a legend to isolate",
    chart_reset:"Reset zoom",share_day:"Share day",day_share_help:"An image with the selected day's performance.",
    nav_overview:"Dashboard",nav_items:"Items",nav_sales:"Sales",nav_calendar:"Calendar",nav_ach:"Achievements",nav_share:"Share",nav_currency:"Robux / R$",collapse:"Collapse",
    range_all:"All",g_day:"Day",g_week:"Week",g_month:"Month",week_of:"Week of {d}",
    top_title:"Top selling items",item_col:"Item",col_type:"Type",col_category:"Category",
    col_created:"Created",col_sales_h:"Sales",col_revenue_h:"Revenue",feed_title:"Recent sales",
    export:"Export CSV",connect_title:"Connect Roblox account",connect_do:"Connect",cancel:"Cancel",
    settings_title:"Settings",
    sources_label:"Sales sources",add_source:"+ Add source",add_source_title:"Add source",
    continue_btn:"Continue",back:"Back",add_btn:"Add",
    pick_sources:"Choose what to track with this account:",
    src_all:"All sources",src_all_sub:"combined",src_personal:"personal account",
    src_group:"group",src_added:"already added",src_owner:"owner",src_remove:"Remove",
    src_color:"Click to change color",
    src_reconnect:"Reconnect (update cookie)",
    reconnect_title:"Reconnect source",
    reconnect_help:"Paste a fresh cookie for <b>{n}</b>. Handy when the cookie expires or you switch accounts.",
    reconnect_btn:"Reconnect",
    err_mismatch:"This cookie is for a different account/group — use the right cookie for this source.",
    split_title:"Split by source",
    src_up:"Move up",src_down:"Move down",
    src_default:"Default",src_default_tip:"Open this source on startup",
    compare_sources:"Compare sources",compare_title:"Compare sources",
    compare_help:"Side by side, for the selected period.",
    compare_need2:"Add 2+ sources to compare.",
    cal_title:"Earnings calendar",cal_sales:"sales",cal_days:"days with sales",
    cur_toggle:"Toggle Robux / Reais (R$)",
    cal_best:"Best day",cal_streak_cur:"Current streak",cal_streak_best:"Best streak this month",
    cal_dword:"days",
    cal_share:"Share month",cal_share_locked:"Available once the month ends",cal_share_help:"An image of the month's calendar.",
    cal_months:["January","February","March","April","May","June","July","August",
      "September","October","November","December"],
    cal_wd:["Mon","Tue","Wed","Thu","Fri","Sat","Sun"],
    cal_wdfull:["Sunday","Monday","Tuesday","Wednesday","Thursday","Friday","Saturday"],
    cal_items_word:"items",cal_no_sales:"No sales that day",
    src_none_picked:"Select at least one account or group",src_empty:"No sources yet",
    interval:"Auto refresh (min)",auto_refresh:"Auto refresh",
    sound:"Sound on new sales",toast:"Notifications",test_notify:"Test notification",start_windows:"Start with Windows",theme:"Theme",language:"Language",disconnect:"Disconnect",
    tab_sources:"Sources",tab_notif:"Notifications",tab_appear:"Appearance",tab_general:"General",
    share_title:"Share card",share_heading:"Shareable card",share_help:"An image with your stats for the selected period and source.",
    share_copy:"Copy image",share_save:"Save PNG",share_copied:"Image copied!",share_saved:"Image saved",share_no_data:"Connect an account first",
    share_btn:"Share all",share_help_ach:"An image of the achievement you unlocked.",share_help_sum:"An image with your achievement progress.",share_ach_none:"No achievements unlocked yet",
    sc_revenue:"Revenue",sc_sales:"Sales",sc_items:"Items",sc_avg:"Avg price",sc_top:"Top item",
    ach_title:"Milestones & achievements",ach_count:"{n} of {total} unlocked",ach_unlocked:"Achievement unlocked!",
    ach_all:"All",ach_revenue:"Revenue",ach_sales:"Sales",ach_items:"Items",ach_best_day:"Best day",ach_buyers:"Buyers",ach_days:"Selling days",ach_members:"Members",
    daily_summary:"Daily summary",summary_preview:"See today's summary",summary_today:"Today's summary",summary_none:"No sales yet today",
    notify_msg_label:"Notification message",notify_msg_hint:"Use {item} and {amount} · empty = default",
    notify_sound_label:"Notification sound",sound_pick:"Choose .wav…",sound_reset:"Default",sound_default:"(default sound)",theme_custom:"Custom",
    connect_help:"Paste your <b>.ROBLOSECURITY</b> cookie. It's stored encrypted on your PC only (DPAPI) and sent only to official Roblox.",
    save:"Save",kpi_balance:"Balance (Robux)",kpi_pending:"Pending",kpi_revenue:"Revenue (Robux)",
    kpi_sales:"Sales",kpi_items:"Items sold",funds_note:"available balance",
    net_note:"pending balance to be released",vs_prev:"vs. previous period",
    top_selling:"Top selling item",top_grossing:"Top grossing item",sales_word:"sales",
    connected_as:"Connected as {n}",updated_at:"Updated {t}",never:"never",now:"now",
    loading:"loading…",loading_app:"Loading your sales…",
    empty_top:"No sales in period",empty_feed:"No sales yet",
    connect_prompt:"Connect your account to see sales",new_sale:"New sale!",
    d_roblox:"View on Roblox",d_close:"Close",d_avg:"Avg price",
    d_first:"First sale",d_last:"Last sale",
    m_ticket:"Avg price",m_ticket_sub:"per sale",m_gross:"Gross revenue",
    m_fee:"Roblox fee",m_keep:"you keep {p}%",m_best:"Best day",
    m_best_empty:"no sales in range",m_stale:"Stalled items",
    m_stale_sub:"no sales in 30+ days",m_stale_none:"none",
    kp_available:"Available",kp_pending:"Pending",kp_total:"Total",kp_equiv:"Equivalent",
    kp_pct_total:"Of total",kp_net:"Net revenue",kp_gross:"Gross revenue",kp_fee:"Roblox fee",
    kp_vs_prev:"vs. previous",kp_best_day:"Best day",kp_total_sales:"Total sales",
    kp_diff_items:"Distinct items",kp_stale:"Idle (30+ days)",kp_hint:"Click a card to see more",
    err_cookie:"Invalid or expired cookie",err_group:"No access to group (needs permission)",
    err_network:"No connection",err_nogroup:"Set the group ID in settings"}
};
let LANG = "pt";
const t = (k,o={}) => (STR[LANG][k]||k).replace(/\{(\w+)\}/g,(_,p)=>o[p]??"");

/* ============================== utilidades ================================ */
const $ = s => document.querySelector(s);
const el = (tag,cls,html) => { const e=document.createElement(tag); if(cls)e.className=cls;
  if(html!=null)e.innerHTML=html; return e; };
const nf = () => new Intl.NumberFormat(LANG==="pt"?"pt-BR":"en-US");
const fmt = n => nf().format(Math.round(n||0));
const RBX = `<svg class="rbx" viewBox="0 0 24 24"><use href="#robux"></use></svg>`;

/* ===== ícones SVG próprios (substituem os emojis; herdam a cor via currentColor) ===== */
const _SK='fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"';
const ICO = {
  crown:`<svg class="i" viewBox="0 0 24 24" fill="currentColor"><path d="M4.6 19h14.8l1.3-9.4-5 3.6L12 5.6 8.3 13.2l-5-3.6L4.6 19zM4.3 20.3h15.4v1.8H4.3z"/></svg>`,
  flame:`<svg class="i" viewBox="0 0 16 16" fill="currentColor"><path d="M8 16c3.314 0 6-2 6-5.5 0-1.5-.5-4-2.5-6 .25 1.5-1.25 2-1.25 2C11 4 9 .5 6 0c.357 2 .5 4-2 6-1.25 1-2 2.729-2 4.5C2 14 4.686 16 8 16m0-1c-1.657 0-3-1-3-2.75 0-.75.25-2 1.25-3C6.125 10 7 10.5 7 10.5c-.375-1.25.5-3.25 2-3.5-.179 1-.25 2 1 3 .625.5 1 1.364 1 2.25C11 14 9.657 15 8 15"/></svg>`,
  trophy:`<svg class="i" viewBox="0 0 24 24" fill="currentColor"><path d="M18 4V2H6v2H2.5v3A4.5 4.5 0 0 0 7 11.5h.4A5 5 0 0 0 11 14.9V18H8v2h8v-2h-3v-3.1a5 5 0 0 0 3.6-3.4h.4A4.5 4.5 0 0 0 21.5 7V4H18zM4.5 7V6H6v3.3A2.5 2.5 0 0 1 4.5 7zm15 0A2.5 2.5 0 0 1 18 9.3V6h1.5v1z"/></svg>`,
  starOn:`<svg class="i" viewBox="0 0 24 24" fill="currentColor"><path d="M12 2.5l2.9 6 6.6.6-5 4.3 1.5 6.4L12 16.9 6 19.8l1.5-6.4-5-4.3 6.6-.6L12 2.5z"/></svg>`,
  starOff:`<svg class="i" viewBox="0 0 24 24" ${_SK}><path d="M12 2.5l2.9 6 6.6.6-5 4.3 1.5 6.4L12 16.9 6 19.8l1.5-6.4-5-4.3 6.6-.6L12 2.5z"/></svg>`,
  check:`<svg class="i" viewBox="0 0 24 24" ${_SK}><polyline points="20 6 9 17 4 12"/></svg>`,
  compare:`<svg class="i" viewBox="0 0 24 24" ${_SK}><polyline points="17 2 21 6 17 10"/><line x1="21" y1="6" x2="4" y2="6"/><polyline points="7 14 3 18 7 22"/><line x1="3" y1="18" x2="20" y2="18"/></svg>`,
  refresh:`<svg class="i" viewBox="0 0 24 24" ${_SK}><polyline points="21 4 21 9 16 9"/><path d="M20 9A8 8 0 1 0 21 14"/></svg>`,
  close:`<svg class="i" viewBox="0 0 24 24" ${_SK}><line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/></svg>`,
  chevU:`<svg class="i" viewBox="0 0 24 24" ${_SK}><polyline points="18 15 12 9 6 15"/></svg>`,
  chevD:`<svg class="i" viewBox="0 0 24 24" ${_SK}><polyline points="6 9 12 15 18 9"/></svg>`,
};

// moeda: "robux" mostra o ícone + número; "brl" converte p/ reais (1k = R$40).
// Os dados sempre ficam em Robux; a conversão é só na exibição.
let CUR = "robux", BRL_RATE = 0.04;
const RS = `<span class="rs">R$</span>`;
const brlFmt = () => new Intl.NumberFormat("pt-BR",{minimumFractionDigits:2,maximumFractionDigits:2});
function cur(){ return CUR==="brl" ? RS : RBX; }               // prefixo/ícone da moeda
function cmoney(v){ return CUR==="brl" ? brlFmt().format((v||0)*BRL_RATE) : fmt(v); }

function fmtPct(p){
  p = Math.round(Math.abs(p));
  return p >= 1000 ? "999+" : String(p);   // sem separador de milhar; teto p/ não confundir
}
function deltaChip(pct){
  if(pct==null) return "";
  const up = pct>=0;
  return `<span class="delta ${up?"up":"down"}">${up?ICO.chevU:ICO.chevD}${fmtPct(pct)}%</span>`;
}
// datas "YYYY-MM-DD" (sem hora) o JS lê como UTC; em fuso negativo isso recua
// um dia na exibição. Aqui forçamos leitura no horário LOCAL. Timestamps com
// hora/offset passam direto (já são absolutos).
function parseISO(iso){
  if(typeof iso==="string" && /^\d{4}-\d{2}-\d{2}$/.test(iso)) return new Date(iso+"T00:00:00");
  return new Date(iso);
}
function fmtDate(iso){
  if(!iso) return "—";
  const d=parseISO(iso); if(isNaN(d)) return "—";
  return LANG==="pt" ? d.toLocaleDateString("pt-BR")
    : d.toLocaleDateString("en-US",{month:"short",day:"numeric",year:"numeric"});
}
function fmtDay(iso){
  const d=parseISO(iso);
  return d.toLocaleDateString(LANG==="pt"?"pt-BR":"en-US",{day:"2-digit",month:"2-digit"});
}
function relTime(iso){
  const d=parseISO(iso), secs=(Date.now()-d.getTime())/1000;
  if(secs<90) return t("now");
  if(secs<3600) return `${Math.floor(secs/60)} min`;
  if(secs<86400) return `${Math.floor(secs/3600)} h`;
  return fmtDay(iso);
}

/* ============================== estado ==================================== */
let cfg = null;
let period = "30d";
let customStart = null, customEnd = null;   // intervalo de datas (YYYY-MM-DD)
let chartRange = 14;
let chartGran = "day";    // day | week | month
let chartMetric = "robux";   // robux | sales
let chartFull = null;     // {dates, series} (diário, janela inteira)
let chartView = null;     // {labels, heads, series} já agrupado
let chartObj = null;
let hiddenSeries = new Set();
let lastData = null;
let pinnedIdx = null;     // ponto fixado no grafico (tooltip travado ao clicar)
let detailChart = null, detailMetric = "robux", detailData = null;

/* =============================== temas ==================================== */
const THEMES = [
  {id:"green",  color:"#2FC896", pt:"Esmeralda", en:"Emerald"},
  {id:"cyan",   color:"#2FD0C8", pt:"Ciano",     en:"Cyan"},
  {id:"blue",   color:"#4FA9F0", pt:"Oceano",    en:"Ocean"},
  {id:"purple", color:"#B57BF0", pt:"Ametista",  en:"Amethyst"},
  {id:"pink",   color:"#F070A8", pt:"Rosa",      en:"Rose"},
  {id:"amber",  color:"#E0A83D", pt:"Dourado",   en:"Gold"},
];
let themePick="green", accentPick="";   // preview das Configurações
function shade(hex, pct){                 // pct>0 clareia, <0 escurece
  const n=parseInt(hex.slice(1),16); let r=(n>>16)&255,g=(n>>8)&255,b=n&255;
  const t=pct<0?0:255, p=Math.abs(pct);
  r=Math.round((t-r)*p+r); g=Math.round((t-g)*p+g); b=Math.round((t-b)*p+b);
  return "#"+((1<<24)+(r<<16)+(g<<8)+b).toString(16).slice(1);
}
function applyTheme(id, accent){
  const ok = THEMES.some(x=>x.id===id) ? id : "green";
  document.documentElement.setAttribute("data-theme", ok);
  const s=document.documentElement.style;
  const a = accent===undefined ? (cfg&&cfg.accent) : accent;
  if(a && /^#[0-9a-fA-F]{6}$/.test(a)){
    s.setProperty("--accent", a);
    s.setProperty("--accent-hi", shade(a,0.22));
    s.setProperty("--accent-dk", shade(a,-0.4));
  } else {
    s.removeProperty("--accent"); s.removeProperty("--accent-hi"); s.removeProperty("--accent-dk");
  }
}
function applyCurrency(){
  CUR = (cfg && cfg.currency==="brl") ? "brl" : "robux";
  if(cfg && cfg.brl_rate) BRL_RATE = cfg.brl_rate;
  const g=$("#curGlyph");
  if(g){ g.innerHTML = CUR==="brl" ? "R$" : RBX; }
  const btn=$("#currencyBtn");
  if(btn) btn.classList.toggle("on", CUR==="brl");
}
async function toggleCurrency(){
  CUR = CUR==="brl" ? "robux" : "brl";
  if(cfg) cfg.currency=CUR;
  applyCurrency();
  await api("set_currency", CUR);
  if(lastData) applyDashboard(lastData);        // re-renderiza tudo na nova moeda
  if(!$("#calendarModal").classList.contains("hidden")) loadCalendar();
  if(!$("#compareModal").classList.contains("hidden")) openCompare();
}
function renderThemeGrid(){
  const box=$("#themeGrid"); if(!box) return; box.innerHTML="";
  THEMES.forEach(th=>{
    const active = th.id===themePick && !accentPick;
    const b=el("button","swatch"+(active?" active":""));
    b.dataset.theme=th.id;
    b.title=LANG==="pt"?th.pt:th.en;
    b.innerHTML=`<span class="dot" style="background:${th.color}"></span>`
      +`<span class="nm">${LANG==="pt"?th.pt:th.en}</span>`;
    b.onclick=()=>{                 // pré-visualiza na hora; persiste ao Salvar
      themePick=th.id; accentPick="";
      applyTheme(themePick, "");
      renderThemeGrid();
    };
    box.appendChild(b);
  });
  // swatch de cor personalizada (qualquer cor)
  const cur = accentPick || "#2FC896";
  const cst=el("label","swatch custom"+(accentPick?" active":""));
  cst.title=t("theme_custom");
  cst.innerHTML=`<span class="dot dot-custom" style="${accentPick?`background:${accentPick}`:""}"></span>`
    +`<span class="nm">${t("theme_custom")}</span>`
    +`<input type="color" id="accentInput" value="${cur}">`;
  const inp=cst.querySelector("#accentInput");
  inp.oninput=()=>{ accentPick=inp.value; applyTheme(themePick, accentPick);
    document.querySelectorAll("#themeGrid .swatch").forEach(x=>x.classList.remove("active"));
    cst.classList.add("active");
    cst.querySelector(".dot-custom").style.background=accentPick; };
  box.appendChild(cst);
}

/* =============================== i18n DOM ================================= */
function applyI18n(){
  document.documentElement.lang = LANG;
  document.querySelectorAll("[data-i18n]").forEach(e=>{
    const k=e.getAttribute("data-i18n");
    if(STR[LANG][k]) e.innerHTML = STR[LANG][k];
  });
}

/* =============================== KPIs ===================================== */
// ícones (16x16) por categoria de KPI — carteira / relógio / gráfico / sacola / caixa
const KPI_ICO = {
  saldo:"M12.136.326A1.5 1.5 0 0 1 14 1.78V3h.5A1.5 1.5 0 0 1 16 4.5v9a1.5 1.5 0 0 1-1.5 1.5h-13A1.5 1.5 0 0 1 0 13.5v-9a1.5 1.5 0 0 1 1.432-1.499L12.136.326zM5.562 3H13V1.78a.5.5 0 0 0-.621-.484L5.562 3zM1.5 4a.5.5 0 0 0-.5.5v9a.5.5 0 0 0 .5.5h13a.5.5 0 0 0 .5-.5v-9a.5.5 0 0 0-.5-.5h-13z",
  liberar:"M8 3.5a.5.5 0 0 0-1 0V9a.5.5 0 0 0 .252.434l3.5 2a.5.5 0 0 0 .496-.868L8 8.71V3.5zM8 16A8 8 0 1 0 8 0a8 8 0 0 0 0 16zm7-8A7 7 0 1 1 1 8a7 7 0 0 1 14 0z",
  receita:"M0 0h1v15h15v1H0V0zm14.817 3.113a.5.5 0 0 1 .07.704l-4.5 5.5a.5.5 0 0 1-.74.037L7.06 6.767l-3.656 5.027a.5.5 0 0 1-.808-.588l4-5.5a.5.5 0 0 1 .758-.06l2.609 2.61 4.15-5.073a.5.5 0 0 1 .704-.07z",
  vendas:"M8 1a2.5 2.5 0 0 1 2.5 2.5V4h-5v-.5A2.5 2.5 0 0 1 8 1zm3.5 3v-.5a3.5 3.5 0 1 0-7 0V4H1v10a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V4h-3.5zM2 5h12v9a1 1 0 0 0 1 1H3a1 1 0 0 1-1-1V5z",
  itens:"M7.443.184a1.5 1.5 0 0 1 1.114 0l7.129 2.852A.5.5 0 0 1 16 3.5v8.662a1 1 0 0 1-.629.928l-7.185 2.874a.5.5 0 0 1-.372 0L.63 13.09a1 1 0 0 1-.63-.928V3.5a.5.5 0 0 1 .314-.464L7.443.184zM8.186 1.113 1.846 3.5 8 5.961 14.154 3.5 8.186 1.113zM15 4.239l-6.5 2.6v7.923l6.5-2.6V4.24zM7.5 14.762V6.838L1 4.239v7.923l6.5 2.6z"
};
const KPIS = [
  {key:"balance", cap:"kpi_balance", note:"funds_note", cat:"saldo",   rbx:true,  delta:null},
  {key:"pending", cap:"kpi_pending", note:"net_note",  cat:"liberar", rbx:true,  delta:null},
  {key:"revenue", cap:"kpi_revenue", note:"vs_prev",   cat:"receita", rbx:true,  delta:"dRevenue"},
  {key:"sales",   cap:"kpi_sales",   note:"vs_prev",   cat:"vendas",  rbx:false, delta:"dSales"},
  {key:"items",   cap:"kpi_items",   note:"vs_prev",   cat:"itens",   rbx:false, delta:null},
];
function renderKpis(k){
  const row=$("#kpiRow"); row.innerHTML="";
  for(const def of KPIS){
    const card=el("div","kpi");
    card.dataset.cat=def.cat;
    const val = k ? (def.key==="balance" && k.balance==null ? "—"
      : (def.rbx?cmoney(k[def.key]):fmt(k[def.key]))) : "—";
    const dv = (k && def.delta!=null) ? k[def.delta] : null;
    card.innerHTML =
      `<div class="chip-ico"><svg viewBox="0 0 16 16" fill="currentColor"><path d="${KPI_ICO[def.cat]}"/></svg></div>
       <div class="kpi-more"><svg viewBox="0 0 16 16" fill="currentColor"><path d="M3.646 6.146a.5.5 0 0 1 .708 0L8 9.793l3.646-3.647a.5.5 0 0 1 .708.708l-4 4a.5.5 0 0 1-.708 0l-4-4a.5.5 0 0 1 0-.708z"></path></svg></div>
       <div class="cap">${t(def.cap).replace("Robux", CUR==="brl"?"R$":"Robux")}</div>
       <div class="val">${def.rbx?cur():""}<span>${val}</span></div>
       <div class="sub">${dv!=null?deltaChip(dv):""}<span>${t(def.note)}</span></div>`;
    card.onclick=()=>toggleKpiPop(def.cat, card);
    row.appendChild(card);
  }
}

/* ===== popover de detalhe ao clicar num KPI ===== */
let kpiPopCat=null;
const KPI_POP_COLOR={saldo:"var(--accent)",liberar:"var(--warn)",receita:"#2FD0C8",vendas:"var(--blue)",itens:"#B57BF0"};
const KPI_POP_TITLE={saldo:"kpi_balance",liberar:"kpi_pending",receita:"kpi_revenue",vendas:"kpi_sales",itens:"kpi_items"};
function escHtml(s){return String(s==null?"":s).replace(/[<>&"]/g,c=>({'<':'&lt;','>':'&gt;','&':'&amp;','"':'&quot;'}[c]));}
function kpRow(l,v){return `<div class="kp-row"><span class="kp-l">${l}</span><span class="kp-v">${v}</span></div>`;}
function kpStack(l,v){return `<div class="kp-row stack"><span class="kp-l">${l}</span><span class="kp-v">${v}</span></div>`;}
function rbxToBRL(rbx){return "R$ "+((rbx||0)*BRL_RATE).toLocaleString("pt-BR",{minimumFractionDigits:2,maximumFractionDigits:2});}
function otherCur(rbx){return CUR==="brl" ? (fmt(rbx||0)+" Robux") : rbxToBRL(rbx);}
function kpiPopHtml(cat){
  const d=lastData; if(!d) return "";
  const k=d.kpis||{}, m=d.metrics||{}, h=d.highlights||{};
  const rb=v=>cur()+cmoney(v||0);
  if(cat==="saldo"){
    const tot=(k.balance||0)+(k.pending||0);
    return kpRow(t("kp_available"),rb(k.balance))+kpRow(t("kp_pending"),rb(k.pending))
      +kpRow(t("kp_total"),rb(tot))+kpRow(t("kp_equiv"),otherCur(tot));
  }
  if(cat==="liberar"){
    const tot=(k.balance||0)+(k.pending||0), pct=tot>0?Math.round((k.pending||0)/tot*100):0;
    return kpRow(t("kp_pending"),rb(k.pending))+kpRow(t("kp_equiv"),otherCur(k.pending))
      +kpRow(t("kp_available"),rb(k.balance))+kpRow(t("kp_pct_total"),pct+"%");
  }
  if(cat==="receita"){
    const b=m.bestDay;
    return kpRow(t("kp_net"),rb(k.revenue))+kpRow(t("kp_gross"),rb(m.gross))+kpRow(t("kp_fee"),rb(m.fee))
      +(k.dRevenue!=null?kpRow(t("kp_vs_prev"),deltaChip(k.dRevenue)):"")
      +(b?kpRow(t("kp_best_day"),fmtDay(b.date)+" · "+rb(b.revenue)):"");
  }
  if(cat==="vendas"){
    const b=m.bestDay;
    return kpRow(t("kp_total_sales"),fmt(k.sales))+kpRow(t("m_ticket"),rb(m.avg))
      +(b?kpRow(t("kp_best_day"),fmtDay(b.date)+" · "+fmt(b.sales)+" "+t("sales_word")):"")
      +(k.dSales!=null?kpRow(t("kp_vs_prev"),deltaChip(k.dSales)):"")
      +kpRow(t("kp_diff_items"),fmt(k.items));
  }
  if(cat==="itens"){
    const st=m.stale||{count:0}, s=h.selling, g=h.grossing;
    return kpStack(t("kp_diff_items"),fmt(k.items))
      +(s?kpStack(t("top_selling"),escHtml(s.name)+" · "+fmt(s.sales)):"")
      +(g?kpStack(t("top_grossing"),escHtml(g.name)):"")
      +kpStack(t("kp_stale"),fmt(st.count));
  }
  return "";
}
function ensureKpiPop(){
  let p=$("#kpiPop");
  if(!p){ p=el("div","kpi-pop hidden"); p.id="kpiPop"; document.body.appendChild(p); }
  return p;
}
function openKpiPop(cat,cardEl){
  const p=ensureKpiPop();
  p.style.setProperty("--c", KPI_POP_COLOR[cat]||"var(--accent)");
  const ttl=t(KPI_POP_TITLE[cat]||"kpi_balance").replace("Robux", CUR==="brl"?"R$":"Robux");
  p.innerHTML=`<div class="kp-head"><span class="kp-ico"><svg viewBox="0 0 16 16" fill="currentColor"><path d="${KPI_ICO[cat]}"/></svg></span><span class="kp-title">${ttl}</span></div><div class="kp-body">${kpiPopHtml(cat)}</div>`;
  p.classList.remove("hidden");
  p.style.animation="none"; void p.offsetWidth; p.style.animation="";   // reinicia a animação mesmo ao trocar de card
  const r=cardEl.getBoundingClientRect(), pw=Math.max(p.offsetWidth,240), ph=p.offsetHeight;
  const vw=window.innerWidth, vh=window.innerHeight;
  let left=r.left; if(left+pw>vw-10) left=vw-10-pw; if(left<10) left=10;
  let top=r.bottom+8; if(top+ph>vh-10) top=r.top-8-ph; if(top<10) top=10;
  p.style.left=left+"px"; p.style.top=top+"px";
  kpiPopCat=cat;
  setTimeout(()=>document.addEventListener("click",kpiPopOutside),0);
  document.addEventListener("keydown",kpiPopEsc);
  const sc=$("#scroll"); if(sc) sc.addEventListener("scroll",closeKpiPop,{once:true});
}
function closeKpiPop(){
  const p=$("#kpiPop"); if(p) p.classList.add("hidden"); kpiPopCat=null;
  document.removeEventListener("click",kpiPopOutside); document.removeEventListener("keydown",kpiPopEsc);
}
function kpiPopOutside(e){ if(!e.target.closest("#kpiPop") && !e.target.closest(".kpi")) closeKpiPop(); }
function kpiPopEsc(e){ if(e.key==="Escape") closeKpiPop(); }
function toggleKpiPop(cat,cardEl){ if(kpiPopCat===cat){ closeKpiPop(); } else { closeKpiPop(); openKpiPop(cat,cardEl); } }

/* =========================== destaques =================================== */
function thumbHtml(url, cls){
  return url ? `<img class="${cls}" src="${url}" loading="lazy">`
             : `<div class="${cls} ph"></div>`;
}
function renderHighlights(h){
  const row=$("#highlightRow"); row.innerHTML="";
  const make=(cap,item,valHtml)=>{
    const c=el("div","card highlight");
    if(item&&item.assetId){ c.dataset.itemId=item.assetId; c.classList.add("clickable"); }
    c.innerHTML = thumbHtml(item&&item.thumb,"thumb")+
      `<div><div class="cap">${t(cap)}</div>
       <div class="name">${item?item.name:"—"}</div>
       <div class="val">${item?valHtml:""}</div></div>`;
    return c;
  };
  const s=h&&h.selling, g=h&&h.grossing;
  row.appendChild(make("top_selling", s, s?`<span>${fmt(s.sales)} ${t("sales_word")}</span>`:""));
  row.appendChild(make("top_grossing", g, g?`${cur()}<span>${cmoney(g.revenue)}</span>`:""));
}

/* =========================== métricas extras ============================= */
function metricTile(cap, valHtml, subHtml, title){
  return `<div class="mtile"${title?` title="${title}"`:""}>`
    + `<div class="cap">${cap}</div><div class="val">${valHtml}</div>`
    + `<div class="sub">${subHtml}</div></div>`;
}
function renderMetrics(m){
  const row=$("#metricsRow"); if(!row) return;
  if(!m){ row.innerHTML=""; return; }
  const best=m.bestDay;
  const bestVal=best?fmtDay(best.date):"—";
  const bestSub=best?`${cur()}${cmoney(best.revenue)} · ${fmt(best.sales)} ${t("sales_word")}`
    :t("m_best_empty");
  const st=m.stale||{count:0,items:[]};
  const staleSub=st.count>0?t("m_stale_sub"):t("m_stale_none");
  const staleTitle=(st.items||[]).map(x=>`${x.name} — ${x.days}d`).join("\n").replace(/"/g,"'");
  row.innerHTML =
    metricTile(t("m_ticket"), cur()+cmoney(m.avg), t("m_ticket_sub")) +
    metricTile(t("m_gross"), cur()+cmoney(m.gross),
      `${t("m_fee")} ${cur()}${cmoney(m.fee)} · ${t("m_keep",{p:m.keepPct})}`) +
    metricTile(t("m_best"), bestVal, bestSub) +
    metricTile(t("m_stale"), fmt(st.count), staleSub, staleTitle);
}

/* ============================= tabela ==================================== */
function metric(val, pct, green, rbx){
  return `<span class="metric ${green?"green":""}">${deltaChip(pct)}${rbx?cur():""}`
    +`<span class="v">${rbx?cmoney(val):fmt(val)}</span></span>`;
}
function renderTable(items){
  const tb=$("#tableBody"); tb.innerHTML="";
  if(!items||!items.length){
    tb.innerHTML=`<tr><td colspan="6"><div class="empty">${t("empty_top")}</div></td></tr>`; return;
  }
  for(const it of items){
    const tr=el("tr");
    if(it.assetId){ tr.dataset.itemId=it.assetId; tr.classList.add("clickable"); }
    tr.innerHTML =
      `<td><div class="cell-item">${thumbHtml(it.thumb,"")}<span class="nm">${it.name}</span></div></td>
       <td class="td-dim">${it.type||"—"}</td>
       <td class="td-dim">${it.category||"—"}</td>
       <td class="td-dim">${fmtDate(it.created)}</td>
       <td class="num">${metric(it.sales, it.dSales, false, false)}</td>
       <td class="num">${metric(it.revenue, it.dRevenue, true, true)}</td>`;
    tb.appendChild(tr);
  }
}

/* ============================== feed ===================================== */
function renderFeed(feed){
  const box=$("#feedList"); box.innerHTML="";
  if(!feed||!feed.length){ box.innerHTML=`<div class="empty">${t("empty_feed")}</div>`; return; }
  for(const r of feed){
    const meta = relTime(r.created) + (r.buyer?`  ·  ${r.buyer}`:"") +
      (r.pending?`  ·  ${t("kpi_pending").toLowerCase()}`:"");
    const row=el("div","feed-row");
    if(r.assetId){ row.dataset.itemId=r.assetId; row.classList.add("clickable"); }
    row.innerHTML = thumbHtml(r.thumb,"")+
      `<div class="fr-main"><div class="fr-item">${r.item}</div>
       <div class="fr-meta">${meta}</div></div>
       <div class="fr-amt ${r.pending?"pend":""}">${cur()}+${cmoney(r.amount)}</div>`;
    box.appendChild(row);
  }
}

/* ============================== gráfico ================================== */
const TOTAL_COLOR="#6E8BFF";
const SERIES_COLORS=["#2FC896","#C56BE6","#E0B341","#3FC5E0","#E0574F","#8B7BE8"];
function seriesColor(i,isTotal){ return isTotal?TOTAL_COLOR:SERIES_COLORS[(i-1)%SERIES_COLORS.length]; }

function sliceRange(full, range){
  const n=full.dates.length;
  const k = (range===0||range>n) ? n : range;
  const start=n-k;
  return {
    dates: full.dates.slice(start),
    series: full.series.map(s=>({...s, values:s.values.slice(start),
      counts:(s.counts||[]).slice(start)}))
  };
}

function weekMonday(iso){
  const d=new Date(iso+"T00:00:00"); const off=(d.getDay()+6)%7;
  d.setDate(d.getDate()-off); return d.toISOString().slice(0,10);
}
function monthLabel(key){
  const [y,m]=key.split("-"); const d=new Date(+y,+m-1,1);
  return d.toLocaleDateString(LANG==="pt"?"pt-BR":"en-US",{month:"short",year:"2-digit"});
}
// agrupa a série diária em dia/semana/mês
function bucketize(data, gran){
  if(gran==="day"){
    return {labels:data.dates.map(fmtDay), heads:data.dates.map(fmtDate),
      dates:data.dates.slice(),
      series:data.series.map(s=>({name:s.name,isTotal:s.isTotal,
        values:s.values.slice(), counts:(s.counts||[]).slice()}))};
  }
  const keyFn = gran==="week" ? weekMonday : (iso=>iso.slice(0,7));
  const order=[], pos={};
  data.dates.forEach((iso,i)=>{
    const k=keyFn(iso);
    if(!(k in pos)){ pos[k]=order.length; order.push({key:k, idxs:[i]}); }
    else order[pos[k]].idxs.push(i);
  });
  const labels=order.map(b=> gran==="week"?fmtDay(b.key):monthLabel(b.key));
  const heads =order.map(b=> gran==="week"?t("week_of",{d:fmtDay(b.key)}):monthLabel(b.key));
  const series=data.series.map(s=>({name:s.name,isTotal:s.isTotal,
    values:order.map(b=>b.idxs.reduce((a,i)=>a+s.values[i],0)),
    counts:order.map(b=>b.idxs.reduce((a,i)=>a+((s.counts||[])[i]||0),0))}));
  return {labels, heads, series};
}

// linha vertical sutil no ponto ativo
const crosshair = {
  id:"crosshair",
  afterDraw(c){
    const act=c.tooltip?._active;
    if(!act||!act.length) return;
    const x=act[0].element.x, ya=c.chartArea;
    const ctx=c.ctx; ctx.save();
    ctx.strokeStyle="#1E222A"; ctx.lineWidth=1;
    ctx.beginPath(); ctx.moveTo(x,ya.top); ctx.lineTo(x,ya.bottom); ctx.stroke();
    ctx.restore();
  }
};

/* zoom/pan no grafico principal (chartjs-plugin-zoom) */
if(window.Chart && window.ChartZoom){ try{ Chart.register(window.ChartZoom); }catch(e){} }

function buildChart(){
  chartView=bucketize(sliceRange(chartFull, chartRange), chartGran);
  const field = chartMetric==="sales" ? "counts" : "values";
  $("#chartTitle").textContent = chartMetric==="sales" ? t("sales_title") : t("chart_title");
  const ds=chartView.series.map((s,i)=>{
    const col=seriesColor(i,s.isTotal);
    return {
      label:s.name, data:s[field], borderColor:col, backgroundColor:col,
      pointBackgroundColor:col, pointBorderColor:"#0A0B0D", pointBorderWidth:1,
      borderWidth:s.isTotal?3:2, tension:.4, fill:false,
      pointRadius:2.2, pointHoverRadius:7, pointHoverBorderWidth:2,
      hidden:hiddenSeries.has(s.name), order:s.isTotal?0:1,
    };
  });
  const labels=chartView.labels;
  if(chartObj){ chartObj.data.labels=labels; chartObj.data.datasets=ds; chartObj.update(); return; }
  const ctx=$("#chart").getContext("2d");
  chartObj=new Chart(ctx,{
    type:"line",
    data:{labels, datasets:ds},
    options:{
      responsive:true, maintainAspectRatio:false,
      animation:{duration:500},
      interaction:{mode:"index", intersect:false},
      plugins:{ legend:{display:false}, tooltip:{enabled:false, external:externalTip},
        zoom:{
          pan:{ enabled:true, mode:"x", onPanComplete:afterChartNav },
          zoom:{ wheel:{enabled:true, speed:0.08}, pinch:{enabled:false}, drag:{enabled:false},
                 mode:"x", onZoomComplete:afterChartNav },
          limits:{ x:{ minRange: 2 } }
        } },
      scales:{
        x:{grid:{color:"#1B1F26"}, border:{display:false},
           ticks:{color:"#646A72", font:{size:10}, maxRotation:0, autoSkip:true, maxTicksLimit:10}},
        y:{grid:{color:"#1B1F26"}, border:{display:false}, beginAtZero:true,
           ticks:{color:"#646A72", font:{size:10}, maxTicksLimit:5,
             callback:(v)=> (chartMetric!=="sales" && CUR==="brl")
               ? "R$"+fmt(v*BRL_RATE) : fmt(v)}}
      }
    },
    plugins:[crosshair]
  });
}

/* mostra/esconde o botao "Resetar zoom" conforme o grafico esta com zoom/pan */
function updateZoomReset(ctx){
  const c=(ctx&&ctx.chart)||chartObj, btn=$("#chartReset");
  if(!btn||!c) return;
  let on=false;
  try{ on = c.isZoomedOrPanned ? c.isZoomedOrPanned() : (c.getZoomLevel && c.getZoomLevel()!==1); }catch(e){}
  btn.classList.toggle("hidden", !on);
}

/* arrastar para mover (pan): o chartjs-plugin-zoom so faz pan com Hammer.js,
   entao fazemos na mao via chartObj.pan() (a API funciona sem Hammer) */
function wireChartPan(){
  const cv=$("#chart"); if(!cv) return;
  let panning=false, lastX=0, moved=false, downX=0, downY=0;
  cv.addEventListener("mousedown", e=>{
    if(e.button!==0 || !chartObj) return;
    panning=true; moved=false; lastX=downX=e.clientX; downY=e.clientY; cv.style.cursor="grabbing";
  });
  window.addEventListener("mousemove", e=>{
    if(!panning || !chartObj) return;
    const dx=e.clientX-lastX; if(dx===0) return;
    lastX=e.clientX;
    if(Math.abs(e.clientX-downX)>4 || Math.abs(e.clientY-downY)>4){ moved=true; unpinTip(); }
    if(chartObj.pan) chartObj.pan({x:dx}, undefined, "default");
  });
  window.addEventListener("mouseup", ()=>{
    if(!panning) return;
    panning=false; cv.style.cursor="";
    if(moved) updateZoomReset();
  });
  cv.addEventListener("click", e=>{
    if(moved){ moved=false; return; }            // foi arrasto (pan), nao clique
    if(!chartObj) return;
    const els=chartObj.getElementsAtEventForMode(e,"index",{intersect:false},true);
    if(!els.length){ if(pinnedIdx!=null) unpinTip(); return; }
    const idx=els[0].index;
    if(pinnedIdx===idx) unpinTip(); else pinTip(idx);
  });
}

/* monta o HTML interno do tooltip (linhas das series); com acoes quando fixado */
function tipInner(idx, pinned){
  const field = chartMetric==="sales" ? "counts" : "values";
  const icon = chartMetric==="sales" ? "" : cur();
  const useMoney = chartMetric!=="sales";
  let rows="";
  chartView.series.forEach((s,i)=>{
    if(hiddenSeries.has(s.name)) return;
    const col=seriesColor(i,s.isTotal);
    rows += `<div class="t-row"><span class="d" style="background:${col}"></span>
      <span class="t-name">${s.name.length>26?s.name.slice(0,25)+"…":s.name}</span>
      <span class="t-val">${icon}${useMoney?cmoney(s[field][idx]):fmt(s[field][idx])}</span></div>`;
  });
  let html=`<div class="t-date">${chartView.heads[idx]}</div>${rows}`;
  if(pinned){
    const canShare = chartGran==="day" && chartView.dates && chartView.dates[idx];
    html += `<div class="tip-actions">`
      + (canShare?`<button class="tip-share">${ICO_SHARE} ${t("share_day")}</button>`:"")
      + `<button class="tip-close" title="${t("d_close")}">✕</button></div>`;
  }
  return html;
}
/* posiciona o tooltip perto de (caretX,caretY), virando p/ esquerda perto da borda direita */
function placeTip(tip, caretX, caretY){
  const wrap=$(".chart-wrap").getBoundingClientRect();
  const tw=tip.offsetWidth;
  let x=caretX+16;
  if(x+tw>wrap.width-8) x=caretX-16-tw;           // vira p/ esquerda
  x=Math.max(8, Math.min(x, wrap.width-8-tw));     // garante que cabe
  tip.style.left=x+"px";
  tip.style.top=Math.max(6, caretY-10)+"px";
}
function externalTip(ctx){
  if(pinnedIdx!=null) return;                      // fixado: ignora o hover
  const tip=$("#chartTip"); const m=ctx.tooltip;
  if(!m || m.opacity===0 || !chartView){ tip.classList.add("hidden"); return; }
  const idx=m.dataPoints?.[0]?.dataIndex;
  if(idx==null){ tip.classList.add("hidden"); return; }
  const wasHidden=tip.classList.contains("hidden");   // so anima quando aparece do nada (nao a cada movimento)
  tip.innerHTML=tipInner(idx,false);
  tip.classList.remove("hidden","pinned");         // mostrar ANTES de medir a largura (senao offsetWidth=0 e o corte volta)
  if(wasHidden){ tip.style.animation="none"; void tip.offsetWidth; tip.style.animation="tipIn .16s ease"; }
  placeTip(tip, m.caretX, m.caretY);
}
/* fixa o tooltip num ponto (continua aberto ao tirar o mouse) */
function pinTip(idx){
  if(!chartObj || !chartView) return;
  let pt=null;
  for(let di=0; di<chartObj.data.datasets.length; di++){
    const mt=chartObj.getDatasetMeta(di);
    if(!mt.hidden && mt.data && mt.data[idx]){ pt=mt.data[idx]; break; }
  }
  if(!pt) return;
  pinnedIdx=idx;
  const tip=$("#chartTip");
  tip.innerHTML=tipInner(idx,true);
  tip.classList.remove("hidden"); tip.classList.add("pinned");
  placeTip(tip, pt.x, pt.y);
  const sb=tip.querySelector(".tip-share"); if(sb) sb.onclick=()=>openDayShare(idx);
  const cb=tip.querySelector(".tip-close"); if(cb) cb.onclick=()=>unpinTip();
}
function unpinTip(){
  pinnedIdx=null;
  const tip=$("#chartTip"); if(tip){ tip.classList.add("hidden"); tip.classList.remove("pinned"); }
}
/* chamado apos zoom/pan: atualiza o botao de reset e solta o ponto fixado */
function afterChartNav(ctx){ updateZoomReset(ctx); unpinTip(); }

function renderLegend(){
  const box=$("#legend"); box.innerHTML="";
  const names=chartFull.series.map(x=>x.name);
  chartFull.series.forEach((s,i)=>{
    const col=seriesColor(i,s.isTotal);
    const it=el("div","item"+(hiddenSeries.has(s.name)?" off":""));
    it.innerHTML=`<span class="d" style="background:${col}"></span>${s.name}`;
    let timer=null;
    it.onclick=()=>{                       // 1 clique: liga/desliga a série
      if(timer) return;
      timer=setTimeout(()=>{ timer=null;
        hiddenSeries.has(s.name)?hiddenSeries.delete(s.name):hiddenSeries.add(s.name);
        renderLegend(); buildChart();
      },230);
    };
    it.ondblclick=()=>{                     // duplo clique: isola só este item
      if(timer){ clearTimeout(timer); timer=null; }
      const isolated = hiddenSeries.size===names.length-1 && !hiddenSeries.has(s.name);
      hiddenSeries = isolated ? new Set() : new Set(names.filter(n=>n!==s.name));
      renderLegend(); buildChart();
    };
    box.appendChild(it);
  });
}

/* ============================ carregar dados ============================= */
function setStatus(msg){ $("#statusText").textContent=msg||""; }

/* tela de carregamento (só na abertura/conexão, não a cada refresh) */
function hideLoading(){
  const o=$("#loadingOverlay"); if(!o || o.classList.contains("fade")) return;
  o.classList.add("fade"); setTimeout(()=>o.classList.add("hidden"), 400);
}
function showLoading(){
  const o=$("#loadingOverlay"); if(!o) return;
  o.classList.remove("hidden","fade");
}

function applyDashboard(d){
  lastData=d; chartFull=d.chart; hiddenSeries=new Set(); unpinTip();
  renderKpis(d.kpis); renderHighlights(d.highlights); renderMetrics(d.metrics);
  renderSourcesSplit(d.sourcesSplit);
  renderTable(d.top); renderFeed(d.feed);
  renderLegend(); buildChart();
  setStatus(t("updated_at",{t:t("now")}));
  renderSourceChip();
  hideLoading();
}
function renderSourcesSplit(split){
  const box=$("#sourcesSplit"); if(!box) return;
  if(!split || split.length<2){ box.classList.add("hidden"); box.innerHTML=""; return; }
  const esc=s=>String(s||"").replace(/[<>&"]/g,c=>({'<':'&lt;','>':'&gt;','&':'&amp;','"':'&quot;'}[c]));
  const bar=split.map(s=>`<i style="width:${s.pct}%;background:${s.color||'var(--accent)'}"`
    +` title="${esc(s.label)} · ${s.pct}%"></i>`).join("");
  const leg=split.map(s=>`<button class="split-leg" data-key="${s.key}">`
    +`<span class="sl-dot" style="background:${s.color||'var(--accent)'}"></span>`
    +`<span class="sl-name">${esc(s.label)}</span>`
    +`<span class="sl-val">${CUR==="brl"?"R$ ":""}${cmoney(s.revenue)} · ${s.pct}%</span></button>`).join("");
  box.innerHTML=`<div class="split-head">${t("split_title")}</div>`
    +`<div class="split-bar">${bar}</div><div class="split-legend">${leg}</div>`;
  box.classList.remove("hidden");
}
async function openCompare(){
  const box=$("#compareBody");
  if(box) box.innerHTML=`<div class="src-empty">${t("loading")}</div>`;
  openModal("#compareModal");
  const custom = period==="custom";
  const data=await api("compare_sources", custom?"custom":period,
                       custom?customStart:null, custom?customEnd:null);
  renderCompare(data);
}
function renderCompare(data){
  const box=$("#compareBody"); if(!box) return;
  const srcs=(data&&data.sources)||[];
  if(srcs.length<2){ box.innerHTML=`<div class="src-empty">${t("compare_need2")}</div>`; return; }
  const esc=s=>String(s||"").replace(/[<>&"]/g,c=>({'<':'&lt;','>':'&gt;','&':'&amp;','"':'&quot;'}[c]));
  const unit=s=>s.replace("Robux", CUR==="brl"?"R$":"Robux");
  const rows=[
    {k:"revenue",label:unit(t("kpi_revenue")),rbx:true,lead:true},
    {k:"sales",label:t("kpi_sales"),lead:true},
    {k:"items",label:t("kpi_items"),lead:true},
    {k:"avg",label:t("m_ticket"),rbx:true,lead:true},
    {k:"balance",label:unit(t("kpi_balance")),rbx:true,lead:false},
    {k:"pending",label:t("kpi_pending"),rbx:true,lead:false},
  ];
  const head=`<tr><th class="cmp-corner"></th>`
    +srcs.map(s=>`<th><span class="cmp-h">${srcAvatar(s,true)}`
      +`<span class="cmp-hn">${esc(s.label)}</span></span></th>`).join("")+`</tr>`;
  const body=rows.map(m=>{
    const vals=srcs.map(s=>s[m.k]);
    const max=m.lead?Math.max(...vals.map(v=>(v==null?-Infinity:v))):null;
    const tds=srcs.map((s,i)=>{
      const v=vals[i];
      const lead=m.lead && v!=null && v===max && max>0 && srcs.length>1;
      const txt=v==null?"—":(m.rbx?cur()+cmoney(v):fmt(v));
      return `<td class="${lead?"cmp-lead":""}">${txt}</td>`;
    }).join("");
    return `<tr><th class="cmp-mt">${m.label}</th>${tds}</tr>`;
  }).join("");
  box.innerHTML=`<div class="cmp-wrap"><table class="cmp-table">`
    +`<thead>${head}</thead><tbody>${body}</tbody></table></div>`;
}

/* =========================== calendário de ganhos ======================== */
let calY=0, calM=0;
async function openCalendar(){
  if(!cfg || !cfg.connected) return;
  const now=new Date(); calY=now.getFullYear(); calM=now.getMonth()+1;
  openModal("#calendarModal");
  loadCalendar();
}
async function loadCalendar(){
  const grid=$("#calGrid"); if(grid) grid.innerHTML=`<div class="src-empty">${t("loading")}</div>`;
  renderCalendar(await api("calendar_month", calY, calM));
}
function calShift(delta){
  let m=calM-1+delta, y=calY+Math.floor((calM-1+delta)/12);
  m=((m%12)+12)%12; calM=m+1; calY=y; calDir=delta; loadCalendar();
}
let calData=null, calDir=0;
function renderCalendar(d){
  if(!d || d.error) return;
  calData=d;
  const months=STR[LANG].cal_months, wds=STR[LANG].cal_wd;
  const ym=(y,m)=>`${String(y).padStart(4,"0")}-${String(m).padStart(2,"0")}`;
  $("#calMonth").textContent=`${months[d.month-1]} ${d.year}`;
  const curYM=ym(d.year,d.month);
  $("#calPrev").disabled = curYM<=d.minMonth;
  $("#calNext").disabled = curYM>=d.maxMonth;
  // compartilhar: só meses já fechados (mês que terminou)
  const closed = d.year<d.today.year || (d.year===d.today.year && d.month<d.today.month);
  const sb=$("#calShare");
  if(sb){ sb.disabled=!closed; sb.title=closed?t("cal_share"):t("cal_share_locked"); }
  $("#calWeek").innerHTML=wds.map(w=>`<span>${w}</span>`).join("");
  const best=d.bestDay;
  $("#calSummary").innerHTML=
    `<div class="cal-total">${cur()}<span>${cmoney(d.totalRevenue)}</span></div>`
    +`<div class="cal-meta">`
    +`<span>${fmt(d.totalSales)} ${t("cal_sales")}</span>`
    +`<span class="cal-sep">·</span><span>${d.daysWithSales} ${t("cal_days")}</span>`
    +(best?`<span class="cal-sep">·</span><span>${t("cal_best")}: ${String(best.day).padStart(2,"0")}/`
      +`${String(d.month).padStart(2,"0")} · ${cur()}${cmoney(best.revenue)}</span>`:"")
    +`</div>`;
  const cells=[];
  for(let i=0;i<d.firstWeekday;i++) cells.push(`<div class="cal-cell blank"></div>`);
  const curMonth=d.today.year===d.year && d.today.month===d.month;
  for(let day=1;day<=d.daysInMonth;day++){
    const info=d.days[String(day)];
    const isBest=best && best.day===day;
    const isToday=curMonth && d.today.day===day;
    const cls="cal-cell"+(info?" has":" empty")+(isBest?" best":"")+(isToday?" today":"");
    cells.push(`<div class="${cls}" data-day="${day}">`
      +(isBest?`<span class="cal-crown">${ICO.crown}</span>`:"")
      +`<span class="cal-dnum">${day}</span>`
      +(info?`<span class="cal-dval">${cur()}${cmoney(info.revenue)}</span>`:"")+`</div>`);
  }
  const cg=$("#calGrid"); cg.innerHTML=cells.join("");
  cg.style.animation="none"; void cg.offsetWidth;                         // reinicia a anim
  cg.style.animation=(calDir<0?"calGridL":calDir>0?"calGridR":"calGridIn")+" .28s ease";
  calDir=0;
  $("#calDay").classList.add("hidden");       // fecha o detalhe ao trocar de mês
  $("#calFoot").innerHTML=
    `<span class="cal-streak cur">${ICO.flame} ${t("cal_streak_cur")}: <b>${d.currentStreak} ${t("cal_dword")}</b></span>`
    +`<span class="cal-streak best">${ICO.trophy} ${t("cal_streak_best")}: <b>${d.bestStreak} ${t("cal_dword")}</b></span>`;
}
async function openCalDay(day){
  const grid=$("#calGrid");
  grid.querySelectorAll(".cal-cell.sel").forEach(c=>c.classList.remove("sel"));
  const cell=grid.querySelector(`.cal-cell[data-day="${day}"]`);
  if(cell) cell.classList.add("sel");
  renderCalDay(await api("calendar_day", calY, calM, day));
}
function renderCalDay(d){
  const box=$("#calDay"); if(!box || !d || d.error) return;
  const esc=s=>String(s||"").replace(/[<>&"]/g,c=>({'<':'&lt;','>':'&gt;','&':'&amp;','"':'&quot;'}[c]));
  const wd=STR[LANG].cal_wdfull[new Date(d.year,d.month-1,d.day).getDay()];
  const dd=`${String(d.day).padStart(2,"0")}/${String(d.month).padStart(2,"0")}`;
  const items=(d.items||[]).slice(0,6).map(it=>
    `<div class="cday-item">`+thumbHtml(it.thumb,"cday-th")
    +`<span class="cday-name">${esc(it.name)}</span>`
    +`<span class="cday-val">${it.sales}× · ${cur()}${cmoney(it.revenue)}</span></div>`).join("");
  box.innerHTML=
    `<div class="cday-head"><span class="cday-date">${wd}, ${dd}</span>`
    +`<span class="cday-tot">${cur()}${cmoney(d.revenue)}</span></div>`
    +`<div class="cday-sub">${fmt(d.sales)} ${t("cal_sales")} · ${d.itemCount} ${t("cal_items_word")}</div>`
    +(items?`<div class="cday-items">${items}</div>`
      :`<div class="cday-empty">${t("cal_no_sales")}</div>`);
  box.classList.remove("hidden");
  box.style.animation="none"; void box.offsetWidth; box.style.animation="";   // reinicia a anim mesmo trocando de dia
}

async function loadDashboard(alert=false, refetch=true){
  if(!cfg || !cfg.connected){ showDisconnected(); return; }
  if(!alert) setStatus(t("loading"));
  const custom = period==="custom";
  const d=await api("dashboard", custom?"custom":period, alert, refetch,
                    custom?customStart:null, custom?customEnd:null);
  if(d.error){
    setStatus(t("err_"+({cookie:"cookie",group:"group",network:"network",
      no_group:"nogroup"}[d.error]||"network")));
    if(d.error==="cookie"){ cfg.connected=false; showDisconnected(); scheduleAuto(); }
    hideLoading();
    return;
  }
  applyDashboard(d);
  if(alert && d.newSales && d.newSales.length) notifySales(d.newSales);
  if(alert && d.dailySummary && cfg && cfg.toast)
    toast(d.dailySummary.title, d.dailySummary.body);
  if(alert && d.newAchievements && d.newAchievements.length)
    notifyAchievements(d.newAchievements);
}

/* auto-refresh periódico */
let refreshTimer=null;
function scheduleAuto(){
  if(refreshTimer){ clearInterval(refreshTimer); refreshTimer=null; }
  if(cfg && cfg.connected && cfg.auto_refresh){
    const ms=Math.max(1, cfg.interval||5)*60000;
    refreshTimer=setInterval(()=>loadDashboard(true), ms);
  }
}

/* notificações de novas vendas */
function toast(title, body){
  const host=$("#toastHost");
  const el2=el("div","toast",`<div class="tt">${title}</div><div class="tb">${body}</div>`);
  host.appendChild(el2);
  setTimeout(()=>{ el2.style.opacity="0"; el2.style.transform="translateY(8px)";
    setTimeout(()=>el2.remove(),300); },5500);
}
function notifySales(sales){
  if(cfg && cfg.toast){
    sales.slice(0,5).forEach(s=>toast(t("new_sale"),
      `${s.item} · +${fmt(s.amount)} Robux`));
  }
  // o som de venda toca no backend (play_sale_sound), respeitando a opção "Som"
}

/* =============================== cartão compartilhável ===================== */
const FFAM = "'Segoe UI',system-ui,-apple-system,sans-serif";
function hexA(hex, a){
  const n=parseInt(String(hex).replace("#",""),16);
  return `rgba(${(n>>16)&255},${(n>>8)&255},${n&255},${a})`;
}
function rrect(x,px,py,w,h,r){
  x.beginPath(); x.moveTo(px+r,py);
  x.arcTo(px+w,py,px+w,py+h,r); x.arcTo(px+w,py+h,px,py+h,r);
  x.arcTo(px,py+h,px,py,r); x.arcTo(px,py,px+w,py,r); x.closePath();
}
function periodLabel(){
  if(period==="custom") return (customStart&&customEnd)
    ? fmtDate(customStart)+" – "+fmtDate(customEnd) : t("p_custom");
  return {today:t("p_today"),"7d":t("p_7d"),"30d":t("p_30d"),all:t("range_all")}[period]||"";
}
function cardAmount(v){ return CUR==="brl" ? "R$ "+brlFmt().format((v||0)*BRL_RATE) : fmt(v); }

function drawShareCard(cv){
  const W=1080,H=1080,P=84; cv.width=W; cv.height=H;
  const x=cv.getContext("2d");
  const cs=getComputedStyle(document.documentElement);
  const ac=(cs.getPropertyValue("--accent").trim())||"#2FC896";
  const acH=(cs.getPropertyValue("--accent-hi").trim())||ac;
  const kp=(lastData&&lastData.kpis)||{}, hl=(lastData&&lastData.highlights)||{},
        mt=(lastData&&lastData.metrics)||{};
  // fundo + brilho do tema
  x.fillStyle="#0A0B0D"; x.fillRect(0,0,W,H);
  const g=x.createRadialGradient(W*0.5,-120,80,W*0.5,-120,1000);
  g.addColorStop(0,hexA(ac,0.34)); g.addColorStop(1,"rgba(0,0,0,0)");
  x.fillStyle=g; x.fillRect(0,0,W,H);
  x.strokeStyle=hexA(ac,0.5); x.lineWidth=3; rrect(x,15,15,W-30,H-30,34); x.stroke();
  // marca
  x.textAlign="left"; x.textBaseline="alphabetic";
  x.font=`800 50px ${FFAM}`; x.fillStyle="#F3F5F7"; x.fillText("UGC Tracker ",P,P+46);
  const bw=x.measureText("UGC Tracker ").width;
  x.fillStyle=ac; x.fillText("45s",P+bw,P+46);
  x.font=`600 30px ${FFAM}`; x.fillStyle="#8B929B"; x.fillText(activeSourceLabel(),P,P+92);
  // período (badge à direita)
  const pl=periodLabel();
  if(pl){
    x.font=`700 28px ${FFAM}`;
    const pw=x.measureText(pl).width,padx=26,bh=54,bx=W-P-pw-padx*2,by=P+2;
    x.fillStyle=hexA(ac,0.14); rrect(x,bx,by,pw+padx*2,bh,27); x.fill();
    x.strokeStyle=hexA(ac,0.5); x.lineWidth=2; rrect(x,bx,by,pw+padx*2,bh,27); x.stroke();
    x.fillStyle=acH; x.fillText(pl,bx+padx,by+37);
  }
  // hero: receita
  x.textAlign="center";
  x.font=`700 34px ${FFAM}`; x.fillStyle="#8B929B";
  x.fillText((CUR==="brl"?t("sc_revenue")+" (R$)":t("sc_revenue")).toUpperCase(),W/2,360);
  x.font=`800 148px ${FFAM}`; x.fillStyle="#F3F5F7"; x.fillText(cardAmount(kp.revenue),W/2,502);
  if(CUR!=="brl"){ x.font=`700 40px ${FFAM}`; x.fillStyle=ac; x.fillText("Robux",W/2,562); }
  // tiles
  const tiles=[{v:fmt(kp.sales),l:t("sc_sales")},{v:fmt(kp.items),l:t("sc_items")},
               {v:cardAmount(mt.avg),l:t("sc_avg")}];
  const ty=636,th=170,gap=28,tw=(W-P*2-gap*2)/3;
  tiles.forEach((tl,i)=>{
    const tx=P+i*(tw+gap);
    x.fillStyle="#13161B"; rrect(x,tx,ty,tw,th,22); x.fill();
    x.strokeStyle="#242A32"; x.lineWidth=2; rrect(x,tx,ty,tw,th,22); x.stroke();
    x.textAlign="center";
    x.font=`800 52px ${FFAM}`; x.fillStyle="#F3F5F7"; x.fillText(tl.v,tx+tw/2,ty+86);
    x.font=`700 24px ${FFAM}`; x.fillStyle="#8B929B"; x.fillText(tl.l.toUpperCase(),tx+tw/2,ty+134);
  });
  // item campeão
  const top=hl.grossing||hl.selling, by2=ty+th+40, bh2=150;
  x.fillStyle=hexA(ac,0.10); rrect(x,P,by2,W-P*2,bh2,24); x.fill();
  x.strokeStyle=hexA(ac,0.4); x.lineWidth=2; rrect(x,P,by2,W-P*2,bh2,24); x.stroke();
  x.textAlign="left";
  x.font=`700 24px ${FFAM}`; x.fillStyle=ac; x.fillText(t("sc_top").toUpperCase(),P+40,by2+46);
  x.font=`800 44px ${FFAM}`; x.fillStyle="#F3F5F7";
  let nm=top&&top.name?top.name:"—", maxw=W-P*2-80, cut=false;
  while(x.measureText(nm).width>maxw && nm.length>4){ nm=nm.slice(0,-1); cut=true; }
  if(cut) nm=nm.slice(0,-1)+"…";
  x.fillText(nm,P+40,by2+100);
  if(top){ x.font=`700 28px ${FFAM}`; x.fillStyle="#8B929B";
    x.fillText("+"+cardAmount(top.revenue)+(CUR==="brl"?"":" Robux"),P+40,by2+138); }
  // rodapé
  x.textAlign="center"; x.font=`600 25px ${FFAM}`; x.fillStyle="#6B727B";
  x.fillText("UGC Tracker 45s",W/2,H-42);
}

function openShareCard(){
  if(!cfg||!cfg.connected||!lastData){ toast(t("share_title"),t("share_no_data")); return; }
  $("#shareHelp").textContent=t("share_help");
  drawShareCard($("#shareCanvas"));
  openModal("#shareModal");
}

/* --- cartões de conquista (reaproveitam o mesmo modal de compartilhar) --- */
const ICO_SHARE=`<svg viewBox="0 0 24 24" ${_SK}><circle cx="18" cy="5" r="3"/><circle cx="6" cy="12" r="3"/><circle cx="18" cy="19" r="3"/><line x1="8.6" y1="10.5" x2="15.4" y2="6.5"/><line x1="8.6" y1="13.5" x2="15.4" y2="17.5"/></svg>`;
const ROBUX_SVG=`<svg viewBox="0 0 100 100"><path fill-rule="evenodd" fill="currentColor" d="M18.82 21.00 L40.47 8.50 Q50.00 3.00 59.53 8.50 L81.18 21.00 Q90.70 26.50 90.70 37.50 L90.70 62.50 Q90.70 73.50 81.18 79.00 L59.53 91.50 Q50.00 97.00 40.47 91.50 L18.82 79.00 Q9.30 73.50 9.30 62.50 L9.30 37.50 Q9.30 26.50 18.82 21.00 Z M27.48 28.00 L42.21 19.50 Q50.00 15.00 57.79 19.50 L72.52 28.00 Q80.31 32.50 80.31 41.50 L80.31 58.50 Q80.31 67.50 72.52 72.00 L57.79 80.50 Q50.00 85.00 42.21 80.50 L27.48 72.00 Q19.69 67.50 19.69 58.50 L19.69 41.50 Q19.69 32.50 27.48 28.00 Z M30.95 31.00 L43.07 24.00 Q50.00 20.00 56.93 24.00 L69.05 31.00 Q75.98 35.00 75.98 43.00 L75.98 57.00 Q75.98 65.00 69.05 69.00 L56.93 76.00 Q50.00 80.00 43.07 76.00 L30.95 69.00 Q24.02 65.00 24.02 57.00 L24.02 43.00 Q24.02 35.00 30.95 31.00 Z M37.00 59.00 L37.00 41.00 Q37.00 37.00 41.00 37.00 L59.00 37.00 Q63.00 37.00 63.00 41.00 L63.00 59.00 Q63.00 63.00 59.00 63.00 L41.00 63.00 Q37.00 63.00 37.00 59.00 Z"/></svg>`;
function svgImg(svg, color, px){
  const s=svg.replace(/currentColor/g,color)
             .replace("<svg", `<svg xmlns="http://www.w3.org/2000/svg" width="${px}" height="${px}"`);
  return new Promise(res=>{
    const im=new Image(); im.onload=()=>res(im); im.onerror=()=>res(null);
    im.src="data:image/svg+xml;charset=utf-8,"+encodeURIComponent(s);
  });
}
function cardBase(x,W,H,ac){                      // fundo + brilho + borda + marca + rodapé
  x.fillStyle="#0A0B0D"; x.fillRect(0,0,W,H);
  const g=x.createRadialGradient(W*0.5,-120,80,W*0.5,-120,1000);
  g.addColorStop(0,hexA(ac,0.34)); g.addColorStop(1,"rgba(0,0,0,0)");
  x.fillStyle=g; x.fillRect(0,0,W,H);
  x.strokeStyle=hexA(ac,0.5); x.lineWidth=3; rrect(x,15,15,W-30,H-30,34); x.stroke();
  x.textAlign="left"; x.textBaseline="alphabetic";
  x.font=`800 50px ${FFAM}`; x.fillStyle="#F3F5F7"; x.fillText("UGC Tracker ",84,130);
  const bw=x.measureText("UGC Tracker ").width;
  x.fillStyle=ac; x.fillText("45s",84+bw,130);
  x.textAlign="center"; x.font=`600 25px ${FFAM}`; x.fillStyle="#6B727B";
  x.fillText("UGC Tracker 45s",W/2,H-42);
}
function fitFont(x,txt,weight,start,max){         // reduz a fonte até caber na largura
  let s=start; do{ x.font=`${weight} ${s}px ${FFAM}`; if(x.measureText(txt).width<=max) break;
    s-=4; }while(s>28); return s;
}
async function drawAchCard(cv, a){
  const W=1080,H=1080; cv.width=W; cv.height=H;
  const x=cv.getContext("2d");
  const ac=(getComputedStyle(document.documentElement)
            .getPropertyValue("--accent").trim())||"#2FC896";
  cardBase(x,W,H,ac);
  x.textAlign="center";
  x.font=`800 40px ${FFAM}`; x.fillStyle=ac;
  x.fillText(t("ach_unlocked").toUpperCase(),W/2,290);
  // medalha
  const cx=W/2, cy=540, r=180;
  x.fillStyle=hexA(ac,0.12); x.beginPath(); x.arc(cx,cy,r,0,Math.PI*2); x.fill();
  x.strokeStyle=ac; x.lineWidth=6; x.beginPath(); x.arc(cx,cy,r,0,Math.PI*2); x.stroke();
  const im=await svgImg(ACH_IC[a.metric]||ICO.trophy, ac, 200);
  if(im) x.drawImage(im,cx-100,cy-100,200,200);
  // marco + categoria
  const num=fmt(a.n);
  const fs=fitFont(x,num,"800",128,W-240);
  x.fillStyle="#F3F5F7"; x.font=`800 ${fs}px ${FFAM}`; x.fillText(num,W/2,872);
  x.fillStyle=ac; x.font=`700 46px ${FFAM}`; x.fillText(t("ach_"+a.metric).toUpperCase(),W/2,940);
}
async function drawAchSummary(cv, list){
  const W=1080,H=1080,P=84; cv.width=W; cv.height=H;
  const x=cv.getContext("2d");
  const ac=(getComputedStyle(document.documentElement)
            .getPropertyValue("--accent").trim())||"#2FC896";
  cardBase(x,W,H,ac);
  const un=list.filter(a=>a.unlocked);
  x.textAlign="center";
  x.font=`800 40px ${FFAM}`; x.fillStyle=ac;
  x.fillText(t("ach_title").toUpperCase(),W/2,300);
  x.fillStyle="#F3F5F7"; x.font=`800 190px ${FFAM}`;
  x.fillText(String(un.length),W/2,500);
  x.fillStyle="#8B929B"; x.font=`700 42px ${FFAM}`;
  x.fillText(t("ach_count",{n:un.length,total:list.length}).toUpperCase(),W/2,566);
  // maior marco por categoria (top 6)
  const cats=["revenue","sales","items","buyers","days","best_day","members"];
  let tiles=[];
  cats.forEach(c=>{
    const best=un.filter(a=>a.metric===c).sort((p,q)=>q.n-p.n)[0];
    if(best) tiles.push({metric:c,n:best.n});
  });
  tiles.sort((p,q)=>q.n-p.n); tiles=tiles.slice(0,6);
  const imgs=await Promise.all(tiles.map(ti=>svgImg(ACH_IC[ti.metric]||ICO.trophy,ac,54)));
  const cols=2, gap=20, tw=(W-P*2-gap)/cols, th=112, y0=612;
  tiles.forEach((ti,i)=>{
    const col=i%cols, row=(i/cols)|0;
    const tx=P+col*(tw+gap), ty=y0+row*(th+gap);
    x.fillStyle="#13161B"; rrect(x,tx,ty,tw,th,20); x.fill();
    x.strokeStyle=hexA(ac,0.4); x.lineWidth=2; rrect(x,tx,ty,tw,th,20); x.stroke();
    if(imgs[i]) x.drawImage(imgs[i],tx+30,ty+th/2-27,54,54);
    x.textAlign="left";
    x.fillStyle="#F3F5F7"; x.font=`800 44px ${FFAM}`; x.fillText(shortN(ti.n),tx+104,ty+56);
    x.fillStyle="#8B929B"; x.font=`700 21px ${FFAM}`;
    x.fillText(t("ach_"+ti.metric).toUpperCase(),tx+104,ty+88);
  });
}
async function openAchShare(a){
  $("#shareHelp").textContent=t("share_help_ach");
  await drawAchCard($("#shareCanvas"), a);
  openModal("#shareModal");
}
async function openAchSummaryShare(){
  if(!achList.some(a=>a.unlocked)){ toast(t("ach_title"),t("share_ach_none")); return; }
  $("#shareHelp").textContent=t("share_help_sum");
  await drawAchSummary($("#shareCanvas"), achList);
  openModal("#shareModal");
}

/* --- cartão do calendário do mês (reaproveita o mesmo modal) --- */
async function drawCalCard(cv, d){
  const W=1080,H=1080,P=60; cv.width=W; cv.height=H;
  const x=cv.getContext("2d");
  const ac=(getComputedStyle(document.documentElement)
            .getPropertyValue("--accent").trim())||"#2FC896";
  cardBase(x,W,H,ac);
  const months=STR[LANG].cal_months, wds=STR[LANG].cal_wd, best=d.bestDay, rbx=CUR!=="brl";
  // mês/ano logo abaixo da marca (à esquerda)
  x.textAlign="left"; x.fillStyle=ac; x.font=`800 44px ${FFAM}`;
  x.fillText(`${months[d.month-1]} ${d.year}`.toUpperCase(), 84, 190);
  // total (número + "Robux" na mesma linha, centralizado)
  const num=cardAmount(d.totalRevenue), suf=rbx?" Robux":"";
  x.font=`800 90px ${FFAM}`; const nw=x.measureText(num).width;
  x.font=`700 34px ${FFAM}`; const sw=suf?x.measureText(suf).width:0;
  const sx0=(W-nw-sw)/2;
  x.textAlign="left"; x.fillStyle="#F3F5F7"; x.font=`800 90px ${FFAM}`; x.fillText(num,sx0,312);
  if(suf){ x.fillStyle=ac; x.font=`700 34px ${FFAM}`; x.fillText(suf,sx0+nw,312); }
  // meta: vendas · dias · melhor dia
  let meta=`${fmt(d.totalSales)} ${t("cal_sales")} · ${d.daysWithSales} ${t("cal_days")}`;
  if(best) meta+=` · ${t("cal_best")} ${String(best.day).padStart(2,"0")}: ${cardAmount(best.revenue)}`;
  x.textAlign="center"; x.fillStyle="#8B929B"; x.font=`600 27px ${FFAM}`; x.fillText(meta, W/2, 364);
  // streaks com ícones
  const fIc=await svgImg(ICO.flame, ac, 30), tIc=await svgImg(ICO.trophy, ac, 30);
  const st1=`${t("cal_streak_cur")}: ${d.currentStreak} ${t("cal_dword")}`;
  const st2=`${t("cal_streak_best")}: ${d.bestStreak} ${t("cal_dword")}`;
  x.textAlign="left"; x.font=`700 25px ${FFAM}`;
  const w1=x.measureText(st1).width, w2=x.measureText(st2).width, sep=46;
  let px=(W-(40+w1+sep+40+w2))/2; const py=410;
  if(fIc) x.drawImage(fIc,px,py-24,30,30); x.fillStyle="#CDD2D8"; x.fillText(st1,px+40,py);
  px+=40+w1+sep;
  if(tIc) x.drawImage(tIc,px,py-24,30,30); x.fillStyle="#CDD2D8"; x.fillText(st2,px+40,py);
  // cabeçalho dos dias da semana
  const gap=6, cw=(W-2*P-gap*6)/7;
  x.textAlign="center"; x.fillStyle=ac; x.font=`800 22px ${FFAM}`;
  wds.forEach((w,i)=> x.fillText(w, P+i*(cw+gap)+cw/2, 464));
  // grade (cada dia: +valor com o símbolo do Robux)
  const rbxW=rbx?await svgImg(ROBUX_SVG,"#F3F5F7",40):null;
  const rbxA=rbx?await svgImg(ROBUX_SVG,ac,40):null;
  const crown=best?await svgImg(ICO.crown, ac, 26):null;
  const gy0=486, ch=78, rg=6;
  let col=d.firstWeekday, row=0;
  for(let day=1; day<=d.daysInMonth; day++){
    const cx=P+col*(cw+gap), cy=gy0+row*(ch+rg);
    const info=d.days[String(day)], isBest=best&&best.day===day;
    x.fillStyle=isBest?hexA(ac,0.22):(info?"#14181E":"#0E1116");
    rrect(x,cx,cy,cw,ch,14); x.fill();
    x.strokeStyle=isBest?ac:(info?"#262C34":"#171B21"); x.lineWidth=2; rrect(x,cx,cy,cw,ch,14); x.stroke();
    x.textAlign="left"; x.fillStyle=info?"#C7CCD2":"#5A6069"; x.font=`700 21px ${FFAM}`;
    x.fillText(String(day), cx+12, cy+29);
    if(isBest&&crown) x.drawImage(crown, cx+cw-33, cy+8, 25, 25);
    if(info){
      const val="+"+(rbx?shortN(info.revenue):cardAmount(info.revenue));
      x.font=`800 24px ${FFAM}`;
      const vw=x.measureText(val).width, ic=rbx?21:0, g=rbx?3:0, grp=vw+g+ic;
      const bx=cx+cw/2-grp/2, by=cy+ch-17;
      x.textAlign="left"; x.fillStyle=isBest?ac:"#F3F5F7"; x.fillText(val,bx,by);
      const ri=isBest?rbxA:rbxW;
      if(ri) x.drawImage(ri, bx+vw+g, by-18, 21, 21);
    }
    col++; if(col>6){ col=0; row++; }
  }
}
async function openCalShare(){
  if(!calData) return;
  $("#shareHelp").textContent=t("cal_share_help");
  await drawCalCard($("#shareCanvas"), calData);
  openModal("#shareModal");
}

/* compartilhar o desempenho de um dia (a partir de um ponto do grafico, so no modo Dia) */
async function openDayShare(idx){
  if(chartGran!=="day" || !chartView || !chartView.dates) return;
  const iso=chartView.dates[idx]; if(!iso) return;
  const [y,mo,dy]=iso.split("-").map(Number);
  const d=await api("calendar_day", y, mo, dy);
  if(!d || d.error){ toast(t("share_title"), t("share_no_data")); return; }
  d.year=y; d.month=mo; d.day=dy;
  $("#shareHelp").textContent=t("day_share_help");
  await drawDayCard($("#shareCanvas"), d);
  openModal("#shareModal");
}
async function drawDayCard(cv, d){
  const W=1080,H=1080,P=84; cv.width=W; cv.height=H;
  const x=cv.getContext("2d");
  const ac=(getComputedStyle(document.documentElement).getPropertyValue("--accent").trim())||"#2FC896";
  cardBase(x,W,H,ac);
  const rbx=CUR!=="brl";
  // data abaixo da marca (dia da semana + DD/MM/AAAA)
  const wd=(STR[LANG].cal_wdfull||[])[new Date(d.year,d.month-1,d.day).getDay()]||"";
  const pad=n=>String(n).padStart(2,"0");
  x.textAlign="left"; x.fillStyle=ac; x.font=`800 38px ${FFAM}`;
  x.fillText(`${wd}, ${pad(d.day)}/${pad(d.month)}/${d.year}`.toUpperCase(), 84, 182);
  // hero: receita do dia
  x.textAlign="center"; x.font=`700 32px ${FFAM}`; x.fillStyle="#8B929B";
  x.fillText((rbx?t("sc_revenue"):t("sc_revenue")+" (R$)").toUpperCase(), W/2, 268);
  x.font=`800 112px ${FFAM}`; x.fillStyle="#F3F5F7"; x.fillText(cardAmount(d.revenue), W/2, 372);
  if(rbx){ x.font=`700 36px ${FFAM}`; x.fillStyle=ac; x.fillText("Robux", W/2, 420); }
  // tiles: vendas, itens
  const tiles=[{v:fmt(d.sales),l:t("sc_sales")},{v:fmt(d.itemCount),l:t("sc_items")}];
  const ty=468,th=132,gap=28,tw=(W-P*2-gap)/2;
  tiles.forEach((tl,i)=>{ const tx=P+i*(tw+gap);
    x.fillStyle="#13161B"; rrect(x,tx,ty,tw,th,22); x.fill();
    x.strokeStyle="#242A32"; x.lineWidth=2; rrect(x,tx,ty,tw,th,22); x.stroke();
    x.textAlign="center"; x.font=`800 48px ${FFAM}`; x.fillStyle="#F3F5F7"; x.fillText(tl.v,tx+tw/2,ty+74);
    x.font=`700 23px ${FFAM}`; x.fillStyle="#8B929B"; x.fillText(tl.l.toUpperCase(),tx+tw/2,ty+112);
  });
  // lista dos itens do dia (ate 5)
  const items=(d.items||[]).slice(0,5);
  const ly0=ty+th+36, rh=62, rgap=12;
  const rbxI=rbx?await svgImg(ROBUX_SVG,ac,30):null;
  items.forEach((it,i)=>{
    const ry=ly0+i*(rh+rgap), midY=ry+rh/2;
    x.fillStyle="#13161B"; rrect(x,P,ry,W-P*2,rh,16); x.fill();
    x.strokeStyle="#242A32"; x.lineWidth=2; rrect(x,P,ry,W-P*2,rh,16); x.stroke();
    // cluster da direita: receita (+ icone Robux) e, antes, o "Nx"
    let rx=W-P-26;
    if(rbxI){ x.drawImage(rbxI, rx-30, midY-15, 30, 30); rx-=30+6; }
    const rev=cardAmount(it.revenue);
    x.textAlign="right"; x.fillStyle=ac; x.font=`800 28px ${FFAM}`; x.fillText(rev, rx, midY+10);
    rx-=x.measureText(rev).width+18;
    const sx=`${it.sales}×`;
    x.fillStyle="#8B929B"; x.font=`600 23px ${FFAM}`; x.fillText(sx, rx, midY+9);
    rx-=x.measureText(sx).width+18;
    // nome (esquerda, truncado ate rx)
    x.textAlign="left"; x.fillStyle="#F3F5F7"; x.font=`700 28px ${FFAM}`;
    let nm=it.name||"—"; const maxw=rx-(P+26)-10;
    while(x.measureText(nm).width>maxw && nm.length>2) nm=nm.slice(0,-1);
    if(nm!==(it.name||"—")) nm=nm.replace(/…?$/,"")+"…";
    x.fillText(nm, P+26, midY+10);
  });
  if(!items.length){
    x.textAlign="center"; x.fillStyle="#6B727B"; x.font=`600 30px ${FFAM}`;
    x.fillText(t("cal_no_sales"), W/2, ly0+70);
  }
}
async function saveShareCard(){
  const data=$("#shareCanvas").toDataURL("image/png");
  const r=await api("save_card_png", data);
  if(r&&r.ok) toast(t("share_title"), t("share_saved"));
}
async function copyShareCard(){
  try{
    const blob=await new Promise(res=>$("#shareCanvas").toBlob(res,"image/png"));
    await navigator.clipboard.write([new ClipboardItem({"image/png":blob})]);
    toast(t("share_title"), t("share_copied"));
  }catch(e){ saveShareCard(); }   // sem clipboard de imagem: cai pro salvar
}

/* =============================== marcos e conquistas ===================== */
function shortN(n){
  if(n>=1000000) return (n%1000000? +(n/1000000).toFixed(1) : n/1000000)+"M";
  if(n>=1000)    return (n%1000? +(n/1000).toFixed(1) : n/1000)+"K";
  return ""+n;
}
const ACH_IC={revenue:ICO.crown,sales:ICO.trophy,items:ICO.starOn,best_day:ICO.flame,
  buyers:`<svg class="i" viewBox="0 0 24 24" ${_SK}><path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M23 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/></svg>`,
  days:`<svg class="i" viewBox="0 0 24 24" ${_SK}><rect x="3" y="4.5" width="18" height="17" rx="2"/><line x1="16" y1="2.5" x2="16" y2="6.5"/><line x1="8" y1="2.5" x2="8" y2="6.5"/><line x1="3" y1="9.5" x2="21" y2="9.5"/></svg>`,
  members:`<svg class="i" viewBox="0 0 24 24" fill="currentColor"><path d="M9 11a3.5 3.5 0 1 0 0-7 3.5 3.5 0 0 0 0 7zm7 .5a3 3 0 1 0 0-6 3 3 0 0 0 0 6zM9 13c-3.1 0-6 1.6-6 4.3V20h12v-2.7C15 14.6 12.1 13 9 13zm7 .2c-.5 0-1 .05-1.5.15 1.3 1 2 2.4 2 4v2.65h5V17.5c0-2.5-2.6-4.3-5.5-4.3z"/></svg>`};
const ACH_CATS=["all","revenue","sales","items","buyers","days","best_day","members"];
let achList=[], achCat="all";
async function openAchievements(){
  const d=await api("achievements");
  achList=(d&&d.list)||[]; achCat="all";
  renderAchTabs(); renderAchGrid();
  openModal("#achModal");
}
function renderAchTabs(){
  const bar=$("#achTabs"); bar.innerHTML="";
  ACH_CATS.forEach(c=>{
    if(c!=="all" && !achList.some(a=>a.metric===c)) return;  // só categorias com itens
    const b=el("button","atab"+(c===achCat?" active":""),
      c==="all"?t("ach_all"):t("ach_"+c));
    b.onclick=()=>{ achCat=c; renderAchTabs(); renderAchGrid(); };
    bar.appendChild(b);
  });
}
function renderAchGrid(){
  const list=achCat==="all"?achList:achList.filter(a=>a.metric===achCat);
  const un=list.filter(a=>a.unlocked).length;
  $("#achCount").textContent=t("ach_count",{n:un,total:list.length});
  const grid=$("#achGrid"); grid.innerHTML=""; grid.scrollTop=0;
  list.forEach(a=>{
    const card=el("div","ach-badge"+(a.unlocked?" on":""));
    const sub=a.unlocked?"":
      `<div class="ach-prog"><i style="width:${a.pct}%"></i></div>`
      +`<div class="ach-pct">${fmt(a.value)} / ${fmt(a.n)}</div>`;
    card.innerHTML=(a.unlocked?`<div class="ach-share">${ICO_SHARE}</div>`:"")
      +`<div class="ach-ic">${ACH_IC[a.metric]||ICO.trophy}</div>`
      +`<div class="ach-n">${shortN(a.n)}</div>`
      +`<div class="ach-lbl">${t("ach_"+a.metric)}</div>`+sub;
    if(a.unlocked) card.onclick=()=>openAchShare(a);
    grid.appendChild(card);
  });
  grid.style.animation="none"; void grid.offsetWidth; grid.style.animation="achGridIn .26s ease";  // transicao ao trocar categoria
}
function notifyAchievements(list){
  const host=$("#toastHost"); if(!host) return;
  list.forEach(a=>{
    const e=el("div","toast ach-toast",
      `<div class="tt">${ICO.trophy}${t("ach_unlocked")}</div>`
      +`<div class="tb">${shortN(a.n)} · ${t("ach_"+a.metric)}</div>`);
    host.appendChild(e);
    setTimeout(()=>{ e.style.opacity="0"; e.style.transform="translateY(8px)";
      setTimeout(()=>e.remove(),300); },7000);
  });
}

function showDisconnected(){
  renderKpis(null); renderHighlights(null); renderMetrics(null);
  renderTable([]); renderFeed([]);
  setStatus(t("connect_prompt")); renderSourceChip();
  if(chartObj){ chartObj.destroy(); chartObj=null; }
  hideLoading();
}

/* ---- seletor de fonte (cabeçalho) ---- */
function activeSourceLabel(){
  const srcs=(cfg&&cfg.sources)||[];
  if(!srcs.length) return t("not_connected");
  if(cfg.active_source==="all") return srcs.length>1 ? t("src_all") : srcs[0].label;
  const s=srcs.find(x=>x.key===cfg.active_source);
  return s ? s.label : t("src_all");
}
function srcAvatar(s, sm){
  const color=(s&&s.color)||"#646A72";
  const ini=((((s&&(s.name||s.label))||"?").trim())[0]||"?").toUpperCase();
  const img=(s&&s.icon)?`<img src="${s.icon}" alt="" onerror="this.remove()">`:"";
  return `<span class="src-av${sm?" sm":""}" style="--sc:${color}">`
    +`<span class="src-ini" style="background:${color}">${ini}</span>${img}</span>`;
}
function colorCluster(srcs, cls){
  return `<span class="src-cluster ${cls||""}">`
    +srcs.slice(0,3).map(x=>`<i style="background:${x.color||'var(--accent)'}"></i>`).join("")
    +`</span>`;
}
function chipLeadSource(){
  const srcs=(cfg&&cfg.sources)||[];
  if(!srcs.length) return null;
  if(cfg.active_source!=="all") return srcs.find(x=>x.key===cfg.active_source)||null;
  return srcs.length===1 ? srcs[0] : null;
}
function renderSourceChip(){
  const chip=$("#sourceChip"); if(!chip) return;
  const srcs=(cfg&&cfg.sources)||[];
  const has=!!srcs.length;
  chip.classList.toggle("on", has);
  $("#sourceText").textContent=activeSourceLabel();
  const car=chip.querySelector(".caret"); if(car) car.style.display=has?"":"none";
  const lead=$("#sourceLead");
  if(lead){
    const s=chipLeadSource();
    lead.innerHTML = s ? srcAvatar(s, true)
      : has ? colorCluster(srcs) : '<span class="dot"></span>';
  }
}
function renderSourceMenu(){
  const box=$("#sourceMenu"); if(!box) return; box.innerHTML="";
  const srcs=(cfg&&cfg.sources)||[];
  const mk=(lead,main,sub,active,err,onclick)=>{
    const it=el("button","sm-item"+(active?" active":""));
    it.innerHTML=lead
      +`<span class="sm-main">${main}</span>`
      +(sub?`<span class="sm-sub">${sub}</span>`:"")
      +(err?`<span class="sm-err" title="!">!</span>`:"")
      +(active?`<span class="sm-check">${ICO.check}</span>`:"");
    it.onclick=onclick;
    box.appendChild(it);
  };
  if(srcs.length>1)
    mk(colorCluster(srcs,"sm-lead"), t("src_all"), t("src_all_sub"),
       cfg.active_source==="all", false, ()=>selectSource("all"));
  srcs.forEach(s=>mk(srcAvatar(s,true), s.label,
    s.owner_type==="group"?t("src_group"):t("src_personal"),
    cfg.active_source===s.key, s.error, ()=>selectSource(s.key)));
  box.appendChild(el("div","sm-div"));
  if(srcs.length>1){
    const cmp=el("button","sm-item sm-add",
      `<span class="sm-add-ico">${ICO.compare}</span><span class="sm-main">${t("compare_sources")}</span>`);
    cmp.onclick=()=>{ closeSourceMenu(); openCompare(); };
    box.appendChild(cmp);
  }
  const add=el("button","sm-item sm-add",
    `<span class="sm-add-ico">＋</span><span class="sm-main">${t("add_source")}</span>`);
  add.onclick=()=>{ closeSourceMenu(); openSourceModal(); };
  box.appendChild(add);
}
function openSourceMenu(){
  renderSourceMenu();
  const m=$("#sourceMenu"); m.classList.remove("hidden");
  // recolhida: o overflow da sidebar corta o dropdown, entao posiciona com position:fixed ao lado do chip
  if($("#sidebar") && $("#sidebar").classList.contains("collapsed")){
    const r=$("#sourceChip").getBoundingClientRect();
    m.style.position="fixed"; m.style.left=(r.right+6)+"px"; m.style.top=r.top+"px"; m.style.right="auto";
  } else {
    m.style.position=""; m.style.left=""; m.style.top=""; m.style.right="";
  }
}
function closeSourceMenu(){ const m=$("#sourceMenu"); if(m) m.classList.add("hidden"); }
function toggleSourceMenu(){
  if(!cfg || !cfg.sources || !cfg.sources.length){ openSourceModal(); return; }
  const m=$("#sourceMenu");
  m.classList.contains("hidden") ? openSourceMenu() : closeSourceMenu();
}
async function selectSource(key){
  closeSourceMenu();
  if(!cfg || key===cfg.active_source) return;
  await api("set_active", key);
  cfg.active_source=key; renderSourceChip();
  loadDashboard(false, false);   // troca instantânea (cache); busca se for nova
}

/* ============================== modais ================================== */
function openModal(id){ $(id).classList.remove("hidden"); }
function closeModal(id){
  const bd=$(id); if(!bd || bd.classList.contains("hidden")) return;
  const card=bd.querySelector(".modal");
  bd.classList.add("closing");
  let done=false;
  const finish=()=>{ if(done) return; done=true; bd.classList.remove("closing"); bd.classList.add("hidden"); };
  if(card){ const h=e=>{ if(e.target!==card) return; card.removeEventListener("animationend",h); finish(); };
    card.addEventListener("animationend",h); setTimeout(finish,240); }
  else finish();
}

/* ---- detalhe do item ---- */
function statTile(cap, valHtml){
  return `<div class="dt-stat"><div class="dt-cap">${cap}</div><div class="dt-val">${valHtml}</div></div>`;
}
function buildDetailChart(){
  if(!detailData) return;
  if(detailChart){ detailChart.destroy(); detailChart=null; }
  const field = detailMetric==="sales" ? "counts" : "values";
  const isMoney = detailMetric!=="sales";
  const unit = detailMetric==="sales" ? t("m_sales").toLowerCase()
    : (CUR==="brl" ? "" : "Robux");
  const lab = y => isMoney
    ? (CUR==="brl" ? "R$ "+brlFmt().format(y*BRL_RATE) : fmt(y)+" Robux")
    : fmt(y)+" "+unit;
  const ctx=$("#detailChart").getContext("2d");
  detailChart=new Chart(ctx,{
    type:"line",
    data:{labels:detailData.dates.map(fmtDay),
      datasets:[{data:detailData[field], borderColor:"#2FC896",
        backgroundColor:"rgba(47,200,150,.12)", borderWidth:2, tension:.4, fill:true,
        pointRadius:0, pointHoverRadius:5, pointBackgroundColor:"#2FC896"}]},
    options:{responsive:true, maintainAspectRatio:false, animation:{duration:400},
      interaction:{mode:"index", intersect:false},
      plugins:{legend:{display:false},
        tooltip:{backgroundColor:"#12151A", borderColor:"#1E222A", borderWidth:1,
          titleColor:"#9AA0A6", bodyColor:"#ECEDEE", padding:10, displayColors:false,
          callbacks:{label:c=>" "+lab(c.parsed.y)}}},
      scales:{x:{grid:{color:"#1B1F26"}, border:{display:false},
          ticks:{color:"#646A72", font:{size:10}, maxRotation:0, autoSkip:true, maxTicksLimit:8}},
        y:{grid:{color:"#1B1F26"}, border:{display:false}, beginAtZero:true,
          ticks:{color:"#646A72", font:{size:10}, maxTicksLimit:4,
            callback:(v)=> (isMoney && CUR==="brl") ? "R$"+fmt(v*BRL_RATE) : fmt(v)}}}}
  });
}
async function openItemDetail(assetId){
  if(!assetId) return;
  const d=await api("item_detail", assetId);
  if(!d || d.error) return;
  $("#dtThumb").className = "dt-thumb" + (d.thumb?"":" ph");
  $("#dtThumb").style.backgroundImage = d.thumb ? `url(${d.thumb})` : "";
  $("#dtName").textContent = d.name || "—";
  $("#dtMeta").textContent = [d.type, d.category].filter(Boolean).join("  ·  ")
    + (d.created ? `  ·  ${t("col_created")} ${fmtDate(d.created)}` : "");
  $("#dtStats").innerHTML =
    statTile(t("kpi_sales"), fmt(d.sales)) +
    statTile(t("kpi_revenue").replace("Robux", CUR==="brl"?"R$":"Robux"), cur()+cmoney(d.revenue)) +
    statTile(t("d_avg"), cur()+cmoney(d.avg)) +
    statTile(t("kpi_pending"), cur()+cmoney(d.pendingAmount)) +
    statTile(t("d_first"), fmtDate(d.first)) +
    statTile(t("d_last"), fmtDate(d.last));
  $("#dtRoblox").onclick=()=> api("open_external", "https://www.roblox.com/catalog/"+d.assetId);
  detailData=d.chart; detailMetric="robux";
  document.querySelectorAll("#dtMetricSeg button").forEach(x=>x.classList.toggle("active", x.dataset.dmetric==="robux"));
  openModal("#detailModal");
  buildDetailChart();
}
function closeDetail(){
  closeModal("#detailModal");
  setTimeout(()=>{ if(detailChart){ detailChart.destroy(); detailChart=null; } }, 200);  // destroi o chart so depois da anim de saida
}

/* ---- adicionar fonte ---- */
let srcCookie=null, srcReconnectKey=null;
function openSourceModal(){
  srcCookie=null; srcReconnectKey=null;
  $("#cookieInput").value="";
  $("#connectErr").classList.add("hidden");
  $("#srcErr2").classList.add("hidden");
  $("#srcStep2").classList.add("hidden");
  $("#srcStep1").classList.remove("hidden");
  $("#sourceModalTitle").innerHTML=t("add_source_title");
  $("#connectHelp").innerHTML=t("connect_help");
  $("#srcNext").textContent=t("continue_btn");
  openModal("#sourceModal");
}
function openReconnect(key){
  openSourceModal();
  srcReconnectKey=key;
  const s=((cfg&&cfg.sources)||[]).find(x=>x.key===key);
  $("#sourceModalTitle").innerHTML=t("reconnect_title");
  $("#connectHelp").innerHTML=t("reconnect_help",{n:(s&&s.label)||""});
  $("#srcNext").textContent=t("reconnect_btn");
}
async function srcNext(){
  const ck=$("#cookieInput").value.trim();
  const err=$("#connectErr");
  if(!ck){ err.textContent=t("err_cookie"); err.classList.remove("hidden"); return; }
  err.classList.add("hidden");
  const btn=$("#srcNext"); btn.disabled=true;
  if(srcReconnectKey){                       // modo reconectar: sem passo 2
    const r=await api("reconnect_source", srcReconnectKey, ck);
    btn.disabled=false;
    if(!r || r.error){
      err.textContent = r&&r.error==="mismatch" ? t("err_mismatch")
        : t("err_"+(r&&r.error==="cookie"?"cookie":"network"));
      err.classList.remove("hidden"); return;
    }
    closeModal("#sourceModal");
    cfg=await api("boot"); renderSourceChip();
    if(!$("#settingsModal").classList.contains("hidden")) renderSourceList();
    showLoading(); loadDashboard();
    return;
  }
  const p=await api("source_preview", ck);
  btn.disabled=false;
  if(!p || p.error){
    err.textContent=t("err_"+(p&&p.error==="cookie"?"cookie":"network"));
    err.classList.remove("hidden"); return;
  }
  srcCookie=ck;
  renderPicks(p);
  $("#srcStep1").classList.add("hidden");
  $("#srcStep2").classList.remove("hidden");
}
function renderPicks(p){
  const box=$("#srcPicks"); box.innerHTML="";
  const esc=s=>String(s||"").replace(/[<>&"]/g,c=>({'<':'&lt;','>':'&gt;','&':'&amp;','"':'&quot;'}[c]));
  const row=(otype,oid,title,sub,added,checked)=>{
    const lab=el("label","pick"+(added?" added":""));
    lab.innerHTML=`<input type="checkbox" ${added?"disabled":""} ${checked&&!added?"checked":""}`
      +` data-otype="${otype}" data-oid="${esc(oid)}">`
      +srcAvatar({name:title}, true)
      +`<span class="pk-main">${esc(title)}</span>`
      +`<span class="pk-sub">${sub}${added?" · "+t("src_added"):""}</span>`;
    box.appendChild(lab);
  };
  const u=p.user||{};
  row("user", u.id, u.display||u.name||("#"+u.id), t("src_personal"), p.userAdded, !p.userAdded);
  (p.groups||[]).forEach(g=>{
    const sub=t("src_group")+(g.isOwner?" · "+t("src_owner"):"");
    row("group", g.id, g.name, sub, g.added, false);
  });
}
async function srcAdd(){
  if(!srcCookie) return;
  const picks=[];
  $("#srcPicks").querySelectorAll("input[type=checkbox]:checked").forEach(cb=>{
    if(!cb.disabled) picks.push({owner_type:cb.dataset.otype, owner_id:cb.dataset.oid});
  });
  const err=$("#srcErr2");
  if(!picks.length){ err.textContent=t("src_none_picked"); err.classList.remove("hidden"); return; }
  err.classList.add("hidden");
  const btn=$("#srcAdd"); btn.disabled=true;
  const res=await api("add_sources", srcCookie, picks);
  btn.disabled=false;
  if(!res || res.error){
    err.textContent=t("err_"+(res&&res.error==="cookie"?"cookie":"network"));
    err.classList.remove("hidden"); return;
  }
  closeModal("#sourceModal");
  const wasFirst = !(cfg && cfg.sources && cfg.sources.length);
  cfg=await api("boot"); applyLang(cfg.language); applyTheme(cfg.theme);
  renderSourceChip();
  if(!$("#settingsModal").classList.contains("hidden")) renderSourceList();
  if(wasFirst){ period="30d"; setActivePeriod(); syncDateRange(); }
  showLoading(); loadDashboard(); scheduleAuto();
}

function openSettings(){
  $("#intervalInput").value=cfg.interval||5;
  $("#autoRefresh").checked=!!cfg.auto_refresh;
  $("#soundToggle").checked=!!cfg.sound;
  $("#toastToggle").checked=!!cfg.toast;
  $("#dailySummaryToggle").checked=!!cfg.daily_summary;
  $("#startupToggle").checked=!!cfg.start_with_windows;
  $("#notifyMsgInput").value=cfg.notify_msg||"";
  renderSoundName();
  setSeg("#langSeg","lang",cfg.language);
  themePick=cfg.theme||"green"; accentPick=cfg.accent||"";
  renderThemeGrid();
  renderSourceList();
  setSettingsTab("sources");
  openModal("#settingsModal");
}
function renderSoundName(){
  const el2=$("#soundName"); if(!el2) return;
  el2.textContent=cfg.sound_name ? cfg.sound_name : t("sound_default");
}
function setSettingsTab(tab){
  document.querySelectorAll("#settingsTabs .stab").forEach(b=>
    b.classList.toggle("active", b.dataset.tab===tab));
  document.querySelectorAll(".settings-body .spanel").forEach(p=>
    p.classList.toggle("hidden", p.dataset.panel!==tab));
  const body=$(".settings-body"); if(body) body.scrollTop=0;
}
function renderSourceList(){
  const box=$("#sourceList"); if(!box) return; box.innerHTML="";
  const srcs=(cfg&&cfg.sources)||[];
  if(!srcs.length){ box.innerHTML=`<div class="src-empty">${t("src_empty")}</div>`; return; }
  const esc=s=>String(s||"").replace(/"/g,"&quot;");
  const def=(cfg&&cfg.default_source)||"";
  srcs.forEach((s,i)=>{
    const sub=s.owner_type==="group"?t("src_group"):t("src_personal");
    const dot=s.error?"err":(s.connected?"on":"");
    const isDef=def===s.key;
    const card=el("div","src-card");
    card.innerHTML=
      `<div class="src-top">`
      +`<span class="src-ord">`
      +`<button class="src-up" data-key="${s.key}" title="${t("src_up")}"${i===0?" disabled":""}>${ICO.chevU}</button>`
      +`<button class="src-down" data-key="${s.key}" title="${t("src_down")}"${i===srcs.length-1?" disabled":""}>${ICO.chevD}</button>`
      +`</span>`
      +srcAvatar(s)
      +`<input class="src-label" value="${esc(s.label)}" data-key="${s.key}" maxlength="40">`
      +`<button class="src-recon${s.error?" err":""}" data-key="${s.key}" title="${t("src_reconnect")}">${ICO.refresh}</button>`
      +`<button class="src-del" data-key="${s.key}" title="${t("src_remove")}">${ICO.close}</button>`
      +`</div>`
      +`<div class="src-bot">`
      +`<span class="src-dot ${dot}"></span><span class="src-sub">${sub}</span>`
      +`<span class="src-gap"></span>`
      +`<button class="src-color" data-key="${s.key}" style="background:${s.color||'#646A72'}" title="${t("src_color")}"></button>`
      +`<button class="src-star${isDef?" on":""}" data-key="${s.key}" title="${t("src_default_tip")}">`
      +`${isDef?ICO.starOn:ICO.starOff} ${t("src_default")}</button>`
      +`</div>`;
    box.appendChild(card);
  });
}
async function saveSettings(){
  const lang=$("#langSeg .active")?.dataset.lang||"pt";
  const labels=[...document.querySelectorAll("#sourceList .src-label")]
    .map(i=>({key:i.dataset.key, label:i.value.trim()})).filter(x=>x.label);
  if(labels.length) await api("rename_sources", labels);
  const patch={interval:parseInt($("#intervalInput").value)||5,
    auto_refresh:$("#autoRefresh").checked, sound:$("#soundToggle").checked,
    toast:$("#toastToggle").checked, daily_summary:$("#dailySummaryToggle").checked,
    language:lang, theme:themePick,
    accent:accentPick, notify_msg:$("#notifyMsgInput").value.trim()};
  cfg=await api("save_settings", patch);
  applyLang(cfg.language); applyTheme(cfg.theme, cfg.accent||""); renderSourceChip();
  closeModal("#settingsModal"); loadDashboard(false,false); scheduleAuto();
}

function setSeg(sel, attr, val){
  document.querySelectorAll(sel+" button").forEach(b=>
    b.classList.toggle("active", b.dataset[attr]===val));
}
function setActivePeriod(){ setSeg("#periodSeg","period",period); }

function localISO(d){
  const z=new Date(d.getTime()-d.getTimezoneOffset()*60000);
  return z.toISOString().slice(0,10);
}
function syncDateRange(){
  const show = period==="custom";
  $("#dateRange").classList.toggle("hidden", !show);
  if(show){
    if(!customStart || !customEnd){
      const end=new Date(), start=new Date(); start.setDate(end.getDate()-29);
      customEnd=localISO(end); customStart=localISO(start);
    }
    $("#dateStart").value=customStart; $("#dateEnd").value=customEnd;
  }
}

function applyLang(l){ LANG=(l==="en")?"en":"pt"; applyI18n();
  if(lastData){ renderKpis(lastData.kpis); renderHighlights(lastData.highlights);
    renderMetrics(lastData.metrics);
    renderTable(lastData.top); renderFeed(lastData.feed);
    if(chartFull){ renderLegend(); buildChart(); } } }

/* ============================== eventos ================================= */
/* ---- navegacao entre paginas (sidebar) ---- */
let curView = "painel";
function setView(name, persist=true){
  curView = name;
  document.querySelectorAll(".view").forEach(v=>v.classList.toggle("hidden", v.id!=="view-"+name));
  document.querySelectorAll(".sb-item[data-view]").forEach(b=>b.classList.toggle("active", b.dataset.view===name));
  const titles={painel:"nav_overview", itens:"nav_items", vendas:"nav_sales"};
  const pt=$("#pageTitle"); if(pt) pt.textContent=t(titles[name]||"nav_overview");
  const sc=$("#scroll"); if(sc) sc.scrollTop=0;
  const av=$("#view-"+name); if(av){ av.style.animation="none"; void av.offsetWidth; av.style.animation="viewIn .26s ease"; }  // transicao ao trocar de pagina
  if(name==="painel" && chartObj && chartObj.resize){ try{ chartObj.resize(); }catch(e){} }
  if(persist) api("set_ui_pref","last_view",name);   // lembra a pagina entre aberturas
}

function wire(){
  // fechar ao clicar fora (Adicionar fonte fica de fora: fluxo de colagem do cookie)
  [["detailModal",closeDetail],["calendarModal",null],["compareModal",null],["achModal",null],["shareModal",null],
   ["settingsModal",()=>{ applyTheme(cfg.theme, cfg.accent||""); closeModal("#settingsModal"); }]].forEach(([id,fn])=>{
    const b=$("#"+id);
    if(b) b.addEventListener("mousedown", e=>{ if(e.target===b){ fn?fn():closeModal("#"+id); } });
  });
  document.querySelectorAll(".sb-item[data-view]").forEach(b=>{
    b.onclick=()=>setView(b.dataset.view);
  });
  const col=$("#collapseBtn");
  if(col) col.onclick=()=>{
    const sb=$("#sidebar"); sb.classList.toggle("collapsed");
    api("set_ui_pref","sidebar_collapsed", sb.classList.contains("collapsed"));  // lembra o estado
    if(chartObj && chartObj.resize) setTimeout(()=>{ try{ chartObj.resize(); }catch(e){} },210);
  };
  $("#periodSeg").addEventListener("click",e=>{
    const b=e.target.closest("button"); if(!b)return;
    period=b.dataset.period; setActivePeriod(); syncDateRange();
    loadDashboard(false, false);  // usa cache: instantâneo
  });
  $("#dateApply").onclick=()=>{
    const s=$("#dateStart").value, e=$("#dateEnd").value;
    if(!s || !e) return;
    customStart=s; customEnd=e; period="custom"; setActivePeriod(); syncDateRange();
    loadDashboard(false, false);
  };
  $("#rangeSeg").addEventListener("click",e=>{
    const b=e.target.closest("button"); if(!b)return;
    chartRange=parseInt(b.dataset.range);
    document.querySelectorAll("#rangeSeg button").forEach(x=>x.classList.toggle("active",x===b));
    unpinTip();
    if(chartObj){ chartObj.destroy(); chartObj=null; }
    if(chartFull) buildChart();
    updateZoomReset();
  });
  $("#granSeg").addEventListener("click",e=>{
    const b=e.target.closest("button"); if(!b)return;
    chartGran=b.dataset.gran;
    document.querySelectorAll("#granSeg button").forEach(x=>x.classList.toggle("active",x===b));
    unpinTip();
    if(chartObj){ chartObj.destroy(); chartObj=null; }
    if(chartFull) buildChart();
    updateZoomReset();
  });
  $("#metricSeg").addEventListener("click",e=>{
    const b=e.target.closest("button"); if(!b)return;
    chartMetric=b.dataset.metric;
    document.querySelectorAll("#metricSeg button").forEach(x=>x.classList.toggle("active",x===b));
    unpinTip();
    if(chartFull) buildChart();
  });
  const crst=$("#chartReset");
  if(crst) crst.onclick=()=>{ if(chartObj&&chartObj.resetZoom) chartObj.resetZoom(); updateZoomReset(); };
  wireChartPan();
  $("#refreshBtn").onclick=()=>loadDashboard(false);
  $("#sourceChip").onclick=(e)=>{ e.stopPropagation(); toggleSourceMenu(); };
  $("#sourcesSplit").addEventListener("click",(e)=>{
    const b=e.target.closest(".split-leg"); if(b) selectSource(b.dataset.key);
  });
  document.addEventListener("click",(e)=>{ if(!e.target.closest(".source-picker")) closeSourceMenu(); });
  $("#settingsBtn").onclick=openSettings;
  $("#addSourceBtn").onclick=openSourceModal;
  $("#srcNext").onclick=srcNext;
  $("#srcCancel").onclick=()=>closeModal("#sourceModal");
  $("#srcBack").onclick=()=>{ $("#srcStep2").classList.add("hidden");
    $("#srcStep1").classList.remove("hidden"); $("#srcErr2").classList.add("hidden"); };
  $("#srcAdd").onclick=srcAdd;
  $("#compareClose").onclick=()=>closeModal("#compareModal");
  $("#currencyBtn").onclick=toggleCurrency;
  $("#shareBtn").onclick=openShareCard;
  $("#shareClose").onclick=()=>closeModal("#shareModal");
  $("#shareSave").onclick=saveShareCard;
  $("#shareCopy").onclick=copyShareCard;
  $("#achBtn").onclick=openAchievements;
  $("#achShare").onclick=openAchSummaryShare;
  $("#achClose").onclick=()=>closeModal("#achModal");
  $("#calendarBtn").onclick=openCalendar;
  $("#calShare").onclick=openCalShare;
  $("#calClose").onclick=()=>closeModal("#calendarModal");
  $("#calPrev").onclick=()=>calShift(-1);
  $("#calNext").onclick=()=>calShift(1);
  $("#calGrid").addEventListener("click",(e)=>{
    const c=e.target.closest(".cal-cell.has"); if(c) openCalDay(+c.dataset.day);
  });
  $("#sourceList").addEventListener("click",async(e)=>{
    const col=e.target.closest(".src-color");
    if(col){                                   // cicla a cor da fonte na paleta
      const pal=(cfg&&cfg.source_colors)||[];
      const s=((cfg&&cfg.sources)||[]).find(x=>x.key===col.dataset.key);
      if(s&&pal.length){
        const next=pal[(pal.indexOf(s.color)+1)%pal.length];
        const r=await api("set_source_color", col.dataset.key, next);
        if(r&&r.sources){ cfg.sources=r.sources; renderSourceList(); renderSourceChip(); }
      }
      return;
    }
    const rc=e.target.closest(".src-recon");
    if(rc){ openReconnect(rc.dataset.key); return; }
    const mv=e.target.closest(".src-up,.src-down");
    if(mv){                                      // reordena pra cima/baixo
      const keys=((cfg&&cfg.sources)||[]).map(x=>x.key);
      const i=keys.indexOf(mv.dataset.key);
      const j=mv.classList.contains("src-up")?i-1:i+1;
      if(i<0||j<0||j>=keys.length) return;
      keys.splice(j,0,keys.splice(i,1)[0]);
      const r=await api("reorder_sources", keys);
      if(r&&r.sources){ cfg.sources=r.sources; renderSourceList(); renderSourceChip(); loadDashboard(false,false); }
      return;
    }
    const st=e.target.closest(".src-star");
    if(st){                                      // marca/desmarca fonte padrão
      const key=(cfg&&cfg.default_source)===st.dataset.key?"":st.dataset.key;
      const r=await api("set_default_source", key);
      if(r&&r.ok){ cfg.default_source=r.default_source; renderSourceList(); }
      return;
    }
    const d=e.target.closest(".src-del"); if(!d) return;
    await api("remove_source", d.dataset.key);
    cfg=await api("boot"); renderSourceChip(); renderSourceList(); loadDashboard(false,false);
  });
  $("#settingsCancel").onclick=()=>{ applyTheme(cfg.theme, cfg.accent||""); closeModal("#settingsModal"); };
  $("#settingsSave").onclick=saveSettings;
  $("#settingsTabs").addEventListener("click",(e)=>{
    const b=e.target.closest(".stab"); if(b) setSettingsTab(b.dataset.tab);
  });
  $("#pickSoundBtn").onclick=async()=>{
    const r=await api("pick_sound");
    if(r&&r.ok){ cfg.sound_name=r.sound_name||""; renderSoundName(); }
    else if(r&&r.reason==="invalid_wav")
      toast(t("notify_sound_label"), LANG==="en"?"Invalid .wav file":"Arquivo .wav inválido");
  };
  $("#resetSoundBtn").onclick=async()=>{
    await api("reset_sound"); cfg.sound_name=""; renderSoundName();
  };
  $("#testNotifyBtn").onclick=async()=>{
    const r=await api("test_notification");
    const ok=r&&r.ok;
    const msg=ok?(LANG==="en"?"Sent — check the corner of your screen"
                             :"Enviada — veja no canto da tela")
               :(LANG==="en"?"Notifications unavailable on this system"
                            :"Notificações indisponíveis neste sistema");
    toast(t("test_notify"), msg);
  };
  $("#previewSummaryBtn").onclick=async()=>{
    const r=await api("preview_daily_summary");
    if(r&&r.ok) toast(t("summary_today"),
      r.sales ? r.body : t("summary_none"));
    else toast(t("summary_today"),
      LANG==="en"?"Notifications unavailable on this system"
                 :"Notificações indisponíveis neste sistema");
  };
  $("#startupToggle").onchange=async(e)=>{
    const want=e.target.checked;
    const r=await api("set_startup", want);
    if(r&&r.ok){ cfg.start_with_windows=!!r.enabled; e.target.checked=!!r.enabled; }
    else{
      e.target.checked=!want;  // reverte
      const dev=r&&r.reason==="not_frozen";
      toast(t("start_windows"), dev
        ?(LANG==="en"?"Only works in the installed app":"Só funciona no app instalado")
        :(LANG==="en"?"Couldn't change this setting":"Não foi possível alterar"));
    }
  };
  $("#disconnectBtn").onclick=async()=>{ await api("disconnect");
    cfg=await api("boot"); applyTheme(cfg.theme); closeModal("#settingsModal");
    renderSourceChip(); showDisconnected(); scheduleAuto(); };
  $("#langSeg").addEventListener("click",e=>{ const b=e.target.closest("button"); if(!b)return;
    setSeg("#langSeg","lang",b.dataset.lang); });
  $("#exportBtn").onclick=async()=>{
    const r=await api("export_csv"); if(!r.csv) return;
    const blob=new Blob([r.csv],{type:"text/csv"}); const a=document.createElement("a");
    a.href=URL.createObjectURL(blob); a.download="ugc_vendas.csv"; a.click();
  };
  $("#updateBtn").onclick=async()=>{ if(window.__update) api("do_update",window.__update.url,window.__update.size); };
  const openFromClick=e=>{ const n=e.target.closest("[data-item-id]"); if(n) openItemDetail(n.dataset.itemId); };
  $("#tableBody").addEventListener("click", openFromClick);
  $("#highlightRow").addEventListener("click", openFromClick);
  $("#feedList").addEventListener("click", openFromClick);
  $("#dtClose").onclick=closeDetail;
  $("#dtCloseBtn").onclick=closeDetail;
  $("#dtMetricSeg").addEventListener("click",e=>{
    const b=e.target.closest("button"); if(!b)return;
    detailMetric=b.dataset.dmetric;
    document.querySelectorAll("#dtMetricSeg button").forEach(x=>x.classList.toggle("active",x===b));
    buildDetailChart();
  });
}

async function checkUpdate(){
  const u=await api("check_update");
  if(u){ window.__update=u; $("#updateBtn").classList.remove("hidden"); }
}

/* =============================== início ================================= */
async function start(){
  wire();
  cfg = await api("boot");
  applyLang(cfg.language); applyTheme(cfg.theme); applyCurrency();
  if(cfg.sidebar_collapsed) $("#sidebar").classList.add("collapsed");
  setView(cfg.last_view || "painel", false);          // restaura a ultima pagina
  $("#verLabel").textContent = cfg.version || "";
  setActivePeriod(); syncDateRange();
  if(cfg.connected) loadDashboard(); else showDisconnected();
  scheduleAuto();
  checkUpdate();
}
// start idempotente: dispara no pywebviewready (ponte pronta) e, como fallback,
// no DOMContentLoaded — com um respiro quando o pywebview existe mas a api ainda não.
let started=false, bootPoll=null;
function boot(){ if(started) return; started=true;
  if(bootPoll){ clearInterval(bootPoll); bootPoll=null; } start(); }
// app real: espera a ponte (window.pywebview.api) ficar pronta antes de carregar,
// pra nunca piscar os dados de exemplo. Sem ponte em ~3s = preview no navegador (mock).
window.addEventListener("pywebviewready", boot);
document.addEventListener("DOMContentLoaded", ()=>{
  if(window.pywebview && window.pywebview.api){ boot(); return; }
  let waited=0;
  bootPoll=setInterval(()=>{
    if(window.pywebview && window.pywebview.api) boot();
    else if((waited+=120) >= 3000) boot();
  }, 120);
});

/* ============================ mock (preview) ============================= */
const MOCK_COLORS=["#2FC896","#4FA9F0","#B57BF0","#F070A8","#E0A83D","#2FD0C8","#E0574F","#6E8BFF"];
const MOCK_SOURCES=[
  {key:"group:454",label:"45s",name:"45s",owner_type:"group",owner_id:"454",
   color:"#2FC896",icon:null,connected:true,user:null},
  {key:"user:1",label:"desnorte",name:"desnorte",owner_type:"user",owner_id:"1",
   color:"#4FA9F0",icon:null,connected:true,user:{id:1,name:"desnorte",display:"desnorte"}}];
function mockCfg(extra){
  return {language:"pt",theme:"green",auto_refresh:true,interval:5,sound:true,toast:true,
    webhook_url:"",has_webhook:false,connected:true,version:"2.0.0",
    active_source:"all",default_source:"",currency:"robux",brl_rate:0.04,
    start_with_windows:false,accent:"",notify_msg:"",sound_file:"",sound_name:"",daily_summary:true,
    sidebar_collapsed:false,last_view:"painel",
    sources:MOCK_SOURCES,source_colors:MOCK_COLORS,
    user:{all:true,count:MOCK_SOURCES.length}, ...(extra||{})};
}
function mock(method, args){
  if(method==="boot"||method==="get_settings") return mockCfg();
  if(method==="save_settings") return mockCfg(args[0]||{});
  if(method==="set_active") return {ok:true,active:args[0]};
  if(method==="set_ui_pref") return {ok:true};
  if(method==="source_preview") return {ok:true,user:{id:1,name:"desnorte",display:"desnorte"},
    userKey:"user:1",userAdded:true,
    groups:[{id:"454",name:"45s",isOwner:true,key:"group:454",added:true},
            {id:"999",name:"Outro Grupo",isOwner:false,key:"group:999",added:false}]};
  if(method==="add_sources") return {ok:true,added:1,sources:MOCK_SOURCES};
  if(method==="remove_source") return {ok:true,removed:1,active:"all",sources:MOCK_SOURCES};
  if(method==="rename_sources") return {ok:true,sources:MOCK_SOURCES};
  if(method==="set_source_color"){
    const s=MOCK_SOURCES.find(x=>x.key===args[0]); if(s) s.color=args[1];
    return {ok:true,sources:MOCK_SOURCES};
  }
  if(method==="reconnect_source") return {ok:true,sources:MOCK_SOURCES};
  if(method==="reorder_sources"){
    const keys=args[0]||[]; MOCK_SOURCES.sort((a,b)=>keys.indexOf(a.key)-keys.indexOf(b.key));
    return {ok:true,sources:MOCK_SOURCES};
  }
  if(method==="set_default_source") return {ok:true,default_source:args[0]||""};
  if(method==="set_currency") return {ok:true,currency:args[0]||"robux"};
  if(method==="test_notification") return {ok:true};
  if(method==="set_startup") return {ok:true,enabled:!!args[0]};
  if(method==="pick_sound") return {ok:true,sound_name:"meu_som.wav"};
  if(method==="reset_sound") return {ok:true,sound_name:""};
  if(method==="preview_daily_summary") return {ok:true,sales:7,revenue:1680,top:"Dark Red Cross Beanie",
    title:"Resumo de hoje 📊",body:"7 vendas · +1.680 Robux · 🔥 Dark Red Cross Beanie"};
  if(method==="save_card_png") return {ok:true,path:"mock.png"};
  if(method==="achievements"){
    const st={revenue:128450,sales:980,items:12,best_day:6200,buyers:210,days:95,members:1340};
    const defs=[["rev1k","revenue",1000],["rev10k","revenue",10000],["rev50k","revenue",50000],
      ["rev100k","revenue",100000],["rev250k","revenue",250000],["rev500k","revenue",500000],["rev1m","revenue",1000000],
      ["sale10","sales",10],["sale50","sales",50],["sale100","sales",100],["sale250","sales",250],["sale500","sales",500],
      ["sale1k","sales",1000],["sale2k5","sales",2500],["sale5k","sales",5000],["sale10k","sales",10000],
      ["item5","items",5],["item10","items",10],["item25","items",25],["item50","items",50],["item100","items",100],
      ["buyer10","buyers",10],["buyer50","buyers",50],["buyer100","buyers",100],["buyer500","buyers",500],
      ["days7","days",7],["days30","days",30],["days100","days",100],["days365","days",365],
      ["day1k","best_day",1000],["day5k","best_day",5000],["day10k","best_day",10000],["day25k","best_day",25000],["day50k","best_day",50000],
      ["mem10","members",10],["mem100","members",100],["mem500","members",500],["mem1k","members",1000],
      ["mem5k","members",5000],["mem10k","members",10000],["mem50k","members",50000],["mem100k","members",100000]];
    const list=defs.map(([id,m,n])=>({id,metric:m,n,value:st[m],unlocked:st[m]>=n,
      pct:Math.min(100,Math.round(st[m]/n*100))}));
    return {stats:st,list};
  }
  if(method==="calendar_month"){
    const y=args[0], m=args[1];
    const ndays=new Date(y,m,0).getDate();
    const first=(new Date(y,m-1,1).getDay()+6)%7;   // segunda=0
    const days={}; let tot=0,sales=0,best=null;
    for(let d=1;d<=ndays;d++){ if(Math.random()<0.8){
      const rev=Math.round(200+Math.random()*2500), s=1+Math.round(Math.random()*12);
      days[d]={revenue:rev,sales:s}; tot+=rev; sales+=s;
      if(!best||rev>best.revenue) best={day:d,revenue:rev};
    }}
    let bs=0,run=0; for(let d=1;d<=ndays;d++){ if(days[d]){run++;bs=Math.max(bs,run);}else run=0; }
    const td=new Date();
    return {ok:true,year:y,month:m,days,firstWeekday:first,daysInMonth:ndays,
      totalRevenue:tot,totalSales:sales,daysWithSales:Object.keys(days).length,
      bestDay:best,currentStreak:5,bestStreak:bs,minMonth:"2026-09",
      maxMonth:`${td.getFullYear()}-${String(td.getMonth()+1).padStart(2,"0")}`,
      today:{year:td.getFullYear(),month:td.getMonth()+1,day:td.getDate()},source:"all"};
  }
  if(method==="calendar_day"){
    const names=["Dark Red Cross Beanie","Black Cross Beanie","White Cross Beanie",
      "Dark Purple Cross Beanie"];
    const n=2+Math.round(Math.random()*2);
    const items=[]; let rev=0,sales=0;
    for(let i=0;i<n;i++){ const s=1+Math.round(Math.random()*8), r=Math.round(150+Math.random()*900);
      items.push({name:names[i],assetId:1000+i,sales:s,revenue:r,thumb:null}); rev+=r; sales+=s; }
    items.sort((a,b)=>b.revenue-a.revenue);
    return {ok:true,year:args[0],month:args[1],day:args[2],
      revenue:rev,sales:sales,itemCount:n,items};
  }
  if(method==="compare_sources") return {ok:true,period:args[0],sources:[
    {key:MOCK_SOURCES[0].key,label:MOCK_SOURCES[0].label,color:MOCK_SOURCES[0].color,icon:null,
     revenue:7000,sales:102,items:5,avg:69,balance:1800,pending:1600},
    {key:MOCK_SOURCES[1].key,label:MOCK_SOURCES[1].label,color:MOCK_SOURCES[1].color,icon:null,
     revenue:3473,sales:51,items:4,avg:68,balance:851,pending:988}]};
  if(method==="disconnect") return {ok:true};
  if(method==="check_update") return null;
  if(method==="export_csv") return {ok:true,csv:"id,item,robux\n1,Teste,100\n"};
  if(method==="dashboard") return mockDash();
  if(method==="item_detail") return mockItemDetail(args[0]);
  return {};
}
function mockItemDetail(id){
  const days=30, dates=[], vals=[]; const base=new Date();
  for(let i=days-1;i>=0;i--){ const d=new Date(base); d.setDate(d.getDate()-i);
    dates.push(d.toISOString().slice(0,10)); vals.push(Math.round(40+60*Math.random())); }
  return {assetId:id||1000, name:"Dark Red Cross Beanie", type:"Hat", category:"Head Accessories",
    created:"2026-10-31T12:00:00Z", thumb:null, sales:50, revenue:2800, avg:56,
    pendingAmount:180, pendingSales:3, first:dates[0]+"T12:00:00Z",
    last:new Date().toISOString(), chart:{dates, values:vals, counts:vals.map(x=>Math.max(1,Math.round(x/50)))}};
}
function mockDash(){
  const names=["Dark Red Cross Beanie","Black Gothic Messy Edgelord Emo Boy Hair Vkei",
    "White Cross Beanie","Black Cross Beanie","Dark Purple Cross Beanie","Black spiky horns cap"];
  const types=[["Hat","Head Accessories"],["Hair","Hair Accessories"],["Hat","Head Accessories"],
    ["Hat","Head Accessories"],["Hat","Head Accessories"],["Hat","Head Accessories"]];
  const days=95, dates=[]; const base=new Date();
  for(let i=days-1;i>=0;i--){const d=new Date(base);d.setDate(d.getDate()-i);dates.push(d.toISOString().slice(0,10));}
  const totals=new Array(days).fill(0), totalsC=new Array(days).fill(0);
  const series=[{name:"Total",values:totals,counts:totalsC,isTotal:true}];
  names.slice(0,5).forEach((n,si)=>{const v=dates.map((_,k)=>Math.max(0,Math.round(60*Math.sin((k+si*3)/3)+40+Math.random()*30)));
    const c=v.map(x=>Math.max(0,Math.round(x/50)));
    v.forEach((x,k)=>totals[k]+=x); c.forEach((x,k)=>totalsC[k]+=x);
    series.push({name:n,values:v,counts:c,isTotal:false});});
  const top=names.map((n,i)=>({name:n,assetId:1000+i,type:types[i][0],category:types[i][1],
    created:"2026-10-31T12:00:00Z",sales:Math.round(50-i*6),revenue:Math.round(2800-i*380),
    dSales:[129,83,166,-12,40,33][i],dRevenue:[31,-26,153,-18,61,14][i],thumb:null}));
  const feed=[]; for(let i=0;i<24;i++){const n=i%names.length;
    feed.push({item:names[n],assetId:1000+n,created:new Date(Date.now()-i*5e6).toISOString(),
      buyer:"buyer"+(n+1),pending:i<3,amount:90+n*10,thumb:null});}
  const split=(cfg && cfg.active_source==="all" && MOCK_SOURCES.length>1)
    ? [{key:MOCK_SOURCES[0].key,label:MOCK_SOURCES[0].label,color:MOCK_SOURCES[0].color,
        icon:null,sales:102,revenue:7000,pct:67},
       {key:MOCK_SOURCES[1].key,label:MOCK_SOURCES[1].label,color:MOCK_SOURCES[1].color,
        icon:null,sales:51,revenue:3473,pct:33}] : [];
  return {connected:true,user:{id:1,display:"45s"},period,updatedAt:new Date().toISOString(),
    kpis:{balance:2651,pending:2588,revenue:10473,sales:153,items:6,dRevenue:52,dSales:143},
    metrics:{avg:68,net:10473,gross:14961,fee:4488,keepPct:70,
      bestDay:{date:dates[days-3],revenue:980,sales:12},
      stale:{count:1,items:[{name:"Black spiky horns cap",assetId:1005,
        lastSale:dates[10]+"T12:00:00Z",days:40,sales:8,revenue:420}]}},
    highlights:{selling:top[0],grossing:top[4]},top,feed,chart:{dates,series},
    sourcesSplit:split,newSales:[],dailySummary:null,newAchievements:[]};
}
