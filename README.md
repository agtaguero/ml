# 大语言模型基础

用 26 张架构图学习大语言模型，每个模型一张图。前 13 张打基础，后 13 张是正在使用的前沿架构。建议按顺序看：每一步只比上一步多一两个新概念。

每个模型的文字讲解、横向对比表和自测题见 **[架构说明](架构说明.md)**。

## 基础篇

| 顺序 | 架构图 | 这张图的新概念 | 读图时可以思考的问题 |
| --- | --- | --- | --- |
| 1 | [Transformer](transformer/架构图.png) | 编码器、解码器、注意力 | 交叉注意力的 Q、K、V 分别来自哪里？ |
| 2 | [BERT-base](bert-base/架构图.svg) | 只用编码器、双向注意力 | 为什么 BERT 不能直接逐词生成？ |
| 3 | [GPT-2](gpt-2/架构图.svg) | 只用解码器、因果掩码、Pre-Norm | 去掉因果掩码后，训练会出什么问题？ |
| 4 | [Llama-3.1-8B](llama-3.1-8b/架构图.svg) | RMSNorm、RoPE、GQA、SwiGLU | 8 组 K/V 怎样供 32 个 Q 头使用？ |
| 5 | [Qwen3-8B](qwen3-8b/架构图.png) | QK-Norm | 从 token ID 到 logits，张量形状如何变化？ |
| 6 | [Gemma-3-12B](gemma-3-12b/架构图.svg) | 滑动窗口、Sandwich-Norm | 局部层看不到远处，信息怎么传过来？ |
| 7 | [Mixtral-8x7B](mixtral-8x7b/架构图.svg) | 混合专家（MoE） | 没被选中的专家参与计算吗？ |
| 8 | [Qwen3-30B-A3B](qwen3-30b-a3b/架构图.png) | 细粒度 MoE | 路由器给出的“编号”和“权重”各用在哪里？ |
| 9 | [DeepSeek-V3](deepseek-v3/架构图.png) | MLA、共享专家、MTP | 共享专家和路由专家的输出在哪里汇合？ |
| 10 | [Mamba-2.8B](mamba-2.8b/架构图.svg) | 状态空间模型，不用注意力 | 固定大小的状态有什么代价？ |
| 11 | [Qwen3-Next-80B-A3B](qwen3-next-80b-a3b/架构图.svg) | 线性注意力与标准注意力混合 | 为什么要保留 1/4 的标准注意力层？ |
| 12 | [DeepSeek-V4-Flash](deepseek-v4-flash/架构图.svg) | 压缩稀疏注意力、mHC | MLA 与 CSA 压缩的分别是什么？ |
| 13 | [Qwen3-VL-8B](qwen3-vl-8b/架构图.svg) | 视觉编码器、多模态 | 一张图片会变成多少个 token？ |

时间有限的话，先看 1 → 3 → 4 → 7 → 9，这五张覆盖了主线。

## 前沿篇

除 Qwen3-Omni（2025 年）外，都是 2026 年发布的模型。

