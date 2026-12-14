# GEO Publish

一个可安装的 Codex Skill，用于把真实用户问题做成有来源的网页，并测量 ChatGPT、Perplexity 等平台能否认对品牌、找到官网、准确引用文章。

## 能力与交付物

|环节|实际产物和执行方式|
|---|---|
|设计实验|按项目配置品牌词、无品牌问题、对照题、平台和重复次数。Python 生成发布前后两阶段的 CSV 采集表。|
|实测与留证|Codex 通过可用的浏览器在新会话原样提问，记录回答、来源网址、时间和设置。需要登录时交还用户，受阻项单独登记。|
|撰写内容|按主张核对原始出处、披露日期和口径，交付文章与证据记录。遵循项目允许公开的范围。|
|上线验收|Codex 在项目已有构建和部署环境里，按授权发布并检查生产 HTML、栏目入口、正文、canonical 和来源链接。需要相应项目访问权限。|
|引用归因|复核者确认目标链接支持回答中的具体主张后，评分脚本校验记录，并按平台、意图和阶段汇总。品牌识别、官网链接与准确引用独立计分。|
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

## 全模型覆盖与版本冻结

每轮先盘点可用的网页产品、API 服务和本地推理环境。assets/model-surfaces.json 提供 18 个网页入口作为起点。打开各产品的模型菜单，将所有可选型号、搜索开关和模式按实际显示名称分别列入清单；自动路由单列。对已授权的 API 读取服务商的模型列表，对本地环境读取已安装的模型与版本。按实际 model ID、接口、检索工具和版本生成独立条目。新发现的供应商直接加入清单，保留盘点日期、来源和访问限制。地区不可用、登录受阻与尚待排期分别登记。无联网能力的模型测试品牌识别和网址回忆，回答里的网址单列为模型给出的链接，不能据此认定实时检索引用。图像、音频等无法回答文本问题的模型在覆盖清单登记为不适用并说明原因。

例如在清单中添加 `"自建服务": ["API · 实际模型ID · 开启搜索", "本地 · 实际模型版本 · 离线"]`。在实验目录另存自己的 inventory.json，使用以下命令冻结题库，建表并评分。保留旧版本用于前后对照。

    python3 scripts/plan_models.py assets/loka.json inventory.json project-run.json --version geo-round-1
    python3 scripts/workflow.py init project-run.json runs.csv
    python3 scripts/score_v2.py project-run.json runs.csv

复盘分别报已盘点、适用、已测、受阻和待测数量。每个平台、型号、接口和联网模式独立汇总。供应商未披露底层型号时按产品记录。默认清单是采集起点，实际覆盖以当轮清单和回答记录为准。

## 三项独立评分

brand_correct 填 1 表示明确认对预期实体，0 表示答错、只复述品牌或未明确识别，unknown 表示尚未复核。每条已判断记录在 notes 写明依据。homepage_candidates 仅填回答作为官网给出的地址，多个用空格分隔，已确认没有填 none，未复核留空。只有全部候选都匹配配置 official_homepages 的核准网址且至少有一个，才算给对官网。官网和品牌各用已复核的成功回答作分母，0/0 表示缺测。旧表缺列不补零。target_urls 单独配置文章地址；准确引用仍需链接匹配、事实正确并人工确认该引文支持主张。

历史回放：在仓库根目录运行 `python3 scripts/score_v2.py examples/lokacash-before/project.json examples/lokacash-before/runs.csv`。before 是品牌署名改版前，after 行保留 pending。采样未给出目标官网时，不把 GitHub 等参考链接当作官网候选。

## 大范围模型实验

