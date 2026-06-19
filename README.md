# kilo-skill-draw-diagram

一个 [Kilo](https://kilo.ai) / opencode 的 skill，用 **OpenAI `gpt-image-2`** 把自然语言提示词渲染成图像（PNG / JPEG / WebP）。

零第三方依赖，仅需 `python3`。真正的出图由 skill 目录下的 `generate_image.py` 调用 OpenAI Image API 完成。

> API 形态依据 OpenAI 官方文档：<https://platform.openai.com/docs/guides/image-generation>

## 适用 / 不适用

- 适用：叙事型、概念型、插画型等视觉冲击为主、文字较少的图（如资本市场故事图、产品概念图）。
- 不适用：架构图、流程图、时序图、关系图等结构化图——文生图的文字与结构不可靠，这类请改用 Mermaid → SVG。

## 安装

### 方式一：复制到项目（最常见）

把 `skills/draw-diagram/` 整个目录复制到你项目的 `.kilo/skills/` 下：

```bash
git clone https://github.com/zji996/kilo-skill-draw-diagram.git /tmp/dd
cp -r /tmp/dd/skills/draw-diagram .kilo/skills/
```

### 方式二：通过 kilo.json 引用

在项目的 `kilo.json`（或全局 `~/.config/kilo/kilo.json`）里：

```jsonc
{
  "skills": {
    "paths": ["./kilo-skill-draw-diagram"]
  }
}
```

加载约定为 `skills/<name>/SKILL.md`，本仓库结构与之匹配。

## 配置

1. 配置 `OPENAI_API_KEY`：写入项目根 `.env`（不入库）或 export 到环境。
   ```bash
   cp .env.example .env   # 然后填入真实 key
   ```
2. 可选 `OPENAI_BASE_URL`：指向 OpenAI 兼容端点，留空用官方 `https://api.openai.com/v1`。
3. 使用 `gpt-image-2` 前需在 OpenAI 控制台完成 [API Organization Verification](https://help.openai.com/en/articles/10910291-api-organization-verification)。
4. 环境变量优先于 `.env`。

## 用法

```bash
python3 .kilo/skills/draw-diagram/generate_image.py \
  --prompt "A wide cinematic shot of smart farm machinery ..." \
  --out images/cover.png \
  --size 1536x1024 --quality high
```

提示词也可经 stdin 传入；先用 `--quality low` 打样更省时省钱。

### 主要参数

| 参数 | 默认 | 说明 |
|---|---|---|
| `--out` | （必填） | 输出路径 |
| `--prompt` | stdin | 提示词 |
| `--model` | `gpt-image-2` | gpt-image-2 / 1.5 / 1 / 1-mini |
| `--size` | `auto` | WxH，如 1536x1024；须满足官方约束 |
| `--quality` | `auto` | low / medium / high / auto |
| `--format` | `png` | png / jpeg / webp |
| `--compression` | 无 | 0-100，仅 jpeg/webp |
| `--background` | `auto` | opaque / auto（gpt-image-2 不支持 transparent） |
| `--moderation` | `auto` | auto / low |
| `--n` | `1` | 生成数量 |

完整约束与注意见 [`SKILL.md`](./skills/draw-diagram/SKILL.md)。

## License

MIT
