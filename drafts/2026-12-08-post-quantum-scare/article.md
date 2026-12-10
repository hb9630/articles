---
title: 后量子时代要提前到来，你的钱包还安全吗？
slug: post-quantum-scare
date: 2026-12-08
column: science
tags: [后量子密码, 量子计算, 公钥密码, 信息安全, AI, NIST]
status: draft
summary: 一篇把「量子计算机要破解加密」讲清楚：共享密钥、公钥私钥、Shor 算法、银河算法、先存后解、后量子换地基，以及 12 月 3 日真实发生的消息串。事实随文标注。
description: 从一个共享的密钥，到不用交换任何秘密的公私钥：网银和微信用的加密为何怕量子计算机；12 月 3 日比特币跌约 14%、以太坊跌约 4%+、加密市场跌破 2 万亿美元，NSA 喊话加速迁移、Cloudflare 把时间表提前到 2027，恐慌与事实之间的真实关系。讲不透的概念一律不讲。
coverImage: imgs/cover.svg
---

# 后量子时代要提前到来，你的钱包还安全吗？

本周的消息串在一起：
* 比特币跌约 14%、以太坊跌约 4%+、加密市场跌破 2 万亿美元（[Reuters](https://www.reuters.com/legal/government/crypto-prices-sink-us-tech-companies-sound-quantum-security-alarm-2026-12-03)）
* 美国国家安全局罕见喊话，要求国家安全系统立即加速向后量子密码迁移（[NSA](https://www.nsa.gov/Press-Room/Press-Releases-Statements/Press-Release-View/Article/4662430/)）
* Cloudflare 把全面后量子加密的时间表从 2029 提前到 2027（[Cloudflare](https://blog.cloudflare.com/pq-is-still-safe)）
* 导火索是一篇数学论文：Anthropic 11 月 30 日发布四篇格密码理论论文（[NPR](https://www.npr.org/2026/11/30/nx-s1-6058206/anthropic-ai-lattice-advanced-encryption)、[Reuters](https://www.reuters.com/legal/government/crypto-prices-sink-us-tech-companies-sound-quantum-security-alarm-2026-12-03)）

但先说结论：**这篇论文没有攻破任何东西。**

它的结论是"我发现了新算法"，而不是"我的算法能破加密"。真正的故事，是这篇论文为什么会引发一场持续三天的恐慌——以及你到底该不该慌。

## 开场：消息串从一篇论文开始

11 月 30 日，Anthropic 发布四篇关于格密码（lattice cryptography）的理论论文，同时公开了 Lean 形式化验证（[NPR](https://www.npr.org/2026/11/30/nx-s1-6058206/anthropic-ai-lattice-advanced-encryption)、[NBC](https://www.nbcnews.com/tech/security/anthropic-discovers-theoretical-attack-post-quantum-encryption-sources-rcna612068)、[Reuters](https://www.reuters.com/legal/government/crypto-prices-sink-us-tech-companies-sound-quantum-security-alarm-2026-12-03) 等媒体相继报道）。此前数日，网络上已经疯传一条耸动的消息："前沿 AI 破掉了 RSA-2048"。

这条消息是假的：那篇论文针对的不是 RSA，而是**后量子格密码**。MLQ 方面专门写了澄清（[mlq.ai](https://mlq.ai/news/anthropics-coming-crypto-result-targets-post-quantum-encryption-not-rsa)）。

* 12 月 1 日，Cloudflare 发布技术博客《Post-quantum cryptography is still safe》（[原文](https://blog.cloudflare.com/pq-is-still-safe)）；
* 12 月 2 日，NSA 发布新闻稿（[原文](https://www.nsa.gov/Press-Room/Press-Releases-Statements/Press-Release-View/Article/4662430/)）；
* 12 月 3 日，CISA、ONCD、NSA 联合表态（[The Record](https://therecord.media/cisa-oncd-nsa-cryptography-warnings-quantum-resistance-guidance)），加密市场暴跌，Cloudflare 把时间表提前，OpenAI 和 Anthropic 宣布加速自家系统的迁移。

一条新闻链，一篇论文，一个"恐慌"。下面我们一层层剥开。

## 一、对称加密：凯撒的移位

两千年前，凯撒在远方征战，军令要靠信使穿过敌境送到将军手上。信使随时可能被截获，于是凯撒和将军们事先约定了一套写法（罗马史家苏维托尼乌斯记下了它）：**每个字母沿字母表后移 3 位**——A 写成 D、B 写成 E……到了末尾就绕回开头：X 写成 A、Y 写成 B、Z 写成 C。

比如军令 ATTACK（攻击），逐字后移 3 位，密文就是 **DWWDFN**。将军收到，每个字母前移 3 位，还原出 ATTACK。截获密信的敌军只看到一串乱码——不知道挪了几位，就读不出军令。

这就是**对称加密**：加密挪 3 格、解密挪回 3 格，**同一个密钥（挪几位），互逆的运算**。注意"X 写成 A"这个绕回动作——26 个字母首尾相接围成一圈，转过头就从头数，数学上叫**取余数**。它是后面一切故事的伏笔。今天加密你绝大部分数据流量的 AES 就是这套思想的现代版：共享密钥加互逆运算，只是运算复杂了亿万倍，秘密全在密钥里。

而它有个绕不过去的死结：**"挪几位"这个约定，怎么先安全地送到将军手上？** 跟军令一起送，信使被抓就连密钥一起落网；事先当面约定，你和每天第一次打开的每个陌生网站，可没有碰过面。网上发密钥，半路被抄走，密钥一泄，密文全成明文。

## 二、公钥密码：把密钥拆成一对

公钥密码的解法：把密钥**一分为二**——

- **公钥**：公开，**可以随意分发**，谁拿到都能用，用来**加密**；
- **私钥**：自己留着，谁也拿不走，用来**解密**。

它们不是两件实物，就是两组数字、两条互逆的运算规则。

于是出现一件乍看自相矛盾的事：公钥满大街都是，谁都能拿它加密；**但加密出来的东西，拿公钥自己解不开**——别人解不开，连加密的人自己也解不开，全世界只有握着私钥的那个人能解开。

还是传那封军令：计算机里字母本来就是数字（A 的编码就是 65），你拿对方的公钥把数字运算成乱码再发出去；对方拿私钥运算回来，还原出军令。密文就算被截获、被复制也没用——截获的人手里同样有公钥，可公钥就是解不开。第一节的死结就此解开：**双方要共享的密钥，不存在了**——真密钥（私钥）从头到尾不出门。

用一把人人可见的"钥匙"上锁，却只有从未示人的另一把能开——**这怎么可能？下一节我们来算一遍。**

## 三、RSA：大数分解难

公钥密码有很多实现，最出名的是 RSA（1977 年）。下面照着算法流程真的走一遍，数字都是真的。

假设你要生成一对钥匙：

1. **随机选两个素数**：61 和 53（实际应用中，每个素数有上千个二进制位）；
2. **相乘**：n = 61×53 = 3233（n 的二进制位数就是"密钥长度"——这把玩具钥匙只有 12 位）；
3. **巴拉巴拉，算出一个中间数 3120**（数学上叫欧拉函数 φ(n)，怎么算的不讲——费劲，而且不影响主线）；
4. **选一个加密指数 e = 17**（需要满足一个小条件，跳过）；
5. **算出解密指数 d = 2753**：它必须满足 e×d 除以 3120 余 1。验一下：17×2753 = 46801 = 3120×15 + 1 ✓（怎么求出来的也跳过）。

到此钥匙生成完毕：**公钥 = (3233, 17)，私钥 = (3233, 2753)**。

公钥全世界可见，拿着它能不能把私钥推出来？来推推看——

- 你要找的 2753，定义是 **17 × 2753 除以 3120 余 1**（"来回抵消"的全部秘密）。第一步就卡住：**3120 你没有**——公钥里只有 3233 和 17；
- 想自己算出 3120？不行——这个数恰恰只能从 61 和 53 算出来，而这两个数从未公开；
- 唯一的指望，是把公开的 3233 **分解**回 61×53。

分解是什么难度？**61×53，正向一秒算完；反向，只能从 2、3、5、7……挨个试除**，一直试到 53 才命中。乘法是高速公路，分解只有徒步——这就是**单向**。

3233 徒步几分钟能走到头。真实世界呢？2020 年，国际团队全力分解一个 829 位二进制（250 位十进制）的大数，折算烧了约 **2700 个"单核跑一年"**（[RSA-250](https://en.wikipedia.org/wiki/RSA_numbers)）；今天通用的 RSA-2048 是 2048 个二进制位，按同样的算法外推，**时间远超宇宙年龄**。这就是 RSA 的全部家底：大数分解，除了挨个试，没有更快的办法。

用法（接着传那封军令）：

- **加密**：别人要给你发密信，把消息变成数字、拆成一小段一段（每段都要小于 3233；字母的编码天生是小数字，A 的编码 65 一段就装得下），逐段算"这一段的 17 次方，除以 3233 取余数"。65 的 17 次方除以 3233，余 **2790**——这就是密文（不信可以拿 Python 验：`pow(65, 17, 3233)`）；
- **解密**：你收到 2790，算"2790 的 2753 次方，除以 3233 取余数"，正好还原 65。一来一回能还原，靠的就是第 5 步那个"e×d 除以 3120 余 1"的精巧设计。

注意"除以 3233 取余数"和第一节的字母绕回是同一个动作——圆圈从 26 个字母换成 3233 个数字，"往后挪 3 格"换成"自乘 17 次"。真实消息更长，就拆成一段一段逐段处理，再拼起来还原。

现在兑现第二节的悬念：**为什么公钥自己解不开？**

给截获者发齐装备：n=3233、e=17、密文 2790，连解密规则都公开——就差 d。他最直觉的路"密文开 17 次方"当场撞墙：2790 开 17 次方约等于 1.6，和 65 毫无关系。原因正是那个绕圈：65 的 17 次方是个 31 位的大数，除以 3233 一共绕了约 2×10²⁷ 圈，取余数只记下"最后停在哪格"，绕过的圈数全被丢弃——而且丢得干干净净：65、3298、6531……无穷多个数的 17 次方余数都是 2790，单看密文分不出是哪个。想捞回来，只能把候选挨个加密验证：玩具钟面只有 3233 格，一试便中 65，穷举拦不住谁；真实钟面是 2²⁰⁴⁸ 格，这条路是天文数字。

至于把 d 造出来的那条路，刚才钥匙亮相时已经推过了：卡在 3120，而 3120 埋在"分解 3233"的后面——两条路最后撞的是同一堵墙。

这就是 RSA 的地基：**大数分解难**。

回到这次传言："被 AI 破解"的正是 RSA。它撑着网银和支付、99% 网站的 HTTPS；比特币钱包用的椭圆曲线（ECC）虽是另一套实现，却是它的表亲——同属公钥密码，押着同一类"算不动"的数学难题。传言若是真的，RSA 撑着的一切当场塌方，ECC 也无人再敢信任——你的登录通道、聊天加密、链上钱包一起裸奔。这就是为什么一句"前沿 AI 破了 RSA-2048"，能让加密市场一天之内跌破 2 万亿美元。


## 四、量子计算机能咬掉的"蛋糕"

但是RSA有一个公开的宿敌：量子计算机。1994 年，数学家发现了一类量子算法（Shor 算法）：量子计算机天生擅长的一类计算，恰好包括分解大数和求离散对数——也就是 RSA、椭圆曲线（ECC）这类公钥密码的地基。

这等于说：理论上，一台足够大的量子计算机能分解大数、能求离散对数。达摩克利斯之剑悬在公钥密码头上。

但关键是——**剑挂在那里，不等于剑已经落地**。量子计算机需要"足够大"才能咬动大数，而今天的量子计算机还小得可怜。


## 五、还没造出来的威胁：先存后解

真正的威胁不是"明天量子计算机就破了 RSA"，而是**先存后解（harvest now, decrypt later）**。

逻辑很简单：攻击者今天先截获加密数据（邮件、流量、数据库里的密文），存起来；等量子计算机造出来，再回头解。

数据一旦被存了十年，这十年里积累的密文全部等着被解。这就是"还没造出来，为什么已经是威胁"的答案。

![先存后解：今天存数据，将来解](imgs/05-harvest-now.svg)

## 六、后量子密码：换地基

后量子密码（PQC）不是给旧算法打补丁，是**换地基**。它不追求"破解量子计算机"，而是换一种**连量子计算机也啃不动的数学难题**——格（lattice）、编码（code-based）、多变量、哈希签名等。

NIST 在 2024 年 8 月发布了后量子标准：FIPS 203（ML-KEM/Kyber）和 FIPS 204（ML-DSA/Dilithium）。它们只给名字和参数，具体实现细节太多，这里不展开。

![后量子密码：换地基](imgs/06-ground-swap.svg)

## 七、12 月 3 日到底发生了什么

四样东西的关系，一张图说清：**量子计算机咬的是旧地基（左）；Anthropic 论文敲的是新地基（右）；迁移＝从左搬到右**——谁也没被攻破。

![全景：左旧地基 RSA/ECC 完好，右新地基格密码挨了论文一击；全行业从左往右迁移](imgs/07-landscape.png)

**Anthropic 的论文**：四篇关于格密码的理论论文，针对的是 Module-LWE 与 Module-SIS（ML-KEM、ML-DSA 的安全地基），含 Lean 形式化。纯理论，不影响已部署系统的安全。

**两个"不实用"**：

1. **机器不存在**：需要至少数十亿逻辑量子比特；今天的量子计算机只有数千量子比特，还需要 10-100 倍提升才能先破 RSA/ECC——量子计算机更可能先破 ECC 和 RSA，再破格密码。
2. **银河算法**：理论渐近上"看似高效"，实际跑真实参数需要的资源超过银河系；对 ML-DSA 的实际复杂度约 2^x（x>1000），而目标安全级是 2^128——比已知最好经典攻击还慢若干数量级。

**NSA 与监管**：NSA 要求加速的"迁移"，就是**从旧地基（RSA/ECC）搬进新地基（后量子密码）**；CISA、ONCD、NSA 联合表态。

**市场**：加密市场跌破 2 万亿美元（BTC 约 -14%、ETH 约 -4%+）（[Reuters](https://www.reuters.com/legal/government/crypto-prices-sink-us-tech-companies-sound-quantum-security-alarm-2026-12-03)）。

**行业**：Cloudflare 把全面后量子时间表从 2029 提前到 2027（[Cloudflare 博客](https://blog.cloudflare.com/pq-is-still-safe)）；OpenAI、Anthropic 加速自家系统迁移。

### 事件时间线

| 日期 | 事件 |
|---|---|
| 2026-11-30 | Anthropic 发布四篇格密码理论论文（含 Lean 形式化验证），NPR/NBC/Reuters 相继报道；此前网络疯传"前沿 AI 破掉了 RSA-2048"——假消息，论文针对的是后量子格密码（见 [mlq.ai 澄清](https://mlq.ai/news/anthropics-coming-crypto-result-targets-post-quantum-encryption-not-rsa)） |
| 2026-12-01 | Cloudflare 发布技术博客《Post-quantum cryptography is still safe》，对论文给出"仍然安全"的结论（[原文](https://blog.cloudflare.com/pq-is-still-safe)） |
| 2026-12-02 | NSA 发布新闻稿：建议国家安全系统立即加速向后量子密码（PQC）迁移（[原文](https://www.nsa.gov/Press-Room/Press-Releases-Statements/Press-Release-View/Article/4662430/)） |
| 2026-12-03 | CISA/ONCD/NSA 联合表态；加密市场跌破 2 万亿美元（BTC 约 -14%、ETH 约 -4%+）（[Reuters](https://www.reuters.com/legal/government/crypto-prices-sink-us-tech-companies-sound-quantum-security-alarm-2026-12-03)）；Cloudflare 把全面后量子加密时间表从 2029 提前到 2027；OpenAI/Anthropic 宣布加速自家系统迁移 |

## 八、为什么市场还慌了

论文没有攻破东西，市场却崩了。很多人因此困惑：**论文针对的是后量子密码，怎么大家的反应反而是加速迁往后量子密码？**这不是慌昏了头，恰恰是算清楚的结果：

- RSA 和 ECC 是**确定会倒**的地基：Shor 算法 1994 年就摆在那里，量子计算机一旦造出来，它们整体沦陷，没有任何悬念——唯一的悬念是机器哪天造出来；
- 格密码是**挨了一记理论重拳、但毫发无伤**的地基：论文的改进停在数学渐近层面，真要跑起来需要的资源超过一个星系。

从"确定会倒"搬进"挨了一拳但站稳的"，方向没有任何变化。论文改变的不是"搬不搬"，而是"搬多快"：它证明连这块最年轻的地基也在被数学研究一步步逼近——而且是 AI 在加速这种研究。谁也说不准下一锤什么时候来，而换一次地基要以十年计，想留足安全余量，只能现在就动。

再叠加先存后解：保密期长的数据今天就必须用后量子加密存起来，否则等于明文裸存，等将来的量子计算机回头翻旧账。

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

- [Cloudflare：《Post-quantum cryptography is still safe》](https://blog.cloudflare.com/pq-is-still-safe)（2026-12-01）
- [Anthropic / OpenAI 联合声明](https://www.anthropic.com/news/joint-statement-cryptography)（2026-12-05）
- [Reuters：加密市场暴跌、监管喊话](https://www.reuters.com/legal/government/crypto-prices-sink-us-tech-companies-sound-quantum-security-alarm-2026-12-03)（2026-12-03）
- [NPR：Anthropic 格密码研究](https://www.npr.org/2026/11/30/nx-s1-6058206/anthropic-ai-lattice-advanced-encryption)（2026-11-30）
- [MLQ.ai：澄清论文针对后量子加密而非 RSA](https://mlq.ai/news/anthropics-coming-crypto-result-targets-post-quantum-encryption-not-rsa)
- [NSA 新闻稿](https://www.nsa.gov/Press-Room/Press-Releases-Statements/Press-Release-View/Article/4662430/)（2026-12-02）
- [ENISA：《Impact of AI on Post Quantum Cryptography》](https://www.enisa.europa.eu/news/impact-of-ai-on-post-quantum-cryptography)（2026-12-07）

***

**声明**：本文由 AI 辅助整理与加工，事实素材来自文中所列公开来源（Cloudflare 博客、Anthropic/OpenAI 联合声明、Reuters、NPR、NSA、ENISA、MLQ.ai 等），发布前经作者审订。
