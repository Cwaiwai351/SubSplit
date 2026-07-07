# ============================================================
# 子词分词系统 — Gradio 图形化交互界面（美化版）
# 启动方式: python app.py
# 浏览器访问: http://127.0.0.1:7860
# 备份文件: app_backup.py
# ============================================================

import os
import sys
import datetime
import gradio as gr

from subword_tokenizer import (
    SentenceEncoder,
    MODEL_DIR,
    MODEL_PREFIX_TEMPLATE,
)

# ==================== 全局配置 ====================

VOCAB_SIZES = [1000, 5000, 10000]
OUTPUT_DIR = "output"
ENCODERS: dict = {}

TEST_SENTENCES = [
    "the unhappiness of chatgpt users is a serious problem",
    "machine learning algorithms require substantial computational resources",
    "hello world how are you doing today",
    "neuralink develops biocompatible microelectrodes for brain computer interfaces",
    "the cat sat on the mat",
    "unbelievably the antidisestablishmentarianism movement gained traction",
    "i would like to order a pizza with extra cheese please",
    "subword tokenization improves multilingual natural language processing",
    "the year two thousand twenty four saw significant advances in artificial intelligence research",
    "the unprecedented development of transformer based architectures has revolutionized how we approach sequence modeling tasks",
]

# ==================== 模型预加载 ====================

def load_all_models() -> dict:
    global ENCODERS
    print("[Start] Loading models...")
    for vs in VOCAB_SIZES:
        model_path = os.path.join(
            MODEL_DIR, MODEL_PREFIX_TEMPLATE.format(vocab_size=vs) + ".model"
        )
        if os.path.exists(model_path):
            enc = SentenceEncoder(model_path)
            ENCODERS[vs] = enc
            print(f"  [OK] vocab={vs} (actual size: {enc.vocab_size})")
        else:
            print(f"  [WARN] Model not found: {model_path}")
    return ENCODERS


# ==================== UI 回调函数 ====================

def get_model_info_card(vocab_size: int) -> str:
    """以 HTML 卡片形式展示模型信息"""
    if vocab_size not in ENCODERS:
        return '<div style="color:#e74c3c;padding:20px;">模型未加载</div>'

    enc = ENCODERS[vocab_size]
    model_path = os.path.join(
        MODEL_DIR, MODEL_PREFIX_TEMPLATE.format(vocab_size=vocab_size) + ".model"
    )
    model_kb = os.path.getsize(model_path) / 1024

    colors = {1000: "#FF6B6B", 5000: "#4ECDC4", 10000: "#667eea"}
    labels = {1000: "小词表", 5000: "中词表", 10000: "大词表"}
    color = colors.get(vocab_size, "#667eea")
    label = labels.get(vocab_size, "")

    return f"""
    <div style="display:flex;align-items:center;gap:16px;padding:4px 0;">
        <div style="
            background:{color};color:white;border-radius:12px;
            padding:10px 18px;text-align:center;min-width:90px;
            box-shadow:0 4px 12px {color}44;
        ">
            <div style="font-size:11px;opacity:0.9;">{label}</div>
            <div style="font-size:28px;font-weight:900;">{enc.vocab_size}</div>
        </div>
        <div style="display:grid;grid-template-columns:auto auto;gap:2px 16px;font-size:13px;color:#444;">
            <span>算法</span><span style="font-weight:600;">BPE (Byte Pair Encoding)</span>
            <span>模型大小</span><span style="font-weight:600;">{model_kb:.1f} KB</span>
            <span>训练语料</span><span style="font-weight:600;">text8（维基百科 1亿字符）</span>
            <span>字符覆盖</span><span style="font-weight:600;">100%</span>
        </div>
    </div>
    """


