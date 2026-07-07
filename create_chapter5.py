# ============================================================
# 创建第五章 Word 文档：系统实现
# 独立 .docx 文件，用户自行插入到主报告中
# ============================================================
from docx import Document
from docx.shared import Pt, Cm, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
import os

doc = Document()

# ---------- 页面设置 ----------
for section in doc.sections:
    section.top_margin = Cm(2.5)
    section.bottom_margin = Cm(2.5)
    section.left_margin = Cm(3.0)
    section.right_margin = Cm(2.5)

# ---------- 确保样式存在 ----------
# 主报告使用黑体三号(16pt)作章标题、黑体四号(14pt)作节标题、宋体小四(12pt)作正文
# 尝试使用主报告的样式名，不存在则用默认

style_chapter = doc.styles['Heading 1']
style_chapter.font.name = '黑体'
style_chapter.font.size = Pt(16)
style_chapter.font.bold = True
style_chapter.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
style_chapter.paragraph_format.space_before = Pt(6)
style_chapter.paragraph_format.space_after = Pt(6)
# 设置中文字体
rPr = style_chapter.element.get_or_add_rPr()
rFonts = rPr.makeelement(qn('w:rFonts'), {})
rFonts.set(qn('w:eastAsia'), '黑体')
rPr.insert(0, rFonts)

style_section = doc.styles['Heading 2']
style_section.font.name = '黑体'
style_section.font.size = Pt(14)
style_section.font.bold = True
style_section.paragraph_format.space_before = Pt(6)
style_section.paragraph_format.space_after = Pt(6)
rPr2 = style_section.element.get_or_add_rPr()
rFonts2 = rPr2.makeelement(qn('w:rFonts'), {})
rFonts2.set(qn('w:eastAsia'), '黑体')
rPr2.insert(0, rFonts2)

style_body = doc.styles['Normal']
style_body.font.name = '宋体'
style_body.font.size = Pt(12)
style_body.paragraph_format.line_spacing = 1.5
style_body.paragraph_format.first_line_indent = Pt(24)  # 两字符缩进
rPr3 = style_body.element.get_or_add_rPr()
rFonts3 = rPr3.makeelement(qn('w:rFonts'), {})
rFonts3.set(qn('w:eastAsia'), '宋体')
rPr3.insert(0, rFonts3)


def add_chapter_title(text):
    """添加章标题（Heading 1, 黑体三号居中）"""
    para = doc.add_paragraph(text, style='Heading 1')
    return para

def add_section_title(text):
    """添加节标题（Heading 2, 黑体四号）"""
    para = doc.add_paragraph(text, style='Heading 2')
    return para

def add_body(text):
    """添加正文段落（宋体小四，1.5倍行距，首行缩进）"""
    para = doc.add_paragraph(text, style='Normal')
    return para

def add_code_block(code_text):
    """添加代码块（等宽字体，灰色背景提示）"""
    para = doc.add_paragraph()
    para.style = doc.styles['Normal']
    para.paragraph_format.first_line_indent = Pt(0)
    para.paragraph_format.space_before = Pt(6)
    para.paragraph_format.space_after = Pt(6)
    run = para.add_run(code_text)
    run.font.name = 'Consolas'
    run.font.size = Pt(9)
    run.font.color.rgb = None  # 黑色
    return para

def add_note(text):
    """添加截图提示段落（加粗提示）"""
    para = doc.add_paragraph()
    para.paragraph_format.first_line_indent = Pt(0)
    run = para.add_run(text)
    run.font.name = '宋体'
    run.font.size = Pt(11)
    run.font.bold = True
    return para


# ================================================================
# 第五章正文开始
# ================================================================

add_chapter_title("第5章 系统实现")

# ---------- 5.1 ----------
add_section_title("5.1 开发环境搭建")

add_body(
    "本系统的开发环境基于Windows 11操作系统，使用Python 3.10作为开发语言。"
    "与传统的深度学习项目不同，本系统不依赖TensorFlow或PyTorch等大型深度学习框架——"
    "SentencePiece BPE分词模型的训练是纯粹的统计算法，完全在CPU上运行，无需GPU加速。"
    "环境搭建步骤极为简洁，仅需以下三步："
)

