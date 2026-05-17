const API = "";

const state = {
  route: "events",
  kind: "sports",
  league: "all",
  leagues: [],
  events: [],
  event: null,
  feedTimer: null,
  lang: localStorage.getItem("pm-lens-lang") || "en",
  walletPage: 1,
  walletPeriod: "month",
  chartState: null,
  walletRefreshTimer: null,
  walletMode: "board",
  currentWallet: null,
  currentWalletData: null,
  openPage: 1,
  closedPage: 1,
  monitorPage: 1,
  positionSort: {
    open: { key: "time", dir: "desc" },
    closed: { key: "ended", dir: "desc" },
  },
};

const $ = (sel) => document.querySelector(sel);
const $$ = (sel) => [...document.querySelectorAll(sel)];

const I18N = {
  en: {
    brandName: "Polymarket Wallet Lens",
    brandSub: "Sports & esports smart wallet tracking",
    markets: "Markets",
    wallet: "Wallet",
    walletAddress: "Wallet address",
    search: "Search",
    eventBoard: "Event Board",
    heroTitle: "Track who is betting each match",
    sports: "Sports",
    esports: "Esports",
    all: "All",
    eventSearch: "Search team, player, event, or slug",
    refresh: "Refresh",
    backendConnecting: "Backend connecting...",
    loadingEvents: "Loading Polymarket events...",
    eventsSynced: "events synced",
    matchDetail: "Match Detail",
    loadingEvent: "Loading event...",
    openPolymarket: "Open on Polymarket",
    backMarkets: "← Markets",
    walletSummary: "Wallet Summary",
    marketView: "Market View",
    liveFeed: "Live Feed",
    walletsEvent: "Wallets in this event",
    walletsEventSub: "Aggregated across the event's related Polymarket markets",
    liveFeedSub: "Polled from Polymarket trades for the selected event",
    walletProfile: "Wallet Profile",
    searchWalletTitle: "Search a wallet",
    openPositions: "Open positions",
    openPositionsSub: "Current market exposure",
    closedPositions: "Closed positions",
    closedPositionsSub: "Used for realized win rate",
    positions: "Positions",
    topOutcome: "Top Outcome",
    totalBought: "Total Bought",
    currentValue: "Current Value",
    totalPnl: "Total P&L",
    realizedPnl: "Realized P&L",
    time: "Time",
    market: "Market",
    type: "Type",
    side: "Side",
    outcome: "Outcome",
    price: "Price",
    size: "Size",
    value: "Value",
    avg: "Avg",
    pnl: "P&L",
    bought: "Bought",
    realized: "Realized",
    ended: "Ended",
    volume: "Volume",
    volume24h: "24h Volume",
    liquidity: "Liquidity",
    wallets: "Wallets",
    marketsCount: "Markets",
    noStartTime: "No start time",
    clickWallets: "click for wallets",
    loadingWalletPositions: "Loading wallet positions...",
    loadingLiveFeed: "Loading live feed...",
    noWalletPositions: "No wallet positions returned for this event yet.",
    noMarketPositions: "No current positions for this market.",
    noTrades: "No recent trades returned for this event.",
    loadingWallet: "Loading wallet...",
    loadingOpenPositions: "Loading open positions...",
    loadingClosedPositions: "Loading closed positions...",
    noOpenPositions: "No open positions.",
    noClosedPositions: "No closed positions.",
    realizedMetric: "Realized P&L",
    openPnl: "Open P&L",
    winRate: "Win Rate",
    switchLanguage: "Switch language",
    open: "Open",
    leagueFilter: "League",
    allLeagues: "All leagues",
    live: "LIVE",
    preGame: "PRE-GAME",
    closed: "CLOSED",
    priceChart: "Price Trend",
    priceChartSub: "Historical outcome probability from Polymarket CLOB",
    chartLoading: "Loading chart...",
    chartNoData: "No price history returned for this event.",
    walletBoardTitle: "Wallet Discovery",
    walletBoard: "Wallet Leaderboard",
  walletBoardSub: "Default stats are calculated from Jan 1, 2026 where available",
  sortBy: "Sort by",
  period: "Period",
  rank: "Rank",
    settled: "Settled",
    loadingWalletBoard: "Loading wallet leaderboard...",
  },
  zh: {
    brandName: "Polymarket 钱包追踪",
    brandSub: "体育与电竞聪明钱包追踪",
    markets: "市场",
    wallet: "钱包",
    walletAddress: "钱包地址",
    search: "搜索",
    eventBoard: "比赛列表",
    heroTitle: "查看每场比赛是谁在下注",
    sports: "体育",
    esports: "电竞",
    all: "全部",
    eventSearch: "搜索球队、选手、赛事或 slug",
    refresh: "刷新",
    backendConnecting: "正在连接后端...",
    loadingEvents: "正在加载 Polymarket 赛事...",
    eventsSynced: "个赛事已同步",
    matchDetail: "比赛详情",
    loadingEvent: "正在加载赛事...",
    openPolymarket: "在 Polymarket 打开",
    backMarkets: "← 返回市场",
    walletSummary: "钱包汇总",
    marketView: "玩法视图",
    liveFeed: "实时成交",
    walletsEvent: "本场相关钱包",
    walletsEventSub: "聚合该赛事下相关 Polymarket markets 的持仓",
    liveFeedSub: "轮询该赛事相关 market 的 Polymarket 成交",
    walletProfile: "钱包画像",
    searchWalletTitle: "搜索钱包",
    openPositions: "当前持仓",
    openPositionsSub: "当前市场暴露",
    closedPositions: "已关闭持仓",
    closedPositionsSub: "用于计算已实现胜率",
    positions: "持仓",
    topOutcome: "主要选项",
    totalBought: "累计买入",
    currentValue: "当前价值",
    totalPnl: "总盈亏",
    realizedPnl: "已实现盈亏",
    time: "时间",
    market: "市场",
    type: "类型",
    side: "方向",
    outcome: "选项",
    price: "价格",
    size: "数量",
    value: "金额",
    avg: "均价",
    pnl: "盈亏",
    bought: "买入",
    realized: "已实现",
    ended: "结束",
    volume: "成交量",
    volume24h: "24h 成交",
    liquidity: "流动性",
    wallets: "钱包数",
    marketsCount: "玩法",
    noStartTime: "暂无开始时间",
    clickWallets: "点击查看钱包",
    loadingWalletPositions: "正在加载钱包持仓...",
    loadingLiveFeed: "正在加载实时成交...",
    noWalletPositions: "这个赛事暂时没有返回钱包持仓。",
    noMarketPositions: "这个 market 暂无当前持仓。",
    noTrades: "这个赛事暂无近期成交。",
    loadingWallet: "正在加载钱包...",
    loadingOpenPositions: "正在加载当前持仓...",
    loadingClosedPositions: "正在加载已关闭持仓...",
    noOpenPositions: "暂无当前持仓。",
    noClosedPositions: "暂无已关闭持仓。",
    realizedMetric: "已实现盈亏",
    openPnl: "当前盈亏",
    winRate: "胜率",
    switchLanguage: "切换语言",
    open: "打开",
    leagueFilter: "联赛",
    allLeagues: "全部联赛",
    live: "直播中",
    preGame: "赛前",
    closed: "已结束",
    priceChart: "价格走势",
    priceChartSub: "来自 Polymarket CLOB 的历史结果概率",
    chartLoading: "正在加载走势图...",
    chartNoData: "这个事件暂时没有返回价格历史。",
    walletBoardTitle: "钱包发现",
    walletBoard: "钱包排行榜",
    walletBoardSub: "默认尽量按 2026 年 1 月 1 日以来的数据统计",
    sortBy: "排序",
    rank: "排名",
    settled: "已结算",
    loadingWalletBoard: "正在加载钱包排行榜...",
  },
};