def tokenize_single(sentence: str, vocab_size: int):
    """对单句进行分词与编码"""
    if not sentence or not sentence.strip():
        return "", "", "", "", "请输入句子！"
    if vocab_size not in ENCODERS:
        return "", "", "", "", f"模型 vocab={vocab_size} 未加载"

    enc = ENCODERS[vocab_size]
    encoded = enc.encode(sentence)
    decoded = enc.decode(encoded["ids"])
    roundtrip_ok = enc.verify_roundtrip(sentence)

    pieces_display = " | ".join(encoded["pieces"])
    ids_display = str(encoded["ids"])

    oov = enc.analyze_oov(sentence)
    oov_lines = []
    for word, pieces, cnt in oov["details"]:
        oov_lines.append(f"  {word}  ->  {' + '.join(pieces)}    (拆分为 {cnt} 个子词)")
    oov_display = "\n".join(oov_lines) if oov_lines else "（所有单词均在词表中，无需拆分）"

    cr = enc.compute_compression_rate(sentence)
    words_count = len(sentence.lower().strip().split())
    status = "通过 (编码-解码完全可逆)" if roundtrip_ok else "注意 (含未收录字符)"

    summary = (
        f"单词数: {words_count}  |  "
        f"子词数: {encoded['num_pieces']}  |  "
        f"压缩率: {cr:.3f}  |  "
        f"OOV词: {oov['oov_words']}/{oov['total_words']}  |  "
        f"闭环验证: {status}"
    )
    return pieces_display, ids_display, decoded, oov_display, summary


def compare_all_models(sentence: str):
    """一键对比3个模型"""
    if not sentence or not sentence.strip():
        empty = "（请输入句子后点击对比）"
        return empty, empty, empty, empty, empty, empty, empty

    rows_data = {}
    for vs in VOCAB_SIZES:
        if vs not in ENCODERS:
            continue
        enc = ENCODERS[vs]
        encoded = enc.encode(sentence)
        oov = enc.analyze_oov(sentence)
        cr = enc.compute_compression_rate(sentence)
        rows_data[vs] = {
            "pieces": " | ".join(encoded["pieces"]),
            "ids": str(encoded["ids"]),
            "num": encoded["num_pieces"],
            "cr": cr,
            "oov": oov["oov_words"],
            "total": oov["total_words"],
            "words": len(sentence.lower().strip().split()),
        }

    table = """| 指标 | vocab=1000 | vocab=5000 | vocab=10000 |
|------|-----------|-----------|------------|
"""
    for label, key in [("单词数", "words"), ("子词数", "num"), ("压缩率", "cr"), ("OOV词数", "oov")]:
        vals = []
        for vs in VOCAB_SIZES:
            val = rows_data.get(vs, {}).get(key, "-")
            if key == "cr" and isinstance(val, float):
                vals.append(f"{val:.3f}")
            elif key == "oov" and vs in rows_data:
                vals.append(f"{val}/{rows_data[vs]['total']}")
            else:
                vals.append(str(val))
        table += f"| {label} | {vals[0]} | {vals[1]} | {vals[2]} |\n"

    rd = rows_data
    seg_1000 = f"**vocab=1000** ({rd.get(1000, {}).get('num', '-')} 子词):\n> {rd.get(1000, {}).get('pieces', '-')}"
    seg_5000 = f"**vocab=5000** ({rd.get(5000, {}).get('num', '-')} 子词):\n> {rd.get(5000, {}).get('pieces', '-')}"
    seg_10000 = f"**vocab=10000** ({rd.get(10000, {}).get('num', '-')} 子词):\n> {rd.get(10000, {}).get('pieces', '-')}"
    ids_1000 = f"**vocab=1000 IDs:** {rd.get(1000, {}).get('ids', '-')[:300]}"
    ids_5000 = f"**vocab=5000 IDs:** {rd.get(5000, {}).get('ids', '-')[:300]}"
    ids_10000 = f"**vocab=10000 IDs:** {rd.get(10000, {}).get('ids', '-')[:300]}"

    return table, seg_1000, seg_5000, seg_10000, ids_1000, ids_5000, ids_10000


