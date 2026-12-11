---
name: mg-caption-writer
description: >-
  Write the TikTok caption, 3–5 hashtags, cover text, and post settings for an
  approved hook block, using the niche vocabulary and objections from a strategy
  brief. Defaults to a manual upload: no Publora, no auto-post. Use when the user
  asks "写文案", "配 caption", "hashtag 怎么选", "write the caption", or has an
  approved hook and a rendered video. Not for the hook itself
  (mg-hook-scripter) or the week plan (mg-content-planner).
---

# Caption Writer (thin adapter)

TikTok is video-only: a caption cannot save a weak hook. This skill writes the
layer around the video — caption, hashtags, cover text, settings — and hands the
user a manual upload checklist. Nothing is posted automatically.

## 🌍 Language rule

Explain in `niche.user_lang`; write the caption in `niche.content_lang`. Keep
source quotes in their original language.

## When to use / not

Use:
- "钩子定了，帮我写 caption"
- "选 5 个 hashtag"
- "这条挂车文案怎么写"
- "write the caption and settings for this video"

Not:
- Hook not approved yet → `mg-hook-scripter`.
- Full script → ask; this is the layer under the video.
- Scheduling / auto-publish → out of scope (manual upload by default).
- Claims the product cannot support → refuse and ask for evidence.

## Input

1. `strategy-brief.json` (path optional; auto-discovers the newest run).
2. The **approved hook block** (spoken / on-screen / visual / goal).
3. The video's real content: what it shows, the result, the product/link if any.
4. Disclosure status: organic / sponsored / affiliate.

## Read the brief

```bash
DECODER=""
for d in "${MONSTERGET_HOME:-$HOME/.monsterget}/skills" "$HOME/.monsterget/skills" ".agents/skills" "skills"; do
  if [ -f "$d/tiktok-trend-decoder/scripts/slice.py" ]; then DECODER="$d/tiktok-trend-decoder"; break; fi
done
[ -n "$DECODER" ] || { echo "tiktok-trend-decoder not installed"; exit 1; }
python3 "$DECODER/scripts/slice.py" --for caption --top 3
```

Use:

| Field | Use |
|---|---|
| `vocabulary[]` | reuse the niche's own words, not synonyms |
| `objections[]` | answer exactly one in the caption |
| `winners[]` | benchmark tone and length; never copy their caption |
| `pitfall` | the claim to avoid |
| `niche.content_lang` | caption language |
| `guardrails` | structure-only, no invented claims, approval required |

## Steps

1. **Pick the caption's job.** One of: add context the video did not say, answer
   one objection, or give the next step. It is never a transcript of the hook.
2. **Write the first line.** It must add information, not repeat the hook. Assume
   the viewer already watched; do not re-explain the video.
3. **Write the body.** 2–4 short lines, spoken rhythm, the niche's vocabulary.
   One concrete detail from the video. No adjective stacking.
4. **Answer one objection** from `objections[]`, briefly and without defensiveness.
5. **Choose 3–5 hashtags**, mixed reach: 1 broad, 2 niche, 1 brand or campaign
   (only if the user has one). No hashtag walls, no unrelated trend tags.
6. **Write cover text**, 3–7 words, different from both the hook and the caption.
7. **Set the settings**: viewer, comments, duet, stitch, commercial disclosure.
8. **Self-check and show the approval card.**

## Hard rules

- **Caption ≤ 2,200 characters.** Shorter is better; aim for 80–200.
- **Do not repeat the hook verbatim.** The caption is the second layer.
- **Use the audience's words**, not marketing synonyms.
- **No invented claims**, prices, results, guarantees, or urgency.
- **No medical / financial / legal advice.** No "guaranteed" outcomes.
- **One CTA**, matching the hook's goal (save / comment / share / follow).
- **Disclose** sponsored or affiliate content in the caption and the setting.
- **Never copy** a competitor's caption or a winner's exact phrasing.
- **Manual upload by default.** Do not claim a post was scheduled or published.
- **Approval before publish.** Show the final text and wait.

## Output template

```markdown
## Caption
```
[first line: adds context or answers one objection]
[2–4 short lines]
[one CTA]
```

## Hashtags（4）
#broad #niche1 #niche2 #brand

## 封面文字
`[3–7 words]`

## 发布设置
- 可见性：公开 / 好友
- 评论：开 / 关
- 合拍：开 / 关
- 拼接：开 / 关
- 商业内容披露：无 / 赞助 / 联盟

## 上传清单
1. 视频已是 mp4（无第三方水印）
2. 封面文字与钩子不同
3. 挂车链接/商品已确认
4. 发布后 30 分钟回第一条评论

## 依据
- 用到的评论区原话：`...`
- 回答的质疑：`...`
- 避开的坑：`...`
```

## Handoff

- Caption approved → manual upload (no auto-post)
- Need a new hook → `mg-hook-scripter`
- Need the week → `mg-content-planner`
- Need fresh vocabulary → re-run `tiktok-trend-decoder`

## Attribution

This adapter is independent. The T1–T10 taxonomy it references belongs to
[sergebulaev/tiktok-skills](https://github.com/sergebulaev/tiktok-skills) (MIT).
No Apify, no Publora, no copied skill text.