Object.assign(I18N.zh, {
  brandName: "Polymarket 钱包追踪",
  brandSub: "体育与电竞钱包追踪",
  markets: "市场",
  wallet: "钱包",
  walletAddress: "钱包地址",
  search: "搜索",
  eventBoard: "比赛列表",
  heroTitle: "查看每场比赛是谁在下注",
  sports: "体育",
  esports: "电竞",
  all: "全部",
  eventSearch: "搜索球队、选手、赛事或 slug",
  refresh: "刷新",
  backendConnecting: "正在连接后端...",
  loadingEvents: "正在加载 Polymarket 赛事...",
  eventsSynced: "个赛事已同步",
  matchDetail: "比赛详情",
  loadingEvent: "正在加载赛事...",
  openPolymarket: "在 Polymarket 打开",
  backMarkets: "← 返回市场",
  walletSummary: "钱包汇总",
  marketView: "玩法视图",
  liveFeed: "实时成交",
  walletsEvent: "本场相关钱包",
  walletsEventSub: "按本赛事相关 Polymarket markets 聚合",
  liveFeedSub: "轮询本赛事相关 market 的 Polymarket 成交",
  walletProfile: "钱包画像",
  searchWalletTitle: "搜索钱包",
  openPositions: "当前持仓",
  openPositionsSub: "当前市场敞口",
  closedPositions: "已关闭持仓",
  closedPositionsSub: "用于计算已实现胜率",
  positions: "持仓",
  topOutcome: "主要选项",
  totalBought: "累计买入",
  currentValue: "当前价值",
  totalPnl: "总盈亏",
  realizedPnl: "已实现盈亏",
  time: "时间",
  market: "市场",
  type: "类型",
  side: "方向",
  outcome: "选项",
  price: "价格",
  size: "数量",
  value: "金额",
  avg: "均价",
  pnl: "盈亏",
  bought: "买入",
  realized: "已实现",
  ended: "结束",
  volume: "成交量",
  volume24h: "24H 成交",
  liquidity: "流动性",
  wallets: "钱包数",
  marketsCount: "玩法",
  noStartTime: "暂无开始时间",
  clickWallets: "点击查看钱包",
  loadingWalletPositions: "正在加载钱包持仓...",
  loadingLiveFeed: "正在加载实时成交...",
  noWalletPositions: "这个赛事暂时没有返回钱包持仓。",
  noMarketPositions: "这个 market 暂无当前持仓。",
  noTrades: "这个赛事暂无近期成交。",
  loadingWallet: "正在加载钱包...",
  loadingOpenPositions: "正在加载当前持仓...",
  loadingClosedPositions: "正在加载已关闭持仓...",
  noOpenPositions: "暂无当前持仓。",
  noClosedPositions: "暂无已关闭持仓。",
  realizedMetric: "本地已实现盈亏",
  openPnl: "当前盈亏",
  winRate: "胜率",
  switchLanguage: "切换语言",
  open: "打开",
  leagueFilter: "联赛",
  allLeagues: "全部联赛",
  live: "直播中",
  preGame: "赛前",
  closed: "已结束",
  priceChart: "价格走势",
  priceChartSub: "来自 Polymarket CLOB 的历史结果概率",
  chartLoading: "正在加载走势图...",
  chartNoData: "这个事件暂时没有返回价格历史。",
  walletBoardTitle: "钱包发现",
  walletBoard: "钱包排行榜",
  walletBoardSub: "默认尽量按 2026 年 1 月 1 日以来的本地数据统计；PM PNL 使用所选周期",
  sortBy: "排序",
  period: "周期",
  rank: "排名",
  settled: "已结算",
  loadingWalletBoard: "正在加载钱包排行榜...",
});

const t = (key) => I18N[state.lang][key] || I18N.en[key] || key;

const fmtUsd = (n) => {
  const value = Number(n || 0);
  return value.toLocaleString(undefined, {
    style: "currency",
    currency: "USD",
    maximumFractionDigits: value < 100 ? 2 : 0,
  });
};
const fmtNum = (n, digits = 2) => Number(n || 0).toLocaleString(undefined, { maximumFractionDigits: digits });
const clsPnl = (n) => Number(n || 0) >= 0 ? "pos" : "neg";
const periodLabel = (period) => ({ week: "周榜", month: "月榜", all: "All-time榜" }[period || "month"] || "月榜");
const periodName = (period) => ({
  zh: { week: "周榜", month: "月榜", all: "ALL-TIME" },
  en: { week: "WEEK", month: "MONTH", all: "ALL-TIME" },
}[state.lang]?.[period || "month"] || (state.lang === "zh" ? "月榜" : "MONTH"));
const pmPnlLabel = (period) => `PM ${periodName(period)} PNL`;
const watchKey = "pm-lens-watchlist-v1";
const notesKey = "pm-lens-notes-v1";
const getWatchlist = () => {
  try { return JSON.parse(localStorage.getItem(watchKey) || "{}"); } catch { return {}; }
};
const getNotes = () => {
  try { return JSON.parse(localStorage.getItem(notesKey) || "{}"); } catch { return {}; }
};
const saveWatchlist = (value) => {
  localStorage.setItem(watchKey, JSON.stringify(value));
  fetch("/api/watchlist/backup", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ wallets: value, notes: getNotes() }),
  }).catch(() => {});
};
const saveNotes = (value) => {
  localStorage.setItem(notesKey, JSON.stringify(value));
  fetch("/api/watchlist/backup", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ wallets: getWatchlist(), notes: value }),
  }).catch(() => {});
};
const isWatched = (wallet) => Boolean(getWatchlist()[String(wallet || "").toLowerCase()]);
const walletNote = (wallet) => getNotes()[String(wallet || "").toLowerCase()] || "";
const shortWalletText = (wallet) => {
  const value = String(wallet || "");
  return value.length > 12 ? `${value.slice(0, 6)}...${value.slice(-4)}` : value;
};
const watchText = () => state.lang === "zh" ? "监控" : "Watch";
const watchedText = () => state.lang === "zh" ? "已监控" : "Watching";
const removeWatchText = () => state.lang === "zh" ? "解除" : "Remove";
const positionTime = (pos) => {
  const raw = pos.endDate || pos.endDateIso || pos.createdAt || pos.timestamp || 0;
  if (typeof raw === "number") return raw > 1e12 ? raw / 1000 : raw;
  const parsed = Date.parse(raw);
  return Number.isFinite(parsed) ? parsed / 1000 : 0;
};
const eventTitle = (event) => {
  if (state.lang !== "zh") return event.title || "Untitled event";
  let title = event.titleZh || event.translatedTitle || event.title || "Untitled event";
  title = title
    .replace(/\s+vs\.\s+/gi, " 对 ")
    .replace(/\s+-\s+More Markets$/i, " - 更多玩法")
    .replace(/\s+-\s+Exact Score$/i, " - 精确比分")
    .replace(/\s+-\s+Halftime Result$/i, " - 半场结果")
    .replace(/\s+Season Winner$/i, " 赛季冠军");
  return title;
};
const leagueName = (event) => state.lang === "zh" ? (event.leagueZh || event.league || event.kind || "Polymarket") : (event.league || event.kind || "Polymarket");
const TEAM_ZH = {
  "Spurs": "马刺",
  "Timberwolves": "森林狼",
  "Cavaliers": "骑士",
  "Pistons": "活塞",
  "Lakers": "湖人",
  "Thunder": "雷霆",
  "Atlanta Dream": "亚特兰大梦想",
  "Minnesota Lynx": "明尼苏达山猫",
  "Philadelphia Phillies": "费城费城人",
  "Pittsburgh Pirates": "匹兹堡海盗",
  "Toronto Blue Jays": "多伦多蓝鸟",
  "Detroit Tigers": "底特律老虎",
  "Chicago Cubs": "芝加哥小熊",
  "Chicago White Sox": "芝加哥白袜",
  "Texas Rangers": "德州游骑兵",
  "Houston Astros": "休斯顿太空人",
  "Miami Marlins": "迈阿密马林鱼",
  "Tampa Bay Rays": "坦帕湾光芒",
  "Milwaukee Brewers": "密尔沃基酿酒人",
  "St. Louis Cardinals": "圣路易斯红雀",
  "FC Bayern München": "拜仁慕尼黑",
  "1. FC Köln": "科隆",
  "FC St. Pauli 1910": "圣保利",
  "VfL Wolfsburg": "沃尔夫斯堡",
  "1. FC Heidenheim 1846": "海登海姆",
  "1. FSV Mainz 05": "美因茨",
  "SV Werder Bremen": "云达不莱梅",
  "BV Borussia 09 Dortmund": "多特蒙德",
  "SC Freiburg": "弗赖堡",
  "RB Leipzig": "RB 莱比锡",
  "Borussia Mönchengladbach": "门兴格拉德巴赫",
  "TSG 1899 Hoffenheim": "霍芬海姆",
  "Manchester United FC": "曼联",
  "Nottingham Forest FC": "诺丁汉森林",
  "Olympique Lyonnais": "里昂",
  "Racing Club de Lens": "朗斯",
  "FC Barcelona": "巴塞罗那",
  "Real Betis Balompié": "皇家贝蒂斯",
};
const escapeRegExp = (value) => value.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
const displayEventTitle = (event) => {
  if (state.lang !== "zh") return event.title || "Untitled event";
  let out = event.titleZh || event.translatedTitle || event.title || "Untitled event";
  out = out
    .replace(/\s+vs\.\s+/gi, " 对 ")
    .replace(/\s+-\s+More Markets$/i, " - 更多玩法")
    .replace(/\s+-\s+Exact Score$/i, " - 精确比分")
    .replace(/\s+-\s+Halftime Result$/i, " - 半场结果")
    .replace(/\s+Season Winner$/i, " 赛季冠军");
  Object.entries(TEAM_ZH)
    .sort((a, b) => b[0].length - a[0].length)
    .forEach(([en, zh]) => {
      out = out.replace(new RegExp(escapeRegExp(en), "gi"), zh);
    });
  return out;
};
const statusLabel = (status) => status === "live" ? t("live") : status === "closed" ? t("closed") : t("preGame");
const statusClass = (status) => status === "live" ? "live" : status === "closed" ? "closed" : "pregame";
const timeAgo = (ts) => {
  const n = Number(ts || 0);
  if (!n) return "--";
  const diff = Math.max(0, Date.now() / 1000 - n);
  if (diff < 60) return `${Math.floor(diff)}s ago`;
  if (diff < 3600) return `${Math.floor(diff / 60)}m ago`;
  if (diff < 86400) return `${Math.floor(diff / 3600)}h ago`;
  return new Date(n * 1000).toLocaleDateString();
};
const fmtDateTime = (ts) => ts ? new Date(ts * 1000).toLocaleString(undefined, {
  year: "numeric", month: "2-digit", day: "2-digit", hour: "2-digit", minute: "2-digit"
}) : "--";

