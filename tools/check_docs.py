"""检查文档：本地链接、锚点、表格列数、章节与自测题编号、SVG 是否可解析、每张图是否都写进了文档。
用法：在仓库根目录运行 python3 tools/check_docs.py；没有问题时只打印图的数量。"""
import glob, os, re, sys, xml.dom.minidom as minidom

bad = []
def slug(t): return re.sub(r"[^\w\- ]", "", t.strip().lower()).replace(" ", "-")
figs = sorted(os.path.dirname(p) for p in glob.glob("*/架构图.*"))
for f in ("README.md", "架构说明.md"):
    s = open(f, encoding="utf-8").read()
    heads = {slug(h) for h in re.findall(r"^#+ (.+)$", s, re.M)}
    for link in re.findall(r"\]\(([^)]+)\)", s):
        if link.startswith("http"): continue
        path, _, anchor = link.partition("#")
        if path and not os.path.exists(path): bad.append(f"{f}: 链接不存在 {link}")
        if anchor and not path and anchor not in heads: bad.append(f"{f}: 锚点不存在 {link}")
    cols = None
    for i, line in enumerate(s.split("\n"), 1):
        n = line.count("|") if line.startswith("|") else None
        if n and cols and n != cols: bad.append(f"{f}:{i}: 表格列数不一致")
        cols = n
    bad += [f"{f}: 没有提到 {d}" for d in figs if f"{d}/架构图" not in s]
s = open("架构说明.md", encoding="utf-8").read()
for name, nums in (("章节", re.findall(r"^### (\d+)\.", s.split("## 逐个模型讲解")[1], re.M)), ("自测题", re.findall(r"<summary>(\d+)\.", s))):
    if [int(n) for n in nums] != list(range(1, len(nums) + 1)): bad.append(f"{name}编号不连续：{nums}")
    if name == "章节" and len(nums) != len(figs): bad.append(f"有 {len(figs)} 张图，却有 {len(nums)} 节讲解")
if f"用 {len(figs)} 张架构图" not in open("README.md", encoding="utf-8").read(): bad.append("README 开头的图数量不对")
for p in glob.glob("*/架构图.svg"): minidom.parse(p)
print(len(figs), "张图"); print("\n".join(bad)); sys.exit(bool(bad))
