[English](README.md) | [日本語](README.ja.md) | [简体中文](README.zh-CN.md)

# 零基础通关！高中生日商簿记2级 完全自学教材与习题集

一套离线可用的日语 HTML 自学门户与 A4 纵横混排 PDF 构建系统，专为零簿记基础（未取得3级证书）的学习者体系化备考日本商工会议所簿记检定2级（同时支持 CBT 机考与统一笔试）而设计。

## 主要功能

- **全25章＋别册4册的渐进式课程体系**：涵盖学习指南（Part 0）、簿记3级基础（Part 1：共6章）、2级商业簿记（Part 2〜3：共10章）、2级工业簿记（Part 4〜5：共8章），并附带高频分录100题特训、会计科目辞典与公式速查表以及2套全真模拟试卷（Workbook：共4册）。
- **五要素配色与黑白打印兼容设计**：所有会计科目均附带 `[資]`（资产）、`[負]`（负债）、`[純]`（净资产）、`[収]`（收益）、`[費]`（费用）文字徽标，无论在彩色屏幕还是黑白打印纸面上都能清晰辨识。
- **丰富的 SVG 图解与12种标准会计组件**：内置分录卡片、T型账户、8栏精算表、财务报表（资产负债表、损益表、制造费用报告书、股东权益变动表）、合并精算表、综合成本计算2×2方框图、工业簿记账户流转图、施拉特差异分析图、时间轴图与 CVP 本量利图。
- **浏览器交互式自学辅助**：提供课后练习解析的单题／全部展开折叠按钮，以及基于浏览器 `localStorage` 的学习进度追踪器（实时显示总体与各部分完成率）。
- **A4 纵横混排 PDF 构建与自动化质量校验流水线**：借助 Headless Chrome/Edge 与 PyMuPDF，可将普通页面按 A4 纵向、超宽报表自动切换为 A4 横向输出单册 PDF 及带层级书签（TOC）与统一页码页脚的合订本 PDF，并通过 Python 脚本自动校验借贷平衡与打印越界问题。

## 运行环境与前置条件

- **仅在浏览器中阅读与学习 HTML 版时**
  - 现代 Web 浏览器（Google Chrome、Microsoft Edge、Firefox、Safari 等）
  - 无需互联网连接或本地 Web 服务器（可直接双击打开 `index.html` 使用）
- **运行 PDF 构建与自动化校验脚本时**
  - Python 3.10 及以上版本
  - Python 依赖包：`pymupdf`、`beautifulsoup4`
  - Google Chrome 或 Microsoft Edge（用于无头模式渲染生成 PDF）

## 安装与使用方法

### 1. 在浏览器中开始学习

直接使用 Web 浏览器打开仓库根目录下的 `index.html`。即可从目录门户进入各章节或别册，使用解析折叠开关与进度清单开展学习。

### 2. 构建单册 PDF 与完整合订本 PDF

安装 Python 依赖包后运行 `scripts/build_pdfs.py`，即可在 `pdf/` 目录下生成30份单册 PDF（`pdf/individual/*.pdf`）以及完整合订本 PDF（`pdf/日商簿記2級_完全独学テキスト_合本版.pdf`）。

```powershell
pip install pymupdf beautifulsoup4

# 在临时目录中使用组件示例页对 PDF 构建流水线进行自检
python scripts/build_pdfs.py --test-showcase

# 构建全部单册 PDF 与完整合订本 PDF
python scripts/build_pdfs.py
```

### 3. 自动校验会计逻辑、HTML 结构与打印排版

修改教材内容或样式后，可运行以下校验脚本，确认全部分录借贷平衡、无已废除考纲词汇混入、无本地死链且 PDF 排版无越界裁切。

```powershell
# 校验分录借贷平衡、已结账 T 型账户合计、现行考纲合规性与模拟卷分值比例
python scripts/verify_accounting.py

# 快速校验 HTML 结构与本地相对链接（跳过 Chrome 渲染）
python scripts/verify_html_print.py --skip-chrome

# 完整校验（包含 Headless Chrome A4 纵横尺寸、页面边界越界与分页隔离检查）
python scripts/verify_html_print.py
```

## 配置与数据存储

- **API 密钥与环境变量**：本项目不进行任何外部 API 通信，无需配置 API 密钥或 `.env` 文件。
- **浏览器本地存储（`localStorage`）**：学习完成勾选状态仅保存在当前浏览器的 `boki2_textbook_progress_v1` 键下，不会发送至任何外部服务器（可随时点击门户页面的重置按钮清空）。
- **PDF 构建命令行参数**：`scripts/build_pdfs.py` 支持 `--workers <并发数>`（默认 `4`）、`--out-dir <输出目录>` 以及 `--allow-partial`（允许仅对已存在的章节进行部分构建）。

## 目录结构与相关文档

- `AGENTS.md`：项目目录地图、绝对约束规则与编码／编写规范
- `docs/SPEC.md`：已实现功能、课程结构与流水线脚本的事实规格说明
- `docs/DECISIONS.md`：架构决策记录、排除范围（Non-Goals）与技术债务待办清单
- `docs/VERIFY.md`：变更后的冒烟测试清单与自动化校验步骤
- `specs/design-system-spec.md` / `specs/curriculum-master.json`：教材设计系统规范与课程／会计科目主数据

## 注意事项与限制

- `pdf/` 目录作为构建产物已通过 `.gitignore` 排除在 Git 版本控制之外。新克隆仓库后若需通过 `index.html` 打开 PDF 链接，请先运行 `python scripts/build_pdfs.py` 生成 PDF 文件。
- 从浏览器直接打印（`Ctrl+P`）时，请在打印设置中勾选“背景图形”，以确保五要素配色与图表清晰输出；打印模式下所有隐藏的解析内容会自动全部展开。
- 课程内容严格遵循现行日商簿记2级・3级出题范围（包含收入确认准则、税效果会计、租赁会计、合并会计等），已主动剔除旧考纲废除考点（特殊商品买卖、传票会计、大陆式决算法等）。
- 学习进度保存在当前浏览器配置文件的 `localStorage` 中，不会跨设备或跨浏览器自动同步。