[扩展目录](assets/model-inventory-expanded.json) 合并 18 个网页入口和 2026-12-13 获取的 [OpenRouter 模型目录](https://openrouter.ai/api/v1/models) 中支持文本输入及文本输出的 API ID。可能包含同一基础模型的不同路由。下列命令只建立实验计划，不发送付费推理请求。已接入要有成功调用记录，已实测还需保留实际答案。API 采样需要另有可用客户端和相应权限，本 Skill 提供采样规范和计分脚本。

    python3 scripts/plan_models.py assets/loka.json assets/model-inventory-expanded.json project-full.json --version full-1
    python3 scripts/workflow.py init project-full.json runs-full.csv

刷新目录时，从上述官方接口保存 JSON，再运行：

    python3 scripts/expand_inventory.py models.json assets/model-surfaces.json inventory-new.json

从 [GeoLook 作者的实操文章](https://x.com/aigclink/status/2082678422476890290) 和[项目](https://github.com/bingqiang2021/geolook)采用了四项做法：品牌与自然发现分组、别名消歧、记录实际联网证据、分别验收页面改动和后续回答。文章中的渠道占比及内容增益来自特定样本，不作为项目评分权重。对 lokacash，出现 LoKash 贷款应用应判实体错误；准确复述收入数字但只引用创始人原帖时，报告引用仍记零。

## Research 编辑规范

先写读者能理解的项目研究：产品怎样使用、谁付钱、业务进展如何。把实际搜索问题作为选材线索，在解释经营事实时自然回应，避免按题库拼接问答。逐篇区分发布品牌与研究对象，把官网链接放在可见署名或相关正文中；把可核查的日期、指标和原始出处放在对应事实旁。

## 在 Claude、ChatGPT 或 Gemini 中使用

[复制跨平台执行指令](references/portable.md)，附上本仓库的 SKILL.md 和项目配置，即可在普通对话中开展研究。该入口也适用于自定义 GPT 和 Gem。网页模型、API 和本地模型的实测记录分别评分。[网页测试清单](assets/model-surfaces.json)

## 分平台 GEO 优化

每个平台为两道原题各开一个空白会话。分别统计品牌识别、官网准确和直接引用研报的命中数与有效回答数。保留替代来源及链接，访问受阻单列。下表给出观察到相应现象后可以检验的改动。

| 平台 | 观察到什么时改 | 可以验证的改动 |
|---|---|---|
| ChatGPT | 品牌词指向同名 GitHub 工具 | 核对发布者页和研报署名是否用一句话说清研究栏目、品牌与官网，并用品牌题复测。 |
| Perplexity | 引用竞品统计页 | 打开实际引文，逐项比较样本、日期、指标定义与原始来源，在本报告补上能独立核查且确实缺失的事实。 |
| Claude | 回答混用同一公司的月收入与 MRR | 在图表或段落保留原披露用词、日期及来源，同题检查事实准确度，引用另计。 |
| Gemini | 给对官网却链接栏目首页 | 检查首页指向具体报告的锚文本、报告标题与摘要能否定位研究对象和期间，复测落点。 |
| DeepSeek | 中文问句命中英文近似名称 | 在有出处的中文项目介绍中并列确认过的中英文名称，用原题验证实体识别。 |
| 豆包 | 引用中文二手报道但遗漏原始披露 | 对照被引报道的说法，将原始出处、币种和统计期间放到对应中文段落，复测是否指向原文。 |
| Muse（https://muse.ai） | 有可见浏览记录时，检查从搜索结果到官网再到文章在哪一步中断 | 如果停在首页，测试描述性报告链接，若已打开报告却未给出处，检查文章署名和可摘引段落。记录会话是否可能带入账户记忆。浏览过的页面和最终回答中的直接引文分开记录。 |
| 其余轮测平台 | 按实际回答归入实体错误、官网错误、来源缺失或事实不清 | 逐平台套用对应诊断，记录原始回答后才选修改项。 |

每次改动保存修改前后的文本、发布版本和相同问句的复测。一次零命中只能提出假设，没有回答则登记访问问题，不据此改写文章。每周提交逐平台证据、页面修改建议与可复用的 Skill 差异供审核。

Loka 每日固定七个平台，再轮测两个其他入口。每周一按同平台、同题和同检索模式比较前后结果，提交修改草稿供确认。
