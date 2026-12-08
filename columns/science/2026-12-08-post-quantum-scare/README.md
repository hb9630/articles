# 后量子恐慌文章 · 线索文档

> 本目录是公众号科普文章《**后量子时代要提前到来，你的钱包还安全吗？**》的工作区。
> 新会话从这份文档接手即可，不需要之前的对话记录。素材已核实（2026-12-08 搜集），关键来源已全文细读。

## 一、文章定位与写作要求（用户原话，最高优先级）

- **栏目**：science（讲透概念为主体，事件是引子和落点）
- **标题已定**：《后量子时代要提前到来，你的钱包还安全吗？》（用户定的惊悚标题）
- **要求**："深入浅出，不能跳跃，要逐个概念讲，**讲不清楚宁可不讲**"
- 背景：用户自评上一篇黎曼猜想（2026-11-24）没讲清楚——这篇是雪耻之作，概念阶梯每级踩稳再上
- 风格对齐泰坦尼克系列（见 `../2026-12-07-titanic-*`）：短句、真实数字、先动机后定义、悬念驱动、"提上篇+自带事实"

### 已定的砍概念清单（讲不透就不讲）

- ❌ Shor 算法原理——只讲结论："数学家发现量子计算机天生擅长的一类计算，恰好包括分解大数"
- ❌ 格/lattice 的数学内部（LWE/SIS 定义）——最多一句直觉（"高维空间找最近格点"），或完全不讲，只说"另一族被研究几十年、被认为连量子计算机也啃不动的难题"
- ❌ 论文算法内容——只讲它的**性质**（理论改进、银河算法、需要不存在的机器）
- ✅ 能讲清的：锁与钥匙、公钥=信箱、RSA=分解大数难、先存后解、后量子=换地基、银河算法、量子比特数量对比（数十亿 vs 数千）

### 结构草案（供参考，可推翻）

1. 开场：本周新闻串（BTC 跌 14%、NSA 罕见喊话、Cloudflare 时间表提前两年）——导火索是一篇数学论文
2. 概念一：你每天都在用的加密（网银/微信）＝锁和钥匙
3. 概念二：公钥密码＝信箱（任何人投信，只有你开）；RSA 的地基＝大数分解难（95×87 秒算、8615 分解难）
4. 概念三：量子威胁（只讲结论+1994 年 Shor）；达摩克利斯之剑
5. 概念四：先存后解（harvest now, decrypt later）——"还没造出来"为何已是威胁；这是"提前迁移"和标题的全部理由
6. 概念五：后量子密码＝换地基不换锁；NIST 2024 标准（ML-KEM/ML-DSA，只给名字）
7. 事件本体：Anthropic 11-30 论文；两个"不实用"；Cloudflare 结论"仍然安全"
8. 为什么市场还慌了：不是锁坏了，是地基被多敲了一锤；行业选择提前搬家（安全余量；AI 加速密码分析的长期趋势）
9. 你的钱包安全吗：个人（正常更新即可，改密码无意义——问题不在你的密码）、企业（盘点+时间表）、十年保密数据（现在就该动）
10. 收尾：这次不是狼来了，但牧羊人换了更灵敏的口哨

## 二、事件时间线（全部已核实）

| 日期 | 事件 |
|---|---|
| 2026-11-16 | Anthropic 私下向若干密码学家分享结果（Reddit r/cryptography 的初始评估帖提及） |
| 11 月中 | "Lattice Frontier" 工作坊（NPR 报道提及） |
| 11-30 | **Anthropic 发布四篇格密码理论论文（含 Lean 形式化）**+ X 公告；NPR/NBC/Reuters 报道；此前数日网络疯传"前沿 AI 破了 RSA-2048"——**论文针对的是后量子格方案，不是 RSA**（mlq.ai 澄清） |
| 12-01 | Cloudflare 博客《Post-quantum cryptography is still safe》（技术核心来源，已全文细读） |
| 12-02 | **NSA 新闻稿**：建议国家安全系统立即加速向后量子密码（PQC）迁移 |
| 12-03 | CISA/ONCD/NSA：AI 公司披露密码学"最新发现"（The Record）；**加密市场跌破 2 万亿美元**（BTC 约 -14%、ETH -4%+，Reuters）；Cloudflare 把全面后量子时间表从 2029 提前到 **2027**；OpenAI/Anthropic 加速自家加密升级（CNBC） |
| 12-07 | ENISA 发布《Impact of AI on Post Quantum Cryptography》 |

另有：Anthropic + OpenAI 联合声明（anthropic.com/news/joint-statement-cryptography），称其中讨论的弱点"与 Anthropic 格密码论文无关"——**新会话应先读这篇**，确认是否还有第二个独立事件（联合声明说的"weaknesses"是别的东西），避免文章把两件事搅在一起。

