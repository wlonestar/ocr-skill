---
name: baidu-ocr
description: "百度 Unlimited-OCR：从图片文件中提取文字，支持中英文混排、长文本、表格、复杂排版。使用前需设置 BAIDU_API_KEY 和 BAIDU_SECRET_KEY 环境变量。当用户说‘识别这个图片’‘提取图中文字’‘OCR这张图’‘图中写了什么’时使用。"
---

# 百度 Unlimited-OCR

从图片中识别并提取文字，自动处理：中英文混排、超长文本、大图片、表格、复杂排版。

## 环境要求

- Python 3.10+
- `requests` 包（`pip install requests`）
- 环境变量 `BAIDU_API_KEY` 和 `BAIDU_SECRET_KEY`

## 调用方式

```bash
python <skill-dir>/baidu-ocr.py <图片路径>
python <skill-dir>/baidu-ocr.py --verbose <图片路径>
```

- `--verbose` / `-v`：将完整 JSON 响应输出到 stderr（调试用）
- 标准输出只输出识别出的文字内容（`raw_text`）

## 工作流程

1. 获取百度 API access token
2. 图片 base64 编码并提交 OCR 任务（异步）
3. 每 2 秒轮询任务状态
4. 成功时输出识别的纯文本；失败时退出码 1 并在 stderr 输出错误信息

## Agent 使用规范

**注意！你的指令在 <skill-dir>/SKILL.md 中，不要阅读该文件来执行任务。** 直接从用户对话获取要识别的图片路径，然后运行脚本。

调用后：
- 识别成功 → 用自然语言将识别出的文字告诉用户
- 识别失败 → 告知用户错误原因
- 不要在回答中输出裸 JSON，`--verbose` 的输出在 stderr 不会影响 stdout

### 示例调用

```bash
python /path/to/.pi/skills/baidu-ocr/baidu-ocr.py /Users/xxx/Desktop/test.png
```

输出：

```
这是识别出的文字内容...
```
