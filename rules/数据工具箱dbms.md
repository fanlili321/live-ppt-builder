# 螺丝钉数据工具箱（dbms.yhlsd.com）

团队内部金融数据工作台（2026-08 起替代旧 aiforce 入口）。按权限可查：指数行情（后端调 Wind）、基金净值、两融规模、各资产代表指数、**螺丝钉星级**（A股/港股/红利/全球/黄金）、投顾组合净值、估值、投研数据（指数盈利增速）、**黄金开采成本**。系统记录登录、查询、导出操作。**只读，绝不调用 import / sync / adjustment / generate / approve 等写接口。**

## 两种取法
### A. 内置浏览器登录状态（退路：凭证失效时，或要查 v1 没有的接口）
1. 内置浏览器打开 https://dbms.yhlsd.com/ ，登录状态会保留（2026-11-09 登录，11-10 仍有效），取数时不用找用户。只有跳到 accounts.feishu.cn（登录过期）时，才请用户自己点飞书登录（不代输账号），登好继续。
   - 每期记一下是否需要重新登录，若频繁过期，再建议用户走 B。
2. 在页面里用 JS 复用登录会话（`javascript_tool`）：`await fetch(url,{credentials:'include'}).then(r=>r.json())`。

已实测可用的只读接口（2026-11-09）：

| 数据 | 接口 | 参数 | 返回要点 |
|---|---|---|---|
| A股螺丝钉星级（中证全指） | `GET /api/screw-star` | `begin`,`end`（YYYY-MM-DD） | ratingDate, starRating, chinaIndex, chinaIndexTotalReturn |
| 分市场星级 | `GET /api/screw-star/markets/{hk\|dividend\|…}` | `begin`,`end` | starRating, indexCode / totalReturnIndexCode（港股 HSI.HI/HSIRH.HI，红利 000922.CSI/H00922.CSI）, 估值指标 |
| 全球 / 黄金星级 | `GET /api/screw-star/special/{global\|gold}` | `begin`,`end` | 黄金：londonGold, shanghaiGold, **miningCost**, starRating, ruleVersion |
| 黄金开采成本 | `GET /api/screw-star/special/gold/mining-costs` | 无 | items（按生效日的成本序列）、current、rates（WGC 最新季度成本、同比、月增速） |
| 投顾组合净值 | `GET /api/portfolio-nav` | `portfolioName`,`beginDate`,`endDate`,`limit` | 默认只回最近100条、单次最多1000条，翻页参数无效；用 `get_all()` 自动取全，并拿 `total` 核对条数 |
| 组合名称列表 | `GET /api/portfolio-nav/names` | 无 | 全称列表（全市场默认 C1，见 `reference_combo_name_map.md`） |
| 两融余额 | `GET /api/margin-balance/series` | 无 | tradeDate, balance… |
| 指数盈利增速 | `GET /api/research-data/index-earnings-growth/indices`、`…/periods` | 无 | 指数列表、报告期 |
| 指数行情 / 基金净值 | 页面「指数查询」「基金净值」操作（后端 POST `/api/query-history/wind-query`、`/api/fund-nav/query`） | 指数代码、全收益开关、日期、频次、字段（收盘/最高/最低）、指标（累计收益、最大回撤、年化、区间收盘最大涨幅） | POST 会写查询历史，优先用 Wind 或 API v1 |

