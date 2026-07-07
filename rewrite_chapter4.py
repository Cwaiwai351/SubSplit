# ============================================================
# 重写课程设计报告第四章：实验环境配置与模型训练
# 只修改第四章内容 (paras 244-268)，其他章节保持不变
# 第四章使用 Heading 3 作为子节标题（保持原格式）
# ============================================================
from docx import Document
import shutil

SRC = '《神经网络与深度学习课程设计》报告.docx'
BACKUP = '《神经网络与深度学习课程设计》报告_第四章备份.docx'

# 备份
shutil.copy(SRC, BACKUP)
print(f"[备份] {BACKUP}")

doc = Document(SRC)

# ========== 第四章新内容 (段落索引 244-268，共25段) ==========
# 原第四章子节标题使用 Heading 3 样式，保持不变

CHAPTER4_CONTENT = [
    # ---- 章节标题 (244) ----
    ("Heading 1", "第4章 实验环境配置与模型训练"),

    # ---- 4.1 实验环境配置 (245-250) ----
    ("Heading 3", "4.1 实验环境配置"),
    ("Normal", "本系统的开发与实验运行在一台普通个人计算机上完成，无需GPU等专业计算设备。系统的核心依赖为Google SentencePiece库（用于BPE分词模型训练）和Gradio库（用于图形化交互界面构建），其余依赖为标准的数据处理和可视化工具。软硬件环境的具体配置如表4.1所示："),
    ("表格标题样式2", "表4.1 实验环境配置清单"),
    ("Normal", "本系统所有依赖均可通过pip一键安装（pip install -r requirements.txt），无需额外配置编译环境或CUDA等加速库。SentencePiece的训练过程完全基于CPU运行，不依赖GPU加速，vocab=10000的模型在Intel Core i7 CPU上训练耗时约5分钟，三种词表大小（1000/5000/10000）的完整训练总耗时约10分钟。Gradio Web界面启动后在本机浏览器中访问http://127.0.0.1:7860即可使用，支持Windows、macOS和Linux三大平台。"),
    ("Normal", "项目的文件目录结构遵循模块化设计原则，各目录和文件的职责划分清晰：subword_tokenizer.py为核心引擎模块，封装了SubwordTokenizerTrainer（语料下载、预处理、BPE训练）和SentenceEncoder（编码、解码、OOV分析、压缩率计算）两个核心类；main.py为实验主流程脚本，一键完成从语料下载到模型评估和图表生成的完整管线；app.py为基于Gradio的图形化交互界面，提供四个功能标签页供答辩现场演示；data/目录存放训练语料文件（text8原始文件、Gutenberg小说文本、预处理后的混合训练文件）；models/目录存放训练好的SentencePiece模型文件（.model和.vocab）；output/目录存放实验生成的可视化图表（.png文件）；requirements.txt列出所有Python依赖；README.md为项目的完整技术文档。"),

    # ---- 4.2 模型训练过程 (251-256) ----
    ("Heading 3", "4.2 模型训练过程"),
    ("Normal", "本系统的模型训练采用一键式自动化流程。用户在项目根目录下执行python main.py后，系统自动依次完成以下六个阶段的工作：阶段一（数据准备与模型训练）——检查并下载text8语料（若本地不存在则从网络下载约31MB的ZIP压缩包并解压），加载Gutenberg小说语料，对两种语料执行统一的小写归一化、标点处理、空白压缩和行切分预处理，将预处理后的混合语料（约1.1亿字符、86,808行）输入SentencePiece BPE训练器，依次训练vocab_size=1000、5000、10000三个模型，保存.model和.vocab文件至models/目录，并输出每种词表的前20个高频子词用于词表分析。"),
    ("Normal", "由于BPE训练是确定性算法（相同语料和参数总是产生相同的合并序列），训练过程不涉及损失函数、梯度下降或随机初始化等神经网络训练中的概念。SentencePiece库自身会输出详细的训练日志，关键信息包括：加载的句子总数（\"Loaded all 86808 sentences\"）、语料总字符数（约1.1亿字符）、字符表大小（Alphabet size=44）、最终字符覆盖率（Final character coverage=1），以及每轮BPE合并的详细信息（合并生成的子词及其频率，如\"Added: freq=640969 piece=it\"）。这些日志信息帮助验证训练数据的正确加载和BPE合并过程的有效性。训练完成后，三种词表大小的模型文件统计如表4.2所示："),
    ("表格标题样式2", "表4.2 三种词表大小模型文件与训练耗时统计"),
    ("Normal", "三种词表大小的模型文件总大小均在600KB以内，对现代存储设备而言完全可忽略。训练耗时与词表大小呈近似线性关系——vocab=10000的训练时间是vocab=1000的约2.5倍，这是因为更大的词表需要更多轮的BPE迭代合并（vocab=1000约需952轮合并，vocab=10000约需9,952轮合并），每轮的统计计算量相同但总轮数更多。所有模型文件和词表文件均为UTF-8编码的纯文本格式（.vocab）或Protobuf二进制格式（.model），可直接被SentencePiece的SentencePieceProcessor加载使用，无需额外的模型转换或格式适配步骤。"),

    # ---- 4.3 模型性能分析 (257-264) ----
    ("Heading 3", "4.3 模型性能分析"),
    ("Normal", "模型性能评估使用10句手工挑选的英文测试句子（详见第三章表3.7），覆盖了日常口语、学术文本、OOV密集词、派生词/复合词、数字表达和长句等多种场景。评估指标包括四项核心维度：① 平均压缩率（子词数/单词数）——衡量编码效率，值越低表示分词越接近词级分词的效率，理想值为1.0（每个单词恰好映射为1个子词）；② OOV词比例——统计在词表中不存在的单词（需被拆分为多个子词的单词）占总单词数的比例，反映词表对词汇的覆盖能力；③ 平均子词序列长度——每句子词数的均值，反映编码后序列的紧凑程度；④ 编码-解码闭环验证通过率——验证encode(text)→decode(ids)→text'的可逆性，确保分词过程不丢失原始文本信息。在10句测试集（共89个单词）上的评估结果如表4.3所示："),
    ("表格标题样式2", "表4.3 三种词表大小评估结果汇总（10句测试集）"),
    ("Normal", "从表4.3可以看出，词表大小对各项评估指标的影响呈现清晰的单调趋势。在压缩率方面，vocab=1000的平均压缩率为2.618（每单词平均拆分为2.6个子词），vocab=5000降至1.708，vocab=10000进一步降至1.539。vocab=1000到5000的压缩率降幅为0.91，而vocab=5000到10000的降幅仅为0.169——前者是后者的5.4倍，充分体现了BPE合并的边际收益递减规律。在OOV覆盖率方面，vocab=1000时高达62.9%的单词无法被词表直接覆盖，vocab=5000时降至33.7%，vocab=10000时降至24.7%。值得注意的是，即使在vocab=10000的大词表下，仍有约四分之一的单词属于OOV词——这并非系统的缺陷，恰恰是子词分词设计的精髓所在：这些OOV词不会被替换为<unk>造成信息丢失，而是被自动拆分为有意义的子词单元（如unhappiness→un+happ+iness），实现了对任意输入文本的完整覆盖。在序列长度方面，平均子词数从23.3个/句（vocab=1000）减少到13.7个/句（vocab=10000），序列长度约缩短41%，可显著降低下游语言模型的计算开销。"),
    ("Normal", "闭环验证是评估分词系统信息完整性的关键测试。使用character_coverage=1.0训练的所有三种模型，在10句测试集上的编码-解码闭环验证通过率均为100%——即对于任意测试句子，encode(text)→decode(ids)→text'，结果text'严格等于预处理后的原始文本。这一性质对于实际NLP应用（如机器翻译的预处理、文本摘要的编码）至关重要，因为它保证了分词阶段不会引入信息丢失，下游模型接收到的Token序列包含了原始文本的全部信息。"),
    ("Normal", "系统运行python main.py后，在output/目录下自动生成三张可视化图表：图4.1（compression_rate_comparison.png）展示词表大小与压缩率的关系柱状图，可直观看到压缩率随词表增大而递减并趋近理想线（1.0）；图4.2（oov_analysis.png）展示词表大小与OOV词比例的关系柱状图，反映词表覆盖能力的提升趋势；图4.3（sequence_length_comparison.png）展示不同词表大小下的平均单词数与平均子词数对比，直观呈现子词序列长度随词表增大的收敛情况。所有图表均使用中文字体（SimHei黑体）渲染，确保在Windows环境下正常显示中文标题和坐标轴标签。"),

    # ---- 4.4 不同词表大小模型对比分析 (265-268) ----
    ("Heading 3", "4.4 不同词表大小模型对比分析"),
    ("Normal", "本节从分词粒度、编码效率和适用场景三个维度，对三种词表大小的模型进行综合对比分析。在分词粒度方面，vocab=1000的小词表模型产生最细粒度的切分——大量常见单词被拆分为字符级碎片。以测试句\"the cat sat on the mat\"为例，vocab=1000将其切分为8个子词（the | c | at | s | at | on | the | mat），其中\"cat\"被拆为\"c\"+\"at\"、\"sat\"被拆为\"s\"+\"at\"，出现了不理想的孤儿字符；vocab=5000和10000均将其正确切分为6个子词（the | cat | sat | on | the | mat），所有单词保持完整。这表明vocab=5000已足以覆盖英语中最常用的词汇。"),
    ("Normal", "在OOV词处理方面，三种模型均能完整处理所有OOV词（无<unk>替换），但拆分粒度差异显著。以OOV密集句\"the unhappiness of chatgpt users is a serious problem\"为例，vocab=1000切分为14个子词（拆分最细：un+h+app+iness），vocab=5000切分为11个子词（un+happ+iness），vocab=10000切分为10个子词（拆分最粗）。随着词表增大，子词片段更长、语义更完整（如vocab=5000能识别\"happ\"而vocab=1000只能拆到\"h\"+\"app\"），这对下游语言模型的语义理解有利。综合以上分析，本系统推荐以vocab=5000作为默认配置。该配置在压缩率（1.708）、OOV覆盖率（66.3%的单词被直接收录）、模型文件大小（385KB）和训练耗时（约3分钟）之间取得了最佳平衡。对于资源严格受限的移动端部署场景，vocab=1000是轻量化选择（模型仅259KB）；对于追求极致分词效率且不介意略大存储开销的场景，vocab=10000是最优选择（压缩率最低达1.539）。三种词表大小的综合适用场景推荐如表4.4所示："),
    ("表格标题样式2", "表4.4 三种词表大小适用场景推荐"),
    ("Normal", "总体而言，本系统的实验验证了子词分词的核心价值：通过合理选择词表大小，可以在编码效率和OOV鲁棒性之间取得灵活平衡。BPE算法以数据驱动的方式自动学习英语的构词法规律（前缀、后缀、词根），使任何未登录词都能被拆分为有意义的、可被下游模型理解的子词单元。这一特性使得子词分词成为现代NLP系统（从BERT到GPT）不可或缺的基础组件。"),
]

