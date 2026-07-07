# ============================================================
# 子词嵌入方法完成英语句子分词任务 — 实验主流程
# 课程设计：自然语言处理
# 运行方式: python main.py
# ============================================================

import os
import matplotlib
matplotlib.use("Agg")  # 非交互式后端，适合无 GUI 的服务器 / 终端环境
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm
import numpy as np

# ==================== 中文字体配置 ====================
# 解决 Windows 下 matplotlib 图表中文显示为方框的问题。
# 方案：直接修改 matplotlib 全局字体配置，将 SimHei（黑体）设为首选。
# SimHei 是 Windows 自带传统 TrueType 字体，兼容性远好于可变字体（VF）。

_CJK_FONT_PATH = None
# 优先 SimHei（传统ttf，最可靠），其次微软雅黑，最后思源黑体
_CANDIDATE_PATHS = [
    "C:/Windows/Fonts/simhei.ttf",           # 黑体 ★首选
    "C:/Windows/Fonts/msyh.ttc",             # 微软雅黑
    "C:/Windows/Fonts/NotoSansSC-VF.ttf",    # 思源黑体
]
for _p in _CANDIDATE_PATHS:
    if os.path.exists(_p):
        _CJK_FONT_PATH = _p
        break

if _CJK_FONT_PATH:
    # 全局替换默认字体 —— 最彻底的方式
    fm.fontManager.addfont(_CJK_FONT_PATH)
    _font_prop = fm.FontProperties(fname=_CJK_FONT_PATH)
    _font_name = _font_prop.get_name()

    # 同时设置 rcParams（matplotlib 3.x 兼容）
    matplotlib.rcParams["font.family"] = "sans-serif"
    matplotlib.rcParams["font.sans-serif"] = [_font_name, "DejaVu Sans"]
    matplotlib.rcParams["axes.unicode_minus"] = False

    # 强制 font_manager 重新扫描
    fm._load_fontmanager(try_read_cache=False)

    print(f"[Font] Using: {_font_name}  ({_CJK_FONT_PATH})")
else:
    print("[Font] WARNING: No Chinese font file found!")


def _fp(size: int = 12) -> fm.FontProperties:
    """获取中文字体 FontProperties（额外保险）"""
    if _CJK_FONT_PATH:
        return fm.FontProperties(fname=_CJK_FONT_PATH, size=size)
    return fm.FontProperties(size=size)


def _fp_bold(size: int = 12) -> fm.FontProperties:
    """获取粗体中文字体"""
    if _CJK_FONT_PATH:
        return fm.FontProperties(fname=_CJK_FONT_PATH, size=size, weight="bold")
    return fm.FontProperties(size=size, weight="bold")


# 导入核心模块
from subword_tokenizer import (
    SubwordTokenizerTrainer,
    SentenceEncoder,
    explain_perplexity,
    DATA_DIR,
    MODEL_DIR,
    MODEL_PREFIX_TEMPLATE,
)

# ---------------------- 全局配置 ----------------------
# 三种词表大小用于对比实验
VOCAB_SIZES = [1000, 5000, 10000]

# 测试句子（包含 OOV 词、常见词、复合词、标点等）
TEST_SENTENCES = [
    # OOV 词测试：unhappiness (不在小词表中), chatgpt (人造词)
    # 注意：text8 不含标点，故测试句以无标点为主，确保可逆编码
    "the unhappiness of chatgpt users is a serious problem",
    # 混合常见词 + 罕见词
    "machine learning algorithms require substantial computational resources",
    # 带标点的句子（标点可能在 text8 词表中缺失，演示 OOV 处理）
    "hello world how are you doing today",
    # 多 OOV 词：neuralink, biocompatible, microelectrodes
    "neuralink develops biocompatible microelectrodes for brain computer interfaces",
    # 简单句
    "the cat sat on the mat",
    # 复合词 / 派生词测试
    "unbelievably the antidisestablishmentarianism movement gained traction",
    # 日常用语
    "i would like to order a pizza with extra cheese please",
    # 科技类 OOV: tokenization, subword, multilingual
    "subword tokenization improves multilingual natural language processing",
    # 包含数字和其他符号
    "the year two thousand twenty four saw significant advances in artificial intelligence research",
    # 长句综合测试
    "the unprecedented development of transformer based architectures has revolutionized how we approach sequence modeling tasks",
]