add_body(
    "第一步，安装Python 3.8或更高版本（推荐Python 3.10）。在Windows系统下，"
    "可从Python官网（https://www.python.org）下载安装包，安装时勾选\"Add Python to PATH\"选项，"
    "以确保python和pip命令可在终端中直接使用。安装完成后，在终端执行python --version确认版本号。"
)

add_body(
    "第二步，安装项目依赖。打开终端（推荐Git Bash或Windows Terminal），"
    "将工作目录切换到项目根文件夹，执行以下命令一键安装所有依赖："
)

add_code_block("cd 子词嵌入英语分词系统\npip install -r requirements.txt")

add_body(
    "requirements.txt中列出了六个依赖包：sentencepiece≥0.2.0（BPE分词模型训练与推理引擎）、"
    "matplotlib≥3.5.0（实验图表绘制）、numpy≥1.21.0（数值计算基础库）、"
    "requests≥2.25.0（HTTP下载text8语料）、tqdm≥4.60.0（进度条显示）、"
    "gradio≥4.0.0（Web图形化交互界面）。所有依赖均为纯Python包，无需编译C扩展或配置CUDA环境，"
    "安装过程通常在1分钟内完成。"
)

add_body(
    "第三步，运行实验脚本验证环境。在终端执行python main.py，系统将自动完成"
    "语料下载、文本预处理、BPE模型训练、模型评估和图表生成的全流程。"
    "如果所有步骤正常完成（终端末尾输出\"实验完成！\"），说明开发环境配置成功。"
    "此外，执行python app.py可启动Gradio图形化交互界面，在浏览器中访问"
    "http://127.0.0.1:7860即可使用系统的全部交互功能。"
    "开发工具方面，本项目使用VS Code作为代码编辑器，配合Git Bash终端完成所有开发和调试工作。"
)

# ---------- 5.2 ----------
add_section_title("5.2 数据读取与预处理模块实现")

add_body(
    "数据读取与预处理模块封装在SubwordTokenizerTrainer类中（位于subword_tokenizer.py）。"
    "该类的构造函数__init__(data_dir, model_dir)负责创建data/和models/两个目录，"
    "并设置原始语料路径和预处理输出路径。类中包含四个核心方法，职责分明："
)

add_body(
    "download_text8()方法实现text8语料的自动获取。首先检查data/text8文件是否已存在，"
    "若已存在则直接返回路径（避免重复下载）；若不存在，则使用requests库从"
    "http://mattmahoney.net/dc/text8.zip以流式传输方式下载约31MB的ZIP压缩包，"
    "通过iter_content(chunk_size=8192)分块写入磁盘以节省内存；下载完成后使用Python标准库"
    "zipfile解压出约100MB的原始text8文件，并删除临时ZIP文件释放空间。"
    "该方法的关键代码逻辑如下："
)

add_code_block(
    'def download_text8(self) -> str:\n'
    '    if os.path.exists(self.raw_path):\n'
    '        return self.raw_path\n'
    '    resp = requests.get(TEXT8_URL, stream=True, timeout=120)\n'
    '    with open(zip_path, "wb") as f:\n'
    '        for chunk in resp.iter_content(chunk_size=8192):\n'
    '            f.write(chunk)\n'
    '    with zipfile.ZipFile(zip_path, "r") as zf:\n'
    '        zf.extract(TEXT8_FILENAME, self.data_dir)\n'
    '    os.remove(zip_path)\n'
    '    return self.raw_path'
)

add_body(
    "load_gutenberg_corpus()方法负责加载Project Gutenberg英文经典小说语料。"
    "该方法读取data/gutenberg_books.txt文件（约9.3MB，包含11本经典小说的完整文本），"
    "若文件不存在则返回空字符串，系统自动降级为仅使用text8语料。"
    "这种容错设计确保了即使Gutenberg语料缺失，系统的核心训练流程仍能正常执行。"
)