# ========== 应用修改 ==========
OLD_START = 244
OLD_END = 268
NEW_COUNT = len(CHAPTER4_CONTENT)

print(f"[信息] 原第四章段落数: {OLD_END - OLD_START + 1} (索引 {OLD_START}-{OLD_END})")
print(f"[信息] 新第四章段落数: {NEW_COUNT}")

# Replace matching paragraphs
for i, (style_name, text) in enumerate(CHAPTER4_CONTENT):
    para_idx = OLD_START + i
    if para_idx < len(doc.paragraphs):
        para = doc.paragraphs[para_idx]
        if style_name and para.style.name != style_name:
            try:
                para.style = doc.styles[style_name]
            except KeyError:
                print(f"  [警告] 样式 '{style_name}' 不存在，保留 '{para.style.name}'")

        # Clear and set text
        if para.runs:
            for run in para.runs:
                run.text = ""
            para.runs[0].text = text
        else:
            from docx.oxml.ns import qn
            run_elem = para._element.makeelement(qn('w:r'), {})
            text_elem = para._element.makeelement(qn('w:t'), {})
            text_elem.text = text
            run_elem.append(text_elem)
            para._element.append(run_elem)

# Clear any excess old paragraphs (if new content is shorter)
clear_start = OLD_START + NEW_COUNT
clear_end = OLD_END
if clear_start <= clear_end:
    print(f"[信息] 清空多余旧段落: 索引 {clear_start}-{clear_end} (共 {clear_end - clear_start + 1} 个)")
    for i in range(clear_start, clear_end + 1):
        if i < len(doc.paragraphs):
            para = doc.paragraphs[i]
            for run in para.runs:
                run.text = ""
            while len(para.runs) > 1:
                para.runs[-1]._element.getparent().remove(para.runs[-1]._element)

print(f"[完成] 共修改 {min(NEW_COUNT, OLD_END - OLD_START + 1)} 个段落")

# 保存
doc.save(SRC)
print(f"[保存] 已保存到: {SRC}")
print(f"[提示] 备份文件: {BACKUP}")