# 输出目录
OUTPUT_DIR = "output"
os.makedirs(OUTPUT_DIR, exist_ok=True)


# ============================================================
# 第一部分：评估工具函数
# ============================================================

def evaluate_models(model_paths: dict, test_sentences: list) -> dict:
    """
    使用不同词表大小的模型对测试句子进行批量评估。

    Args:
        model_paths:    {vocab_size: model_path} 映射
        test_sentences: 测试句子列表

    Returns:
        结构化评估结果字典
    """
    evaluation = {}

    for vs, path in model_paths.items():
        print(f"\n{'='*60}")
        print(f"[评估] 词表大小 = {vs}")
        print(f"{'='*60}")
        encoder = SentenceEncoder(path)
        batch_result = encoder.batch_analyze(test_sentences)

        evaluation[vs] = {
            "encoder": encoder,
            "batch_result": batch_result,
            "avg_pieces": batch_result["avg_pieces"],
            "avg_words": batch_result["avg_words"],
            "avg_compression_rate": batch_result["avg_compression_rate"],
            "total_oov": batch_result["total_oov"],
            "total_words": batch_result["total_words"],
            "oov_ratio": (batch_result["total_oov"] / batch_result["total_words"]
                          if batch_result["total_words"] > 0 else 0.0),
        }

        print(f"  平均单词数/句:      {batch_result['avg_words']:.1f}")
        print(f"  平均子词数/句:      {batch_result['avg_pieces']:.1f}")
        print(f"  平均压缩率:         {batch_result['avg_compression_rate']:.3f}")
        print(f"  OOV词数/总词数:     {batch_result['total_oov']}/{batch_result['total_words']}")
        print(f"  OOV比例:            {evaluation[vs]['oov_ratio']:.2%}")

    return evaluation


# ============================================================
# 第二部分：可视化
# ============================================================

def plot_compression_rate(evaluation: dict):
    """
    绘制柱状图：词表大小 vs 平均压缩率。
    所有中文文本使用 FontProperties 显式指定字体，确保 Windows 下正常渲染。
    """
    vocab_sizes = sorted(evaluation.keys())
    rates = [evaluation[vs]["avg_compression_rate"] for vs in vocab_sizes]

    fig, ax = plt.subplots(figsize=(8, 5))
    colors = ["#FF6B6B", "#4ECDC4", "#45B7D1"]
    bars = ax.bar(
        [str(v) for v in vocab_sizes],
        rates,
        color=colors,
        edgecolor="black",
        linewidth=1.2,
    )

    for bar, rate in zip(bars, rates):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + 0.01,
            f"{rate:.3f}",
            ha="center", va="bottom",
            fontsize=12, fontweight="bold",
        )

    ax.set_xlabel("词表大小 (Vocabulary Size)", fontsize=13, fontweight="bold",
                  fontproperties=_fp_bold(13))
    ax.set_ylabel("平均压缩率 (Subwords / Words)", fontsize=13, fontweight="bold",
                  fontproperties=_fp_bold(13))
    ax.set_title("词表大小对子词压缩率的影响\n(压缩率越低 = 分词颗粒越粗 = 效率越高)",
                 fontsize=14, fontweight="bold", fontproperties=_fp_bold(14))
    ax.set_ylim(0, max(rates) * 1.2)
    ax.grid(axis="y", alpha=0.3, linestyle="--")
    ax.axhline(y=1.0, color="green", linestyle="--", linewidth=1.5,
               label="ideal line (compression=1)")
    ax.legend(fontsize=11, prop=_fp(11))

    plt.tight_layout()
    save_path = os.path.join(OUTPUT_DIR, "compression_rate_comparison.png")
    fig.savefig(save_path, dpi=150, bbox_inches="tight")
    print(f"\n[OK] 图表已保存: {save_path}")
    plt.close(fig)