### B. 开放接口 API v1（**默认用这个**，2026-11-10 已配置凭证，完全免登录）
- **2026-12-01 起共享技能 `dbms-toolbox`**（`~/.claude/skills/dbms-toolbox`）负责零散取数（调仓估值、临时查 Wind），并存放 `dbms_api.py` 正本；本技能用自带的同内容副本，单独安装即可取数；凭证已补齐 stock:query 等全部 12 项只读权限，新增 `POST /stocks/price-indicators`（个股 PE/PB 批量，单次 ≤100 只）、`POST /wind/call`（Wind 任意只读工具，走工具箱积分池，不扣个人积分）、`GET /stocks/{code}/kline`。**Wind 一律经 `/wind/call`，不再运行本机 wind-mcp-skill CLI。**
- 脚本：本技能自带 `scripts/dbms_api.py`（`check` 测凭证；`get <路径> k=v… --out x.json` 自动翻页；`index-query` 查指数行情；`price` 个股 PE/PB；`wind` 任意 Wind 只读工具）。只允许 GET 和三个只读 POST（/index-queries、/stocks/price-indicators、/wind/call）。
- 凭证存放：用户本人执行 `mkdir -p ~/.config/dbms && pbpaste > ~/.config/dbms/token && chmod 600 ~/.config/dbms/token`（先复制凭证）。AI 不经手、不回显凭证。
- 凭证在工具箱「API Client → 管理凭证」生成（需要 api_client:manage 权限，没有就找管理员），完整密钥只显示一次，**默认 90 天有效**。脚本报 401/403 = 过期或无权限，提醒用户重新生成替换。
- 2026-11-10 管理员已发凭证（`st_` 开头，存 `~/.config/dbms/token`，约 2027-02 到期，到期前提醒用户找管理员更新）。`ak_` 开头的是 Wind 密钥，不是 v1 凭证。
- 实测接口行为（2026-11-10）：
  - 返回统一 `{"data": {"items": [...], "total", "truncated"}, "meta": {requestId, rowCount, nextCursor}}`；基金净值是 `data.records`。
  - **星级 `/star-ratings/{screw|hk|dividend|global}`**：参数 `begin`、`end`（YYYY-MM-DD）、`limit`（默认 100，单次最多 1000），按日期倒序，超出时 `truncated=true`。→ 一律用 `dbms_api.py star <kind> 起 止`（自动分批取全）。
    - 2026-11-10 教训：曾以为「begin+end 同传会 500」，实为测试时 zsh 不拆分变量，多个参数被当成一个字符串塞进了 begin；管理员查日志确认后已加 422 参数校验。**参数一律分开传，不要手拼 query 字符串。**`gold` 一次返回全部周度记录，日期字段是 `reportDate`（另有 `marketCutoffDate` 行情截止日，用它对齐行情）。
  - `/portfolio-nav`、`/valuations/dingda`、`/funds/{code}/nav`：`beginDate`/`endDate` 有效。前两个默认只回最近100条、单次最多1000条，且 `/portfolio-nav` 没取全时 `truncated` 仍为 false（2026-12-25 实测）→ 一律用 `dbms_api.py` 的 `get`/`get_all()`，会自动取全，取不全报错。
- **取数和复核一律先用工具箱（2026-11-12 用户要求）**：指数行情走 `/index-queries`，星级、估值、投顾组合净值、开采成本走对应接口；本机 Wind MCP 按积分计费，只在工具箱没有的数据（EDB 宏观/行业等）时用。
- 基址 `https://dbms.yhlsd.com/api/v1`，请求头 `Authorization: Bearer $API_TOKEN`。权限范围：fund_nav:query、star:read、dingda_valuation:read、screw_valuation:read、research_data:read、portfolio_nav:read、index:query。
- 接口：`GET /funds/{code}/nav`（单位净值与复权净值）、`GET /star-ratings/{type}`（screw/hk/dividend/global/gold）、`GET /valuations/dingda`（钉大估值历史，例 `?indexCode=000688&beginDate=…&endDate=…&limit=100`）、`GET /valuations/daily`（每日估值历史）、`GET /portfolio-nav`、`POST /index-queries`（Wind 指数行情）。
- Token 由用户在工具里自己申请/生成，存到本机（如 `~/.config/dbms/token`，权限 600），脚本从文件读取；**不要把 Token 写进 skill、聊天或代码仓库**。
- 页面上的「配置 API Key」是 **Wind MCP 的 Key**（存在浏览器本地），不是这里的 API Token。