async function getJson(path) {
  const res = await fetch(API + path);
  const data = await res.json();
  if (!res.ok || data.error) throw new Error(data.error || `HTTP ${res.status}`);
  return data;
}

function applyLanguage() {
  document.documentElement.lang = state.lang === "zh" ? "zh-CN" : "en";
  $$("[data-i18n]").forEach((el) => {
    el.textContent = t(el.dataset.i18n);
  });
  $$("[data-i18n-placeholder]").forEach((el) => {
    el.placeholder = t(el.dataset.i18nPlaceholder);
    el.setAttribute("aria-label", t(el.dataset.i18nPlaceholder));
  });
  const toggle = $("#languageToggle");
  toggle.textContent = "🌐";
  toggle.title = state.lang === "zh" ? "Switch to English" : "切换中文";
  toggle.textContent = "🌐";
  toggle.title = state.lang === "zh" ? "Switch to English" : "切换中文";
  toggle.setAttribute("aria-label", t("switchLanguage"));
  const period = $("#walletPeriod");
  if (period) {
    period.closest("label")?.querySelector("span") && (period.closest("label").querySelector("span").textContent = t("period"));
    period.options[0].textContent = state.lang === "zh" ? "周榜" : "Week";
    period.options[1].textContent = state.lang === "zh" ? "月榜" : "Month";
    period.options[2].textContent = state.lang === "zh" ? "全部" : "All";
  }
  const watchHead = document.querySelector("#walletBoardPanel thead th:nth-child(3)");
  if (watchHead) watchHead.textContent = state.lang === "zh" ? "监控" : "Watch";
  $$("[data-dynamic-i18n='watch']").forEach((el) => {
    el.textContent = state.lang === "zh" ? "监控" : "Watch";
  });
  toggle.innerHTML = `<span class="${state.lang === "en" ? "active" : ""}">EN</span><span>/</span><span class="${state.lang === "zh" ? "active" : ""}">中文</span>`;
  toggle.title = state.lang === "zh" ? "Switch to English" : "切换中文";
  if (period) {
    period.closest("label")?.querySelector("span") && (period.closest("label").querySelector("span").textContent = t("period"));
    period.options[0].textContent = state.lang === "zh" ? "周榜" : "Week";
    period.options[1].textContent = state.lang === "zh" ? "月榜" : "Month";
    period.options[2].textContent = state.lang === "zh" ? "全部" : "All";
  }
  syncWalletBoardLabels();
  syncMonitorControls();
  renderLeagueOptions();
}

function syncWalletBoardLabels() {
  const sort = $("#walletSort");
  if (sort?.options?.[0]) sort.options[0].textContent = state.lang === "zh" ? "周期 PNL" : "Period PNL";
  const headRow = document.querySelector("#walletBoardPanel thead tr");
  if (headRow && headRow.children.length === 9) {
    const th = document.createElement("th");
    headRow.insertBefore(th, headRow.children[8]);
  }
  const heads = document.querySelectorAll("#walletBoardPanel thead th");
  const labels = state.lang === "zh"
    ? ["排名", "钱包", "监控", pmPnlLabel(state.walletPeriod), "胜率", "已结算", "当前持仓", "成交量", "已实现盈亏", "当前盈亏"]
    : ["Rank", "Wallet", "Watch", pmPnlLabel(state.walletPeriod), "Win Rate", "Settled", "Open Positions", "Volume", "Realized P&L", "Open P&L"];
  heads.forEach((th, idx) => {
    th.textContent = labels[idx] || th.textContent;
  });
  $$("[data-dynamic-i18n='watch']").forEach((el) => {
    el.textContent = watchText();
  });
}

function syncMonitorControls() {
  const root = $("#monitor-view .section-head");
  if (!root) return;
  let controls = $("#monitorPeriodControls");
  if (!controls) {
    controls = document.createElement("div");
    controls.id = "monitorPeriodControls";
    controls.className = "wallet-board-controls";
    controls.innerHTML = `
      <label>
        <span></span>
        <select id="monitorPeriod">
          <option value="week"></option>
          <option value="month"></option>
          <option value="all"></option>
        </select>
      </label>
    `;
    root.appendChild(controls);
    $("#monitorPeriod").addEventListener("change", () => {
      state.walletPeriod = $("#monitorPeriod").value;
      if ($("#walletPeriod")) $("#walletPeriod").value = state.walletPeriod;
      renderMonitorList();
    });
  }
  const select = $("#monitorPeriod");
  select.value = state.walletPeriod;
  controls.querySelector("span").textContent = t("period");
  select.options[0].textContent = state.lang === "zh" ? "周榜" : "Week";
  select.options[1].textContent = state.lang === "zh" ? "月榜" : "Month";
  select.options[2].textContent = state.lang === "zh" ? "全部" : "All";
}

function setRoute(route) {
  state.route = route;
  if (location.hash.replace("#", "") !== route) history.replaceState(null, "", `#${route}`);
  $("#events-view").hidden = route !== "events";
  $("#detail-view").hidden = route !== "detail";
  $("#wallet-view").hidden = route !== "wallet";
  $("#monitor-view").hidden = route !== "monitor";
  $$(".nav-tabs a").forEach((a) => a.classList.toggle("active", a.dataset.route === route));
  if (route !== "detail" && state.feedTimer) {
    clearInterval(state.feedTimer);
    state.feedTimer = null;
  }
}

async function loadEvents() {
  setRoute("events");
  $("#statusLine").textContent = t("loadingEvents");
  const q = encodeURIComponent($("#eventSearch").value.trim());
  try {
    const data = await getJson(`/api/events?kind=${state.kind}&sport=${state.league}&q=${q}`);
    state.events = data.events || [];
    renderEvents();
    $("#statusLine").textContent = `${state.events.length} ${t("eventsSynced")} · ${new Date().toLocaleTimeString()}`;
  } catch (err) {
    $("#statusLine").textContent = `Error: ${err.message}`;
    $("#eventGrid").innerHTML = "";
  }
}

async function loadLeagues() {
  try {
    const data = await getJson("/api/leagues");
    state.leagues = data.leagues || [];
    renderLeagueOptions();
  } catch (err) {
    state.leagues = [];
  }
}

function renderLeagueOptions() {
  const select = $("#leagueSelect");
  if (!select) return;
  const kind = state.kind === "esports" ? "esports" : "sports";
  const leagues = state.leagues.filter((league) => (league.kind || "sports") === kind);
  const options = [`<option value="all">${t("allLeagues")}</option>`]
    .concat(leagues.map((league) => `<option value="${league.code}">${state.lang === "zh" ? (league.labelZh || league.label) : league.label}</option>`));
  select.innerHTML = options.join("");
  select.value = leagues.some((league) => league.code === state.league) ? state.league : "all";
  state.league = select.value;
}

function renderEvents() {
  $("#eventGrid").innerHTML = state.events.map((event) => `
    <article class="event-card ${statusClass(event.status)}" data-slug="${event.slug || ""}">
      <div class="event-topline">
        <div>
          <div class="event-meta"><span>${(event.kind || "market").toUpperCase()}</span> · <span class="league-name">${leagueName(event)}</span></div>
          <div class="event-title">${displayEventTitle(event)}</div>
        </div>
        <img class="event-logo" src="${event.logo || event.image || ""}" alt="" loading="lazy" />
      </div>
      <div class="event-spacer"></div>
      <div class="stat-row">
        <div class="stat"><span>${t("marketsCount")}</span><strong>${event.marketsCount || 0}</strong></div>
        <div class="stat"><span>${t("volume")}</span><strong>${fmtUsd(event.volume)}</strong></div>
        <div class="stat"><span>24h</span><strong>${fmtUsd(event.volume24hr)}</strong></div>
      </div>
      <div class="event-foot">
        <span class="status-badge ${statusClass(event.status)}">${statusLabel(event.status)}</span>
        <span>${event.gameStartTime ? new Date(event.gameStartTime * 1000).toLocaleString() : event.startDate ? new Date(event.startDate).toLocaleString() : t("noStartTime")}</span>
      </div>
    </article>
  `).join("");
  $$(".event-card").forEach((card) => card.addEventListener("click", () => loadEvent(card.dataset.slug)));
}