def plot_oov_analysis(evaluation: dict):
    """
    绘制柱状图：词表大小 vs OOV 比例。
    """
    vocab_sizes = sorted(evaluation.keys())
    oov_ratios = [evaluation[vs]["oov_ratio"] * 100 for vs in vocab_sizes]

    fig, ax = plt.subplots(figsize=(8, 5))
    colors = ["#FF6B6B", "#4ECDC4", "#45B7D1"]
    bars = ax.bar(
        [str(v) for v in vocab_sizes],
        oov_ratios,
        color=colors,
        edgecolor="black",
        linewidth=1.2,
    )

    for bar, ratio in zip(bars, oov_ratios):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + 0.3,
            f"{ratio:.1f}%",
            ha="center", va="bottom",
            fontsize=12, fontweight="bold",
        )

    ax.set_xlabel("词表大小 (Vocabulary Size)", fontsize=13, fontweight="bold",
                  fontproperties=_fp_bold(13))
    ax.set_ylabel("OOV 词比例 (%)", fontsize=13, fontweight="bold",
                  fontproperties=_fp_bold(13))
    ax.set_title("词表大小对 OOV (未登录词) 比例的影响\n(词表越大 = 完整单词收录越多 = OOV 比例越低)",
                 fontsize=14, fontweight="bold", fontproperties=_fp_bold(14))
    ax.grid(axis="y", alpha=0.3, linestyle="--")

    plt.tight_layout()
    save_path = os.path.join(OUTPUT_DIR, "oov_analysis.png")
    fig.savefig(save_path, dpi=150, bbox_inches="tight")
    print(f"[OK] 图表已保存: {save_path}")
    plt.close(fig)


def plot_subword_length_distribution(evaluation: dict):
    """
    绘制分组柱状图：不同词表大小下的平均子词序列长度。
    """
    vocab_sizes = sorted(evaluation.keys())
    avg_pieces = [evaluation[vs]["avg_pieces"] for vs in vocab_sizes]
    avg_words = [evaluation[vs]["avg_words"] for vs in vocab_sizes]

    x = np.arange(len(vocab_sizes))
    width = 0.35

    fig, ax = plt.subplots(figsize=(8, 5))
    bars1 = ax.bar(x - width/2, avg_words, width, label="avg words",
                   color="#95E1D3", edgecolor="black", linewidth=1.2)
    bars2 = ax.bar(x + width/2, avg_pieces, width, label="avg subwords",
                   color="#F38181", edgecolor="black", linewidth=1.2)

    for bar in bars1:
        ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.1,
                f"{bar.get_height():.1f}", ha="center", va="bottom", fontsize=10)
    for bar in bars2:
        ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.1,
                f"{bar.get_height():.1f}", ha="center", va="bottom", fontsize=10)

    ax.set_xlabel("词表大小 (Vocabulary Size)", fontsize=13, fontweight="bold",
                  fontproperties=_fp_bold(13))
    ax.set_ylabel("平均序列长度", fontsize=13, fontweight="bold",
                  fontproperties=_fp_bold(13))
    ax.set_title("不同词表大小下的单词数与子词数对比", fontsize=14, fontweight="bold",
                 fontproperties=_fp_bold(14))
    ax.set_xticks(x)
    ax.set_xticklabels([str(v) for v in vocab_sizes])
    ax.legend(fontsize=11, prop=_fp(11))
    ax.grid(axis="y", alpha=0.3, linestyle="--")

    plt.tight_layout()
    save_path = os.path.join(OUTPUT_DIR, "sequence_length_comparison.png")
    fig.savefig(save_path, dpi=150, bbox_inches="tight")
    print(f"[OK] 图表已保存: {save_path}")
    plt.close(fig)


# ============================================================
# 第三部分：结果展示（文本表格）
# ============================================================