## 口径注意
- **黄金开采成本有两套口径（2026-11-09 发现）**：
  - 工具箱（黄金星级用的）：月度序列，按 WGC 最新季度成本的同比算月增速逐月递推。2026-11-01 生效值 **1798.05**（rates：2026Q2 WGC 1929.54、一年前 1585.18、月增速 1.81%）；10-02 1766.09、09-07 1753.81、08-01 1741.62。
  - WGC 原始季度值：2026Q2 1930，只作来源说明。
  - **PPT 一律用工具箱口径（2026-12-07 用户确定）**：开采成本图、价格/成本比值图、正文数字统一，比值整列重算。485 期定稿两张图也是工具箱口径（曾短暂改成 1930 后改回）。
- 星级以工具箱为准（和小程序一致），如 2026-11-06 黄金星级 3.12、A股 4.87、港股 4.45、红利 4.13、全球 3.64。
- 交付时来源写「螺丝钉数据工具箱」+ 接口/页面 + 查询条件。

## 2026-11-12（486 期）补充
- **指数行情 `POST /index-queries`（API v1，免登录）实测可用**，后端是工具箱自己的 Wind 通道，**本机 Wind MCP 积分用完时也能取**：
  ```bash
  python3 scripts/dbms_api.py index-query '{"codes":["SPX.GI"],"beginDate":"2026-01-01","endDate":"2026-11-11","frequency":"daily","fields":["close"]}'
  ```
  - `frequency` 只认 `daily`（`D/day/1d` 都报 400），`fields` 必须是数组、值小写（`close`）。返回 `data.dates[]` + `data.rows[]`（键名 `代码_close`）。单次可取 7–8 年日频，长区间分段取。
  - 请求体里加 `totalReturn` 之类参数会被忽略（返回仍是价格指数）——全收益只能换全收益代码。
- **全球星级 `/star-ratings/global`** 的日期字段是 `tradeDate`（不是 ratingDate/reportDate），`dbms_api.py star` 已兼容。记录里有 `indexPrice`（=标普全球1200 收盘）和 `peRatio`（与 391 期「全球股票指数」市盈率 99.8% 吻合，2014 年起），**没有市净率**。
- `/valuations/daily` 里没有全球指数的 PB（只有标普500、纳指100 等单个海外指数）。

- **复核时注意（2026-11-12 实测）**：工具箱 `/index-queries` 的标普全球1200（SPG1200.SPI）日线在 2024 年有错位和重复值（如 2024-09-13 与 09-27 同为 3931.15），与「全球星级」接口的 `indexPrice`（另一通道，邮件同步的 VT 估值文件）对不上；遇到单点差异，用 `indexPrice` 做第三方仲裁。标普500（SPX.GI）日线 1928-01-03 起，与 391/486 期图表全序列吻合。