add_body(
    "preprocess(lowercase, keep_punctuation, min_word_len)方法是预处理管道的核心实现，"
    "对原始语料执行四个标准化步骤：① 大小写归一化——调用str.lower()将所有字符转为小写，"
    "减少词表稀疏度；② 标点符号处理——使用正则表达式re.sub(r\"[^a-z0-9\\s.,?!;:'\\\"\\-]\", \" \", text)"
    "过滤非法字符，再用re.sub(r\"([.,?!;:'\\\"\\-])\", r\" \\1 \", text)在保留的标点前后添加空格，"
    "使标点作为独立Token被BPE学习；③ 空白压缩——re.sub(r\"\\s+\", \" \", text).strip()"
    "将连续空白合并为单个空格并去除首尾空白；④ 行切分——将单词按约200词为一段"
    "（chunk_size=200）切分为多行，解决text8单行1亿字符远超SentencePiece"
    "max_sentence_length限制的问题。预处理后的文本写入data/text8_preprocessed.txt。"
)

add_body(
    "run_full_training(vocab_sizes, lowercase, keep_punctuation)方法提供一站式训练入口，"
    "串联了download_text8()→load_gutenberg_corpus()→preprocess()→"
    "train_tokenizer()（三次，对应三种词表大小）→analyze_vocabulary()的完整调用链。"
    "该方法接收词表大小列表（默认[1000, 5000, 10000]），返回{vocab_size: model_path}映射字典，"
    "供后续的SentenceEncoder加载使用。"
)

# ---------- 5.3 ----------
add_section_title("5.3 核心分词算法模块实现")

add_body(
    "核心分词算法模块封装在SentenceEncoder类中（位于subword_tokenizer.py）。"
    "该类的构造函数__init__(model_path)接收一个训练好的.model文件路径，"
    "内部调用SentencePieceProcessor.load()加载模型，并通过get_piece_size()获取实际词表大小。"
    "模型加载后，即可使用encode_as_pieces()和encode_as_ids()两个核心方法进行分词编码。"
    "类中提供了六个主要方法，覆盖了编码、解码、OOV分析、压缩率计算和批量评估的完整功能："
)

add_body(
    "encode(text, out_type)方法将输入英文句子编码为子词序列和Token ID序列。"
    "方法首先对输入执行与训练时完全一致的预处理（小写+空白压缩），确保输入分布与训练语料一致；"
    "然后依次调用SentencePieceProcessor的encode_as_pieces()（返回子词字符串列表，"
    "如['▁the', '▁cat', '▁sat']）和encode_as_ids()（返回整数ID列表，如[11, 45, 78]）。"
    "返回的字典包含原始文本、规范化文本、子词列表、Token ID列表和子词数量五个字段，"
    "方便下游代码按需取用。"
)

add_body(
    "decode(ids)方法实现从Token ID序列到文本的解码还原。内部调用"
    "SentencePieceProcessor.decode_ids()，将整数ID序列逐一映射回对应的子词字符串并拼接，"
    "自动处理空格符（▁→空格）的还原。verify_roundtrip(text)方法进一步验证编码-解码的"
    "往返一致性：对输入文本先后调用encode()和decode()，比较原始规范化文本与解码结果，"
    "返回布尔值指示闭环是否通过。"
)

add_body(
    "analyze_oov(text)方法对句子中的OOV（未登录词）进行逐词分析。"
    "方法先将输入文本按空格切分为单词列表，然后对每个单词独立调用encode_as_pieces()；"
    "若某单词被切分为多个子词（len(pieces) > 1），则判定该单词为OOV词，"
    "将其加入OOV详情列表。方法返回总单词数、OOV词数和OOV覆盖率三个统计量。"
)

add_body(
    "compute_compression_rate(text)方法计算压缩率——子词数与单词数的比值。"
    "方法分别统计输入文本的单词数（按空格split）和子词数（encode_as_pieces后的列表长度），"
    "返回二者的比值。压缩率越低表示分词效率越高（越接近词级分词的1.0理想线）。"
)