async function loadEvent(slug) {
  if (!slug) return;
  setRoute("detail");
  $("#detailTitle").textContent = t("loadingEvent");
  $("#walletRows").innerHTML = rowMessage(7, t("loadingWalletPositions"));
  $("#markets-tab").innerHTML = "";
  $("#feedRows").innerHTML = rowMessage(9, t("loadingLiveFeed"));
  try {
    const data = await getJson(`/api/event?slug=${encodeURIComponent(slug)}`);
    state.event = data;
    renderEvent(data);
    loadChart(slug);
    await loadFeed();
    state.feedTimer = setInterval(loadFeed, 12000);
  } catch (err) {
    $("#detailTitle").textContent = `Error: ${err.message}`;
  }
}

function renderEvent(data) {
  const event = data.event || {};
  const markets = data.markets || [];
  const wallets = data.wallets || [];
  $("#detailKind").textContent = `${event.kind || "event"} · ${markets.length} ${t("marketsCount").toLowerCase()}`;
  $("#detailTitle").textContent = event.title || "Untitled event";
  $("#detailLink").href = event.url || "#";
  $("#detailMetrics").innerHTML = [
    metric(t("volume"), fmtUsd(event.volume)),
    metric(t("volume24h"), fmtUsd(event.volume24hr)),
    metric(t("liquidity"), fmtUsd(event.liquidity)),
    metric(t("wallets"), fmtNum(wallets.length, 0)),
  ].join("");

  $("#walletRows").innerHTML = wallets.length ? wallets.map((w) => `
    <tr>
      <td><button class="linkish wallet-link" data-wallet="${w.wallet}">${w.short}</button></td>
      <td>${w.positions}</td>
      <td>${w.topOutcome || "--"}</td>
      <td>${fmtUsd(w.totalBought)}</td>
      <td>${fmtUsd(w.currentValue)}</td>
      <td class="${clsPnl(w.totalPnl)}">${fmtUsd(w.totalPnl)}</td>
      <td class="${clsPnl(w.realizedPnl)}">${fmtUsd(w.realizedPnl)}</td>
    </tr>
  `).join("") : rowMessage(7, t("noWalletPositions"));

  $("#markets-tab").innerHTML = markets.map(renderMarketCard).join("");
  bindWalletLinks();
}

async function loadChart(slug) {
  $("#chartEmpty").hidden = false;
  $("#chartEmpty").textContent = t("chartLoading");
  $("#chartLegend").innerHTML = "";
  const tooltip = $("#chartTooltip");
  if (tooltip) tooltip.hidden = true;
  state.chartState = null;
  const canvas = $("#eventPriceChart");
  const ctx = canvas.getContext("2d");
  ctx.clearRect(0, 0, canvas.width, canvas.height);
  try {
    const data = await getJson(`/api/chart?slug=${encodeURIComponent(slug)}`);
    renderPriceChart(data.series || []);
  } catch (err) {
    $("#chartEmpty").textContent = `Chart error: ${err.message}`;
  }
}

function renderPriceChart(series) {
  const canvas = $("#eventPriceChart");
  const ctx = canvas.getContext("2d");
  const dpr = window.devicePixelRatio || 1;
  const rect = canvas.getBoundingClientRect();
  canvas.width = Math.max(600, Math.floor(rect.width * dpr));
  canvas.height = Math.floor(230 * dpr);
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  const w = rect.width;
  const h = 230;
  ctx.clearRect(0, 0, w, h);

  const valid = series.filter((s) => (s.points || []).length > 1);
  if (!valid.length) {
    $("#chartEmpty").hidden = false;
    $("#chartEmpty").textContent = t("chartNoData");
    $("#chartLegend").innerHTML = "";
    state.chartState = null;
    return;
  }
  $("#chartEmpty").hidden = true;
  $("#chartLegend").innerHTML = valid.map((s) => `
    <span class="legend-item"><i style="background:${s.color}"></i>${s.label} <b>${Math.round((s.current || 0) * 100)}%</b></span>
  `).join("");

  const allPoints = valid.flatMap((s) => s.points || []);
  const minT = Math.min(...allPoints.map((p) => p.t));
  const maxT = Math.max(...allPoints.map((p) => p.t));
  const prices = allPoints.map((p) => Number(p.p || 0)).filter((p) => Number.isFinite(p));
  const rawMin = Math.min(...prices);
  const rawMax = Math.max(...prices);
  const range = Math.max(0.08, rawMax - rawMin);
  const minP = Math.max(0, rawMin - range * 0.25);
  const maxP = Math.min(1, rawMax + range * 0.25);
  const pad = { left: 42, right: 18, top: 18, bottom: 34 };
  const innerW = w - pad.left - pad.right;
  const innerH = h - pad.top - pad.bottom;
  const x = (ts) => pad.left + ((ts - minT) / Math.max(1, maxT - minT)) * innerW;
  const y = (price) => pad.top + ((maxP - price) / Math.max(0.01, maxP - minP)) * innerH;
  state.chartState = { series: valid, minT, maxT, minP, maxP, pad, width: w, height: h };

  ctx.strokeStyle = "rgba(145, 164, 183, .22)";
  ctx.lineWidth = 1;
  ctx.fillStyle = "#91a4b7";
  ctx.font = "12px Inter, sans-serif";
  Array.from({ length: 4 }, (_, idx) => minP + ((maxP - minP) * (idx + 1)) / 5).forEach((tick) => {
    const yy = y(tick);
    ctx.beginPath();
    ctx.setLineDash([2, 6]);
    ctx.moveTo(pad.left, yy);
    ctx.lineTo(w - pad.right, yy);
    ctx.stroke();
    ctx.setLineDash([]);
    ctx.fillText(`${Math.round(tick * 100)}%`, 8, yy + 4);
  });

  valid.forEach((s) => {
    ctx.strokeStyle = s.color;
    ctx.lineWidth = 2.5;
    ctx.beginPath();
    (s.points || []).forEach((p, idx) => {
      const px = x(p.t);
      const py = y(Number(p.p || 0));
      if (idx === 0) ctx.moveTo(px, py);
      else ctx.lineTo(px, py);
    });
    ctx.stroke();
    const last = s.points[s.points.length - 1];
    ctx.fillStyle = s.color;
    ctx.beginPath();
    ctx.arc(x(last.t), y(last.p), 4, 0, Math.PI * 2);
    ctx.fill();
  });

  ctx.fillStyle = "#91a4b7";
  ctx.font = "12px Inter, sans-serif";
  const start = new Date(minT * 1000).toLocaleDateString(undefined, { month: "short", day: "numeric" });
  const end = new Date(maxT * 1000).toLocaleDateString(undefined, { month: "short", day: "numeric" });
  ctx.fillText(start, pad.left, h - 10);
  ctx.fillText(end, w - pad.right - 48, h - 10);
}

function nearestPoint(points, ts) {
  if (!points?.length) return null;
  let best = points[0];
  let bestGap = Math.abs(best.t - ts);
  for (const point of points) {
    const gap = Math.abs(point.t - ts);
    if (gap < bestGap) {
      best = point;
      bestGap = gap;
    }
  }
  return best;
}

function handleChartHover(event) {
  const chart = state.chartState;
  const tooltip = $("#chartTooltip");
  const canvas = $("#eventPriceChart");
  if (!chart || !tooltip || !canvas) return;
  const rect = canvas.getBoundingClientRect();
  const x = event.clientX - rect.left;
  const left = chart.pad.left;
  const right = chart.width - chart.pad.right;
  if (x < left || x > right) {
    tooltip.hidden = true;
    return;
  }
  const ts = chart.minT + ((x - left) / Math.max(1, right - left)) * (chart.maxT - chart.minT);
  const rows = chart.series.map((serie) => ({ serie, point: nearestPoint(serie.points, ts) })).filter((row) => row.point);
  if (!rows.length) {
    tooltip.hidden = true;
    return;
  }
  const stamp = new Date(rows[0].point.t * 1000).toLocaleString();
  tooltip.innerHTML = `
    <strong>${stamp}</strong>
    ${rows.map(({ serie, point }) => `
      <span><i style="background:${serie.color}"></i>${serie.label}: <b>${Math.round(Number(point.p || 0) * 100)}%</b></span>
    `).join("")}
  `;
  tooltip.hidden = false;
  const tooltipW = tooltip.offsetWidth || 220;
  const tooltipH = tooltip.offsetHeight || 120;
  tooltip.style.left = `${Math.min(Math.max(10, x + 14), rect.width - tooltipW - 10)}px`;
  tooltip.style.top = `${Math.min(Math.max(52, event.clientY - rect.top - tooltipH - 12), rect.height - tooltipH - 8)}px`;
}

