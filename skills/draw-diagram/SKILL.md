---
name: draw-diagram
description: 用 OpenAI gpt-image-2 把自然语言提示词渲染成 PNG/JPEG/WebP 概念图或叙事图。当用户要求把文字描述、配图提示词生成成图像（资本市场叙事图、概念图、插画等）时使用。
---

# draw-diagram：OpenAI gpt-image-2 文生图 skill

通过 OpenAI `gpt-image-2` 把自然语言提示词渲染成图像文件。

> API 形态依据 OpenAI 官方文档：
> https://platform.openai.com/docs/guides/image-generation
> 端点 `POST {base}/images/generations`，响应取 `data[0].b64_json`。

## 适用与不适用

**适用**：叙事型、概念型、插画型等视觉冲击为主、文字较少的图。

**不适用**：架构图、流程图、时序图、关系图等结构化图——文生图文字与结构不可靠，这类图请改用 Mermaid → SVG（结构准确、可改、不花钱）。

## 前置条件

1. 配置 `OPENAI_API_KEY`（写入项目根 `.env` 或 export）。`.env` 不应入库。
2. 可选 `OPENAI_BASE_URL` 指向 OpenAI 兼容端点，留空用官方 `https://api.openai.com/v1`。
3. 需在 OpenAI 控制台完成 [API Organization Verification](https://help.openai.com/en/articles/10910291-api-organization-verification) 才能用 gpt-image-2。
4. 环境变量优先于 `.env`。

脚本零第三方依赖，仅需 `python3`。

## 脚本路径

脚本位于本 skill 目录下的 `generate_image.py`。安装方式不同，路径不同：

- 复制安装（最常见）：`.kilo/skills/draw-diagram/generate_image.py`
- `skills.paths` 引用本仓库：`<repo>/skills/draw-diagram/generate_image.py`

## 工作流

1. 把用户给的画面描述整理成提示词；中文长文本容易乱字，复杂画面建议转英文或中英混排。
2. 运行 `generate_image.py`，`--out` 指定输出路径，提示词经 `--prompt` 或 stdin。
3. 先用 `--quality low` 快速打样，确认方向后再用 `high` 出终稿。
4. 生成后向用户报告路径；不达标则调整提示词或建议改用 Mermaid。

## 命令示例

```bash
python3 .kilo/skills/draw-diagram/generate_image.py \
  --prompt "..." \
  --out images/cover.png \
  --size 1536x1024 --quality high
```

stdin 喂提示词：

```bash
python3 .kilo/skills/draw-diagram/generate_image.py \
  --out images/cover.png --quality low \
  < prompt.txt
```

## 参数（gpt-image-2 官方取值）

| 参数 | 默认 | 说明 |
|---|---|---|
| `--out` | （必填） | 输出路径，目录不存在自动创建 |
| `--prompt` | stdin | 提示词 |
| `--model` | `gpt-image-2` | 也可填 gpt-image-1.5 / gpt-image-1 / gpt-image-1-mini |
| `--size` | `auto` | auto 或 WxH。常用 1024x1024 / 1536x1024(横) / 1024x1536(竖) / 2048x1152(2K横) / 3840x2160(4K横) |
| `--quality` | `auto` | low(最快打样) / medium / high / auto |
| `--format` | `png` | png / jpeg(更快) / webp |
| `--compression` | 无 | 0-100，仅 jpeg/webp |
| `--background` | `auto` | opaque / auto（**gpt-image-2 不支持 transparent**） |
| `--moderation` | `auto` | auto / low |
| `--n` | `1` | 一次生成数量 |

### size 硬约束（脚本会校验）

- 最大边 ≤ 3840px
- 两边均为 16 的倍数
- 长短边比 ≤ 3:1
- 总像素 655,360 ~ 8,294,400

## 注意

- 复杂提示词可能耗时近 2 分钟，超时设为 300s。
- 超过 2560x1440（2K）的输出官方标注为 experimental。
- 文字渲染虽有改善，精确排版仍不可靠。