def get_performance_html():
    """性能仪表盘 HTML 卡片（美化版）"""
    cards = ""
    config = {
        1000: {"color": "#FF6B6B", "label": "小词表", "icon": "S", "desc": "精细拆分，OOV适应性强"},
        5000: {"color": "#4ECDC4", "label": "中词表", "icon": "M", "desc": "效率与覆盖的平衡点"},
        10000: {"color": "#667eea", "label": "大词表", "icon": "L", "desc": "粗粒度，更多完整单词"},
    }
    for vs in VOCAB_SIZES:
        if vs not in ENCODERS:
            continue
        enc = ENCODERS[vs]
        batch = enc.batch_analyze(TEST_SENTENCES)
        cr = batch["avg_compression_rate"]
        oov_ratio = batch["total_oov"] / batch["total_words"] if batch["total_words"] > 0 else 0
        cfg = config[vs]
        c = cfg["color"]

        cards += f"""
        <div style="
            background:#fff;border-radius:16px;padding:20px 16px;margin:8px;
            text-align:center;min-width:200px;flex:1;
            box-shadow:0 2px 16px rgba(0,0,0,0.07);
            border-top:4px solid {c};
            transition:transform 0.2s;
        " onmouseover="this.style.transform='translateY(-4px)'" onmouseout="this.style.transform='translateY(0)'">
            <div style="
                background:{c};color:white;width:48px;height:48px;
                border-radius:12px;display:flex;align-items:center;justify-content:center;
                margin:0 auto 12px;font-size:20px;font-weight:900;
                box-shadow:0 4px 12px {c}44;
            ">{cfg['icon']}</div>
            <div style="font-size:14px;color:{c};font-weight:700;">{cfg['label']} · vocab={vs}</div>
            <div style="font-size:30px;font-weight:900;color:#1a1a2e;margin:6px 0;">{enc.vocab_size}</div>
            <div style="color:#999;font-size:11px;">{cfg['desc']}</div>
            <div style="
                background:#f8f9fa;border-radius:10px;padding:12px;margin-top:12px;
                display:grid;grid-template-columns:1fr 1fr;gap:6px 8px;
                text-align:left;font-size:12px;
            ">
                <div>平均压缩率</div><div style="font-weight:700;text-align:right;color:{c};">{cr:.3f}</div>
                <div>平均子词/句</div><div style="font-weight:700;text-align:right;">{batch['avg_pieces']:.1f}</div>
                <div>平均单词/句</div><div style="font-weight:700;text-align:right;">{batch['avg_words']:.1f}</div>
                <div>OOV词比例</div><div style="font-weight:700;text-align:right;">{oov_ratio:.1%}</div>
            </div>
        </div>"""
    return f'<div style="display:flex;flex-wrap:wrap;justify-content:center;gap:8px;">{cards}</div>'


# --------- 历史记录 ----------

_history: list = []

def add_to_history(sentence: str, vocab_size: int):
    global _history
    if not sentence or not sentence.strip():
        return format_history()
    if vocab_size not in ENCODERS:
        return format_history()
    enc = ENCODERS[vocab_size]
    encoded = enc.encode(sentence)
    decoded = enc.decode(encoded["ids"])
    _history.insert(0, {
        "time": datetime.datetime.now().strftime("%H:%M:%S"),
        "sentence": sentence.strip(),
        "vocab": vocab_size,
        "pieces": " | ".join(encoded["pieces"]),
        "ids": str(encoded["ids"]),
        "decoded": decoded,
    })
    if len(_history) > 50:
        _history = _history[:50]
    return format_history()

def format_history() -> str:
    if not _history:
        return "（暂无历史记录）"
    return "\n".join(
        f"[{r['time']}] vocab={r['vocab']} | {r['sentence'][:70]}"
        for r in _history[:20]
    )

def get_history_detail(index_val):
    try:
        idx = int(index_val) - 1
        if 0 <= idx < len(_history):
            r = _history[idx]
            return r["sentence"], f"vocab={r['vocab']}", r["pieces"], r["ids"], r["decoded"]
    except (ValueError, IndexError):
        pass
    return "", "", "", "", ""

def export_history():
    if not _history:
        return "无历史记录可导出"
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    filepath = os.path.join(OUTPUT_DIR, "tokenization_history.txt")
    with open(filepath, "w", encoding="utf-8") as f:
        f.write("=" * 70 + "\n")
        f.write("  子词分词系统 - 历史记录\n")
        f.write(f"  导出时间: {datetime.datetime.now()}\n")
        f.write("=" * 70 + "\n\n")
        for i, r in enumerate(_history, 1):
            f.write(f"--- 记录 #{i} ---\n")
            f.write(f"  时间:      {r['time']}\n")
            f.write(f"  模型:      vocab={r['vocab']}\n")
            f.write(f"  原始句子:  {r['sentence']}\n")
            f.write(f"  子词切分:  {r['pieces']}\n")
            f.write(f"  Token IDs: {r['ids']}\n")
            f.write(f"  解码还原:  {r['decoded']}\n\n")
    return f"已导出到: {filepath}"


# ==================== 构建 Gradio 界面 ====================