function renderMarketCard(market) {
  const positions = market.positions || [];
  return `
    <article class="market-card">
      <div class="market-head">
        <div>
          <strong>${market.question}</strong>
          <div class="outcome-row">
            <span class="pill">${market.type}</span>
            ${(market.outcomes || []).map((o) => `<span class="pill">${o.outcome}: ${o.price ?? "--"}</span>`).join("")}
          </div>
        </div>
        <a class="external-link" href="${market.url || "#"}" target="_blank" rel="noreferrer">${t("open")}</a>
      </div>
      <div class="table-panel">
        <table>
          <thead>
            <tr><th>${t("wallet")}</th><th>${t("outcome")}</th><th>${t("size")}</th><th>${t("avg")}</th><th>${t("value")}</th><th>${t("totalPnl")}</th></tr>
          </thead>
          <tbody>
            ${positions.length ? positions.slice(0, 60).map((p) => `
              <tr>
                <td><button class="linkish wallet-link" data-wallet="${p.wallet}">${p.short}</button></td>
                <td>${p.outcome || "--"}</td>
                <td>${fmtNum(p.size)}</td>
                <td>${fmtNum(p.avgPrice, 4)}</td>
                <td>${fmtUsd(p.currentValue)}</td>
                <td class="${clsPnl(p.totalPnl)}">${fmtUsd(p.totalPnl)}</td>
              </tr>
            `).join("") : rowMessage(6, t("noMarketPositions"))}
          </tbody>
        </table>
      </div>
    </article>
  `;
}

async function loadFeed() {
  const slug = state.event?.event?.slug;
  if (!slug) return;
  try {
    const data = await getJson(`/api/feed?slug=${encodeURIComponent(slug)}`);
    renderFeed(data.trades || []);
  } catch (err) {
    $("#feedRows").innerHTML = rowMessage(9, `Feed error: ${err.message}`);
  }
}

function renderFeed(trades) {
  $("#feedRows").innerHTML = trades.length ? trades.map((trade) => `
    <tr>
      <td>${timeAgo(trade.timestamp)}</td>
      <td><button class="linkish wallet-link" data-wallet="${trade.wallet}">${trade.short}</button></td>
      <td>${trade.market || "--"}</td>
      <td><span class="pill">${trade.type || "other"}</span></td>
      <td>${trade.side || "--"}</td>
      <td>${trade.outcome || "--"}</td>
      <td>${fmtNum(trade.price, 4)}</td>
      <td>${fmtNum(trade.size)}</td>
      <td>${fmtUsd(trade.value)}</td>
    </tr>
  `).join("") : rowMessage(9, t("noTrades"));
  bindWalletLinks();
}

async function loadWallet(address) {
  if (!address) address = $("#walletInput").value.trim();
  if (!address) return;
  setRoute("wallet");
  history.replaceState(null, "", `#wallet/${address.toLowerCase()}`);
  state.walletMode = "profile";
  state.currentWallet = address.toLowerCase();
  $("#walletBoardPanel").hidden = true;
  $("#walletLeaguePanel").hidden = false;
  $("#walletPositionsGrid").hidden = false;
  $("#walletTitle").textContent = t("loadingWallet");
  $("#walletMetrics").innerHTML = "";
  $("#leagueRows").innerHTML = rowMessage(7, t("loadingWallet"));
  $("#openRows").innerHTML = rowMessage(6, t("loadingOpenPositions"));
  $("#closedRows").innerHTML = rowMessage(5, t("loadingClosedPositions"));
  try {
    const data = await getJson(`/api/wallet?address=${encodeURIComponent(address)}&period=${state.walletPeriod}`);
    renderWallet(data);
  } catch (err) {
    $("#walletTitle").textContent = `Error: ${err.message}`;
  }
}

async function loadWalletBoard() {
  setRoute("wallet");
  history.replaceState(null, "", "#wallet");
  if ($("#walletPeriod")) $("#walletPeriod").value = state.walletPeriod;
  state.walletMode = "board";
  state.currentWallet = null;
  $("#walletBoardPanel").hidden = false;
  $("#walletLeaguePanel").hidden = true;
  $("#walletPositionsGrid").hidden = true;
  $("#walletTitle").textContent = t("walletBoardTitle");
  $("#walletExternalLink").hidden = true;
  $("#walletNoteBtn").hidden = true;
  $("#walletClearNoteBtn").hidden = true;
  $("#walletNoteText").textContent = "";
  $("#walletMetrics").innerHTML = "";
  $("#walletBoardRows").innerHTML = rowMessage(10, t("loadingWalletBoard"));
  $("#walletPager").innerHTML = "";
  const sort = $("#walletSort")?.value || "pnl";
  state.walletPeriod = $("#walletPeriod")?.value || state.walletPeriod || "month";
  try {
    const data = await getJson(`/api/wallets?sort=${encodeURIComponent(sort)}&page=${state.walletPage}&pageSize=10&period=${state.walletPeriod}&since=2026-01-01`);
    renderWalletBoard(data);
    startWalletBoardRefresh();
  } catch (err) {
    $("#walletBoardRows").innerHTML = rowMessage(10, `Error: ${err.message}`);
  }
}

async function startWalletBoardRefresh() {
  if (state.walletRefreshTimer) return;
  try {
    await getJson(`/api/db/refresh-wallets?period=${state.walletPeriod}&limit=100&since=2026-01-01`);
  } catch (err) {
    return;
  }
  let checks = 0;
  state.walletRefreshTimer = setInterval(async () => {
    checks += 1;
    try {
      const data = await getJson("/api/db/refresh-status");
      const job = (data.jobs || [])[0];
      if (job?.status === "done") {
        clearInterval(state.walletRefreshTimer);
        state.walletRefreshTimer = null;
      } else if (checks > 24) {
        clearInterval(state.walletRefreshTimer);
        state.walletRefreshTimer = null;
      }
    } catch (err) {
      clearInterval(state.walletRefreshTimer);
      state.walletRefreshTimer = null;
    }
  }, 5000);
}

function renderWalletBoard(data) {
  syncWalletBoardLabels();
  const rows = data.rows || [];
  const page = Number(data.page || 1);
  const pages = Number(data.pages || 1);
  $("#walletBoardRows").innerHTML = rows.length ? rows.map((row, idx) => `
    <tr class="wallet-board-row" data-wallet="${row.wallet}">
      <td>${(page - 1) * 10 + idx + 1}</td>
      <td>
        <button class="linkish wallet-link" data-wallet="${row.wallet}">
          <span class="wallet-name">${row.userName || row.short}</span>
          <small class="wallet-subline">${row.short}${walletNote(row.wallet) ? `<span class="wallet-note">备注：${walletNote(row.wallet)}</span>` : ""}</small>
        </button>
      </td>
      <td class="${clsPnl(row.pnl)}">${fmtUsd(row.pnl)}${row.pnlSource === "local" ? `<small class="sample-tag">本地</small>` : `<small class="sample-tag">PM</small>`}</td>
      <td>${row.winRate == null ? "--" : `${fmtNum(row.winRate, 1)}%`}${row.sampleLow ? `<small class="sample-tag">样本低</small>` : ""}</td>
      <td>${row.settledPositions || 0}</td>
      <td>${row.openPositions || 0}</td>
      <td>${fmtUsd(row.volume)}</td>
      <td class="${clsPnl(row.localPnl)}">${fmtUsd(row.localPnl)}</td>
      <td class="${clsPnl(row.openPnl)}">${fmtUsd(row.openPnl)}</td>
    </tr>
  `).join("") : rowMessage(10, t("noWalletPositions"));
  renderWalletPager(page, pages);
  bindWalletLinks();
  $$("#walletBoardRows tr.wallet-board-row").forEach((rowEl) => {
    const wallet = rowEl.dataset.wallet;
    const subline = rowEl.querySelector(".wallet-subline");
    const note = walletNote(wallet);
    if (subline) {
      subline.innerHTML = `${shortWalletText(wallet)}${note ? `<span class="wallet-note">${state.lang === "zh" ? "备注" : "Note"}：${note}</span>` : ""}`;
    }
    if (rowEl.children.length === 9) {
      rowEl.insertCell(2).innerHTML = watchButton(wallet);
    }
    [rowEl.children[3], rowEl.children[8], rowEl.children[9]].forEach((cell) => cell?.classList.add("nowrap"));
  });
  $$(".wallet-board-row").forEach((row) => {
    row.addEventListener("click", () => loadWallet(row.dataset.wallet));
  });
  bindWatchButtons();
}

function renderWalletPager(page, pages) {
  const pager = $("#walletPager");
  if (!pager) return;
  const pageList = [];
  const start = Math.max(1, page - 2);
  const end = Math.min(pages, page + 2);
  if (start > 1) pageList.push(1);
  if (start > 2) pageList.push("gap-start");
  for (let i = start; i <= end; i += 1) pageList.push(i);
  if (end < pages - 1) pageList.push("gap-end");
  if (end < pages) pageList.push(pages);
  pager.innerHTML = `
    <button ${page <= 1 ? "disabled" : ""} data-page="${page - 1}">Prev</button>
    ${pageList.map((item) => item.toString().startsWith("gap")
      ? `<span>...</span>`
      : `<button class="${item === page ? "active" : ""}" data-page="${item}">${item}</button>`
    ).join("")}
    <button ${page >= pages ? "disabled" : ""} data-page="${page + 1}">Next</button>
  `;
  pager.querySelectorAll("button[data-page]").forEach((btn) => {
    btn.addEventListener("click", () => {
      state.walletPage = Number(btn.dataset.page || 1);
      loadWalletBoard();
    });
  });
}

