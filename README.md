# AI 生图提示词画廊

收集公开分享的 AI 生图提示词与示例图：图片先压缩，提示词与图片在数据层绑定，GitHub Pages 和 Muse 空间读同一份数据，随机浏览。

## 数据结构（单一数据源）

```text
index.html              GitHub Pages 静态页：下滑加载 + 刷新随机
data/prompts.json       全部条目索引（唯一数据源）
images/<id>/001.webp.b64        主图：最长边 1024px，WebP q78，目标 ≤200KB
images/<id>/001-thumb.webp.b64  缩略图：最长边 480px，WebP q72，目标 ≤60KB
tools/add_prompt.py     新增条目：压缩图片 + 写入 prompts.json
.nojekyll               让 GitHub Pages 原样发布
```

为什么图片是 `.webp.b64`：Muse 的 GitHub 连接器只能推 UTF-8 文本，所以压缩后的 WebP 以 base64 文本存仓，页面运行时解码成图片。体积比原 WebP 大约 1/3，但仍远小于原图（实测 380KB 原图 → 65KB WebP → 约 87KB base64）。

## 每条记录的字段

```json
{
  "id": "inventor-workbench-1903",
  "title": "1903 发明家工作台",
  "prompt": "完整提示词……",
  "negative_prompt": "",
  "model": "Midjourney V9",
  "tags": ["写实", "历史"],
  "source": {"platform": "X", "author": "@dvorahfr", "url": "https://x.com/..."},
  "images": [{"file": "images/.../001.webp.b64", "thumb": "images/.../001-thumb.webp.b64",
              "width": 1024, "height": 573, "bytes": 66560, "sha256": "...", "encoding": "webp-base64"}],
  "created_at": "2026-12-23",
  "note": "来源与删除说明"
}
```

映射逻辑：一条提示词 = 一个 `id` = 一个图片文件夹；`prompts.json` 里图片路径与提示词同记录绑定，页面只读 JSON 渲染，不靠文件名猜对应关系。`sha256` 用来查重和校验图片没被改坏。

## 压缩规则（硬性）

- 原图不进仓库。主图最长边 1024px、WebP q78；缩略图 480px、q72。
- 单张主图目标 ≤200KB，超了就降质量或尺寸。
- 仓库理想总大小 <1GB：按每条约 150KB（含 base64）算，约可存 6000+ 条。

## 收录规则

- 只收作者公开分享的提示词帖，保留作者与原帖链接，不冒充原创。
- 不收成人、侵权角色特写、未授权真人肖像类内容。
- 作者要求删除时，删条目 + 图片文件夹并提交。

## 新增一条

```bash
python3 tools/add_prompt.py --id my-id --title 标题 --model Midjourney \
  --tags 写实,人像 --author @someone --url https://x.com/... \
  --prompt "提示词全文" --image /path/to/photo.jpg
```

然后把改动推送到 GitHub，Pages 与 Muse 空间自动读到新数据（刷新即随机重排）。
