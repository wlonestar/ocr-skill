# OCR skill — 百度 Unlimited-OCR

从图片中提取文字，借助百度 Unlimited-OCR API 实现中英文混排、表格、复杂排版等场景的识别。

## 功能特点

- **高识别率**：基于百度 OCR，支持中英文混排、超长文本、大图片、表格、复杂排版
- **异步任务**：图片提交后自动轮询，直到获取识别结果
- **轻量无依赖**（除 `requests` 外无第三方 ML 库）
- **即拿即用**：设置两个环境变量即可运行

## 环境要求

- Python 3.10+
- 依赖：`requests`

## 快速开始

### 1. 安装依赖

```bash
pip install requests
```

或使用虚拟环境：

```bash
python -m venv .venv
source .venv/bin/activate
pip install requests
```

### 2. 获取百度 API 密钥

前往 [百度 AI 开放平台](https://console.bce.baidu.com/ai/#/ai/ocr/overview/index) 创建应用，获取 **API Key** 和 **Secret Key**。

### 3. 设置环境变量

```bash
export BAIDU_API_KEY="你的API Key"
export BAIDU_SECRET_KEY="你的Secret Key"
```

建议写入 shell 配置文件（`~/.zshrc` / `~/.bashrc`）或 `.env` 文件。

### 4. 运行

```bash
python baidu-ocr.py <图片路径>
```

默认脚本中硬编码了 `~/Desktop/ocr-test.png`，建议通过命令行参数指定图片：

```bash
python baidu-ocr.py /path/to/image.png
```

如需查看完整 JSON 响应（调试用），可加 `--verbose` / `-v` 参数：

```bash
python baidu-ocr.py --verbose /path/to/image.png
```

## 使用方法

### 基本用法

```python
from pathlib import Path
from baidu_ocr import unlimited_ocr

text = unlimited_ocr("/path/to/image.png")
print(text)
```

### 命令行

```bash
python baidu-ocr.py ~/Desktop/screenshot.png
```

## 输出说明

- **标准输出**：识别出的文字内容（`raw_text`）
- **Stderr**（`--verbose` 时）：完整的 API JSON 响应，用于调试

## 文件结构

```
.
├── baidu-ocr.py        # 主脚本：OCR 识别逻辑
├── README.md           # 本文件
├── .gitignore          # 忽略虚拟环境等
└── .pi/                # pi 智能体技能定义（仅供 pi 使用）
    └── skills/
        └── baidu-ocr/
            └── SKILL.md
```

## 工作原理

1. 使用 API Key / Secret Key 获取百度 OAuth 2.0 access token
2. 将图片 base64 编码，提交异步 OCR 任务
3. 每 2 秒轮询任务状态，直至返回 `success` 或 `failed`
4. 输出识别文字

## 注意事项

- 图片文件不宜过大（建议 < 10MB），百度 API 有请求体大小限制
- 异步任务最长可能耗时数十秒，请耐心等待
- API 调用有免费额度，超出后需付费，详见[百度 OCR 定价](https://ai.baidu.com/ai-doc/OCR/Ek3h9xcq7)

## License

MIT