function watchButton(wallet) {
  const watched = isWatched(wallet);
  return `
    <button class="watch-btn ${watched ? "watched" : ""}" data-watch-wallet="${wallet}">
      ${watched ? "已监控" : "监控"}
    </button>
    ${watched ? `<button class="watch-btn remove" data-unwatch-wallet="${wallet}">解除</button>` : ""}
  `;
}

watchButton = function(wallet) {
  const watched = isWatched(wallet);
  const watchText = state.lang === "zh" ? "监控" : "Watch";
  const watchedText = state.lang === "zh" ? "已监控" : "Watching";
  const removeText = state.lang === "zh" ? "解除" : "Remove";
  return `
    <button class="watch-btn ${watched ? "watched" : ""}" data-watch-wallet="${wallet}">
      ${watched ? watchedText : watchText}
    </button>
    ${watched ? `<button class="watch-btn remove" data-unwatch-wallet="${wallet}">${removeText}</button>` : ""}
  `;
};

watchButton = function(wallet) {
  const watched = isWatched(wallet);
  return `
    <button class="watch-btn ${watched ? "watched" : ""}" data-watch-wallet="${wallet}">
      ${watched ? watchedText() : watchText()}
    </button>
    ${watched ? `<button class="watch-btn remove" data-unwatch-wallet="${wallet}">${removeWatchText()}</button>` : ""}
  `;
};

function bindWatchButtons() {
  $$("[data-watch-wallet]").forEach((btn) => {
    btn.addEventListener("click", (event) => {
      event.stopPropagation();
      const wallet = btn.dataset.watchWallet.toLowerCase();
      const list = getWatchlist();
      list[wallet] = list[wallet] || { wallet, note: "", addedAt: Date.now() };
      saveWatchlist(list);
      if (state.walletMode === "board") loadWalletBoard();
    });
  });
  $$("[data-unwatch-wallet]").forEach((btn) => {
    btn.addEventListener("click", (event) => {
      event.stopPropagation();
      const wallet = btn.dataset.unwatchWallet.toLowerCase();
      const list = getWatchlist();
      delete list[wallet];
      saveWatchlist(list);
      if (state.route === "monitor") renderMonitorList();
      else if (state.walletMode === "board") loadWalletBoard();
    });
  });
}

function renderWallet(data) {
  state.currentWalletData = data;
  const summary = data.summary || {};
  const official = data.officialLeaderboard || {};
  const leagueStats = summary.byLeague || [];
  const settledRows = []
    .concat((data.resolvedPositions || []).map((pos) => ({ ...pos, _resolvedUnclaimed: true })))
    .concat(data.closed || []);
  $("#walletTitle").textContent = data.wallet;
  const external = $("#walletExternalLink");
  if (external) {
    external.href = `https://polymarket.com/profile/${data.wallet}`;
    external.hidden = false;
  }
  renderWalletNoteActions(data.wallet);
  $("#walletInput").value = data.wallet;
  $("#walletMetrics").innerHTML = [
    metric(pmPnlLabel(state.walletPeriod), official.pnl == null ? "--" : fmtUsd(official.pnl), clsPnl(official.pnl)),
    metric(t("realizedMetric"), fmtUsd(summary.adjustedRealizedPnl ?? summary.realizedPnl), clsPnl(summary.adjustedRealizedPnl ?? summary.realizedPnl)),
    metric(t("openPnl"), fmtUsd(summary.openPnl), clsPnl(summary.openPnl)),
    metric(t("winRate"), summary.winRate == null ? "--" : `${fmtNum(summary.winRate, 1)}%`),
    metric(t("totalBought"), fmtUsd(summary.totalBought)),
  ].join("");

  $("#leagueRows").innerHTML = leagueStats.length ? leagueStats.map((row, idx) => `
    <tr>
      <td><button class="expand-btn" data-league-toggle="${idx}">+</button>${row.league || "--"}</td>
      <td>${row.count || 0}</td>
      <td><span class="pos">${row.wins || 0}</span> / <span class="neg">${row.losses || 0}</span></td>
      <td>${row.winRate == null ? "--" : `${fmtNum(row.winRate, 1)}%`}</td>
      <td>${fmtUsd(row.bought)}</td>
      <td class="${clsPnl(row.pnl)} nowrap">${fmtUsd(row.pnl)}</td>
      <td>${row.roi == null ? "--" : `${fmtNum(row.roi, 1)}%`}</td>
    </tr>
    <tr id="league-detail-${idx}" hidden><td colspan="7">${renderLeagueDetails(row.details || [])}</td></tr>
  `).join("") : rowMessage(7, "暂无联赛统计");

  bindLeagueToggles();

  const openRows = sortPositions(data.positions || [], "open");
  const openPage = paginateRows(openRows, state.openPage, 10);
  state.openPage = openPage.page;
  $("#openRows").innerHTML = openPage.rows.length ? openPage.rows.map((pos) => `
    <tr>
      <td>${pos.title || pos.slug || "--"}</td>
      <td>${pos.outcome || "--"}</td>
      <td>${fmtNum(pos.avgPrice, 4)}</td>
      <td>${fmtNum(pos.size)}</td>
      <td>${fmtUsd(pos.currentValue)}</td>
      <td class="${clsPnl(pos.totalPnl || pos.cashPnl)} nowrap">${fmtUsd(pos.totalPnl || pos.cashPnl)}</td>
    </tr>
  `).join("") + pagerRow(6, openPage.page, openPage.pages, "open") : rowMessage(6, t("noOpenPositions"));

  const closedRows = sortPositions(settledRows, "closed");
  const closedPage = paginateRows(closedRows, state.closedPage, 10);
  state.closedPage = closedPage.page;
  $("#closedRows").innerHTML = closedPage.rows.length ? closedPage.rows.map((pos) => {
    const pnl = pos._resolvedUnclaimed ? (pos.cashPnl ?? pos.totalPnl) : pos.realizedPnl;
    return `
    <tr>
      <td>${pos.title || pos.slug || "--"}</td>
      <td>${pos.outcome || "--"}</td>
      <td>${fmtUsd(pos.totalBought)}</td>
      <td class="${clsPnl(pnl)} nowrap">${fmtUsd(pnl)}</td>
      <td>${fmtDateTime(positionTime(pos))}</td>
    </tr>
  `;
  }).join("") + pagerRow(5, closedPage.page, closedPage.pages, "closed") : rowMessage(5, t("noClosedPositions"));
  bindPositionPagers();
}

function metric(label, value, klass = "") {
  return `<article class="metric"><span>${label}</span><strong class="${klass}">${value}</strong></article>`;
}

function renderLeagueDetails(details) {
  if (!details.length) return `<div class="muted">暂无明细</div>`;
  const sorted = [...details].sort((a, b) => Number(b.eventTime || b.latestTs || 0) - Number(a.eventTime || a.latestTs || 0));
  return `
    <table class="nested-table">
      <thead><tr><th>比赛时间</th><th>对战信息</th><th>投注选项</th><th>投注金额</th><th>平均赔率</th><th>盈亏金额</th></tr></thead>
      <tbody>
        ${sorted.map((item) => `
          <tr>
            <td>${fmtDateTime(item.eventTime || item.latestTs)}</td>
            <td>${item.market || "--"}</td>
            <td>${item.outcome || "--"}</td>
            <td>${fmtUsd(item.amount)}</td>
            <td>${fmtNum(item.avgPrice, 4)}</td>
            <td class="${clsPnl(item.pnl)} nowrap">${fmtUsd(item.pnl)}</td>
          </tr>
        `).join("")}
      </tbody>
    </table>
  `;
}

function bindLeagueToggles() {
  $$("[data-league-toggle]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const target = $(`#league-detail-${btn.dataset.leagueToggle}`);
      if (!target) return;
      target.hidden = !target.hidden;
      btn.textContent = target.hidden ? "+" : "-";
    });
  });
}

function sortPositions(rows, type) {
  const sort = state.positionSort[type] || { key: "time", dir: "desc" };
  const sign = sort.dir === "asc" ? 1 : -1;
  return [...rows].sort((a, b) => {
    if (sort.key === "pnl") {
      const av = Number(a.realizedPnl ?? a.totalPnl ?? a.cashPnl ?? 0);
      const bv = Number(b.realizedPnl ?? b.totalPnl ?? b.cashPnl ?? 0);
      return (av - bv) * sign;
    }
    return (positionTime(a) - positionTime(b)) * sign;
  });
}