CSS = """
/* ---- 桌面宽屏布局：Gradio 6.x 默认将内容限制在 ~720px，以下全部撑开 ---- */
/* 根容器占满屏幕 */
gradio-app,
.gradio-container {
    max-width: 100vw !important;
    width: 100% !important;
    margin: 0 !important;
}

/* 内部所有 div 容器去掉宽度限制 */
.gradio-container > div,
.gradio-container > div > div,
.gradio-container > div > div > div {
    max-width: 100% !important;
}

/* 覆盖 Gradio 硬编码的固定宽度 */
.gradio-container [style*=\"max-width\"],
.gradio-container div[style*=\"max-width\"] {
    max-width: 100% !important;
}

/* 给内容适当的边距，不会贴边 */
.gradio-container {
    padding-left: 24px !important;
    padding-right: 24px !important;
}

/* ---- 顶栏横幅（亮色渐变，白色文字清晰可读）---- */
.header-banner {
    background: linear-gradient(135deg, #4f46e5 0%, #6366f1 30%, #818cf8 60%, #a78bfa 100%) !important;
    color: #ffffff !important;
    border-radius: 18px !important;
    padding: 28px 30px 24px !important;
    margin-bottom: 24px !important;
    position: relative !important;
    overflow: hidden !important;
    box-shadow: 0 6px 24px rgba(99,102,241,0.30) !important;
}
.header-banner::before {
    content: '';
    position: absolute; top: -50%; right: -8%;
    width: 260px; height: 260px;
    background: radial-gradient(circle, rgba(255,255,255,0.10) 0%, transparent 70%);
    border-radius: 50%;
}
.header-banner h2 {
    margin: 0 0 6px !important;
    font-size: 1.8em !important;
    font-weight: 800 !important;
    letter-spacing: 0.02em !important;
    color: #ffffff !important;
    text-shadow: 0 1px 3px rgba(0,0,0,0.15);
}
.header-banner p {
    margin: 0 !important;
    opacity: 0.95 !important;
    font-size: 0.95em !important;
    font-weight: 400 !important;
    color: #e8e8ff !important;
}
.header-banner .badge-row {
    margin-top: 12px !important;
    display: flex !important;
    gap: 8px !important;
    flex-wrap: wrap !important;
}
.header-badge {
    background: rgba(255,255,255,0.18) !important;
    backdrop-filter: blur(6px) !important;
    padding: 4px 14px !important;
    border-radius: 20px !important;
    font-size: 0.82em !important;
    color: #ffffff !important;
    border: 1px solid rgba(255,255,255,0.25) !important;
    display: inline-block !important;
}
.header-banner * { position: relative; z-index: 1; }

/* ---- 分隔标题 ---- */
.section-title {
    font-size: 1.05em !important;
    font-weight: 700 !important;
    color: #2d2d4e !important;
    padding-bottom: 8px !important;
    margin: 12px 0 14px !important;
    border-bottom: 3px solid #667eea !important;
    display: inline-block !important;
}

/* ---- 页脚 ---- */
.app-footer {
    text-align: center !important;
    padding: 20px 0 0 !important;
    border-top: 1px solid #eef0f4 !important;
    margin-top: 36px !important;
    color: #999 !important;
    font-size: 0.82em !important;
}
.app-footer a { color: #667eea !important; text-decoration: none !important; }

/* ---- 隐藏 Gradio 默认页脚 ---- */
footer { display: none !important; }
"""


