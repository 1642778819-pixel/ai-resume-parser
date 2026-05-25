<!--
<link rel="preload" href="#quick-start" as="document">
<link rel="preload" href="#usage-guide" as="document">
<link rel="preload" href="#how-it-works" as="document">
<link rel="preload" href="#project-structure" as="document">
-->
# AI 简历自动解析与填写系统

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-green.svg)](https://www.python.org/)
[![Chrome Extension](https://img.shields.io/badge/Chrome-Extension-orange.svg)](#browser-extension)

**上传简历 → AI 智能解析 → 一键自动填写到任意招聘网站。**

核心功能：
- **简历解析**：上传 PDF / Word / TXT 简历，调用 DeepSeek 大模型提取结构化信息
- **浏览器扩展**：Chrome/Edge 扩展，可在任意公司招聘网站上一键自动填表
- **STAR 润色**：AI 自动对工作经历进行 STAR 法则润色，让简历更专业
- **智能匹配**：内置 50+ 中英文关键词映射，自动识别任意网页上的表单字段

## 目录

- [快速开始](#quick-start)
- [使用教程](#usage-guide)
- [工作原理](#how-it-works)
- [项目结构](#project-structure)
- [API 文档](#api-documentation)
- [常见问题](#faq)

---

## <a id="quick-start"></a>快速开始

### 1. 环境要求

- Python 3.10+
- Chrome 或 Edge 浏览器（最新版）
- DeepSeek API Key（[免费注册获取](https://platform.deepseek.com/api_keys)）

### 2. 下载项目

```bash
git clone https://github.com/your-username/ai-resume-parser.git
cd ai-resume-parser
```

### 3. 配置后端

```bash
# 创建虚拟环境
python -m venv venv

# 激活虚拟环境
# Windows:
venv\Scripts\activate
# macOS / Linux:
source venv/bin/activate

# 安装依赖
pip install -r requirements.txt

# 配置 API Key
cp .env.example .env
# 编辑 .env 文件，将 your_api_key_here 替换为你的 DeepSeek API Key
```

`.env` 文件内容：
```env
DEEPSEEK_API_KEY=sk-xxxxxxxxxxxxxxxxxxxxxxxx
DEEPSEEK_BASE_URL=https://api.deepseek.com/v1
DEEPSEEK_MODEL=deepseek-chat
```

### 4. 启动后端

```bash
python main.py
```

看到以下输出说明启动成功：
```
INFO:     Uvicorn running on http://127.0.0.1:8000
```

### 5. 安装浏览器扩展

1. 打开 Chrome，地址栏输入 `chrome://extensions/` 回车
2. 打开右上角 **"开发者模式"** 开关
3. 点击 **"加载已解压的扩展程序"**
4. 选择项目中的 `extension/` 目录（即包含 `manifest.json` 的那个文件夹）
5. 扩展图标会出现在浏览器右上角工具栏

---

## <a id="usage-guide"></a>使用教程

### 方式一：在自己的 Demo 页面测试（验证后端可用）

1. 打开浏览器访问 `http://127.0.0.1:8000`
2. 左侧上传简历文件 → 点击"开始解析"
3. 右侧表单自动填充 ← 验证后端解析功能正常

### 方式二：在模拟招聘网站测试（验证扩展可用）

1. 打开浏览器访问 `http://127.0.0.1:8000/static/test-company.html`
2. 点击浏览器右上角 **扩展图标**，弹出上传窗口
3. 拖拽或点击上传简历文件 → 点击「**上传并解析**」
4. 看到解析摘要后，点击「**填充到当前页面**」
5. 观察测试页面上的表单字段自动填入并 **绿色高亮闪烁**

> 也可以直接点击测试页面右下角的浮动按钮「🤖 AI填表」一键填充。

### 方式三：在真实招聘网站使用

1. 打开任意招聘网站（Boss 直聘、猎聘、拉勾、公司官网投递页等）
2. 点击扩展图标 → 上传简历 → 点击「填充到当前页面」
3. 扩展会自动检测页面上的表单字段并智能填入

### 支持的文件格式

| 格式 | 说明 |
|------|------|
| `.pdf` | PDF 简历（文本型，扫描版需 OCR 效果不佳） |
| `.docx` | Word 文档 |
| `.txt` | 纯文本简历 |

---

## <a id="how-it-works"></a>工作原理

### 整体架构

```
┌──────────────┐     ┌──────────────────┐     ┌─────────────┐
│  浏览器扩展   │────▶│  FastAPI 后端     │────▶│  DeepSeek   │
│  (Chrome)    │◀────│  localhost:8000   │◀────│  大模型      │
└──────────────┘     └──────────────────┘     └─────────────┘
       │                       │
       ▼                       ▼
┌──────────────┐     ┌──────────────────┐
│  任意招聘网站  │     │  PDF / DOCX / TXT │
│  自动填表     │     │  文件解析         │
└──────────────┘     └──────────────────┘
```

### 数据流（5 步）

```
1. 用户上传简历文件
        │
2. 后端提取纯文本 (pdfplumber / python-docx)
        │
3. 发送文本到 DeepSeek 大模型
        │  ┌─ System Prompt: 专业猎头角色 + JSON Schema 约束
        │  └─ response_format: json_object (严格 JSON 模式)
        │
4. 返回结构化 JSON
        │  {
        │    "basic_info": { name, phone, email, job_intention },
        │    "education": [{ school, degree, date, major }],
        │    "work_experience": [{ company, position, date, achievements }],
        │    "skills": ["Python", "FastAPI", ...]
        │  }
        │
5. Chrome 扩展收到 JSON → 智能匹配 → 填入页面表单
```

### 智能字段匹配引擎

扩展的 `field-mapping.js` 包含 **50+ 关键词**的映射表：

| 简历字段 | 网页常见 label / placeholder / name |
|---------|----------------------------------|
| 姓名 | 姓名 / 名字 / name / fullname / your_name |
| 电话 | 手机号 / 联系电话 / phone / mobile / tel |
| 邮箱 | 电子邮箱 / email / mail / e-mail |
| 学校 | 毕业院校 / school / university / institution |
| 学历 | 最高学历 / degree / education_level |
| 公司 | 工作单位 / company / employer / organization |
| 技能 | 专业技能 / 技术栈 / skills / tech_stack |

匹配策略：
1. 扫描页面所有 `input` / `textarea` / `select`
2. 提取每个元素的 `label` / `placeholder` / `name` / `id` / `aria-label`
3. 与映射表做**包含匹配**（关键词越长置信度越高）
4. 填入值并触发 `input` + `change` 事件（兼容 React / Vue / Angular）

---

## <a id="project-structure"></a>项目结构

```
ai-resume-parser/
├── main.py                      # FastAPI 应用入口
├── requirements.txt             # Python 依赖
├── .env.example                 # 环境变量模板（可提交）
├── .env                         # 实际配置（已 gitignore）
├── .gitignore
├── LICENSE                      # MIT
├── README.md
│
├── utils/
│   ├── __init__.py
│   └── document_parser.py       # PDF / DOCX / TXT 文本提取
│
├── services/
│   ├── __init__.py
│   └── llm_service.py           # DeepSeek API 调用 + Prompt 设计
│
├── static/
│   ├── index.html               # Demo 页面（上传 + 填表预览）
│   └── test-company.html        # 模拟招聘网站测试页
│
├── extension/                   # Chrome 浏览器扩展
│   ├── manifest.json            # Manifest V3
│   ├── popup.html               # 扩展弹窗界面
│   ├── popup.js                 # 弹窗逻辑（上传 + 触发填表）
│   ├── content.js               # 内容脚本（注入浮动按钮 + 自动填表）
│   ├── field-mapping.js         # 字段匹配引擎（50+ 关键词映射）
│   └── icon*.png                # 扩展图标
│
└── uploads/                     # 上传文件暂存目录
    └── .gitkeep
```

---

## <a id="api-documentation"></a>API 文档

启动后端后，访问 `http://127.0.0.1:8000/docs` 查看 Swagger 交互式文档。

### `POST /api/upload_resume`

上传简历文件，返回结构化 JSON。

**请求**：`multipart/form-data`

| 参数 | 类型 | 说明 |
|------|------|------|
| `file` | file | 简历文件（.pdf / .docx / .txt） |

**成功响应** `200`：

```json
{
  "basic_info": {
    "name": "张三",
    "phone": "13800138000",
    "email": "zhangsan@example.com",
    "job_intention": "高级Python开发工程师"
  },
  "education": [{
    "school": "北京大学",
    "degree": "硕士",
    "start_date": "2018-09",
    "end_date": "2021-06",
    "major": "计算机科学与技术"
  }],
  "work_experience": [{
    "company": "字节跳动",
    "position": "后端开发工程师",
    "start_date": "2021-07",
    "end_date": "2024-01",
    "achievements": [
      "负责用户增长中台的后端架构设计与开发，在日均请求量5000万+的高并发场景下..."
    ]
  }],
  "skills": ["Python", "FastAPI", "MySQL", "Redis", "Docker"]
}
```

**错误响应**：

| 状态码 | 说明 |
|--------|------|
| `400` | 文件格式不支持 / 文件为空 |
| `500` | 解析失败 / AI 调用失败 |

---

## <a id="faq"></a>常见问题

<details>
<summary><strong>Q: 扩展提示"无法连接后端服务"？</strong></summary>

确保后端正在运行：
```bash
python main.py
```
然后确认 `http://127.0.0.1:8000/docs` 可以正常访问。
</details>

<details>
<summary><strong>Q: 清单文件获取失败 / Failed to load manifest？</strong></summary>

1. 确认选择的是 `extension/` 目录（包含 `manifest.json`），而非项目根目录
2. 确认 Chrome 已开启"开发者模式"
3. 确认 `extension/` 目录中所有文件完整（6 个文件）
</details>

<details>
<summary><strong>Q: 可以换成其他模型吗（如 OpenAI / GLM）？</strong></summary>

可以。编辑 `services/llm_service.py`，修改 `base_url` 和 `model` 参数即可。只要是兼容 OpenAI SDK 的接口都支持。
</details>

<details>
<summary><strong>Q: 某些网站的表单字段填不进去？</strong></summary>

可能原因：
1. 该网站使用了 `iframe` 嵌套表单（扩展默认只注入顶层页面）
2. 字段 label 使用了非常规命名

欢迎提 Issue 附上网站 URL，可以补充关键词映射。
</details>

<details>
<summary><strong>Q: 上传的简历文件会保存吗？</strong></summary>

文件临时保存在 `uploads/` 目录。每次上传会覆盖同名文件。该目录已在 `.gitignore` 中排除。
</details>

---

## 技术栈

| 层 | 技术 |
|---|------|
| 后端框架 | FastAPI + Uvicorn |
| 文件解析 | pdfplumber + python-docx |
| AI 模型 | DeepSeek-V4（OpenAI 兼容接口） |
| 浏览器扩展 | Chrome Extension Manifest V3 |
| 前端 | 原生 HTML + Vanilla JS + CSS |

## License

MIT © 2025