add_body(
    "batch_analyze(sentences)方法对一组测试句子进行批量评估，返回包含以下汇总指标的字典："
    "总句子数、平均子词数/句、平均单词数/句、平均压缩率、总OOV数和总单词数，"
    "以及每句的详细分析结果（子词切分、ID编码、压缩率、OOV详情）。"
    "该方法在main.py的模型评估阶段被调用，是生成对比表格和可视化图表的数据源。"
)

# ---------- 5.4 ----------
add_section_title("5.4 模型训练与功能测试实现")

add_body(
    "本系统的模型训练与功能测试统一在main.py中编排，以\"一键运行\"的方式执行完整的实验管线。"
    "用户在项目根目录下执行python main.py后，系统依次自动完成六个阶段的工作，"
    "无需任何手动干预。以下按阶段详述各阶段的实现逻辑和关键代码。"
)

add_body(
    "阶段一（数据准备与模型训练）：调用SubwordTokenizerTrainer.run_full_training()，"
    "传入VOCAB_SIZES=[1000, 5000, 10000]、lowercase=True和keep_punctuation=True参数。"
    "该方法内部自动完成text8下载、Gutenberg加载、预处理管道执行、三个BPE模型的依次训练"
    "（每个调用SentencePieceTrainer.train()，传入相同的预处理语料路径，仅vocab_size不同）"
    "以及词表分析（打印每种词表的前20个高频子词）。训练完成后，models/目录下生成"
    "三个.model文件和三个.vocab文件。"
    "\n\n"
    "【截图位置 — 控制台】运行python main.py后，终端输出的训练日志。关键截取内容："
    "① \"[训练] SentencePiece BPE 模型\"部分（显示vocab_size、model_type、"
    "character_coverage等参数）；② \"Loaded all 86808 sentences\"日志行；"
    "③ \"[词表分析]\"部分（前20个高频子词表格）。"
    "截取终端窗口即可，建议截取包含以上三处关键信息的区域。"
)

add_body(
    "阶段二（模型评估）：遍历三种词表大小，对每个模型创建SentenceEncoder实例，"
    "调用batch_analyze()方法在TEST_SENTENCES（10句覆盖多种场景的英文测试句）上执行批量评估。"
    "评估结果存入evaluation字典，键为词表大小，值包含encoder对象、平均子词数/句、平均单词数/句、"
    "平均压缩率、OOV词总数和OOV比例。控制台同步打印每种词表大小的四项核心指标。"
    "\n\n"
    "【截图位置 — 控制台】终端输出中\"[评估]\"部分。对于三种词表大小（1000/5000/10000），"
    "分别显示：平均单词数/句、平均子词数/句、平均压缩率、OOV词数/总词数、OOV比例。"
    "三种模型的评估数据应同屏或连续显示，便于对比。"
)

add_body(
    "阶段三（编码-解码闭环验证）：选取无标点的测试句子（因text8不含标点，"
    "含标点的句子在规范化后可能略有差异），对三种词表大小分别执行encode()→decode()→"
    "verify_roundtrip()验证链路。控制台输出每条测试句的原始文本、规范化后文本、子词切分、"
    "Token IDs、解码还原文本和闭环验证结果（[PASS]或[FAIL]）。"
    "\n\n"
    "【截图位置 — 控制台】终端输出中\"阶段三：编码-解码闭环验证\"部分。"
    "截取显示vocab_size=1000/5000/10000三种模型的验证结果，确认每个模型的闭环验证"
    "均为[PASS]。重点截取包含\"原始句子\"\"子词切分\"\"Token IDs\"\"解码还原\"\"闭环验证\""
    "这五行输出的区域。"
)

