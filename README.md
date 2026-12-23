# 大语言模型基础

用 13 张架构图学习大语言模型，每个模型一张图。建议按下面的顺序看：每一步只比上一步多一两个新概念。

每个模型的文字讲解、横向对比表和自测题见 **[架构说明](架构说明.md)**。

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

## 对照练习

1. 并排打开 Qwen3-8B 和 Qwen3-30B-A3B，找到注意力层之后的前馈网络。分别画出一个 token 经过稠密前馈层和混合专家层（MoE）时走过的路径，标出专家选择和加权求和发生的位置。
2. 并排打开 Llama-3.1-8B 和 Qwen3-8B，找出注意力内部唯一的结构差别。
3. 并排打开 DeepSeek-V3 和 DeepSeek-V4-Flash，列出注意力、残差连接、前 3 层前馈网络各自的变化。
