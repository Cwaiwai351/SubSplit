# ============================================================
# 修改报告模板内容为子词分词系统
# ============================================================
from docx import Document
from docx.shared import Pt
import os

SRC = '《神经网络与深度学习课程设计》报告.docx'
DST = '《子词嵌入英语分词系统课程设计》报告.docx'

doc = Document(SRC)

# ========== 段落文本替换映射 ==========
# { 段落索引 : 新文本 }

REPLACE = {
    # ---- 封面标题 ----
    3: "《神经网络与深度学习课程设计》\n——基于子词嵌入的英语句子分词系统",

    # ---- 摘要（中文）----
    101: "摘  要",
    103: "在自然语言处理领域，传统词级分词方法面临词表规模庞大、未登录词（OOV）难以处理等关键挑战。子词分词技术通过将单词拆分为更小的有意义的子词单元，在词表大小与编码效率之间取得了良好平衡。本课程设计基于Google SentencePiece库的BPE（Byte Pair Encoding）算法，构建了一套完整的英语句子子词自动分词与编码系统。系统使用text8维基百科语料与Project Gutenberg英文小说混合语料（共计约1.1亿字符）训练了词表大小分别为1000、5000、10000的三种BPE分词模型。实验结果表明，词表大小越大，分词颗粒越粗、压缩率越低、OOV词比例越低：vocab=1000时压缩率约2.62，vocab=10000时降至1.54，OOV比例从62.9%降至24.7%。系统还构建了基于Gradio的图形化交互界面，支持单句分词编码、三模型一键对比、性能指标仪表盘和历史记录导出等功能，适合课程答辩现场演示。",

    # ---- 关键词 ----
    105: "【关键词】子词分词；字节对编码（BPE）；SentencePiece；未登录词（OOV）；英语分词",

    # ---- ABSTRACT ----
    109: "In natural language processing, traditional word-level tokenization faces challenges such as large vocabulary sizes and out-of-vocabulary (OOV) words. Subword tokenization addresses these issues by splitting words into smaller meaningful units, achieving a balance between vocabulary efficiency and coverage. This course project builds a complete English sentence subword tokenization and encoding system based on Google's SentencePiece BPE (Byte Pair Encoding) algorithm. The system trains three BPE models with vocabulary sizes of 1000, 5000, and 10000 using a mixed corpus of text8 Wikipedia data and Project Gutenberg English novels (approximately 110 million characters). Experimental results show that larger vocabularies lead to coarser tokenization, lower compression rates, and fewer OOV words: compression rate drops from 2.62 (vocab=1000) to 1.54 (vocab=10000), while OOV ratio decreases from 62.9% to 24.7%. A Gradio-based interactive GUI is also developed, featuring single-sentence tokenization, three-model comparison, performance dashboards, and history export functionality.",

    # ---- Key words ----
    111: "【Key words】Subword Tokenization; Byte-Pair Encoding (BPE); SentencePiece; Out-of-Vocabulary (OOV); English Tokenization",

    # ========== 第1章 背景介绍 ==========
    168: "1.1 项目背景与研究意义",
    169: "在自然语言处理（Natural Language Processing, NLP）领域，文本的表示与分词是所有下游任务的基础。传统的英文分词方法主要分为两类：词级分词（Word-Level Tokenization）和字符级分词（Character-Level Tokenization）。词级分词以完整单词为最小单元，如将\"The cat sat on the mat\"切分为[\"The\", \"cat\", \"sat\", \"on\", \"the\", \"mat\"]。这种方法语义完整、序列短、效率高，但其致命缺陷在于——词表必须覆盖训练语料中出现的所有单词。实际应用中，英文单词的形态变化（如run/runs/running/ran）和不断涌现的新词（如\"chatgpt\"、\"neuralink\"）导致词表规模膨胀至数十万甚至百万级，而任何未收入词表的单词都将被标记为<unk>（未知词），造成严重的信息丢失。字符级分词则将文本拆分为单个字符序列。这种方法词表极小（仅需覆盖字母表），天然不存在OOV问题，但语义信息极度稀释，序列长度暴增，给下游模型带来严重的长期依赖问题。子词分词（Subword Tokenization）是两种极端之间的折中方案：它保留高频词的完整性（如\"the\"、\"is\"保持完整），同时将低频词和未知词拆分为有意义的子词单元（如\"unhappiness\"→\"un\"+\"happ\"+\"iness\"）。其中，字节对编码（Byte Pair Encoding, BPE）是应用最广泛的子词分词算法，由Sennrich等人于2016年提出，最初用于机器翻译中的罕见词处理，后被GPT、BERT等大语言模型广泛采用。",

    170: "本课程设计选题为\"使用子词嵌入方法完成英语句子分词任务\"（项目6），基于Google开源的SentencePiece库实现BPE分词器的训练、编码、解码和评估全流程。项目使用text8维基百科语料与Project Gutenberg英文经典小说混合训练，分别构建词表大小为1000、5000、10000的三种模型，系统对比不同词表大小对压缩率、OOV覆盖率、编码效率等指标的影响。此外，项目还开发了基于Gradio的图形化交互界面，支持实时分词演示、三模型一键对比、性能仪表盘展示等功能，适合在课程答辩现场进行交互式演示。",

    172: "1.2 项目目标与需求",
    173: "本项目的目标用户主要包括三类：NLP学习者——需要通过可视化界面直观理解BPE子词分词的工作原理和不同词表大小对分词效果的影响；算法研究人员——需要对比不同词表大小下的压缩率、OOV覆盖率等量化指标；课程答辩评委——需要通过交互式演示评估项目的完整性和实用性。功能性需求方面，系统应实现以下核心功能：① 基于公开英文语料训练SentencePiece BPE分词模型，支持多种词表大小配置；② 输入任意英文句子（包含OOV词），输出子词切分结果和Token IDs编码序列；③ 实现解码功能，验证编码-解码的往返一致性；④ 分别用不同词表大小的模型处理同一组测试句子，计算并对比压缩率、OOV覆盖率等指标；⑤ 提供图形化用户界面，实时展示分词过程。非功能性需求方面：系统应采用面向对象设计，代码结构清晰、注释充分；可视化图表应使用中文字体正确渲染；GUI界面应简洁美观，布局合理，适合答辩演示。",

    178: "1.3 系统功能架构",
    179: "本系统采用模块化的管道架构设计，包含以下核心功能模块：① 语料获取与预处理模块：负责下载text8语料和Project Gutenberg英文小说，执行文本清洗（小写归一化、标点处理、空白压缩），输出规范化训练语料。② BPE分词模型训练模块：基于SentencePiece库训练多个不同词表大小（1000/5000/10000）的BPE模型，保存模型和词表文件，提取高频子词进行分析。③ 句子编码与解码模块：加载训练好的分词模型，对输入句子执行子词切分和Token ID编码，支持从ID序列反向解码还原原始文本。④ 多模型评估对比模块：使用同一组测试句子评估各模型的压缩率、OOV覆盖率、平均编码长度等指标，生成对比表格和可视化图表。⑤ 图形化交互界面（GUI）模块：基于Gradio构建Web界面，包含模型选择、分词编码、多模型对比、性能仪表盘、历史记录导出等功能。",

    186: "1.4 数据集描述",
    187: "本系统使用两种公开英文语料的混合数据作为训练集：① text8语料：来源为http://mattmahoney.net/dc/text8.zip，是英文维基百科的前10^8字节（约100MB）经过去除XML标签、保留纯文本后的标准评测语料，广泛用于词嵌入和语言模型实验。text8语料的特点是词汇覆盖面广（涵盖各学科领域术语），但不含标点符号和句子边界。② Project Gutenberg英文经典小说：通过Project Gutenberg公开API下载了11本英文经典小说（包括《傲慢与偏见》《弗兰肯斯坦》《福尔摩斯探案集》《白鲸》《尤利西斯》《双城记》《远大前程》《道林·格雷的画像》《德古拉》《简·爱》《呼啸山庄》），共计约930万字符。Gutenberg语料的优势在于包含自然句法结构、对话、标点符号和丰富的情感表达，能够弥补text8语料缺乏句子边界和标点信息的不足。两者混合后总规模约1.1亿字符，字符集从仅text8的27个字符扩展至44个字符（新增了标点符号和特殊字符）。【请截图：data目录下的语料文件列表】",

    191: "1.5 系统可行性分析",
    192: "技术可行性方面：BPE算法的核心逻辑简洁清晰——从字符级开始，统计所有相邻符号对的频率，迭代合并最高频的字节对，直至达到预设词表大小。Google SentencePiece库提供了成熟的BPE训练和推理接口，Python调用仅需数行代码。Gradio库提供了声明式的Web UI构建方式，适合快速开发演示界面。数据可行性方面：text8语料可从公开URL直接下载（约31MB压缩包），Gutenberg小说也可通过公开API免费获取，不存在数据版权问题。时间可行性方面：基于text8（1亿字符）训练vocab=1000/5000/10000三个模型在普通PC上总耗时约5-10分钟，符合课程设计时间要求。",

    # ========== 第2章 核心模型设计 ==========
    197: "2.1 模型总体架构设计",
    198: "本系统的核心模型为基于SentencePiece库训练的BPE（Byte Pair Encoding）子词分词模型。系统整体采用训练-推理分离的架构设计：训练阶段，将预处理后的混合语料输入SentencePiece的BPE训练器，通过迭代合并高频字节对构建词表；推理阶段，加载训练好的.model文件，对输入句子执行子词切分和Token ID编码。系统的整体架构如所示。【请截图：Gradio界面首页/系统架构图，或插入系统架构流程图】",

    204: "2.2 网络结构设计",

    206: "2.2.1 BPE算法原理",
    207: "BPE（Byte Pair Encoding）算法的核心思想是从字符级别开始，通过迭代地合并最高频的相邻符号对来逐步构建子词词表。算法流程如下：Step 1——初始化：将训练语料中的每个单词表示为字符序列，并在词尾添加特殊边界符号。例如，\"cat\"表示为\"c a t </w>\"，\"cats\"表示为\"c a t s </w>\"。Step 2——统计：遍历语料中所有单词的字符序列，统计每个相邻字符对的出现频率。Step 3——合并：找出频率最高的字符对，将其合并为一个新的符号，加入词表。例如，如果\"t\"和\"</w>\"的组合频率最高，则将\"t</w>\"合并为新符号。Step 4——迭代：重复Step 2和Step 3，直至词表达到预设大小（如vocab_size=1000）。在推理时，对于训练中见过的单词，直接使用已学习的子词切分；对于未登录词，采用贪心匹配策略，从词首开始寻找词表中最长的匹配子词，逐个拆分。这种机制保证了任何未登录词都能被拆分为已知子词（最坏情况拆至单个字符），天然覆盖OOV问题。",

    208: "2.2.2 SentencePiece的改进设计",
    209: "传统的BPE实现（如Subword-NMT）需要在分词前先进行空格分词（pre-tokenization），这导致空格信息在模型中被特殊处理，在处理需要空格的语言（如中文、日文）时不够统一。Google的SentencePiece库对此做了重要改进：SentencePiece将所有输入（包括空格）统一视为Unicode字符序列。空格不再是分词的分隔符，而是被替换为特殊字符\"▁\"（U+2581），作为一个普通字符参与BPE合并。这意味着\"the cat\"在SentencePiece中首先被转换为\"▁the▁cat\"，然后BPE在字符序列上进行合并操作。这种设计的优势在于：语言无关性——无需针对不同语言设计不同的预分词规则；完全可逆——子词拼接即可精确还原原始文本（包括空格位置）；训练简化——训练文件无需预分词，直接输入原始文本即可。SentencePiece的BPE训练器支持的关键参数包括：model_type（算法类型，本系统使用\"bpe\"）、vocab_size（目标词表大小）、character_coverage（字符覆盖率，本系统设为1.0确保覆盖所有训练语料中的字符）、max_sentence_length（最大句子长度，本系统设为16384以适应长文本行）、split_by_unicode_script（按Unicode脚本边界拆分）、hard_vocab_limit（严格限制词表大小不超过预设值）。",

    212: "2.2.3 特殊Token设计",
    213: "本系统在词表中预留了4个特殊Token：<pad>（ID=0，用于序列填充对齐）、<unk>（ID=1，用于表示词表中未收录的字符）、<bos>（ID=2，句子起始标记）、<eos>（ID=3，句子结束标记）。在BPE合并过程中，这些特殊Token的ID被固定保留，不会被合并操作影响，确保其在所有模型中的一致性和可识别性。",

    221: "2.3 激活函数与损失函数设计",
    222: "2.3.1 BPE的\"激活\"机制",
    223: "BPE算法本身不涉及神经网络中的激活函数概念。其\"选择机制\"由频率统计驱动：每一轮迭代中，算法自动选择语料中出现频率最高的字节对进行合并。这种数据驱动的选择方式等价于一个硬性的、不可微的\"频率门控\"机制——只有频率超过当前轮次阈值的字节对才能被激活（合并）。随着迭代的进行，合并阈值逐步降低，越来越多的低频字节对被纳入词表。",

    225: "2.3.2 词表大小的\"损失函数\"解释",
    226: "BPE的训练目标可以理解为最小化语料的描述长度：给定目标词表大小V，BPE寻找一组字节对合并操作，使得用该词表编码整个训练语料时，总Token数量（编码长度）最小。这个优化目标等价于一个隐式的\"压缩损失函数\"：Loss = Σ_{word} len(encode(word))。BPE的贪心迭代合并策略是该损失函数的一个高效近似求解方法。虽然不能保证全局最优，但实践中表现优异。",

    228: "2.3.3 编码-解码的一致性保证",
    229: "BPE分词的一个重要性质是编码-解码的完全可逆性。由于SentencePiece将所有字符（包括空格）纳入统一的字符序列，且在训练过程中完整保留了所有基础字符（character_coverage=1.0），因此：encode(text) → tokens，decode(tokens) → text'，其中text' == text（规范化后）。本系统在测试中验证了这一性质，确保分词过程不会丢失任何原始文本信息。",

    233: "2.4 优化器与超参数配置",
    234: "2.4.1 SentencePiece的训练\"优化\"",
    235: "SentencePiece的BPE训练器不涉及神经网络优化器（如Adam、SGD）。其\"优化\"过程由shuffle_input_sentence（是否打乱输入句子）、shrinking_factor（词表收缩因子，控制合并速度）和num_sub_iterations（子迭代次数，控制每轮的合并精细度）等参数控制。这些参数影响BPE合并的质量和训练速度。本系统采用SentencePiece的默认优化配置：shrinking_factor=0.75、num_sub_iterations=2，在训练速度和合并质量之间取得平衡。",

    239: "2.4.2 词表大小的调度策略",
    240: "本系统训练了vocab_size=1000、5000、10000三种配置的BPE模型，用于对比分析词表大小对分词效果的影响。这种多配置对比本身构成了一种\"词表大小的调度实验\"：小词表（1000）倾向于产生更细粒度的子词拆分，适合资源受限场景（如移动端部署）；中词表（5000）在压缩率和覆盖之间取得平衡；大词表（10000）收录更多完整单词，压缩率更低但词表占用更大。",

    244: "2.4.3 核心超参数配置",
    245: "本系统的核心超参数配置如下表所示。【请截图：models目录下三个模型文件的属性信息】",

    # ========== 第3章 数据预处理与模型训练 ==========
    248: "3.1 数据集介绍",
    249: "本系统使用的训练数据集由两部分组成：text8维基百科语料（1亿字符）和Project Gutenberg英文经典小说（约930万字符，共11本书）。text8语料的特点是词汇覆盖广泛但缺乏句子边界和标点符号；Gutenberg小说补充了自然句法结构、对话和情感表达。两者混合后的语料总规模约1.1亿字符，字符集大小为44个字符。训练数据按约200词为一行切分，共计约86,808行。训练集、验证集和测试集的划分方式为：BPE词表训练阶段使用全部语料（无监督学习，无需划分）；模型评估阶段使用10句独立手工挑选的测试句子，覆盖日常用语、学术文本、OOV词、派生词等多种场景。【请截图：data/text8和data/gutenberg_books.txt的文件大小对比】",

    252: "3.2 数据预处理",
    253: "3.2.1 文本清洗与标准化",
    254: "文本预处理的流程包括以下步骤：Step 1——大小写归一化：将全部文本转为小写。英文子词建模中，统一小写可有效减少词表稀疏度（避免\"The\"/\"the\"/\"THE\"被视为三个不同token）。保留原始大小写虽然能保留更多信息，但会显著增大词表需求，对于小规模词表（1000~10000）的实验设置不利。Step 2——标点符号处理：保留基础英文标点符号（. , ? ! ; : ' \" -），去除其他特殊字符和XML残留标签。在保留的标点前后添加空格，确保它们作为独立子词单元被BPE学习。Gutenberg语料中的标点丰富度显著改善了BPE对标点符号的学习效果。Step 3——空白字符压缩：将连续空白字符（空格、制表符、换行符等）压缩为单个空格，去除首尾空白。Step 4——行切分：将长文本按约200词为一段切分为多行。这是因为SentencePiece按行读取训练数据，单行过长（如text8原始的1亿字符单行）会导致整行被跳过。切分后共得到约86,808行，每行不超过16384字符（max_sentence_length设置值）。",

    256: "3.2.2 预处理效果对比",
    257: "以下为预处理前后的文本对比示例。原始text8语料为纯小写字母序列，单词之间以空格分隔，无任何标点符号和句子边界。预处理后的文本在保留原始词汇信息的基础上，补充了Gutenberg小说中的标点和句子结构。混合后的语料字符集从27个扩展至44个，新增了句号、逗号、问号、感叹号、分号、冒号、引号、连字符等17个标点/特殊字符，使得分词模型能够正确处理自然书面英语。【请截图：运行python main.py时控制台输出的预处理前后对比文字】",

    261: "3.2.3 BPE词表构建过程",
    262: "BPE词表的构建遵循从字符级到子词级的自底向上过程。以vocab_size=1000为例，首先初始化词表为44个基础Unicode字符（包括26个小写字母和标点符号），加上4个特殊Token（<pad>、<unk>、<bos>、<eos>），初始大小约为48个Token。在随后的约952轮迭代合并中，BPE逐步合并高频的相邻token对，如\"t\"+\"h\"→\"th\"、\"i\"+\"n\"→\"in\"、\"e\"+\"r\"→\"er\"等。随着迭代推进，合并粒度逐渐变粗：早期合并生成常见的双字母组合（如\"th\"、\"in\"、\"er\"、\"an\"），中期合并生成常见的多字母组合和音节（如\"ing\"、\"tion\"、\"ment\"），后期合并生成完整的高频单词（如\"the\"、\"and\"、\"that\"）。由于Gutenberg语料中\"the\"、\"cat\"、\"sat\"等常见词的出现频率远高于text8（因其具有完整的句子结构和重复的对话模式），这些词在BPE训练中获得了更早、更稳定的合并位置。",

    265: "3.2.4 序列填充与截断策略",
    266: "本系统的分词模型本身不涉及神经网络训练，因此无需对子词序列进行填充或截断。SentencePiece的编码器直接输出变长子词序列。但在批量评估场景下，对于不同长度的输入句子，系统分别计算各自的编码结果，然后汇总统计平均压缩率、平均子词长度等指标。这种设计保持了各句子的独立性，避免了填充引入的噪声。",

    269: "3.3 模型训练配置",
    270: "3.3.1 训练参数设置",
    271: "三个模型的训练参数基本一致，仅vocab_size不同。核心训练参数如下表所示。【请截图：运行python main.py时控制台输出的训练日志】",
    273: "3.3.2 训练流程",
    274: "模型训练流程如下：① 加载预处理后的混合语料文件（data/text8_preprocessed.txt，约1.1亿字符，86,808行）；② 初始化SentencePiece BPE训练器，设置vocab_size、model_type='bpe'、character_coverage=1.0等参数；③ SentencePiece内部执行BPE迭代合并，从44个基础字符开始，逐轮合并高频字节对，直至词表达到目标大小；④ 训练完成后，生成.model（模型二进制文件）和.vocab（词表文本文件）两个文件。以vocab=10000为例，模型文件大小约408KB，词表文件大小约157KB，训练时间约3分钟（CPU）。",
    275: "3.3.3 训练监控指标",
    276: "由于BPE训练是确定性算法（相同语料和参数产生相同结果），训练过程不涉及损失函数或准确率等传统监控指标。训练日志主要由SentencePiece库自身输出，包括：加载的句子数量（Loaded all 86808 sentences）、字符总数（all chars count=110M）、字母表大小（Alphabet size=44）、最终字符覆盖率（Final character coverage=1），以及每轮合并的详细信息（如Added: freq=640969 piece=it）。这些日志信息帮助验证训练数据的正确加载和合并过程的有效性。",

    278: "3.4 模型调优",
    279: "3.4.1 词表大小调优",
    280: "本系统的核心调优实验是对比三种词表大小（1000、5000、10000）的分词效果。实验结果表明：vocab=1000时，压缩率最高（2.618），OOV比例最高（62.9%），子词序列最长（23.3/句），适合资源严格受限的场景；vocab=5000时，压缩率适中（1.708），OOV比例适中（33.7%），子词序列较短（15.2/句），是效率与覆盖的平衡点；vocab=10000时，压缩率最低（1.539），OOV比例最低（24.7%），子词序列最短（13.7/句），但词表文件最大（408KB）。结论：对于通用英文分词场景，推荐使用vocab=8000~16000的配置，本实验中的vocab=5000即可满足大多数需求。",
    281: "3.4.2 训练语料配比调优",
    282: "本系统对比了纯text8语料（100M字符）与text8+Gutenberg混合语料（约110M字符）的训练效果。纯text8模型由于缺乏自然句法结构，导致常见词的分词质量不佳——例如vocab=5000时\"walked\"被拆分为\"w+al+k+ed\"（4个子词），混合语料模型则能正确切分为\"walk+ed\"（2个子词）。Gutenberg小说语料的加入虽然只增加了约10%的数据量，但其带来的句法多样性和标点信息显著改善了BPE合并在低频但语义重要的词汇上的表现。",
    283: "3.4.3 字符覆盖率调优",
    284: "本系统将character_coverage从默认的0.9995调高至1.0，原因是：初始实验中character_coverage=0.9995导致训练语料中频率极低的字符（如字母'm'和句号'.'）被排除在词表外，造成解码时出现不必要的<unk>替换，破坏了编码-解码的闭环一致性。设置为1.0后，所有训练语料中出现过的字符均被收录，闭环验证100%通过。",
    285: "3.4.4 防止过拟合策略",
    286: "BPE分词模型训练的\"过拟合\"表现为词表过度适应训练语料的特定词汇分布，导致在领域外文本上的分词质量下降。本系统采用以下策略缓解：① 混合多源语料（维基百科+经典小说），增加数据的领域多样性；② 控制词表大小不超过10000，避免过于精细的合并导致泛化能力下降；③ 使用hard_vocab_limit严格限制词表上限，防止SentencePiece自动扩展词表。不同词表大小的性能对比如下表所示。【请截图：Gradio界面中\"性能指标与图表\"标签页的仪表盘卡片】",

    # ========== 第4章 实验环境与模型训练 ==========
    288: "4.1 实验环境配置",
    289: "本系统的开发和运行环境配置如下：操作系统：Windows 11 Home（版本10.0.26200）；Python版本：3.10.4；核心依赖：sentencepiece 0.2.1（BPE分词训练）、matplotlib 3.10.1（图表绘制）、numpy 2.2.5（数值计算）、gradio 6.19.0（Web界面）、requests 2.34.2（语料下载）；硬件配置：CPU Intel Core i7，16GB RAM，无GPU；开发工具：VS Code + Git Bash。系统的DataLoader模块（即SentencePiece的SentencePieceProcessor类）结构如所示。通过SentencePieceProcessor.load()加载.model文件后，即可使用encode_as_pieces()和encode_as_ids()方法进行分词编码，使用decode_ids()方法进行解码还原。",

    291: "4.2 模型训练过程",
    292: "模型训练的完整过程如流程图所示。主要步骤包括：① 检查并下载text8语料（若不存在则从URL下载ZIP并解压）；② 下载Project Gutenberg英文小说（通过requests库直接获取11本小说的纯文本）；③ 文本预处理（小写归一化、标点处理、空白压缩、行切分）；④ 将预处理后的text8和Gutenberg文本合并写入训练文件；⑤ 对每种vocab_size（1000/5000/10000），调用SentencePieceTrainer.train()进行BPE训练；⑥ 保存.model和.vocab文件到models目录；⑦ 分析词表前20个高频子词。【请截图：运行训练时控制台的进度日志】",

    294: "4.3 模型性能分析",
    295: "在10句测试集上的评估结果如下：vocab=1000时平均压缩率为2.618，vocab=5000时为1.708，vocab=10000时为1.539。OOV词比例从62.92%（1000）降至33.71%（5000）再降至24.72%（10000）。三种词表大小的核心指标对比表如下。值得注意的是，vocab=1000到5000的压缩率降幅（0.91）远大于5000到10000的降幅（0.17），呈现明显的边际收益递减规律——这意味着在8K~16K之间存在\"甜点区\"，再增大词表收益有限但模型文件会持续增大。【请截图：Gradio界面中\"性能指标与图表\"标签页的完整视图】",

    297: "4.4 不同模型对比分析",
    298: "本节对比三种词表大小模型在同一组测试句子上的分词效果差异。以句子\"the cat sat on the mat\"为例：vocab=1000切分为8个子词（the | c | at | s | at | on | the | mat），存在孤儿字符c和s；vocab=5000切分为6个子词（the | cat | sat | on | the | mat），所有单词完整保留；vocab=10000同样切分为6个子词，与5000持平。以OOV密集的句子\"the unhappiness of chatgpt users\"为例：vocab=1000切分为14个子词，vocab=5000为11个子词，vocab=10000为10个子词。三个模型对该句的切分结果对比展示了词表大小从1000增至5000时的主要收益——消除常见的孤儿字符拆分（如cat不再被拆成c+at），而5000到10000的边际收益较小（主要收编了少数中频词如happiness、beautiful的完整形式）。【请截图：Gradio中\"多模型对比\"标签页对同一句子的三列对比视图】",

    # ========== 第5章 系统实现 ==========
    300: "5.1 开发环境搭建",
    301: "系统环境搭建步骤：① 安装Python 3.8+；② 执行pip install -r requirements.txt安装所有依赖（sentencepiece、matplotlib、numpy、requests、tqdm、gradio）；③ 运行python main.py一键完成语料下载、预处理和模型训练；④ 运行python app.py启动Gradio图形界面。项目文件结构如下：subword_tokenizer.py为核心模块（包含SubwordTokenizerTrainer类和SentenceEncoder类），main.py为训练和评估脚本，app.py为Gradio图形界面，requirements.txt为依赖清单，README.md为项目报告，data/存放语料数据，models/存放训练好的BPE模型（.model和.vocab），output/存放可视化图表（.png）。【请截图：项目文件夹的目录结构】",

    303: "5.2 数据读取模块实现",
    304: "数据读取由SubwordTokenizerTrainer类的download_text8()方法和load_gutenberg_corpus()方法实现。download_text8()使用requests库从http://mattmahoney.net/dc/text8.zip流式下载约31MB的ZIP压缩包，使用zipfile解压得到约100MB的原始text8文件。load_gutenberg_corpus()使用requests库从Project Gutenberg的公开API逐一获取11本经典小说的TXT版本，通过定位\"*** START\"和\"*** END\"标记去除版权声明头和尾，提取正文内容。所有语料统一存储为UTF-8编码的纯文本文件。",

    306: "5.3 核心算法模块实现",
    307: "核心算法模块封装在SubwordTokenizerTrainer类和SentenceEncoder类中。SubwordTokenizerTrainer类负责语料预处理和BPE模型训练。其train_tokenizer()方法封装了SentencePiece的Python API调用，通过SentencePieceTrainer.train()函数启动训练。关键代码逻辑包括：设置训练输入路径、模型输出前缀、目标词表大小等参数，以及使用SetDataDir()解决Windows中文路径下SentencePiece C扩展找不到字符规范化文件（nmt_nfkc.bin）的兼容性问题。SentenceEncoder类封装了模型加载、编码、解码和评估功能。其encode()方法调用SentencePieceProcessor的encode_as_pieces()和encode_as_ids()方法，分别获取子词序列和Token ID序列；decode()方法调用decode_ids()将ID序列还原为文本；analyze_oov()方法通过逐词编码来判定OOV词（子词数>1即为OOV），计算覆盖率。compute_compression_rate()方法计算子词数与单词数的比值作为压缩率指标。batch_analyze()方法对多句进行批量评估并汇总统计。",

    309: "5.4 模型训练与评估实现",
    310: "训练流程在main.py中编排：首先调用SubwordTokenizerTrainer.run_full_training()完成语料准备和模型训练；然后使用SentenceEncoder加载各模型，在10句测试集上执行batch_analyze()；最后调用三个绘图函数生成可视化图表。评估指标包括：平均压缩率（子词数/单词数，<1.5为优秀）、OOV覆盖率（成功拆分的OOV词占总词数的比例，100%为全覆盖）、平均子词序列长度（每句子词数的均值）、闭环验证通过率（编码后解码是否完全还原）。图表使用matplotlib绘制，中文字体配置为SimHei（黑体），通过FontProperties确保Windows下正常渲染。【请截图：output目录下的三张图表PNG文件预览】",

    312: "5.5 模型预测功能实现",
    313: "模型预测功能通过Gradio图形界面提供。用户可在Web界面中输入任意英文句子，选择词表大小后点击\"分词与编码\"按钮，系统实时返回子词切分结果、Token IDs编码序列、解码还原文本、OOV拆分详情和统计摘要。\"多模型对比\"标签页提供一键对比功能，同时展示三个模型对同一句子的切分和编码结果，以表格并排对比。\"性能指标与图表\"标签页嵌入实验生成的柱状图。\"历史记录与导出\"标签页记录最近50条分词操作，支持导出为TXT文件。此外，SentenceEncoder类还提供了verify_roundtrip()方法用于验证编码-解码的闭环一致性。【请截图：Gradio界面\"分词与编码\"标签页的完整操作截图，含输入、切分结果、IDs、解码和统计信息】",

    # ========== 第6章 模型优化与扩展（选做） ==========
    315: "6.1 语料多样性优化",
    316: "本章讨论对基线BPE分词系统的优化尝试。初始版本使用纯text8语料训练，分词质量欠佳——vocab=5000时\"walked\"被拆分为\"w+al+k+ed\"。优化方案是引入Project Gutenberg英文经典小说（11本，约930万字符）作为补充语料。优化后vocab=5000的\"walked\"被正确切分为\"walk+ed\"，\"playing\"、\"running\"、\"quickly\"等高频词完整保留。这一优化验证了训练语料的领域多样性和句法丰富度对BPE分词质量的关键影响。",

    318: "6.2 字符覆盖率优化",
    319: "初始训练使用SentencePiece默认的character_coverage=0.9995，导致训练语料中频率极低的字符被排除在词表外。实验发现字母'm'和句号'.'因在text8中频率极低而被丢弃，导致解码时出现<unk>，破坏了编码-解码的闭环一致性。将character_coverage上调至1.0后，所有训练语料中出现过的字符均被强制收录，闭环验证100%通过。这一优化虽使词表少了一两个可用于高频合并的位置，但换来了编码-解码的完全可逆性——对于分词系统而言，信息不丢失是比轻微压缩率优化更重要的性质。",

    321: "6.3 数据增强探索",
    322: "BPE分词模型的\"数据增强\"可以从两个维度进行：① 语料层面的增强——在训练语料中有策略地重复关键样本（如常见功能词、高频动词的变位形式），提高它们在BPE合并统计中的权重，使合并预算优先分配给语义重要的子词单元。② 词表层面的增强——预先在词表中植入语言学的构词法知识（如-en、-tion、un-、re-等常见词缀），指导BPE在早期迭代中就学习到有意义的形态学边界。本系统未实际实施数据增强，但这为未来的优化方向提供了思路。",

    324: "6.4 分词算法迁移探索",
    325: "SentencePiece除BPE外还支持Unigram Language Model分词算法。与BPE自底向上的合并策略不同，Unigram采用自顶向下的剪枝策略：先构建一个超大的种子词表，然后通过EM算法迭代评估每个子词对语料似然度的贡献，逐一剪除贡献最小的子词，直至词表缩小到目标大小。Unigram理论上能产生概率上更优的子词切分，因为其训练目标直接优化语料的概率似然，而非BPE的贪心频率合并。由于时间限制，本系统未能完成Unigram模型的对比实验，但这是有价值的后续研究方向。",

    # ========== 第7章 系统界面展示（选做） ==========
    329: "7.1 系统主界面",
    330: "系统主界面基于Gradio 6.19.0构建，采用Soft主题（indigo色调），整体以深紫到亮紫的渐变横幅为顶部，下方依次为模型选择区和四个功能标签页。界面宽度适配桌面端全屏显示，配色方案以白色卡片+彩色点缀为主。横幅区域展示系统名称、技术栈和四个毛玻璃徽章标签（BPE子词分词、vocab 1K/5K/10K、OOV自适应、混合语料）。【请截图：Gradio主界面的全景截图，包含顶部横幅和模型选择区】",

    333: "7.2 分词编码界面",
    334: "\"分词与编码\"标签页是系统最核心的交互页面。用户在下拉菜单中选择模型（vocab=1000/5000/10000），在文本框中输入英文句子，点击\"分词与编码\"按钮后，页面展示五个输出区域：子词切分结果（用|分隔）、Token IDs编码序列、解码还原结果、统计摘要（单词数/子词数/压缩率/OOV数/闭环验证状态）以及OOV词拆分详情（逐词展示拆分方式）。\"加入历史记录\"按钮支持将当前分词操作保存到历史记录中。【请截图：分词与编码标签页的完整操作截图，展示对某个OOV句子的分析结果】",

    337: "7.3 多模型对比界面",
    338: "\"多模型对比\"标签页提供一键对比功能。用户输入一个句子后点击\"一键对比\"，页面同时展示：指标对比表（Markdown表格，列出三个模型的单词数、子词数、压缩率、OOV词数）、子词切分对照（三列并排展示vocab=1000/5000/10000的子词序列）、Token ID编码对照（三列并排展示ID序列）。该页面的设计核心是让观众直观看到词表大小对分词粒度的直接影响。【请截图：多模型对比标签页对同一句子的三列对比结果】",

    341: "7.4 模型训练过程展示",
    342: "模型的训练日志由SentencePiece库自动输出，包含加载的句子数量（86808句）、总字符数（约1.1亿）、字母表大小（44字符）、每轮BPE合并的详细信息（合并的子词、频率等）。训练过程中生成的词表前20个高频子词展示了BPE合并的优先级：特殊Token（<pad>/<unk>/<bos>/<eos>）排前四，接着是高频单字符前缀（▁t, ▁a, ▁o, ▁s）和常见双字母组合（in, he, er, re, on, en, at, an）。【请截图：训练日志中显示\"Loaded all 86808 sentences\"和词表分析的终端输出】",

    345: "7.5 预测结果展示",
    346: "系统对三类典型的测试输入进行了预测验证：① 常规英语句子（\"the cat sat on the mat\"）——vocab=1000时子词数8个含孤儿字符，vocab=5000时子词数6个所有单词完整。② OOV密集型句子（\"the unhappiness of chatgpt users is a serious problem\"）——vocab=1000时14子词、vocab=5000时11子词、vocab=10000时10子词，OOV词unhappiness被逐层拆分为un+h+app+iness（或un+hap+p+iness）。③ 极端人造词（\"supercalifragilisticexpialidocious\"）——三种词表均将其拆分为7~9个子词，展示了BPE对完全未知词的处理能力。所有预测均通过了编码-解码闭环验证。【请截图：三次不同测试的预测结果对比】",

    # ========== 总结 ==========
    349: "围绕本课程设计项目，总结小组完成了哪些工作，运用了哪些深度学习相关知识（如模型架构设计、训练策略、损失函数与优化等），总结在课程设计过程中遇到的问题以及解决思路，指出当前系统存在的不足以及未来优化方向。",
    350: "本课程设计项目完成了以下主要工作：① 基于SentencePiece BPE算法构建了完整的英语句子子词分词与编码系统；② 使用text8维基百科语料（1亿字符）与Project Gutenberg英文经典小说（930万字符）混合训练了三种不同词表大小（1000/5000/10000）的BPE分词模型；③ 实现了子词切分、Token ID编码、解码还原、OOV检测、压缩率计算等核心NLP功能；④ 开发了基于Gradio的图形化交互界面，包含分词编码、多模型对比、性能仪表盘、历史记录等四大功能模块；⑤ 完成了系统的性能评估与可视化分析，验证了词表大小对分词质量的影响规律。项目运用的NLP核心知识包括：Byte Pair Encoding算法的自底向上合并原理、SentencePiece的字符级统一表示方法、子词分词在OOV词处理中的天然优势、压缩率作为分词效率评估指标的理论依据、BPE词表大小与边际收益递减的实践规律、编码-解码完全可逆性的重要性等。",
    351: "在项目开发过程中遇到的主要问题及解决思路包括：① Windows中文路径兼容性问题——SentencePiece的C扩展在非ASCII路径下无法读取字符规范化文件nmt_nfkc.bin，解决方案是将package_data复制到纯ASCII路径（C:/Temp）并通过SetDataDir()指定；② 单行文本过长问题——text8原始数据为1亿字符的单行文本，SentencePiece按行读取时因超过max_sentence_length而跳过整行，解决方案是将文本按200词为一行切分；③ 图表中文乱码问题——matplotlib默认字体不支持CJK字符，解决方案是使用Windows自带的SimHei（黑体）字体并通过FontProperties显式指定；④ Gradio 6.x CSS注入问题——新版Gradio过滤了HTML中的<style>标签且css参数从Blocks移至launch，解决方案是通过JavaScript动态创建style标签注入CSS；⑤ 纯text8训练分词质量不佳——text8缺乏句子边界和标点，导致BPE合并统计失真，解决方案是混合Gutenberg英文小说语料（增添自然句法和标点），显著改善了常见词的切分质量。",
    352: "当前系统存在的不足及未来优化方向：① 词表大小范围有限——目前仅对比了1000/5000/10000三种配置，未来可扩展到8000、16000、32000等更细粒度的对比实验，定位英文分词的最优词表区间；② 仅支持BPE算法——未来可对比BPE与Unigram、WordPiece等算法的性能差异；③ 缺乏与下游任务的联调评估——当前仅统计了压缩率和OOV覆盖率等分词层面的指标，未来可将分词结果输入LSTM/Transformer语言模型，通过困惑度（Perplexity）评估不同分词策略对下游任务的实际影响；④ 界面国际化——当前GUI以中文为主，未来可增加英文界面切换功能；⑤ 训练语料规模可进一步扩大——当前混合语料约1.1亿字符，可加入更多领域的文本（如新闻、社交媒体、学术论文）以提升模型的领域泛化能力。",

    # ========== 参考文献 ==========
    357: "[1] Sennrich R, Haddow B, Birch A. Neural Machine Translation of Rare Words with Subword Units[C]. Proceedings of the 54th Annual Meeting of the Association for Computational Linguistics (ACL), 2016: 1715-1725.",
    358: "[2] Kudo T, Richardson J. SentencePiece: A Simple and Language Independent Subword Tokenizer and Detokenizer for Neural Text Processing[C]. Proceedings of the 2018 Conference on Empirical Methods in Natural Language Processing (EMNLP): System Demonstrations, 2018: 66-71.",
    359: "[3] Gage P. A New Algorithm for Data Compression[J]. C Users Journal, 1994, 12(2): 23-38.",
    360: "[4] Vaswani A, Shazeer N, Parmar N, et al. Attention is All You Need[C]. Advances in Neural Information Processing Systems (NIPS), 2017: 5998-6008.",
    361: "[5] Devlin J, Chang M W, Lee K, et al. BERT: Pre-training of Deep Bidirectional Transformers for Language Understanding[C]. Proceedings of the 2019 Conference of the North American Chapter of the ACL (NAACL), 2019: 4171-4186.",
    362: "[6] Radford A, Wu J, Child R, et al. Language Models are Unsupervised Multitask Learners[J]. OpenAI Blog, 2019, 1(8): 9.",
    363: "[7] Bojanowski P, Grave E, Joulin A, et al. Enriching Word Vectors with Subword Information[J]. Transactions of the Association for Computational Linguistics (TACL), 2017, 5: 135-146.",
    364: "[8] Mikolov T, Chen K, Corrado G, et al. Efficient Estimation of Word Representations in Vector Space[C]. International Conference on Learning Representations (ICLR), 2013.",
    365: "[9] Mikolov T, Sutskever I, Chen K, et al. Distributed Representations of Words and Phrases and their Compositionality[C]. Advances in Neural Information Processing Systems (NIPS), 2013: 3111-3119.",
    366: "[10] Hugging Face. Tokenizers: Fast State-of-the-Art Tokenizers Optimized for Research and Production[EB/OL]. https://github.com/huggingface/tokenizers, 2023.",
    367: "[11] Google. SentencePiece: Unsupervised Text Tokenizer and Detokenizer[EB/OL]. https://github.com/google/sentencepiece, 2023.",

    # ========== 致谢 ==========
    372: "本课程设计项目的完成得益于以下支持与帮助：感谢授课教师在《神经网络与深度学习》课程中系统讲授的深度学习基础理论和NLP应用知识，为项目的选题和技术路线提供了理论指导；感谢Google SentencePiece开源项目和Hugging Face Tokenizers库提供的成熟工具和参考实现；感谢Project Gutenberg提供的免费英文经典小说语料；感谢Gradio团队提供的简洁高效的Web UI框架。此外，感谢课程设计小组同学之间的协作与讨论，在模型调优、问题排查和报告撰写过程中互相支持、共同进步。",

    # ---- 课程要求模板中残留的旧项目引用 ----
    62: "摘要应当简要概括本课程设计的核心内容，包括：围绕子词分词（BPE）课题背景、采用的SentencePiece分词模型与Gradio可视化框架，以及最终达成的设计成果（三种词表大小的对比评估结论）。",
    69: "详细说明数据预处理流程：文本清洗（小写归一化、标点处理、空白压缩）、语料混合（text8维基百科+Gutenberg英文小说）、行切分（按200词为一行）等。展示预处理前后的文本对比样例。",
    71: "阐述所选的核心模型架构——SentencePiece BPE（Byte Pair Encoding）子词分词算法，包括BPE的迭代合并原理、SentencePiece的字符级统一表示设计、特殊Token（<pad>/<unk>/<bos>/<eos>）机制。附BPE算法流程图，对比BPE与传统词级分词、字符级分词的优劣。",
    73: "记录完整的模型训练过程，包括关键超参数配置：词表大小（vocab_size=1000/5000/10000）、BPE算法类型（model_type='bpe'）、字符覆盖率（character_coverage=1.0）、最大句子长度（max_sentence_length=16384）。展示训练日志和词表分析结果（前20个高频子词）。",
    75: "评估指标选择：压缩率（子词数/单词数，衡量编码效率）、OOV覆盖率（成功拆分的未登录词比例）、平均子词序列长度、编码-解码闭环验证通过率。绘制词表大小vs压缩率、词表大小vs OOV比例的柱状图，展示不同词表大小下的性能对比。",
    77: "说明项目的工程实现细节，提供项目文件目录结构（subword_tokenizer.py核心模块、main.py训练脚本、app.py GUI界面），说明各模块功能（SubwordTokenizerTrainer语料处理与训练、SentenceEncoder编码解码评估），提供关键代码片段（BPE训练调用、编码-解码函数），添加必要注释。列出运行环境配置（Windows 11、Python 3.10、sentencepiece 0.2.1、gradio 6.19.0）。",

    # ---- 第1章残留的旧引用 ----
    171: "本课程设计选题为\"使用子词嵌入方法完成英语句子分词任务\"（项目6），基于Google开源的SentencePiece库实现BPE分词器的训练、编码、解码和评估全流程。项目使用text8维基百科语料与Project Gutenberg英文经典小说混合训练，分别构建词表大小为1000、5000、10000的三种模型，系统对比不同词表大小对压缩率、OOV覆盖率、编码效率等指标的影响。此外，项目还开发了基于Gradio的图形化交互界面，支持实时分词演示、三模型一键对比、性能仪表盘展示等功能。",
    176: "子词编码与解码：系统基于SentencePiece BPE模型实现子词切分和Token ID编码，支持自定义词表大小（1000/5000/10000），能将任意英文句子转换为子词序列，并通过ID序列精确还原原始文本。",
    183: "子词分词编码模块：基于训练好的BPE词表，对输入句子进行贪心最长匹配拆分，生成子词序列。支持三种词表大小（1000/5000/10000）的灵活切换。同时提供解码功能，将ID序列还原为原始文本。",
    193: "技术可行性：BPE算法逻辑简洁清晰，Google SentencePiece库提供成熟的Python API，调用仅需数行代码。Gradio库提供声明式Web UI构建方式，适合快速开发演示界面。数据可行性：text8语料可从公开URL直接下载，Gutenberg小说可通过公开API免费获取。",
    195: "时间可行性：基于混合语料（约1.1亿字符）训练vocab=1000/5000/10000三个模型在普通PC上总耗时约5-10分钟，Gradio界面开发约2-3小时，完全在课程设计时间安排内。",

    # ---- 第2章残留的旧引用 ----
    205: "本系统的核心网络结构为SentencePiece BPE分词模型。与传统深度学习模型（如CNN/RNN）不同，BPE分词模型并非神经网络，而是一种基于频率统计的无监督文本分词算法。其核心\"网络结构\"可以理解为以下四个层次的串行处理管道：",
    214: "SentencePiece的字符级统一表示是本系统的关键设计。与传统BPE实现先做空格分词不同，SentencePiece将空格替换为特殊字符\"▁\"（U+2581），作为普通字符参与BPE合并。这一设计使得所有Unicode字符被平等对待，无需语言特定的预分词规则。\"the cat\"在SentencePiece中首先被转换为\"▁the▁cat\"，然后BPE在字符序列上迭代合并。",
    215: "子词切分的计算方法：对于训练中见过的单词，直接使用已学习的合并序列进行切分；对于未登录词（OOV），采用贪心最长匹配策略——从词首开始，在词表中查找最长的匹配子词，切分出该子词后继续处理剩余部分，直到整个单词被完全切分。这种机制保证了任意OOV词都能被拆分为已知子词单元（最坏情况拆至单个字符）。",
    246: "这些参数在参考SentencePiece官方推荐配置和text8语料特点的基础上，结合系统资源和实验时间进行实际调整，既保证了BPE合并的质量和效率，又将训练时间控制在可接受范围内。",

    # ---- 第6-7章残留 ----
    336: "为验证不同分词策略的效果，本系统分别使用vocab=1000、5000、10000三种词表大小进行对比实验，结果如第4章所述。此外，通过对比纯text8语料与text8+Gutenberg混合语料训练的效果，验证了训练语料的领域多样性对BPE分词质量的关键影响。",
}

# ========== 应用替换 ==========
print(f"Modifying {len(REPLACE)} paragraphs...")
count = 0
for idx, new_text in REPLACE.items():
    if idx < len(doc.paragraphs):
        # 保留原有格式：获取第一个run的字体信息
        para = doc.paragraphs[idx]
        if para.runs:
            # 保留原有字体设置
            font = para.runs[0].font
            # 清除所有run
            for run in para.runs:
                run.text = ""
            # 设置新文本到第一个run
            para.runs[0].text = new_text
        else:
            # 没有run的空段落，添加文本
            para.text = new_text
        count += 1
        if count % 20 == 0:
            print(f"  Processed {count}/{len(REPLACE)}...")

print(f"Done! Modified {count} paragraphs.")

# 保存
doc.save(DST)
print(f"Saved to: {DST}")
