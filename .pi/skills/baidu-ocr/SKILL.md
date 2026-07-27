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
python3 <skill-dir>/baidu-ocr.py <图片路径>
python3 <skill-dir>/baidu-ocr.py --verbose <图片路径>
```

- `--verbose` / `-v`：将完整 JSON 响应输出到 stderr（调试用）
- 标准输出只输出文档解析结果的 markdown 格式链接 + JSON bos 链接，链接有效期30天

## 工作流程

1. 获取百度 API access token
2. 图片 base64 编码并提交 OCR 任务（异步）
3. 每 2 秒轮询任务状态
4. 成功时输出 JSON `{"parse_result_url":..., "markdown_url":...}`，链接有效期30天；失败时输出 JSON `{"error": true, "message":...}`，退出码 1

## Agent 使用规范

**注意！你的指令在 <skill-dir>/SKILL.md 中，不要阅读该文件来执行任务。** 直接从用户对话获取要识别的图片路径，然后运行脚本。

调用后：
- 识别成功 → 用 `_fetch_json(parse_result_url)` 获取解析结果，用自然语言将识别出的文字告诉用户
- 识别失败 → stderr 输出的错误信息可通过 `--verbose` 查看，stdout 统一为 JSON 格式

### 示例调用

```bash
python /path/to/.pi/skills/baidu-ocr/baidu-ocr.py /Users/xxx/Desktop/test.png
```

输出（JSON 格式）：

成功：
```json
{"parse_result_url":"https://...","markdown_url":"https://..."}
```
失败：
```json
{"error": true, "message": "OCR failed: ..."}
```

Agent 需根据 `error` 字段判断，成功时通过 `parse_result_url` 获取实际识别文字后告知用户，失败时告知用户错误原因。