function paginateRows(rows, page, pageSize) {
  const pages = Math.max(1, Math.ceil(rows.length / pageSize));
  const safePage = Math.min(Math.max(1, page), pages);
  return { page: safePage, pages, rows: rows.slice((safePage - 1) * pageSize, safePage * pageSize) };
}

function pagerRow(cols, page, pages, type) {
  if (pages <= 1) return "";
  return `<tr><td colspan="${cols}"><div class="pager compact-pager">
    <button ${page <= 1 ? "disabled" : ""} data-pos-page="${type}:${page - 1}">Prev</button>
    <span>${page} / ${pages}</span>
    <button ${page >= pages ? "disabled" : ""} data-pos-page="${type}:${page + 1}">Next</button>
  </div></td></tr>`;
}

function bindPositionPagers() {
  $$("[data-pos-page]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const [type, page] = btn.dataset.posPage.split(":");
      if (type === "open") state.openPage = Number(page);
      if (type === "closed") state.closedPage = Number(page);
      if (state.currentWalletData) renderWallet(state.currentWalletData);
    });
  });
}

function rowMessage(cols, message) {
  return `<tr><td colspan="${cols}" class="muted">${message}</td></tr>`;
}

function bindWalletLinks() {
  $$(".wallet-link").forEach((el) => {
    el.classList.add("linkish");
    el.addEventListener("click", (event) => {
      event.stopPropagation();
      loadWallet(el.dataset.wallet);
    });
  });
}

async function loadMonitor() {
  setRoute("monitor");
  syncMonitorControls();
  ensureMonitorImportExport();
  saveWatchlist(getWatchlist());
  renderMonitorList();
}

function ensureMonitorImportExport() {
  if ($("#exportWatchlistBtn")) return;
  const title = $("#monitor-view .panel-title");
  if (!title) return;
  const wrap = document.createElement("div");
  wrap.className = "monitor-actions";
  wrap.innerHTML = `
    <button id="exportWatchlistBtn" class="refresh-btn" type="button">导出</button>
    <button id="importWatchlistBtn" class="refresh-btn" type="button">导入</button>
    <input id="importWatchlistFile" type="file" accept="application/json" hidden />
  `;
  title.appendChild(wrap);
  $("#exportWatchlistBtn").addEventListener("click", exportWatchlist);
  $("#importWatchlistBtn").addEventListener("click", () => $("#importWatchlistFile").click());
  $("#importWatchlistFile").addEventListener("change", importWatchlist);
}

async function renderMonitorList() {
  const list = Object.values(getWatchlist()).sort((a, b) => (b.addedAt || 0) - (a.addedAt || 0));
  const pageSize = 10;
  const pages = Math.max(1, Math.ceil(list.length / pageSize));
  state.monitorPage = Math.min(state.monitorPage, pages);
  const pageRows = list.slice((state.monitorPage - 1) * pageSize, state.monitorPage * pageSize);
  const root = $("#monitorList");
  if (!pageRows.length) {
    root.innerHTML = `<div class="empty-state">暂无监控钱包</div>`;
    $("#monitorPager").innerHTML = "";
    return;
  }
  root.innerHTML = pageRows.map((item) => `<article class="monitor-card" data-monitor-card="${item.wallet}"><div class="muted">加载 ${item.wallet}...</div></article>`).join("");
  renderSimplePager("#monitorPager", state.monitorPage, pages, (page) => {
    state.monitorPage = page;
    renderMonitorList();
  });
  for (const item of pageRows) {
    try {
      const data = await getJson(`/api/wallet?address=${encodeURIComponent(item.wallet)}&period=${state.walletPeriod}`);
      renderMonitorCard(item.wallet, data);
    } catch (err) {
      const el = $(`[data-monitor-card="${item.wallet}"]`);
      if (el) el.innerHTML = `<div class="neg">加载失败：${err.message}</div>`;
    }
  }
}

function renderMonitorCard(wallet, data) {
  const list = getWatchlist();
  const note = walletNote(wallet);
  const summary = data.summary || {};
  const official = data.officialLeaderboard || {};
  const el = $(`[data-monitor-card="${wallet}"]`);
  if (!el) return;
  el.innerHTML = `
    <div class="monitor-head">
      <div>
        <div class="monitor-wallet-line">
          <button class="linkish wallet-link" data-wallet="${wallet}"><strong>${wallet}</strong></button>
          <span class="inline-watch">${watchButton(wallet)}</span>
        </div>
        <div class="note-row">
          <button class="icon-mini" data-note-wallet="${wallet}" title="备注">✎</button>
          <span>${note ? `备注：${note}` : "暂无备注"}</span>
          ${note ? `<button class="icon-mini" data-clear-note="${wallet}" title="删除备注">×</button>` : ""}
        </div>
      </div>
    </div>
    <div class="metrics wallet-metrics compact">
      ${metric(pmPnlLabel(state.walletPeriod), official.pnl == null ? "--" : fmtUsd(official.pnl), clsPnl(official.pnl))}
      ${metric("本地已实现", fmtUsd(summary.adjustedRealizedPnl ?? summary.realizedPnl), clsPnl(summary.adjustedRealizedPnl ?? summary.realizedPnl))}
      ${metric("当前盈亏", fmtUsd(summary.openPnl), clsPnl(summary.openPnl))}
      ${metric("胜率", summary.winRate == null ? "--" : `${fmtNum(summary.winRate, 1)}%`)}
      ${metric("累计买入", fmtUsd(summary.totalBought))}
    </div>
    <table class="nested-table">
      <thead><tr><th>联赛</th><th>总数</th><th>W/L</th><th>胜率</th><th>总投注</th><th>盈亏</th><th>ROI</th></tr></thead>
      <tbody>
        ${(summary.byLeague || []).map((row, idx) => `
          <tr>
            <td><button class="expand-btn" data-monitor-league="${wallet}-${idx}">+</button>${row.league}</td>
            <td>${row.count || 0}</td>
            <td><span class="pos">${row.wins || 0}</span> / <span class="neg">${row.losses || 0}</span></td>
            <td>${row.winRate == null ? "--" : `${fmtNum(row.winRate, 1)}%`}</td>
            <td>${fmtUsd(row.bought)}</td>
            <td class="${clsPnl(row.pnl)} nowrap">${fmtUsd(row.pnl)}</td>
            <td>${row.roi == null ? "--" : `${fmtNum(row.roi, 1)}%`}</td>
          </tr>
          <tr id="monitor-league-${wallet}-${idx}" hidden><td colspan="7">${renderLeagueDetails(row.details || [])}</td></tr>
        `).join("") || rowMessage(7, "暂无联赛统计")}
      </tbody>
    </table>
    ${renderMonitorPositions(data)}
  `;
  const noteRow = el.querySelector(".note-row span");
  if (noteRow) noteRow.textContent = note ? `${state.lang === "zh" ? "备注" : "Note"}：${note}` : (state.lang === "zh" ? "暂无备注" : "No note");
  if (noteRow) {
    noteRow.textContent = note ? `${state.lang === "zh" ? "备注" : "Note"}：${note}` : (state.lang === "zh" ? "暂无备注" : "No note");
    noteRow.classList.toggle("wallet-note", Boolean(note));
  }
  const labels = [pmPnlLabel(state.walletPeriod), t("realizedMetric"), t("openPnl"), t("winRate"), t("totalBought")];
  el.querySelectorAll(".wallet-metrics .metric span").forEach((span, idx) => {
    span.textContent = labels[idx] || span.textContent;
  });
  const headers = state.lang === "zh"
    ? ["联赛", "总数", "W/L", "胜率", "总投注", "盈亏", "ROI"]
    : ["League", "Total", "W/L", "Win Rate", "Total Bet", "P&L", "ROI"];
  el.querySelectorAll(".nested-table thead th").forEach((th, idx) => {
    th.textContent = headers[idx] || th.textContent;
  });
  bindWalletLinks();
  bindWatchButtons();
  bindNoteButtons();
  $$("[data-monitor-league]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const target = $(`#monitor-league-${btn.dataset.monitorLeague}`);
      if (!target) return;
      target.hidden = !target.hidden;
      btn.textContent = target.hidden ? "+" : "-";
    });
  });
}