| 顺序 | 架构图 | 这张图的新概念 | 读图时可以思考的问题 | 建议先看 |
| --- | --- | --- | --- | --- |
| 14 | [GLM-5.3](glm-5.3/架构图.svg) | DSA 稀疏注意力、跨层沿用索引 | DSA 省了计算，为什么没有省缓存？ | 9 |
| 15 | [Gemma-4-E4B](gemma-4-e4b/架构图.svg) | 逐层嵌入（PLE）、跨层共享 K/V | 总参数 80 亿，为什么说“有效 45 亿”？ | 6 |
| 16 | [Nemotron-3-Super](nemotron-3-super/架构图.svg) | Mamba-2 混合、LatentMoE | 把专家放到低维空间，省下了什么？ | 7、10 |
| 17 | [Qwen4-35B-A3B](qwen4-35b-a3b/架构图.svg) | 按块稀疏注意力、门控残差、N-gram 表 | 按块打分，为什么还要回看原始 token？ | 11、14 |
| 18 | [Kimi-K3](kimi-k3/架构图.svg) | KDA、Attention Residuals | “层与层之间的注意力”，Q、K、V 各是什么？ | 11、16 |
| 19 | [DeepSeek-V4.1-Flash](deepseek-v4.1-flash/架构图.svg) | 因果编码器-解码器、Engram、KV 极限压缩 | 读提示词时为什么几乎不用跑后 20 层？ | 12、17 |
| 20 | [Inkling-2-Mini](inkling-2-mini/架构图.svg) | 循环 Transformer（同一组层跑 3 遍） | 循环省了参数，省了计算和缓存吗？ | 18 |
| 21 | [DiffusionGemma-26B-A4B](diffusiongemma-26b-a4b/架构图.svg) | 文本扩散：一次写一整块 | 画布能互相看，提示词为什么不能看画布？ | 15 |
| 22 | [Mistral-5-Nano](mistral-5-nano/架构图.svg)（预览版） | GDP 线性注意力、三路残差、Shortcut MoE | 专家提前选好，省的是计算量还是时间？ | 14、16 |
| 23 | [Qwen3-Omni-30B-A3B](qwen3-omni-30b-a3b/架构图.svg) | 语音输入与输出、Thinker-Talker | Talker 为什么只预测 16 个码里的第 1 个？ | 8、13 |
| 24 | [GLM-5.4](glm-5.4/架构图.svg) | 循环时沿用 K/V、逐 token 门控 | 多跑一遍，为什么缓存几乎没变大？ | 14、20 |
| 25 | [LFM3-1.7B](lfm3-1.7b/架构图.svg) | 带门的短卷积，代替一半以上的注意力层 | 卷积的权重是固定的，怎样做到“看情况”？ | 6 |
| 26 | [Nemotron-3.5-Decision-8B](nemotron-3.5-decision-8b/架构图.svg) | 决策模型：不生成文字，一次给出各选项的概率 | 材料只读一遍时，为什么准确率可能下降？ | 2、21 |

时间有限的话，先看 14 → 16 → 18，分别对应稀疏注意力、混合架构、新式残差三个方向。想看“不一样的大模型”，再看 21（不逐字生成）、23（能直接说话）和 26（只做选择题）。想看最新的旗舰改法，看 24（循环）。关心手机上能跑的小模型，看 15 和 25。

## 对照练习

1. 并排打开 Qwen3-8B 和 Qwen3-30B-A3B，找到注意力层之后的前馈网络。分别画出一个 token 经过稠密前馈层和混合专家层（MoE）时走过的路径，标出专家选择和加权求和发生的位置。
2. 并排打开 Llama-3.1-8B 和 Qwen3-8B，找出注意力内部唯一的结构差别。
3. 并排打开 DeepSeek-V3 和 DeepSeek-V4-Flash，列出注意力、残差连接、前 3 层前馈网络各自的变化。
4. 并排打开 GLM-5.3、Qwen4-35B-A3B 和 DeepSeek-V4.1-Flash，比较三种稀疏注意力：打分的单位是什么（单个 token、一块、一条压缩记录）？选中后看的是原始 K/V 还是压缩后的 K/V？
5. 并排打开 DeepSeek-V4-Flash、Qwen4-35B-A3B、Kimi-K3 和 Mistral-5-Nano，比较四种新式残差：各保留了几路信息？不同的路之间会不会互相混合？
6. 并排打开 Qwen3-Next-80B-A3B、Kimi-K3 和 Mistral-5-Nano，比较三种线性注意力：每个 token 更新几次状态？遗忘系数是每个头一个，还是每个通道一个？
7. 并排打开 GPT-2 和 DiffusionGemma，各画一张 6 × 6 的注意力掩码（前 3 个是提示词，后 3 个是要生成的内容），说明差别在哪几格。
8. 并排打开 Inkling-2-Mini 和 GLM-5.4，比较两种循环：第 2 遍从哪里出发？怎样用上前一遍的结果？历史的 K/V 各存几份？
9. 并排打开 Gemma-3-12B、Mamba-2.8B 和 LFM3-1.7B，比较三种“省缓存”的办法：每层要存多少东西？会不会随上下文变长？远处的信息靠什么带回来？
10. 并排打开 BERT、DiffusionGemma 和 Nemotron-3.5-Decision，比较三个能“看后文”的模型：[MASK] 或随机 token 放在哪里？要跑几遍？最后输出的是什么？
