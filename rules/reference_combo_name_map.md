---
name: reference-combo-name-map
description: 投顾组合简称→全称映射表 + 默认导出组合清单 + 导出必须全分页取数规则。从dbms.yhlsd.com取组合净值时用
metadata: 
  node_type: memory
  type: reference
  originSessionId: 0916e9f5-463b-48e5-94e4-b00430082a93
---

从 https://dbms.yhlsd.com/ 取投顾组合净值时的两条长期规则（用户2026-06确认，2026-08已从旧的「螺丝钉数据工具箱」aiforce入口切换到dbms.yhlsd.com，配合 [[feedback_ppt453_chart_rules]]）：

## 1. 简称 → 全称 自动对应（用户只说简称，我自动映射）
默认要导出的就是下面这几个（用户截图红框）：

| 简称 | 全称（选这个组合） |
|---|---|
| 主动优选 | 螺丝钉金钉宝主动优选C |
| 中证全指全市场 / 全市场 | 螺丝钉金钉宝全市场指数**C1** |
| 全球组合 / 全球 | 螺丝钉金钉宝全球指数C |
| 指数增强 | 螺丝钉金钉宝指数增强C |
| 365天 | 螺丝钉银钉宝365天C |
| 90天 | 螺丝钉银钉宝90天C |
| 月薪宝 | 螺丝钉银钉宝月薪宝C |

例：用户说"画主动优选组合的走势图" → 自动取「螺丝钉金钉宝主动优选C」再导出/作图。
⚠️注意区分：全市场默认是 **C1**，下拉里还有"全市场指数C"(不带1)是另一个组合，别选错。（456期P13之前误用了不带1的C，需向用户确认改成C1）

## 2. 必须取全规定区间的数据，不能只拿最近100条
设好规定的起止日期（`beginDate`/`endDate`），用本技能自带脚本直接取，不用登录浏览器：`python3 scripts/dbms_api.py get /portfolio-nav portfolioName=组合全称 beginDate=YYYY-MM-DD endDate=YYYY-MM-DD`（Python 里用 `get_all("/portfolio-nav", {...})`）。接口默认只回最近100条、单次最多1000条，`page`/`pageSize` 无效；脚本会自动取全，取不全会报错。取完核对首尾日期和条数（与返回的 `total` 一致）再作图。

接口说明见 [[数据工具箱dbms]]。
