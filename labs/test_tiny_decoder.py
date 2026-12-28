"""从仓库根目录运行 python3 -m unittest discover -s labs -v。"""

import copy
import math
import unittest

import tiny_decoder as decoder


class DecoderTests(unittest.TestCase):
    def test_softmax_is_stable(self):
        weights = decoder.softmax([1001, 1000, -1000])
        self.assertAlmostEqual(sum(weights), 1)
        self.assertAlmostEqual(weights[0] / weights[1], math.e)

    def test_future_tokens_do_not_affect_prefix(self):
        model = decoder.init_model()
        first = decoder.forward(model, "春夏秋|春夏")
        other = decoder.forward(model, "春夏秋|冬冬")
        self.assertEqual(first[:4], other[:4])
        for i, (_, weights) in enumerate(first):
            self.assertEqual(len(weights), i + 1)
            self.assertAlmostEqual(sum(weights), 1)

    def test_step_equals_full_forward(self):
        model = decoder.init_model()
        cache = []
        text = "冬冬夏|冬冬"
        for i, (char, expected) in enumerate(zip(text, decoder.forward(model, text))):
            # 直接比较每一行的 logits 和注意力权重，只比较最终生成的字可能漏掉错误。
            self.assertEqual(decoder.step(model, char, cache), expected)
            self.assertEqual(len(cache), i + 1)

    def test_order_without_positions(self):
        model = decoder.init_model(positions=False)
        first, _ = decoder.forward(model, "春夏秋|")[-1]
        second, _ = decoder.forward(model, "秋夏春|")[-1]
        for a, b in zip(first, second):
            self.assertAlmostEqual(a, b)

    def test_gradients_by_finite_differences(self):
        # 同一个字出现多次，它对应的行要累加所有位置的梯度。
        model = decoder.init_model()
        after = copy.deepcopy(model)
        prefix, target = "春冬夏|春", "冬"
        decoder.train_step(after, prefix, target, lr=1.0)

        def loss():
            logits, _ = decoder.forward(model, prefix)[-1]
            return -math.log(decoder.softmax(logits)[decoder.LETTERS.index(target)])

        h = 1e-5
        for matrix, changed in zip(model, after):
            for row, new_row in zip(matrix, changed):
                for j, value in enumerate(row):
                    row[j] = value + h
                    upper = loss()
                    row[j] = value - h
                    lower = loss()
                    row[j] = value
                    self.assertAlmostEqual(value - new_row[j], (upper - lower) / (2 * h))

    def test_learn_to_copy(self):
        training, heldout = decoder.split_data()
        self.assertEqual(len(training), 48)
        self.assertEqual(len(heldout), 16)
        self.assertEqual(len(set(training + heldout)), 64)
        model = decoder.init_model()
        before = decoder.mean_loss(model, training)
        decoder.train(model, training, 4000)
        self.assertLess(decoder.mean_loss(model, training), before / 10)
        for word in heldout:
            self.assertEqual(decoder.generate(model, word), word)
            self.assertEqual(decoder.generate(model, word, use_cache=False), word)


if __name__ == "__main__":
    unittest.main()