add_body(
    "阶段四（结果可视化）：调用三个Matplotlib绘图函数——plot_compression_rate()绘制"
    "词表大小vs平均压缩率的柱状图（绿色虚线标注理想线compression=1.0），"
    "plot_oov_analysis()绘制词表大小vs OOV比例的柱状图，"
    "plot_subword_length_distribution()绘制不同词表大小下平均单词数与平均子词数的"
    "分组柱状图。所有图表使用SimHei（黑体）作为中文字体（通过FontProperties显式指定），"
    "以150dpi分辨率保存为PNG文件至output/目录。"
    "\n\n"
    "【截图位置 — 文件】打开output/目录，依次双击三张PNG图表预览："
    "compression_rate_comparison.png、oov_analysis.png、sequence_length_comparison.png。"
    "每张图表单独截图，确保标题、坐标轴标签和数值标注清晰可读。"
)

add_body(
    "阶段五（结果汇总与对比分析）：依次调用print_comparison_table()（打印六项指标的"
    "三列对比表格）、print_segmentation_comparison()（打印前5个测试句在vocab=1000和"
    "vocab=10000下的子词切分和Token ID编码对比）、print_oov_details()"
    "（打印vocab=1000小词表下所有OOV词的详细拆分方式，最多20个）。"
    "\n\n"
    "【截图位置 — 控制台】终端输出中\"阶段五：结果汇总与对比分析\"部分。"
    "重点截取：① \"[结果汇总] 三种词表大小综合对比\"表格（显示六项指标的三列数据）；"
    "② \"[分割样例对比]\"中前2-3个句子的切分对比（原始句子 + vocab=1000切分 + "
    "vocab=10000切分 + 对应编码ID）；③ \"[OOV拆分详情]\"中部分OOV词的拆分展示"
    "（如unhappiness、chatgpt、neuralink的拆分结果）。"
)

add_body(
    "阶段六（困惑度说明）：调用explain_perplexity()函数，在控制台输出困惑度（Perplexity）"
    "的理论说明——包括PPL=exp(CrossEntropyLoss)的数学公式、计算步骤、"
    "以及分词策略（词表大小）对困惑度的预期影响。"
    "此阶段为理论说明，不涉及实际困惑度计算（需额外训练语言模型），"
    "但为读者提供了完整的评估体系视野。"
)

add_body(
    "除main.py的命令行实验外，系统还提供了Gradio图形化界面用于交互式功能测试。"
    "执行python app.py后，浏览器访问http://127.0.0.1:7860，可进行以下功能测试："
    "① 在\"分词与编码\"标签页中输入任意英文句子并选择词表大小，"
    "验证子词切分、Token ID编码、解码还原、OOV检测和压缩率计算的正确性；"
    "② 在\"多模型对比\"标签页中输入同一句子，一键对比三种词表大小的切分和编码差异；"
    "③ 在\"性能指标与图表\"标签页中查看内嵌的实验图表和模型性能卡片；"
    "④ 在\"历史记录与导出\"标签页中查看操作历史并导出为TXT文件。"
    "\n\n"
    "【截图位置 — 网页】浏览器中Gradio界面。推荐截取三张：\n"
    "截图A —— \"分词与编码\"标签页：输入测试句\"the unhappiness of chatgpt users is a serious problem\"，"
    "选择vocab=5000，点击\"分词与编码\"按钮，截取完整页面（含子词切分结果、Token IDs、"
    "解码还原、统计摘要和OOV拆分详情五个输出区）。\n"
    "截图B —— \"多模型对比\"标签页：输入同一句子或\"neuralink develops biocompatible microelectrodes\"，"
    "点击\"一键对比\"按钮，截取三列并排对比视图（含指标对比表、子词切分对照、Token ID编码对照）。\n"
    "截图C —— \"性能指标与图表\"标签页：截取模型性能卡片和内嵌的实验图表区域。"
)

# ---------- 5.5 ----------
add_section_title("5.5 图形化交互界面实现")