def print_comparison_table(evaluation: dict):
    """
    打印词表大小对比表格。
    """
    print(f"\n{'='*80}")
    print("[结果汇总] 三种词表大小综合对比")
    print(f"{'='*80}")
    print(f"{'指标':<30} {'vocab=1000':<15} {'vocab=5000':<15} {'vocab=10000':<15}")
    print(f"{'-'*75}")

    rows = [
        ("词表大小", [f"{vs}" for vs in sorted(evaluation.keys())]),
        ("平均单词数/句",
         [f"{evaluation[vs]['avg_words']:.1f}" for vs in sorted(evaluation.keys())]),
        ("平均子词数/句",
         [f"{evaluation[vs]['avg_pieces']:.1f}" for vs in sorted(evaluation.keys())]),
        ("平均压缩率",
         [f"{evaluation[vs]['avg_compression_rate']:.3f}" for vs in sorted(evaluation.keys())]),
        ("OOV词数",
         [f"{evaluation[vs]['total_oov']}" for vs in sorted(evaluation.keys())]),
        ("总词数",
         [f"{evaluation[vs]['total_words']}" for vs in sorted(evaluation.keys())]),
        ("OOV比例",
         [f"{evaluation[vs]['oov_ratio']:.2%}" for vs in sorted(evaluation.keys())]),
    ]

    for label, values in rows:
        print(f"{label:<30} {values[0]:<15} {values[1]:<15} {values[2]:<15}")

    print(f"{'='*80}")


def print_segmentation_comparison(evaluation: dict, num_examples: int = 5):
    """
    打印分割样例对比表：原始句子 | voc1000切分 | voc10000切分 | 编码(1000词表)。

    只截取前 num_examples 个句子进行展示，保持输出整洁。
    """
    # 获取各词表大小的 encoder（这里用 1000 和 10000 对比最明显）
    vs_list = sorted(evaluation.keys())
    encoders = {vs: evaluation[vs]["encoder"] for vs in vs_list}
    smallest_vs = vs_list[0]   # 1000
    largest_vs = vs_list[-1]   # 10000

    # 从 batch_result 中取句子详情
    details_small = evaluation[smallest_vs]["batch_result"]["sentence_details"]
    details_large = evaluation[largest_vs]["batch_result"]["sentence_details"]

    print(f"\n{'='*100}")
    print(f"[分割样例对比] 词表 {smallest_vs} vs 词表 {largest_vs}")
    print(f"{'='*100}")

    for i in range(min(num_examples, len(details_small))):
        orig = details_small[i]["text"]
        pieces_s = " | ".join(details_small[i]["pieces"][:15])  # 最多展示 15 个子词
        pieces_l = " | ".join(details_large[i]["pieces"][:15])
        ids_s = str(details_small[i]["ids"][:15])

        if len(details_small[i]["pieces"]) > 15:
            pieces_s += " | ..."
        if len(details_large[i]["pieces"]) > 15:
            pieces_l += " | ..."
        if len(details_small[i]["ids"]) > 15:
            ids_s += " , ..."

        print(f"\n{'-'*100}")
        print(f"  原始句子:         {orig}")
        print(f"  vocab={smallest_vs} 切分:  {pieces_s}")
        print(f"  vocab={largest_vs} 切分: {pieces_l}")
        print(f"  对应编码 ({smallest_vs}): [{ids_s}]")

    print(f"\n{'='*100}")


def print_oov_details(evaluation: dict):
    """
    打印 OOV 词处理详情（用小词表展示拆分效果）。
    """
    smallest_vs = sorted(evaluation.keys())[0]
    details = evaluation[smallest_vs]["batch_result"]["sentence_details"]

    print(f"\n{'='*80}")
    print(f"[OOV拆分详情] 词表大小 = {smallest_vs} (小词表下 OOV 拆分最明显)")
    print(f"{'='*80}")

    all_oov = []
    for sent_detail in details:
        for word, pieces, count in sent_detail["oov_details"]:
            all_oov.append((word, pieces, count))

    if all_oov:
        print(f"{'单词':<25} {'拆分结果':<50} {'子词数':<8}")
        print(f"{'-'*83}")
        for word, pieces, count in all_oov[:20]:  # 最多展示20个
            pieces_str = " + ".join(pieces)
            print(f"{word:<25} {pieces_str:<50} {count:<8}")
    else:
        print("  (未检测到 OOV 词 — 所有单词均在词表中)")

    print(f"{'='*80}")