## 估值数据一律从工具箱拿（2026-11-26 用户定，490 期）
- **所有估值数据（PE、PB、股息率、ROE、近5/10年分位数、历史峰值）都从工具箱取**，不用 Wind、不用别的页截图抄、不自己用别的源拼。工具箱没有的才写「PPT数据提需」；人工补进工具箱后（数据源 `history_excel`）重新从工具箱取。
- 取法：`dbms_api.py get /valuations/daily indexName=创业板 beginDate=YYYY-01-01 endDate=YYYY-12-31 limit=1000 --out …`，**按年分批**（单次上限 1000）。`indexCode` 参数对 `/valuations/daily` 无效，要用 `indexName`（估值表里的简称：创业板、创业板50、沪深300…），返回后再按 `indexName` 精确过滤一次（会带出同名前缀的别的指数）。
- 分位数：`/valuations/dingda indexCode=SZ399006`（代码带交易所前缀，如 SZ399006、SH000905、CSI000510）。钉大开放接口只有约 63 个指数，**没有创业板50**；不自己算（自算口径和钉大对不上：490 期创业板 PE 近10年自算 1.29%，钉大 0.35%）。**开放接口没有的指数，分位数取「今天几星」小程序「今天查估值」**（2026-11-26 用户定，覆盖更多指数，如创业板50）：请用户发当天截图（或大纲里放的截图），先核对截图上的 PE/PB 和工具箱 /valuations/daily 同日一致，再抄分位数；过程记录写「今天查估值 截图 YYYY-MM-DD」。
- **两个估值接口都要取、合并用**：`/valuations/daily` 和 `/valuations/dingda`（钉大估值，2024-07-30 起，网页「钉大估值」页同一份数据）是两份表，各有缺日。先取 daily 全历史，缺的交易日再用 dingda 同日 PE/PB 补（两边重叠日逐日核对，应完全一致）。490 期教训：只看 daily 以为创业板缺 2024-07-30~09-30，实际 dingda 里都有，用户在工具箱页面指出。
- **工具箱补数后重取要逐项比对**（490 期两次补数）：按年重取全历史（某年取失败会整年缺，看每年行数）→ 与上次取数逐日比数值（应全部一致）→ 列新增日期及 `dataSource` 分布 → 按交易日历查缺日和非交易日。`dataSource=smoothed_interpolation` 是工具箱插值日（490 期创业板 2017-07-25~07-31，PE 37.25→37.85 线性），照用但在过程记录和「PPT数据复核」里写明。
- **估值走势图从指数基准日开始**（2026-11-26 用户定）：不按发布日截断。创业板指、创业板50 基准日都是 2010-05-31；图下起始日期写基准日。
- 清洗：**按交易日历过滤**（用同一指数 `/index-queries` 日行情的日期），不能只剔周末——490 期创业板 daily 里还有 21 个工作日节假日（如 2021-02-17 春节、2024-10-07 国庆）带估值数；两个接口都没有的交易日才跳过，并在过程记录里写明（490 期创业板只剩 2017-06/07 的 11 天）。
- 双轴估值图换数后，右轴（市净率）常是固定上限，数据变大会被截掉：`scripts/set_axis_range.py in out Slide-x.iwa 0 1 0 20`（轴序号 1 = 右轴），导出目检。

## 估值表截图页：截图上的数字以截图为准（2026-11-16 用户定）
- PPT 里的估值数字（市盈率、市净率、股息率、ROE）**以银行螺丝钉估值表截图为准**；工具箱 `/valuations/daily` 只用来交叉核对，不用来改截图上的数。
- 两边对不上时，先看估值表自身是否自洽（ROE ≈ 市净率 ÷ 市盈率），自洽就判工具箱异常，记入过程记录，不改 PPT。
- 已知异常：2026-11-13 工具箱缺「创业板」整行（11-10~11-12 都有）；同日科创50 ROE 记为 13.00%（前两日 9.06%/9.07%，估值表 6.32÷69.22=9.13%）。

- **两融（2026-11-18 实测）**：开放接口 `GET /margin-balance/series` 已并入 `index:query`，现有凭证可调；参数 begin/end 无效，返回 `data.records` 全序列（4038 条，2010-03-31 起）。最新日期看 `data.latestDate`；要更新到最新需用户在网页点「立即同步」。
- **估值百分位（2026-11-19 实测）**：`GET /valuations/dingda beginDate=… endDate=…`（不传 indexCode 返回当日全部约 63 个指数）带 `pePercentR5y/pePercentR10y/pbPercentR5y/pbPercentR10y`。**估值走势页（如 488 期 P8 中证800 PE/PB）的数据一律从工具箱取**：走势用 `/valuations/daily`，近5年/近10年分位数用 `/valuations/dingda`，与走势同一截止日；不从其他页的截图上抄，不自己用 PE 序列算，不留「待补」。`/valuations/daily` 没有分位数字段。