def build_ui():
    """构建美化版 Gradio Blocks 界面"""

    theme = gr.themes.Soft(
        primary_hue="indigo",
        secondary_hue="blue",
        neutral_hue="slate",
        font=gr.themes.GoogleFont("Inter"),
    )

    with gr.Blocks(title="子词分词系统 · SentencePiece BPE", fill_width=True) as app:

        # 通过 JavaScript 动态注入 CSS（Gradio 6.x 最可靠方式）
        gr.HTML(f"""<script>
(function() {{
    var s = document.createElement('style');
    s.textContent = `{CSS}`;
    document.head.appendChild(s);
}})();
</script>""")

        # ============ 顶栏横幅 ============
        gr.HTML("""
        <div class="header-banner">
            <h2>英语句子子词自动分词系统</h2>
            <p>基于 SentencePiece BPE 算法 · 三种词表大小对比 · 未登录词自适应处理</p>
            <div class="badge-row">
                <span class="header-badge">BPE 子词分词</span>
                <span class="header-badge">vocab 1K / 5K / 10K</span>
                <span class="header-badge">OOV 自适应</span>
                <span class="header-badge">text8 维基百科语料</span>
            </div>
        </div>
        """)

        # ============ 模型选择区（卡片风格） ============
        with gr.Row(equal_height=True):
            with gr.Column(scale=1):
                vocab_dropdown = gr.Dropdown(
                    choices=[(f"vocab_size = {vs}  ({['小词表','中词表','大词表'][idx]})", vs)
                             for idx, vs in enumerate(VOCAB_SIZES)],
                    value=VOCAB_SIZES[1],
                    label="选择模型",
                    interactive=True,
                )
            with gr.Column(scale=2):
                model_info_html = gr.HTML(value=get_model_info_card(VOCAB_SIZES[1]))

        vocab_dropdown.change(
            fn=lambda vs: get_model_info_card(vs),
            inputs=[vocab_dropdown],
            outputs=[model_info_html],
        )

        # ============ 主标签页 ============
        with gr.Tabs():

            # ===== Tab 1：分词与编码 =====
            with gr.TabItem("分词与编码"):
                gr.HTML('<div class="section-title">输入句子进行分词编码</div>')

                with gr.Row(equal_height=True):
                    input_sentence = gr.Textbox(
                        label="输入英语句子",
                        placeholder="试试包含 OOV 词的句子，例如: The unhappiness of chatgpt users is a serious problem",
                        lines=2, scale=5,
                    )
                    with gr.Column(scale=1, min_width=130):
                        encode_btn = gr.Button("分词与编码", variant="primary", size="lg")
                        add_history_btn = gr.Button("加入历史记录", variant="secondary", size="sm")

                gr.HTML('<div class="section-title">编码结果</div>')

                with gr.Row():
                    with gr.Column():
                        pieces_output = gr.Textbox(
                            label="子词切分（用 | 分隔各子词单元）",
                            lines=3, interactive=False,
                        )
                    with gr.Column():
                        ids_output = gr.Textbox(
                            label="Token IDs 编码序列",
                            lines=3, interactive=False,
                        )

                with gr.Row():
                    decoded_output = gr.Textbox(label="解码还原", interactive=False)
                    summary_output = gr.Textbox(
                        label="统计摘要（单词数 · 子词数 · 压缩率 · OOV数 · 闭环验证）",
                        interactive=False,
                    )

                oov_detail_output = gr.Textbox(
                    label="OOV 词拆分详情（展示每个未登录词如何被拆分为已知子词）",
                    lines=4, interactive=False,
                )

                encode_btn.click(
                    fn=tokenize_single,
                    inputs=[input_sentence, vocab_dropdown],
                    outputs=[pieces_output, ids_output, decoded_output, oov_detail_output, summary_output],
                )
                add_history_btn.click(
                    fn=add_to_history, inputs=[input_sentence, vocab_dropdown], outputs=[],
                ).then(lambda: gr.Info("已加入历史记录", duration=2))

            # ===== Tab 2：多模型对比 =====
            with gr.TabItem("多模型对比"):
                gr.HTML('<div class="section-title">一键对比三种词表大小的分词效果</div>')

                with gr.Row():
                    compare_input = gr.Textbox(
                        label="输入英语句子",
                        placeholder="例如: The unhappiness of chatgpt users is a serious problem",
                        lines=2, scale=4,
                    )
                    compare_btn = gr.Button("一键对比", variant="primary", size="lg", scale=1)

                gr.HTML('<div class="section-title">指标对比</div>')
                metrics_table = gr.Markdown("（输入句子后点击「一键对比」查看三模型并排对比结果）")

                gr.HTML('<div class="section-title">子词切分对照</div>')
                with gr.Row():
                    with gr.Column():
                        seg_1000 = gr.Markdown()
                    with gr.Column():
                        seg_5000 = gr.Markdown()
                    with gr.Column():
                        seg_10000 = gr.Markdown()

                gr.HTML('<div class="section-title">Token ID 编码对照</div>')
                with gr.Row():
                    ids_1000_out = gr.Textbox(label="vocab=1000", lines=2, interactive=False)
                    ids_5000_out = gr.Textbox(label="vocab=5000", lines=2, interactive=False)
                    ids_10000_out = gr.Textbox(label="vocab=10000", lines=2, interactive=False)

                compare_btn.click(
                    fn=compare_all_models, inputs=[compare_input],
                    outputs=[metrics_table, seg_1000, seg_5000, seg_10000,
                             ids_1000_out, ids_5000_out, ids_10000_out],
                )

            # ===== Tab 3：性能指标与图表 =====
            with gr.TabItem("性能指标与图表"):
                gr.HTML('<div class="section-title">模型性能仪表盘（基于 10 句测试集统计）</div>')

                with gr.Row():
                    refresh_perf_btn = gr.Button("刷新指标", variant="secondary", size="sm", scale=1)
                dashboard_html = gr.HTML(value=get_performance_html())
                refresh_perf_btn.click(fn=get_performance_html, inputs=[], outputs=[dashboard_html])

                gr.HTML('<div class="section-title" style="margin-top:12px;">实验可视化图表</div>')

                def load_chart(filename: str):
                    path = os.path.join(OUTPUT_DIR, filename)
                    return path if os.path.exists(path) else None

                with gr.Row():
                    chart1 = gr.Image(label="词表大小 vs 压缩率", scale=1, type="filepath")
                    chart2 = gr.Image(label="词表大小 vs OOV 词比例", scale=1, type="filepath")
                with gr.Row():
                    chart3 = gr.Image(label="不同词表下的单词数 vs 子词数对比", type="filepath")

                refresh_chart_btn = gr.Button("刷新图表", variant="secondary")
                refresh_chart_btn.click(
                    fn=lambda: (
                        load_chart("compression_rate_comparison.png"),
                        load_chart("oov_analysis.png"),
                        load_chart("sequence_length_comparison.png"),
                    ),
                    inputs=[], outputs=[chart1, chart2, chart3],
                )

            # ===== Tab 4：历史记录与导出 =====
            with gr.TabItem("历史记录与导出"):
                gr.HTML('<div class="section-title">最近的分词记录（时间倒序，最多 50 条）</div>')

                with gr.Row():
                    with gr.Column(scale=3):
                        history_list = gr.Textbox(
                            label="记录列表",
                            lines=14, interactive=False,
                            value="（暂无历史记录，请先在「分词与编码」页进行分词）",
                        )
                    with gr.Column(scale=1, min_width=150):
                        history_index = gr.Number(label="输入编号查看", value=1, precision=0, minimum=1)
                        show_detail_btn = gr.Button("查看该条详情", variant="secondary")
                        export_btn = gr.Button("导出全部记录 (.txt)", variant="primary")
                        export_status = gr.Textbox(label="导出状态", interactive=False, show_label=False)
                        gr.Button("刷新记录列表", variant="secondary", size="sm").click(
                            fn=format_history, inputs=[], outputs=[history_list],
                        )

                gr.HTML('<div class="section-title" style="margin-top:8px;">记录详情</div>')

                detail_sentence = gr.Textbox(label="原始句子", interactive=False)
                detail_vocab = gr.Textbox(label="使用模型", interactive=False)
                with gr.Row():
                    detail_pieces = gr.Textbox(label="子词切分", lines=3, interactive=False)
                    detail_ids = gr.Textbox(label="Token IDs", lines=3, interactive=False)
                detail_decoded = gr.Textbox(label="解码还原", interactive=False)

                show_detail_btn.click(
                    fn=get_history_detail, inputs=[history_index],
                    outputs=[detail_sentence, detail_vocab, detail_pieces, detail_ids, detail_decoded],
                )
                export_btn.click(fn=export_history, inputs=[], outputs=[export_status])

        # ============ 页脚 ============
        gr.HTML("""
        <div class="app-footer">
            <p>
                <strong>子词分词系统</strong> &copy; 2026 课程设计项目 ·
                基于 <a href="https://github.com/google/sentencepiece" target="_blank">Google SentencePiece</a> (BPE) ·
                语料来源 <a href="http://mattmahoney.net/dc/text8.zip" target="_blank">text8</a>
            </p>
            <p style="font-size:0.85em;margin-top:4px;">
                建议输入含 OOV 词的句子体验子词拆分效果 —— 如 <code>unhappiness</code> <code>chatgpt</code> <code>antidisestablishmentarianism</code>
            </p>
        </div>
        """)

    return app, theme


# ==================== 主入口 ====================

def main():
    print("=" * 60)
    print("  Subword Tokenization System - Gradio GUI (Beautified)")
    print("  Powered by SentencePiece BPE")
    print("=" * 60)

    load_all_models()

    if not ENCODERS:
        print("\n[ERROR] No models found!")
        print("Please run 'python main.py' first to train the models.")
        sys.exit(1)

    app, theme = build_ui()

    print("\n[Start] Launching Gradio server...")
    print("  Local URL:  http://127.0.0.1:7860")
    print("  Press Ctrl+C to stop\n")

    app.launch(
        server_name="127.0.0.1",
        server_port=7860,
        share=False,
        inbrowser=True,
        show_error=True,
        theme=theme,
        css=CSS,
    )


if __name__ == "__main__":
    main()
