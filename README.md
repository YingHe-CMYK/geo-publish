# GEO Publish

一个可安装的 Codex Skill，用于把真实用户问题做成有来源的网页，并测量 ChatGPT、Perplexity 等平台能否认对品牌、找到官网、准确引用文章。

## 能力与交付物

|环节|实际产物和执行方式|
|---|---|
|设计实验|按项目配置品牌词、无品牌问题、对照题、平台和重复次数。Python 生成发布前后两阶段的 CSV 采集表。|
|实测与留证|Codex 通过可用的浏览器在新会话原样提问，记录回答、来源网址、时间和设置。需要登录时交还用户，受阻项单独登记。|
|撰写内容|按主张核对原始出处、披露日期和口径，交付文章与证据记录。遵循项目允许公开的范围。|
|上线验收|Codex 在项目已有构建和部署环境里，按授权发布并检查生产 HTML、栏目入口、正文、canonical 和来源链接。需要相应项目访问权限。|
|引用归因|复核者确认目标链接支持回答中的具体主张后，评分脚本校验记录，并按平台、意图和阶段汇总。品牌识别与官网判断记入复核备注。|
|复测与恢复|在实验目录保存配置、回答和发布版本，从未完成阶段继续。支持多日复测计划，实际执行需要再次调用或接入已有调度器。|

## 安装

需要 Git、Python 3，以及支持本地 Skill 的 Codex。私有仓库需要先取得 GitHub 读取权限。在终端运行：

```sh
gh repo clone YingHe-CMYK/geo-publish "${CODEX_HOME:-$HOME/.codex}/skills/geo-publish"
```

然后在目标项目的新会话中输入：

> 使用 $geo-publish 测试用户搜索我的品牌时，ChatGPT 和 Perplexity 给出哪个官网。保留原始回答和引文，找出写作机会，先交付草稿。

## 验证脚本

在仓库根目录运行。示例生成空白实验，评分中的 pending 表示尚未实测。

```sh
run_dir=$(mktemp -d)
python3 scripts/workflow.py init assets/loka.json "$run_dir/runs.csv"
python3 scripts/score_v2.py assets/loka.json "$run_dir/runs.csv"
```

复制 assets 中的配置即可更换项目。浏览器测量、来源判断和部署由 Codex 配合工具及项目权限执行。Python 脚本负责建表和评分；仅运行脚本不会触发网页发布、收录或 AI 引用。