add_body(
    "本系统的图形化用户界面基于Gradio 6.19.0构建，代码位于app.py（约660行）。"
    "Gradio是一个专为机器学习模型演示设计的开源Python库，支持用少量代码构建功能完整的Web界面，"
    "自动处理前后端通信和界面渲染。app.py在启动时预加载三种词表大小的SentenceEncoder模型"
    "（load_all_models()函数），使后续的分词请求无需重复加载，响应延迟控制在毫秒级。"
)

add_body(
    "界面整体采用自定义CSS样式设计，以indigo色调的渐变横幅为顶部，下方依次排列模型选择区"
    "和四个功能标签页。横幅区域展示项目全称、技术栈描述和四个毛玻璃效果徽章标签"
    "（BPE子词分词、vocab 1K/5K/10K、OOV自适应、混合语料）。模型选择区提供下拉菜单，"
    "允许用户在vocab=1000、5000、10000之间切换。四个功能标签页的设计如下："
)

add_body(
    "\"分词与编码\"标签页是系统最核心的交互页面。用户在下拉菜单中选择模型，在文本框中输入"
    "英文句子（支持任意长度和OOV词），点击\"分词与编码\"按钮后，系统调用SentenceEncoder"
    "的encode()和analyze_oov()方法，在页面上同时展示五个输出区域："
    "子词切分结果（子词用\" | \"分隔）、Token IDs编码序列（整数列表）、"
    "解码还原结果（从ID序列还原的文本，验证闭环一致性）、"
    "统计摘要（单词数、子词数、压缩率、OOV词数、闭环验证状态）"
    "以及OOV词拆分详情（逐词列出OOV单词及其子词拆分方式）。"
    "\"加入历史记录\"按钮支持将当前分词结果保存到会话历史中。"
)

add_body(
    "\"多模型对比\"标签页提供一键三模型对比功能。用户输入一个句子后点击\"一键对比\"，"
    "系统同时使用vocab=1000、5000、10000三个编码器对同一句子进行编码，"
    "页面并排展示三个模型的指标对比Markdown表格（单词数、子词数、压缩率、OOV词数）、"
    "子词切分对照（三列）和Token ID编码对照（三列）。"
    "该页面的设计核心是让观众在同一屏幕上直观看到词表大小对分词粒度的直接影响——"
    "大词表的子词序列更短、片段更大，小词表的子词序列更长、片段更细。"
)

add_body(
    "\"性能指标与图表\"标签页内嵌了main.py生成的三张实验图表（compression_rate_comparison.png、"
    "oov_analysis.png、sequence_length_comparison.png），以Gradio的Image组件加载展示。"
    "同时显示三个模型性能卡片（HTML格式），用不同颜色（vocab=1000红色、vocab=5000青色、"
    "vocab=10000蓝紫色）区分三种配置，卡片内列出压缩率、OOV比例、平均子词数和模型文件大小"
    "四项关键指标。此外，该标签页还包含一个Markdown格式的评估汇总表"
    "和OOV拆分样例展示区。"
)

add_body(
    "\"历史记录与导出\"标签页管理用户的交互历史。系统在内存中维护一个最近50条分词操作记录的"
    "列表（deque数据结构，先进先出），每条记录包含时间戳、词表大小、输入句子、"
    "子词切分结果、压缩率和OOV数。用户可在此标签页中查看所有历史记录，"
    "并点击\"导出为TXT\"按钮将历史记录保存为文本文件。历史记录功能方便用户在答辩现场"
    "回顾之前的演示操作，也便于撰写报告时追溯实验数据。"
)

add_body(
    "Gradio界面的启动极为简单：在项目根目录执行python app.py，终端将显示"
    "\"Running on local URL: http://127.0.0.1:7860\"，在浏览器中打开该地址即可使用。"
    "界面完全在本地运行，无需联网，所有分词计算在本地CPU上完成。"
    "关闭终端或按Ctrl+C即可停止服务。"
)

# ---------- 保存 ----------
output_path = "第5章_系统实现.docx"
doc.save(output_path)
print(f"[完成] 第五章 Word 文档已保存到: {output_path}")
print(f"[提示] 请将该文件内容插入到主报告的第五章位置（替换原模板内容）")