function renderMonitorPositions(data) {
  const settledRows = []
    .concat((data.resolvedPositions || []).map((pos) => ({ ...pos, _resolvedUnclaimed: true })))
    .concat(data.closed || []);
  const openRows = sortPositions(data.positions || [], "open").slice(0, 10);
  const closedRows = sortPositions(settledRows, "closed").slice(0, 10);
  const openTitle = state.lang === "zh" ? "当前持仓" : "Open Positions";
  const closedTitle = state.lang === "zh" ? "已关闭持仓" : "Closed Positions";
  const noOpen = state.lang === "zh" ? "暂无当前持仓" : "No open positions";
  const noClosed = state.lang === "zh" ? "暂无已关闭持仓" : "No closed positions";
  return `
    <div class="monitor-positions two-col">
      <section class="mini-table">
        <div class="mini-title">${openTitle}</div>
        <table class="nested-table">
          <thead>
            <tr><th>${t("market")}</th><th>${t("outcome")}</th><th>${t("avg")}</th><th>${t("size")}</th><th>${t("value")}</th><th>${t("pnl")}</th></tr>
          </thead>
          <tbody>
            ${openRows.length ? openRows.map((pos) => `
              <tr>
                <td>${pos.title || pos.slug || "--"}</td>
                <td>${pos.outcome || "--"}</td>
                <td>${fmtNum(pos.avgPrice, 4)}</td>
                <td>${fmtNum(pos.size)}</td>
                <td>${fmtUsd(pos.currentValue)}</td>
                <td class="${clsPnl(pos.totalPnl || pos.cashPnl)} nowrap">${fmtUsd(pos.totalPnl || pos.cashPnl)}</td>
              </tr>
            `).join("") : rowMessage(6, noOpen)}
          </tbody>
        </table>
      </section>
      <section class="mini-table">
        <div class="mini-title">${closedTitle}</div>
        <table class="nested-table">
          <thead>
            <tr><th>${t("market")}</th><th>${t("outcome")}</th><th>${t("bought")}</th><th>${t("realized")}</th><th>${t("ended")}</th></tr>
          </thead>
          <tbody>
            ${closedRows.length ? closedRows.map((pos) => {
              const pnl = pos._resolvedUnclaimed ? (pos.cashPnl ?? pos.totalPnl) : pos.realizedPnl;
              return `
                <tr>
                  <td>${pos.title || pos.slug || "--"}</td>
                  <td>${pos.outcome || "--"}</td>
                  <td>${fmtUsd(pos.totalBought)}</td>
                  <td class="${clsPnl(pnl)} nowrap">${fmtUsd(pnl)}</td>
                  <td>${fmtDateTime(positionTime(pos))}</td>
                </tr>
              `;
            }).join("") : rowMessage(5, noClosed)}
          </tbody>
        </table>
      </section>
    </div>
  `;
}

function bindNoteButtons() {
  $$("[data-note-wallet]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const wallet = btn.dataset.noteWallet;
      const list = getNotes();
      const note = prompt("输入钱包备注", list[wallet] || "");
      if (note == null) return;
      list[wallet] = note.trim();
      saveNotes(list);
      renderMonitorList();
    });
  });
  $$("[data-clear-note]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const wallet = btn.dataset.clearNote;
      const list = getNotes();
      delete list[wallet];
      saveNotes(list);
      renderMonitorList();
    });
  });
}

function renderWalletNoteActions(wallet) {
  const normalized = wallet.toLowerCase();
  const note = walletNote(normalized);
  const noteBtn = $("#walletNoteBtn");
  const clearBtn = $("#walletClearNoteBtn");
  const noteText = $("#walletNoteText");
  if (!noteBtn || !clearBtn || !noteText) return;
  noteBtn.hidden = false;
  clearBtn.hidden = !note;
  noteText.textContent = note ? `备注：${note}` : "";
  noteBtn.onclick = () => {
    const list = getNotes();
    const next = prompt("输入钱包备注", note);
    if (next == null) return;
    list[normalized] = next.trim();
    saveNotes(list);
    renderWalletNoteActions(normalized);
  };
  clearBtn.onclick = () => {
    const list = getNotes();
    delete list[normalized];
    saveNotes(list);
    renderWalletNoteActions(normalized);
  };
}

function renderSimplePager(selector, page, pages, onPage) {
  const root = $(selector);
  root.innerHTML = `
    <button ${page <= 1 ? "disabled" : ""} data-monitor-page="${page - 1}">Prev</button>
    <span>${page} / ${pages}</span>
    <button ${page >= pages ? "disabled" : ""} data-monitor-page="${page + 1}">Next</button>
  `;
  root.querySelectorAll("[data-monitor-page]").forEach((btn) => {
    btn.addEventListener("click", () => onPage(Number(btn.dataset.monitorPage)));
  });
}

function exportWatchlist() {
  const payload = { exportedAt: new Date().toISOString(), wallets: getWatchlist(), notes: getNotes() };
  const blob = new Blob([JSON.stringify(payload, null, 2)], { type: "application/json" });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = "polymarket-watchlist-backup.json";
  a.click();
  URL.revokeObjectURL(url);
}

function importWatchlist(event) {
  const file = event.target.files?.[0];
  if (!file) return;
  const reader = new FileReader();
  reader.onload = () => {
    try {
      const payload = JSON.parse(String(reader.result || "{}"));
      const wallets = payload.wallets || payload;
      const notes = payload.notes || {};
      if (!wallets || typeof wallets !== "object") throw new Error("invalid file");
      saveWatchlist(wallets);
      if (notes && typeof notes === "object") saveNotes(notes);
      state.monitorPage = 1;
      renderMonitorList();
    } catch (err) {
      alert("导入失败：" + err.message);
    }
  };
  reader.readAsText(file);
}

function bindTabs() {
  $("#detailTabs").addEventListener("click", (event) => {
    const btn = event.target.closest("button[data-tab]");
    if (!btn) return;
    $$("#detailTabs button").forEach((b) => b.classList.toggle("active", b === btn));
    $("#wallets-tab").hidden = btn.dataset.tab !== "wallets";
    $("#markets-tab").hidden = btn.dataset.tab !== "markets";
    $("#feed-tab").hidden = btn.dataset.tab !== "feed";
  });
}

function toggleLanguage() {
  state.lang = state.lang === "zh" ? "en" : "zh";
  localStorage.setItem("pm-lens-lang", state.lang);
  applyLanguage();
  if (state.route === "events") renderEvents();
  if (state.route === "detail" && state.event) {
    renderEvent(state.event);
    loadFeed();
  }
  if (state.route === "wallet") {
    if (state.walletMode === "profile" && state.currentWalletData) renderWallet(state.currentWalletData);
    else if (state.walletMode === "board") loadWalletBoard();
  }
  if (state.route === "monitor") renderMonitorList();
}

function init() {
  applyLanguage();
  bindTabs();
  $("#languageToggle").addEventListener("click", toggleLanguage);
  $("#walletSort").addEventListener("change", () => {
    state.walletPage = 1;
    loadWalletBoard();
  });
  $("#walletPeriod").addEventListener("change", () => {
    state.walletPeriod = $("#walletPeriod").value;
    state.walletPage = 1;
    if ($("#monitorPeriod")) $("#monitorPeriod").value = state.walletPeriod;
    syncWalletBoardLabels();
    if (state.walletMode === "profile" && state.currentWallet) loadWallet(state.currentWallet);
    else loadWalletBoard();
  });
  $("#leagueSelect").addEventListener("change", (event) => {
    state.league = event.target.value;
    loadEvents();
  });
  $("#kindFilter").addEventListener("click", (event) => {
    const btn = event.target.closest("button[data-kind]");
    if (!btn) return;
    state.kind = btn.dataset.kind;
    state.league = "all";
    $("#leagueSelect").disabled = false;
    $$("#kindFilter button").forEach((b) => b.classList.toggle("active", b === btn));
    renderLeagueOptions();
    loadEvents();
  });
  $("#eventSearch").addEventListener("keydown", (event) => {
    if (event.key === "Enter") loadEvents();
  });
  $("#eventSearchBtn").addEventListener("click", loadEvents);
  $("#refreshBtn").addEventListener("click", loadEvents);
  $("#backBtn").addEventListener("click", loadEvents);
  $("#eventPriceChart").addEventListener("mousemove", handleChartHover);
  $("#eventPriceChart").addEventListener("mouseleave", () => {
    const tooltip = $("#chartTooltip");
    if (tooltip) tooltip.hidden = true;
  });
  $("#walletBtn").addEventListener("click", () => loadWallet());
  $("#walletInput").addEventListener("keydown", (event) => {
    if (event.key === "Enter") loadWallet();
  });
  $$("[data-position-sort]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const [type, key] = btn.dataset.positionSort.split(":");
      const current = state.positionSort[type] || {};
      state.positionSort[type] = { key, dir: current.key === key && current.dir === "desc" ? "asc" : "desc" };
      if (type === "open") state.openPage = 1;
      if (type === "closed") state.closedPage = 1;
      if (state.currentWalletData) renderWallet(state.currentWalletData);
    });
  });
  $$(".nav-tabs a").forEach((a) => {
    a.addEventListener("click", (event) => {
      event.preventDefault();
      if (a.dataset.route === "wallet") loadWalletBoard();
      else if (a.dataset.route === "monitor") loadMonitor();
      else loadEvents();
    });
  });
  loadLeagues().finally(() => {
    const hash = location.hash.replace("#", "");
    if (hash.startsWith("wallet/")) loadWallet(hash.split("/")[1]);
    else if (hash === "wallet") loadWalletBoard();
    else if (hash === "monitor") loadMonitor();
    else loadEvents();
  });
}

init();
