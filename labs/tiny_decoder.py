"""用单头因果注意力学会复读，例如输入「春夏秋|」，逐字写出「春夏秋」。"""

import argparse
import math
import random
from itertools import product

LETTERS = "春夏秋冬"
VOCAB = LETTERS + "|"
LENGTH = 3
DIM = 8
SCALE = math.sqrt(DIM)


def softmax(scores):
    peak = max(scores)
    exp = [math.exp(x - peak) for x in scores]
    total = sum(exp)
    return [v / total for v in exp]


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def init_model(seed=42, positions=True):
    # 输入是两个 one-hot 向量拼起来的：[字 ID, 位置 ID]。最长输入为「春夏秋|春夏」。
    rng = random.Random(seed)
    rows = len(VOCAB) + 2 * LENGTH

    def matrix(width):
        # 两组实验的字权重用相同的初值，只改变是否保留位置权重。
        table = [[rng.gauss(0, 0.2) for _ in range(width)] for _ in range(rows)]
        return table if positions else table[:len(VOCAB)]

    # 直接把 V 的 4 个分量当作 4 个候选字的分数，省去输出投影。
    return matrix(DIM), matrix(DIM), matrix(len(LETTERS))


def active_rows(matrix, char, pos):
    # one-hot 乘权重矩阵等于取一行，消融实验中省去位置那一行。
    yield matrix[VOCAB.index(char)]
    if len(matrix) > len(VOCAB):
        yield matrix[len(VOCAB) + pos]


def project(matrix, char, pos):
    return [sum(column) for column in zip(*active_rows(matrix, char, pos))]


def key_values(model, text):
    _, wk, wv = model
    return [(project(wk, c, i), project(wv, c, i)) for i, c in enumerate(text)]


def attend(query, cache):
    scores = [dot(query, key) / SCALE for key, _ in cache]
    weights = softmax(scores)
    logits = [
        sum(w * value[i] for w, (_, value) in zip(weights, cache))
        for i in range(len(LETTERS))
    ]
    return logits, weights


def step(model, char, cache):
    """只投影新增的一个字。cache 属于这条序列，原地追加一对 K、V。"""
    wq, wk, wv = model
    pos = len(cache)
    cache.append((project(wk, char, pos), project(wv, char, pos)))
    return attend(project(wq, char, pos), cache)


def forward(model, text):
    """一次拿到整段输入，每行只能看见自己和左侧，相当于把右上角置为 −∞。"""
    wq, _, _ = model
    kv = key_values(model, text)
    return [attend(project(wq, c, i), kv[:i + 1]) for i, c in enumerate(text)]


def update(matrix, char, pos, grad, lr):
    # 前向把选中的行相加，因此每行都收到相同的梯度。
    for row in active_rows(matrix, char, pos):
        for i, g in enumerate(grad):
            row[i] -= lr * g


def train_step(model, prefix, target, lr=0.15):
    """用一个前缀预测紧随其后的一个字，对交叉熵做一步随机梯度下降。"""
    wq, wk, wv = model
    last = len(prefix) - 1
    q = project(wq, prefix[last], last)
    kv = key_values(model, prefix)
    logits, weights = attend(q, kv)
    probs = softmax(logits)
    label = LETTERS.index(target)
    loss = -math.log(probs[label])

    # 从输出往回走：交叉熵 → logits → 加权和 → 注意力 softmax → Q、K。
    d_logits = probs.copy()
    d_logits[label] -= 1
    d_weights = [dot(d_logits, v) for _, v in kv]
    mean = dot(weights, d_weights)
    d_q = [0.0] * DIM
    for i, (k, _) in enumerate(kv):
        d_score = weights[i] * (d_weights[i] - mean)
        for j in range(DIM):
            d_q[j] += d_score * k[j] / SCALE
        update(wk, prefix[i], i, [d_score * x / SCALE for x in q], lr)
        update(wv, prefix[i], i, [weights[i] * x for x in d_logits], lr)
    update(wq, prefix[last], last, d_q, lr)
    return loss


def split_data():
    # 4³ 个三字串，按整串切分。同一串的所有前缀只能在同一侧。
    data = ["".join(chars) for chars in product(LETTERS, repeat=LENGTH)]
    random.Random(0).shuffle(data)
    return data[:48], data[48:]


def train(model, examples, steps):
    rng = random.Random(1)
    for _ in range(steps):
        word = rng.choice(examples)
        i = rng.randrange(LENGTH)
        # 分隔符后只提供正确答案的前 i 个字（teacher forcing），预测第 i+1 个字。
        train_step(model, word + "|" + word[:i], word[i])


def mean_loss(model, examples):
    # 固定同一批题目，比较训练前后的平均交叉熵。
    total = 0.0
    for word in examples:
        rows = forward(model, word + "|" + word[:-1])
        for (logits, _), target in zip(rows[LENGTH:], word):
            total -= math.log(softmax(logits)[LETTERS.index(target)])
    return total / (len(examples) * LENGTH)


def generate(model, word, use_cache=True, trace=False):
    prefix = word + "|"
    cache = []
    if use_cache:
        for char in word:
            step(model, char, cache)

    for _ in range(LENGTH):
        if use_cache:
            logits, weights = step(model, prefix[-1], cache)
        else:
            logits, weights = forward(model, prefix)[-1]
        chosen = logits.index(max(logits))
        if trace:
            row = "  ".join(f"{c}:{w:.1%}" for c, w in zip(prefix, weights))
            print(f"  {row}  → {LETTERS[chosen]}（预测概率 {softmax(logits)[chosen]:.1%}）")
        prefix += LETTERS[chosen]
    return prefix[-LENGTH:]


def main():
    training, heldout = split_data()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--word", default=heldout[0], help="任意三个字，每个字取自春夏秋冬")
    parser.add_argument("--steps", type=int, default=4000, help="训练步数，设为 0 查看随机初始化")
    parser.add_argument("--no-position", action="store_true", help="训练和生成时都去掉位置输入")
    args = parser.parse_args()
    if len(args.word) != LENGTH or any(c not in LETTERS for c in args.word):
        parser.error("--word 需要三个字，每个字取自春夏秋冬")
    if args.steps < 0:
        parser.error("--steps 不能为负数")

    model = init_model(positions=not args.no_position)
    before = mean_loss(model, training)
    train(model, training, args.steps)
    print(f"训练集平均交叉熵：{before:.4f} → {mean_loss(model, training):.4f}")
    correct = sum(generate(model, w) == w for w in heldout)
    print(f"留出集整串正确：{correct}/{len(heldout)}")
    group = "留出集" if args.word in heldout else "训练集"
    print(f"输入：{args.word}|（{group}），各步注意力权重如下")
    result = generate(model, args.word, trace=True)
    print(f"逐字缓存：{result}　完整重算：{generate(model, args.word, use_cache=False)}")


if __name__ == "__main__":
    main()