# ============================================================
# 第四部分：主流程
# ============================================================

def main():
    """实验主入口"""
    print("=" * 62)
    print("  子词嵌入方法完成英语句子分词任务 — 课程设计实验")
    print("  使用 SentencePiece BPE 算法 | 多词表大小对比评估")
    print("=" * 62)

    # ==================== 阶段一：数据准备与模型训练 ====================
    print(f"\n{'#'*60}")
    print(f"# 阶段一：数据准备与模型训练")
    print(f"{'#'*60}")

    trainer = SubwordTokenizerTrainer(data_dir=DATA_DIR, model_dir=MODEL_DIR)
    model_paths = trainer.run_full_training(
        vocab_sizes=VOCAB_SIZES,
        lowercase=True,
        keep_punctuation=True,
    )

    # ==================== 阶段二：模型评估 ====================
    print(f"\n{'#'*60}")
    print(f"# 阶段二：模型评估")
    print(f"{'#'*60}")

    evaluation = evaluate_models(model_paths, TEST_SENTENCES)

    # ==================== 阶段三：编码-解码闭环验证 ====================
    print(f"\n{'#'*60}")
    print(f"# 阶段三：编码-解码闭环验证")
    print(f"{'#'*60}")

    # 使用无标点的句子做闭环验证（text8 不含标点符号）
    # 确保编码-解码完全可逆
    test_sents_for_roundtrip = [
        "the unhappiness of chatgpt users is a serious problem",
        "machine learning algorithms require substantial computational resources",
        "the cat sat on the mat",
    ]

    for vs in VOCAB_SIZES:
        encoder = evaluation[vs]["encoder"]
        test_sent = test_sents_for_roundtrip[0]  # 用无标点句子做往返验证
        encoded = encoder.encode(test_sent)
        decoded = encoder.decode(encoded["ids"])
        match = encoder.verify_roundtrip(test_sent)

        print(f"\n  vocab_size={vs}:")
        print(f"    原始句子:   {test_sent}")
        print(f"    规范化后:   {encoded['clean_text']}")
        print(f"    子词切分:   {' | '.join(encoded['pieces'][:20])}")
        print(f"    Token IDs:  {encoded['ids'][:20]}")
        print(f"    解码还原:   {decoded}")
        print(f"    闭环验证:   {'[PASS]' if match else '[FAIL]'}")

    # ==================== 阶段四：可视化 ====================
    print(f"\n{'#'*60}")
    print(f"# 阶段四：结果可视化")
    print(f"{'#'*60}")

    plot_compression_rate(evaluation)
    plot_oov_analysis(evaluation)
    plot_subword_length_distribution(evaluation)

    # ==================== 阶段五：结果汇总与对比分析 ====================
    print(f"\n{'#'*60}")
    print(f"# 阶段五：结果汇总与对比分析")
    print(f"{'#'*60}")

    print_comparison_table(evaluation)
    print_segmentation_comparison(evaluation, num_examples=5)
    print_oov_details(evaluation)

    # ==================== 阶段六：困惑度说明 ====================
    print(f"\n{'#'*60}")
    print(f"# 阶段六：困惑度 (Perplexity) 评估说明")
    print(f"{'#'*60}")
    explain_perplexity()

    # ==================== 完成 ====================
    print(f"\n{'#'*60}")
    print(f"# 实验完成！")
    print(f"# 所有输出文件:")
    print(f"#   模型文件: {MODEL_DIR}/bpe_model_vocab*.model")
    print(f"#   词表文件: {MODEL_DIR}/bpe_model_vocab*.vocab")
    print(f"#   图表输出: {OUTPUT_DIR}/*.png")
    print(f"#   预处理语料: {DATA_DIR}/{os.path.basename(trainer.preprocessed_path)}")
    print(f"{'#'*60}")


if __name__ == "__main__":
    main()