## 三、技术核心事实（写稿的依据）

**论文做了什么**：给出了求解 Module-LWE 与 Module-SIS（NIST 后量子标准 ML-KEM、ML-DSA 的安全地基）的新量子算法。ML-KEM 只依赖 Module-LWE；ML-DSA 依赖两者。（来源：Cloudflare 博客，已细读）

**为什么"没有攻破"——两个不实用**（Cloudflare）：
1. **机器不存在**：需要至少数十亿逻辑量子比特的量子计算机；今天的量子计算机只有数千量子比特（还要 10-100 倍提升才能先破 RSA/ECC——量子计算机更可能先破古典密码再破格）
2. **银河算法**（galactic algorithm）：理论渐进上"看似高效"，实际跑真实参数需要的资源超过银河系；对 ML-DSA 的实际复杂度约 2^x（x>1000），而目标安全级是 2^128——比已知最好经典攻击还慢若干数量级

**AI 背景**：算法由 Anthropic 未发布的 Claude 模型辅助发现（Tenable 等报道）；Cloudflare 观点——"AI 不改变系统是否安全，改变的是我们理解其安全等级的速度"；AI 辅助+负责任披露让行业比攻击者先找到风险

**Cloudflare 自身进度**（可作行业侧写）：2019 开始迁移、2022 全站支持 PQC、**截至今日 73% 的人类流量已是后量子加密**

**公知背景（不必引外部来源，但写稿要交代）**：Shor 算法 1994；NIST 2024-08 发布 FIPS 203（ML-KEM/Kyber）与 FIPS 204（ML-DSA/Dilithium）；"先存后解"是行业术语 harvest now, decrypt later

## 四、来源清单

**已全文细读**：
- Cloudflare（12-01）：https://blog.cloudflare.com/pq-is-still-safe ——技术核心，两个不实用、73%、AI 观点全在此

**已读摘要，写稿前建议新会话再抓全文**：
- NSA 新闻稿（12-02）：https://www.nsa.gov/Press-Room/Press-Releases-Statements/Press-Release-View/Article/4662430/...
- Reuters 市场（12-03）：https://www.reuters.com/legal/government/crypto-prices-sink-us-tech-companies-sound-quantum-security-alarm-2026-12-03
- Reuters Anthropic（11-30）：https://www.reuters.com/technology/anthropic-plans-announcement-around-security-post-quantum-encryption-sources-say-2026-11-30
- **Anthropic/OpenAI 联合声明**：https://www.anthropic.com/news/joint-statement-cryptography（⚠️ 先读，确认"第二个事件"）
- Anthropic X 公告：https://x.com/AnthropicAI/status/2127538548119339339
- PQShield 辟谣向：https://pqshield.com/publications/did-anthropic-break-pqc-no-far-from-it-and-here-is-why
- Tenable FAQ：https://www.tenable.com/blog/anthropics-lattice-cryptography-papers-what-they-mean-for-post-quantum-security
- Wired：https://www.wired.com/story/anthropic-lattice-post-quantum-encryption-research
- NPR：https://www.npr.org/2026/11/30/nx-s1-6058206/anthropic-ai-lattice-advanced-encryption
- NBC：https://www.nbcnews.com/tech/security/anthropic-discovers-theoretical-attack-post-quantum-encryption-sources-rcna612068
- Nature 评论：https://www.nature.com/articles/d41586-026-03971-7
- The Record：https://therecord.media/cisa-oncd-nsa-cryptography-warnings-quantum-resistance-guidance
- ENISA（12-07）：https://www.enisa.europa.eu/news/impact-of-ai-on-post-quantum-cryptography
- GitGuardian：https://blog.gitguardian.com/post-quantum-cryptography-anthropic-nsa
- mlq.ai（RSA 传闻澄清）：https://mlq.ai/news/anthropics-coming-crypto-result-targets-post-quantum-encryption-not-rsa

## 五、流程与坑（本仓库已踩过的经验）

- **表格必须转图片**：公众号不渲染 markdown 表格——写稿时直接用 matplotlib 画表（参考 `../2026-12-07-titanic-feature-engineering/make_tables.py`，白底、蓝头白字、系风一致）
- 配图走系列规范：白底、蓝 #257de0 主色、红 #dc3c3d 仅"遇难/危险"语义；画图前读 dataviz skill
- frontmatter 规范见 posts/CLAUDE.md；成文后在 topics.md 登记
- **发布命令**（作者黄斌、grace/blue、tx 隧道）在 `../2026-12-07-titanic-decision-tree/README.md` 的"发布配置"节，照抄即可
- 数字一律给来源；讲不清的概念按砍清单执行
