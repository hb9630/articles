---
title: 后量子时代要提前到来，你的钱包还安全吗？
slug: post-quantum-scare
date: 2026-12-08
column: science
tags: [后量子密码, 量子计算, 公钥密码, 信息安全, AI, NIST]
status: draft
summary: 一篇把「量子计算机要破解加密」讲清楚：锁与钥匙、公钥信箱、Shor 算法、银河算法、先存后解、后量子换地基，以及 12 月 3 日真实发生的消息串。事实随文标注。
description: 从一只钥匙换成一扇信箱说起：网银和微信用的加密为何怕量子计算机；12 月 3 日比特币跌约 14%、以太坊跌约 4%+、加密市场跌破 2 万亿美元，NSA 喊话加速迁移、Cloudflare 把时间表提前到 2027，恐慌与事实之间的真实关系。讲不透的概念一律不讲。
coverImage: imgs/cover.svg
---

# 后量子时代要提前到来，你的钱包还安全吗？

本周的消息串在一起：比特币跌约 14%、以太坊跌约 4%+，加密市场跌破 2 万亿美元（[Reuters](https://www.reuters.com/legal/government/crypto-prices-sink-us-tech-companies-sound-quantum-security-alarm-2026-12-03)）；美国国家安全局罕见喊话，要求国家安全系统立即加速向后量子密码迁移（[NSA](https://www.nsa.gov/Press-Room/Press-Releases-Statements/Press-Release-View/Article/4662430/)）；Cloudflare 把全面后量子加密的时间表从 2029 提前到 2027（[Cloudflare](https://blog.cloudflare.com/pq-is-still-safe)）。导火索是一篇数学论文。

但先说结论：**这篇论文没有攻破任何东西。**

它的结论是"我发现了新算法"，而不是"我的算法能破加密"。真正的故事，是这篇论文为什么会引发一场持续三天的恐慌——以及你到底该不该慌。

* 比特币跌约 14%、以太坊跌约 4%+、加密市场跌破 2 万亿美元（[Reuters](https://www.reuters.com/legal/government/crypto-prices-sink-us-tech-companies-sound-quantum-security-alarm-2026-12-03)）
* 美国国家安全局罕见喊话，要求国家安全系统立即加速向后量子密码迁移（[NSA](https://www.nsa.gov/Press-Room/Press-Releases-Statements/Press-Release-View/Article/4662430/)）
* Cloudflare 把全面后量子加密的时间表从 2029 提前到 2027（[Cloudflare](https://blog.cloudflare.com/pq-is-still-safe)）
* 导火索是一篇数学论文：Anthropic 11 月 30 日发布四篇格密码理论论文（[NPR](https://www.npr.org/2026/11/30/nx-s1-6058206/anthropic-ai-lattice-advanced-encryption)、[Reuters](https://www.reuters.com/legal/government/crypto-prices-sink-us-tech-companies-sound-quantum-security-alarm-2026-12-03)）

## 开场：消息串从一篇论文开始

11 月 30 日，Anthropic 发布四篇关于格密码（lattice cryptography）的理论论文，同时公开了 Lean 形式化验证（[NPR](https://www.npr.org/2026/11/30/nx-s1-6058206/anthropic-ai-lattice-advanced-encryption)、[NBC](https://www.nbcnews.com/tech/security/anthropic-discovers-theoretical-attack-post-quantum-encryption-sources-rcna612068)、[Reuters](https://www.reuters.com/legal/government/crypto-prices-sink-us-tech-companies-sound-quantum-security-alarm-2026-12-03) 等媒体相继报道）。此前数日，网络上已经疯传一条耸动的消息："前沿 AI 破掉了 RSA-2048"。

这条消息是假的：那篇论文针对的不是 RSA，而是**后量子格密码**。MLQ 方面专门写了澄清（[mlq.ai](https://mlq.ai/news/anthropics-coming-crypto-result-targets-post-quantum-encryption-not-rsa)）。

12 月 1 日，Cloudflare 发布技术博客《Post-quantum cryptography is still safe》（[原文](https://blog.cloudflare.com/pq-is-still-safe)）；12 月 2 日，NSA 发布新闻稿（[原文](https://www.nsa.gov/Press-Room/Press-Releases-Statements/Press-Release-View/Article/4662430/)）；12 月 3 日，CISA、ONCD、NSA 联合表态（[The Record](https://therecord.media/cisa-oncd-nsa-cryptography-warnings-quantum-resistance-guidance)），加密市场暴跌，Cloudflare 把时间表提前，OpenAI 和 Anthropic 宣布加速自家系统的迁移。

一条新闻链，一篇论文，一个"恐慌"。下面我们一层层剥开。

## 一、锁与钥匙：加密的全部秘密

你每天用的加密——网银、微信、支付、HTTPS 网站——本质就两样东西：**锁**和**钥匙**。

锁把信封锁上，只有有钥匙的人能打开。加密就是把你的数据装进信封，上一把只有特定人能开的锁。钥匙不在信封里，而在你手里。

问题在于：**锁的钥匙怎么交过去？** 面对面交付最安全，但现实中你总要和陌生人通信——你不可能提前把钥匙送到他手上。

![锁与钥匙：加密的两样东西](imgs/02-lock-key.svg)

## 二、公钥密码：信箱

1976 年，Diffie 和 Hellman 提出了一种新办法：让双方在**不安全的信道上**协商出一把只有双方知道的钥匙。这是公钥密码的起点（原理不做展开）。

做法是造两个钥匙：

- **公钥**：公开，谁都能拿到；
- **私钥**：自己留着，谁都拿不到。

任何人都能用公钥把信锁进去，但只有私钥能打开。公钥像信箱上的投信口：任何人都能往里投信，只有唯一一把私钥能开箱。

这就是"公钥密码＝信箱"。它解决的是"钥匙怎么安全地交给对方"这个问题——这正是公钥密码存在的全部理由。

## 三、RSA：大数分解难

公钥密码有很多实现。RSA 是最出名的一种，它的地基是**大数分解难**：两个大素数相乘很容易，反过来把乘积分解成两个素数极难。

举个例子：95×87=8265，相乘秒算。但如果数字换成 600 位大数，试除法要试到宇宙的年龄。

RSA 的安全建立在"分解大数"这件事上——而这恰好也是量子计算机能做的事。

![RSA：相乘秒算，分解难](imgs/03-rsa-scale.svg)

## 四、量子计算机能咬掉的"蛋糕"

1994 年，数学家发现了一类量子算法（Shor 算法）：量子计算机天生擅长的一类计算，恰好包括分解大数和求离散对数——也就是 RSA、椭圆曲线（ECC）这类公钥密码的地基。

这等于说：理论上，一台足够大的量子计算机能分解大数、能求离散对数。达摩克利斯之剑悬在公钥密码头上。

但关键是——**剑挂在那里，不等于剑已经落地**。量子计算机需要"足够大"才能咬动大数，而今天的量子计算机还小得可怜。

![量子计算机先咬谁：RSA/ECC 先被破，格密码最后](imgs/04-quantum-targets.svg)

## 五、还没造出来的威胁：先存后解

真正的威胁不是"明天量子计算机就破了 RSA"，而是**先存后解（harvest now, decrypt later）**。

逻辑很简单：攻击者今天先截获加密数据（邮件、流量、数据库里的密文），存起来；等量子计算机造出来，再回头解。

数据一旦被存了十年，这十年里积累的密文全部等着被解。这就是"还没造出来，为什么已经是威胁"的答案。

![先存后解：今天存数据，将来解](imgs/05-harvest-now.svg)

## 六、后量子密码：换地基

后量子密码（PQC）不是换锁，是**换地基**。它不追求"破解量子计算机"，而是换一种**连量子计算机也啃不动的数学难题**——格（lattice）、编码（code-based）、多变量、哈希签名等。

NIST 在 2024 年 8 月发布了后量子标准：FIPS 203（ML-KEM/Kyber）和 FIPS 204（ML-DSA/Dilithium）。它们只给名字和参数，具体实现细节太多，这里不展开。

![后量子密码：换地基不换锁](imgs/06-ground-swap.svg)

## 七、12 月 3 日到底发生了什么

**Anthropic 的论文**：四篇关于格密码的理论论文，针对的是 Module-LWE 与 Module-SIS（ML-KEM、ML-DSA 的安全地基），含 Lean 形式化。纯理论，不影响已部署系统的安全。

**两个"不实用"**：

1. **机器不存在**：需要至少数十亿逻辑量子比特；今天的量子计算机只有数千量子比特，还需要 10-100 倍提升才能先破 RSA/ECC——量子计算机更可能先破 ECC 和 RSA，再破格密码。
2. **银河算法**：理论渐近上"看似高效"，实际跑真实参数需要的资源超过银河系；对 ML-DSA 的实际复杂度约 2^x（x>1000），而目标安全级是 2^128——比已知最好经典攻击还慢若干数量级。

**NSA 与监管**：NSA 建议国家安全系统立即加速迁移；CISA、ONCD、NSA 联合表态。

**市场**：加密市场跌破 2 万亿美元（BTC 约 -14%、ETH 约 -4%+）（[Reuters](https://www.reuters.com/legal/government/crypto-prices-sink-us-tech-companies-sound-quantum-security-alarm-2026-12-03)）。

**行业**：Cloudflare 把全面后量子时间表从 2029 提前到 2027（[Cloudflare 博客](https://blog.cloudflare.com/pq-is-still-safe)）；OpenAI、Anthropic 加速自家系统迁移。

![12 月事件时间线](imgs/07-timeline.svg)

## 八、为什么市场还慌了

论文没有攻破东西，市场却崩了。原因是：**威胁不是"锁坏了"，是"地基被多敲了一锤"**——哪怕锤子还没造出来，这声敲击本身就足以让所有行业提前搬家。

行业的选择很理性：留安全余量、提前迁移、把十年保密数据当作"已经泄露"来对待。Cloudflare 自己的进度是：2019 年开始迁移，2022 年全站支持后量子加密，截至本文写作时，**73% 的人类流量已经是后量子加密**。

![Cloudflare 迁移进度：73% 人类流量后量子加密](imgs/08-73-percent.svg)

## 九、你的钱包还安全吗

**个人**：正常更新即可。改密码没有意义——问题不在你的密码，在于整个系统的数学地基。你的钱包现在还安全。

**企业**：盘点自己的加密资产，按时间表排迁移顺序，别等"哪天量子计算机成熟了"。

**十年保密数据**：现在就该动。密文存了十年，先存后解的威胁已经成立。

## 十、收尾

这次不是狼来了。但牧羊人换了更灵敏的口哨——它听见了敲地基的声音，哪怕锤子还不在手里。

你不需要恐慌，但需要知道：地基被敲过的声音，会一直响。

## 延伸阅读

- Cloudflare：《Post-quantum cryptography is still safe》（2026-12-01）https://blog.cloudflare.com/pq-is-still-safe
- Anthropic / OpenAI 联合声明（2026-12-05）https://www.anthropic.com/news/joint-statement-cryptography
- Reuters：加密市场暴跌、监管喊话（2026-12-03）https://www.reuters.com/legal/government/crypto-prices-sink-us-tech-companies-sound-quantum-security-alarm-2026-12-03
- NPR：Anthropic 格密码研究（2026-11-30）https://www.npr.org/2026/11/30/nx-s1-6058206/anthropic-ai-lattice-advanced-encryption
- MLQ.ai：澄清论文针对后量子加密而非 RSA https://mlq.ai/news/anthropics-coming-crypto-result-targets-post-quantum-encryption-not-rsa
- NSA 新闻稿（2026-12-02）https://www.nsa.gov/Press-Room/Press-Releases-Statements/Press-Release-View/Article/4662430/
- ENISA：《Impact of AI on Post Quantum Cryptography》（2026-12-07）https://www.enisa.europa.eu/news/impact-of-ai-on-post-quantum-cryptography

***

**声明**：本文由 AI 辅助整理与加工，事实素材来自文中所列公开来源（Cloudflare 博客、Anthropic/OpenAI 联合声明、Reuters、NPR、NSA、ENISA、MLQ.ai 等），发布前经作者审订。
