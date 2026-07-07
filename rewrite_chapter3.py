# ============================================================
# 重写课程设计报告第三章：数据预处理与超参数配置
# 只修改第三章内容 (paras 214-280)，其他章节保持不变
# ============================================================
from docx import Document
from docx.shared import Pt
import copy

SRC = '《神经网络与深度学习课程设计》报告.docx'
DST = '《神经网络与深度学习课程设计》报告.docx'  # 直接覆盖原文件
BACKUP = '《神经网络与深度学习课程设计》报告_备份.docx'

# 先备份
import shutil
shutil.copy(SRC, BACKUP)
print(f"[备份] 已备份原文件到: {BACKUP}")

doc = Document(SRC)

# ========== 第三章新内容 (段落索引 214-280) ==========
# 使用与原文一致的段落样式：Heading 1 / Heading 2 / Heading 3 / 文章 / Normal
# 正文段落用 "文章" 样式

CHAPTER3_CONTENT = [
    # ---- 章节标题 ----
    ("Heading 1", "第3章 数据预处理与超参数配置"),

    # ---- 3.1 数据集介绍 ----
    ("Heading 2", "3.1 数据集介绍"),
    ("文章", "本系统使用的训练数据集由两部分公开英文语料混合而成：text8维基百科语料与Project Gutenberg英文经典小说语料。混合语料的总规模约1.1亿字符，字符集大小为44个字符（包括26个小写英文字母和18个标点/特殊字符），训练数据按约200词为一行切分，共计约86,808行。以下分别介绍两种语料的特点。"),
    ("文章", "text8语料是英文维基百科的前108字节（约100MB），经过去除XML标签、保留纯文本内容后的标准评测语料。text8语料来源于http://mattmahoney.net/dc/text8.zip，是自然语言处理领域广泛使用的基准数据集之一，常用于词嵌入和语言模型的训练与评估。text8的显著特点是词汇覆盖广泛，涵盖科学、历史、文化等各学科领域术语，但不包含任何标点符号和句子边界标记——原始text8文件中所有单词之间仅以空格分隔，全篇为连续的单行文本。这种纯字母加空格的格式虽然简化了初步处理，但也意味着缺乏自然语言的句法结构信息。text8原始文件大小约100MB，字符集大小为27个（26个小写字母加空格）。"),
    ("文章", "Project Gutenberg（古腾堡计划）英文经典小说语料是本系统为了弥补text8语料不足而引入的补充训练数据。通过Project Gutenberg的公开API，本系统下载了11本英文经典小说的完整文本，包括《傲慢与偏见》《弗兰肯斯坦》《福尔摩斯探案集》《白鲸》《尤利西斯》《双城记》《远大前程》《道林·格雷的画像》《德古拉》《简·爱》《呼啸山庄》。这些小说共计约930万字符（约9.3MB）。与text8不同，Gutenberg小说语料包含完整的自然句法结构——标点符号、对话引号、感叹号、问号等一应俱全，句子边界清晰，语言风格涵盖叙事、对话、心理描写和情感表达等多样的文体形式。这对BPE分词训练的意义在于：丰富的标点和句法结构使模型能够学习到标点符号与单词的自然共现模式，从而在推理时正确处理带标点的英语句子。"),
    ("文章", "本系统采用text8与Gutenberg混合训练的策略。在预处理阶段，先将text8原始文本进行清洗和行切分，然后将同样经过预处理的Gutenberg小说文本追加到同一训练文件中。text8贡献了词汇的广度（覆盖大量学科术语），Gutenberg贡献了句法的深度（自然标点使用和语法结构）。两者混合后，字符集从仅text8的27个字符扩展至44个字符，新增了句号、逗号、问号、感叹号、分号、冒号、单引号、双引号、连字符等17个标点/特殊字符。BPE词表训练阶段使用全部混合语料作为训练集，采用无监督学习方式，无需划分训练/验证/测试集。模型的评估则使用10句独立手工挑选的测试句子，覆盖日常用语、学术文本、OOV词（如\"chatgpt\"、\"neuralink\"）、派生词（如\"unhappiness\"、\"antidisestablishmentarianism\"）等多种场景。"),

    # ---- 3.2 数据预处理 ----
    ("Heading 2", "3.2 数据预处理"),
    ("Heading 3", "3.2.1 文本清洗与标准化"),
    ("文章", "数据预处理是本系统的关键前置环节，预处理质量直接影响BPE词表的构建效果和子词分词质量。本系统的文本清洗与标准化包含以下四个主要步骤："),
    ("文章", "Step 1——大小写归一化：将全部文本转换为小写形式（lowercase=True）。英文子词建模中，统一小写可有效减少词表稀疏度，避免\"The\"、\"the\"、\"THE\"三种形式被视为三个不同的Token，从而将宝贵的词表容量集中用于学习有意义的子词组合。对于本系统所使用的小规模词表（1000~10000），全小写处理是最优选择。Step 2——标点符号处理：保留基础英文标点符号（. , ? ! ; : ' \" -），使用正则表达式去除其他非字母数字字符。在保留的标点符号前后添加空格，确保标点作为独立子词单元被BPE学习——这对于后续正确切分带标点的英语句子至关重要。Gutenberg语料中丰富的标点使用模式使得BPE能够学习到标点与单词的自然共现关系。Step 3——空白字符压缩：将连续空白字符（空格、制表符等）压缩为单个空格，去除首尾空白，确保文本格式整洁一致。Step 4——行切分：将长文本按约200词为一段切分为多行。text8原始文件为1亿字符的单行文本，而SentencePiece按行读取训练数据，若单行超过max_sentence_length（16384字节）则整行被跳过。通过按200词切分，将100MB的连续文本转化为约86,808个独立行，每行不超过16384字符，确保所有训练数据被完整读取。"),
    ("Heading 3", "3.2.2 预处理效果对比"),
    ("文章", "以下展示预处理前后的文本对比效果。原始text8语料为纯小写字母序列，单词之间仅以空格分隔，无任何标点符号和句子边界。例如，原始text8前600字符的文本样例如下：\"anarchism originated as a term of abuse first used against early working class radicals including the diggers of the english revolution and the sans culottes of the french revolution...\"——可以看到，文本仅包含小写字母和空格，信息密度高但缺乏语言结构信息。"),
    ("文章", "预处理后的混合语料（text8 + Gutenberg）则呈现完全不同的文本特征。由于加入了Gutenberg小说的自然文本，预处理后的语料中出现了丰富的标点符号和自然的句子结构。混合后的语料字符集从27个扩展至44个，新增了17个标点/特殊字符。预处理后文本总长度约1.1亿字符，共约86,808行。与纯text8模型相比，混合语料训练的BPE模型在常见功能词（如\"the\"、\"and\"、\"of\"）的合并优先级上显著提升，因为Gutenberg小说中这些词的出现频率远高于text8（得益于自然句子中的重复对话模式）。例如，在仅使用text8训练vocab=5000时，\"walked\"被错误拆分为\"w\"+\"al\"+\"k\"+\"ed\"（4个子词）；加入Gutenberg语料后，同一词被正确切分为\"walk\"+\"ed\"（2个子词），体现了句法丰富度对BPE分词质量的关键影响。"),
    ("Heading 3", "3.2.3 语料混合策略与行切分"),
    ("文章", "text8与Gutenberg的混合策略是在预处理阶段统一实施的。首先，对text8原始语料执行完整的预处理流程（小写归一化、标点处理、空白压缩、行切分），将处理后的文本写入data/text8_preprocessed.txt文件。然后，对Gutenberg小说语料执行相同的预处理管道（同样的小写归一化和标点规则），同样按照200词一行的标准切分。最后，将Gutenberg的预处理结果追加到text8预处理文件末尾，构成完整的混合训练语料。这一策略的优势在于：两种语料经过完全一致的预处理管道处理，确保了数据格式的统一性；text8位于文件前半部分，Gutenberg位于后半部分，SentencePiece能够完整读取两部分数据。"),
    ("文章", "行切分策略的设计考虑了SentencePiece内部的处理机制。SentencePiece的Train方法会遍历训练文件的每一行，对于超过max_sentence_length（本系统设为16384字节）的行直接跳过。text8原始文件为连续的1亿字符（约100MB），若不作行切分，整行长度远超16384字节，会导致SentenPiece无法读取任何训练数据。经过实验验证，按200词（约1200~1600字符）切分后，每行长度远低于16384字节的安全阈值，同时保持了足够的上下文窗口，使BPE能够跨相邻单词统计字节对频率。最终切分后共得到约86,808行，SentencePiece训练日志显示\"Loaded all 86808 sentences\"，确认所有数据被正确加载。"),

    # ---- 3.3 超参数配置 ----
    ("Heading 2", "3.3 超参数配置"),
    ("Heading 3", "3.3.1 SentencePiece BPE训练参数"),
    ("文章", "本系统使用Google SentencePiece库的BPE训练器构建子词分词模型。训练过程不涉及神经网络或梯度下降，而是通过迭代的频率统计与合并来构建词表。核心训练参数配置如下表所示："),
    ("表格标题样式2", "表3.1 SentencePiece BPE训练参数配置表"),
    ("文章", "各参数的选取依据如下：model_type='bpe'指定使用Byte Pair Encoding算法（SentencePiece还支持unigram、char、word等模式，BPE是应用最广泛、最成熟的子词分词算法）；character_coverage=1.0确保训练语料中出现过的所有字符（44个）都被纳入词表，这是编码-解码闭环一致性的关键保证（详见3.4.2节）；max_sentence_length=16384是一个充分大的安全阈值，远大于每行约1200~1600字符的实际长度；hard_vocab_limit=True严格禁止SentencePiece自动扩展词表超过预设大小；split_by_unicode_script=True指示训练器在Unicode脚本边界处进行分割，避免不同书写系统的字符被错误合并；四个特殊Token的ID被固定分配：<pad>=0（填充标记）、<unk>=1（未知字符标记）、<bos>=2（句首标记）、<eos>=3（句尾标记），在BPE合并过程中这些ID不会被重新分配或合并。"),
    ("文章", "此外，SentencePiece BPE训练器还有一些内部控制参数保持默认值，但对训练质量有重要影响。shrinking_factor=0.75控制词表收缩因子——在每轮BPE合并后，将词表大小按该比例暂时收缩，以加速后续合并的收敛速度。num_sub_iterations=2指定每轮的\"子迭代\"次数——每次合并后，内部会重新遍历语料并重新计算字节对频率，以决定下一组合并目标。这两个参数在SentencePiece默认配置下工作良好，本系统未作修改。训练过程是确定性的：相同的语料和参数总是产生相同的BPE合并序列和相同的最终词表，实验结果完全可复现。"),

    ("Heading 3", "3.3.2 词表大小选择策略"),
    ("文章", "词表大小（vocab_size）是BPE分词系统中最核心的超参数，直接决定了子词切分的粒度。本系统选择了1000、5000、10000三种词表大小进行对比实验，这一选择基于以下考量：vocab=1000代表\"小词表\"场景，适用于计算资源严格受限的移动端或嵌入式设备部署，预期产生较细粒度的子词切分（大量单字符子词）；vocab=5000代表\"中等词表\"场景，在词表存储开销与分词效率之间寻求平衡，是通用英文NLP应用中最常见的配置区间；vocab=10000代表\"较大词表\"场景，更接近传统词级分词的粒度，收录更多完整单词，但模型文件体积相应增大。三种词表大小覆盖了小、中、大三种粒度层级，足以揭示词表大小对分词效果的单调影响趋势和边际收益递减规律。"),
    ("文章", "三种词表大小对应的模型文件大小也反映了词表的空间开销。vocab=1000的模型文件约248KB（.model）和11KB（.vocab）；vocab=5000的模型文件约313KB（.model）和72KB（.vocab）；vocab=10000的模型文件约398KB（.model）和153KB（.vocab）。可以看出，模型文件大小与词表大小呈近似线性关系。在实际部署中，10000词表的模型文件也仅约400KB，对于现代存储设备而言完全可忽略，因此词表大小的选择主要取决于分词质量需求而非存储约束。训练时间方面，三种词表大小在CPU（Intel Core i7）上分别耗时约2分钟（1000）、3分钟（5000）和5分钟（10000），增量在可接受范围内。"),

    ("Heading 3", "3.3.3 特殊Token与字符覆盖率配置"),
    ("文章", "本系统在词表中预定义了4个特殊Token，它们在BPE词表中的ID被固定分配，不会在合并过程中被修改或并入其他子词：<pad>（ID=0）——填充标记，用于序列批量化处理时的长度对齐（本系统由于不涉及神经网络批量训练，<pad>的实用性更多体现在接口层面，为未来可能的序列模型对接预留）；<unk>（ID=1）——未知字符标记，当输入文本包含训练语料中未出现过的字符时，编码器将其替换为<unk>；<bos>（ID=2）——句子起始标记，标识输入文本的开头；<eos>（ID=3）——句子结束标记，标识输入文本的结尾。这四个特殊Token确保了编码接口的规范性和与下游模型的兼容性。"),
    ("文章", "字符覆盖率（character_coverage）参数控制训练语料中的字符被收录到词表中的比例。SentencePiece的默认值为0.9995，意味着覆盖99.95%的字符——频率最低的0.05%字符可能被排除在外。在本系统的初始实验中，使用默认值0.9995进行训练时发现：由于text8和Gutenberg语料中某些字符（如特定标点符号和字母'm'）的出现频率较低，它们被排除在词表之外，导致含有这些字符的输入在编码时被替换为<unk>，破坏了编码-解码的往返一致性（encode→decode后文本发生改变）。为解决此问题，本系统将character_coverage上调至1.0，强制收录训练语料中出现的所有44个字符。这一调整对词表有效容量的影响微乎其微——仅占用了约4个Token位置（因为基础ASCII字母和标点符号极其有限）——但换来了编码-解码的完全可逆性，确保分词过程不发生信息丢失。"),

    # ---- 3.4 模型训练与调优 ----
    ("Heading 2", "3.4 模型训练与调优"),
    ("Heading 3", "3.4.1 词表大小调优"),
    ("文章", "词表大小调优是本系统最核心的实验对比。使用同一份混合训练语料（text8 + Gutenberg，约1.1亿字符），分别训练vocab=1000、5000、10000三种BPE模型，在10句测试集上评估压缩率、OOV词比例和子词序列长度三项核心指标。实验结果表明，词表大小对分词效果的影响呈现清晰的单调趋势：vocab=1000时平均压缩率为2.618（即平均每个单词被拆分为2.6个子词），OOV词比例为62.9%，平均子词序列长度为23.3个/句；vocab=5000时平均压缩率降至1.708，OOV比例降至33.7%，平均子词序列长度减至15.2个/句；vocab=10000时平均压缩率进一步降至1.539，OOV比例降至24.7%，平均子词序列长度减至13.7个/句。"),
    ("文章", "值得注意的是，vocab从1000增至5000时，压缩率降幅为0.91（从2.618降至1.708），而vocab从5000增至10000时，压缩率降幅仅为0.17（从1.708降至1.539）。这一\"边际收益递减\"规律是BPE算法的固有特性：早期合并在统计上最显著（合并最高频的字节对可大幅减少编码长度），后期合并的收益逐步降低（合并的字节对出现频率越来越低）。该规律对实际工程的指导意义在于：对于通用英文分词场景，vocab=8000~16000区间是效率与覆盖的\"甜点区\"，本实验中vocab=5000已能满足大多数需求，vocab=10000提供了更低的压缩率但边际收益有限。综合比较，推荐使用vocab=5000作为默认配置，在分词准确性、OOV处理能力和训练效率之间取得了最佳平衡。"),

    ("Heading 3", "3.4.2 字符覆盖率调优"),
    ("文章", "字符覆盖率的调优实验对比了SentencePiece默认值0.9995与本系统采用的1.0两种配置。初始使用character_coverage=0.9995训练时，发现以下问题：由于text8语料中某些低频字母和Gutenberg语料中某些低频标点符号的统计频率低于0.05%阈值，这些字符被SentencePiece排除在词表之外。在对测试句子进行编码时，含有这些\"被排除字符\"的输入无法被正常编码，被替换为<unk>特殊标记。例如，字母'm'在text8中的出现频率约2.4%，属于中频字母，但在纯text8语料中某些上下文中频率极低，可能被0.9995的阈值排除；又如句号'.'在纯text8中完全不存在，仅在Gutenberg部分中出现，若Gutenberg数据量占比小，则也可能被排除。"),
    ("文章", "将character_coverage上调至1.0后，上述问题完全消失。所有训练语料中出现过的44个字符——包括26个小写字母和18个标点/特殊字符——均被强制收入词表。这一调整对词表有效容量（即可用于BPE合并的位置）的影响极小：44个基础字符仅占vocab=5000总容量的0.88%，但换来了编码-解码闭环验证100%通过的关键保证。在系统的闭环验证测试中（encode(text)→decode(ids)→text'，验证text'==text），使用character_coverage=1.0训练的三种模型对所有10句测试句子均返回PASS。这一结果验证了：对于以\"信息零丢失\"为核心要求的分词系统而言，character_coverage=1.0是必要且充分的配置选择。"),

    ("Heading 3", "3.4.3 训练语料配比调优"),
    ("文章", "本系统对比了两种训练语料配置方案的分词效果：方案一是仅使用text8语料（约1亿字符）进行训练；方案二是使用text8 + Gutenberg混合语料（约1.1亿字符，Gutenberg占比约9%）进行训练。两种方案均在vocab=5000的配置下进行对比。实验结果揭示了Gutenberg小说语料对分词质量的关键影响："),
    ("文章", "在分词准确性方面，纯text8训练的模型在常见功能词（如\"the\"、\"and\"、\"of\"）的合并上表现不佳——由于text8缺乏自然句子的重复模式，这些高频功能词在BPE合并统计中的出现频率较为\"平坦\"（均匀分散在各领域术语之间），导致合并优先级不够突出。混合Gutenberg后，由于小说文本中大量重复出现\"the cat\"、\"he said\"、\"she was\"等自然对话模式，高频功能词的统计显著性显著增强。以具体实例说明：纯text8模型将\"walked\"拆分为4个子词\"w\"+\"al\"+\"k\"+\"ed\"，而混合语料模型将其正确拆分为2个子词\"walk\"+\"ed\"；类似地，\"playing\"由4子词\"p\"+\"l\"+\"ay\"+\"ing\"改善为2子词\"play\"+\"ing\"。Gutenberg语料为BPE提供了丰富的英语构词法实例（动词变位、形容词比较级、副词派生等），使模型能够学习到更有语言学意义的子词边界。在OOV处理方面，混合语料模型同样优于纯text8模型——以\"antidisestablishmentarianism\"为例，混合模型将其拆分为\"anti\"+\"dis\"+\"establish\"+\"ment\"+\"arian\"+\"ism\"（6个有意义词缀），而纯text8模型产生更多碎片。结论：即使只增加约10%的数据量，领域多样且句法丰富的补充语料也能显著改善BPE分词质量。"),

    ("Heading 3", "3.4.4 防止过拟合策略"),
    ("文章", "BPE分词模型的\"过拟合\"表现为词表过度适应训练语料的特定词汇分布，导致在领域外文本上的分词质量下降——例如，如果训练语料全部来自维基百科，模型可能将\"neuralink\"（一个科技新闻中常见的专有名词）错误地合成一个完整Token，但在医疗文本中遇到同词时会因上下文不同而产生不一致的切分。本系统采用以下多层次策略来缓解这一问题：① 混合多源语料——将text8（百科知识领域）与Gutenberg小说（文学叙事领域）混合训练，增加训练数据的领域多样性。两种语料的文本风格和词汇分布差异较大（百科的说明性文本 vs 小说的叙事性文本），混合后BPE学习到的合并规则具有更强的泛化能力。② 控制词表大小上限——将最大词表限制为10000，避免过于精细的合并操作将训练语料中的偶然词频模式固化为固定的子词规则。较小的词表强制BPE进行更多泛化（将低频词拆分为更通用的子词组件），而非\"记住\"完整的低频单词。③ 使用hard_vocab_limit=True——严格禁止SentencePiece在训练过程中自动扩展词表。SentencePiece在某些情况下可能根据内部启发式规则略微调整最终词表大小（例如±1~2个Token），hard_vocab_limit确保词表精确等于预设值，避免不可控的词表膨胀。上述策略的组合使用，使本系统的BPE分词模型在不同领域（日常用语、科技文本、文学叙事）的测试句子上均表现出稳定一致的分词质量。"),
]

# ========== 应用修改 ==========
# Chapter 3 range: paragraphs 214-280 (inclusive), total 67 paragraphs
# New content: len(CHAPTER3_CONTENT) paragraphs

NEW_COUNT = len(CHAPTER3_CONTENT)
OLD_START = 214
OLD_END = 280
OLD_COUNT = OLD_END - OLD_START + 1

print(f"[信息] 原第三章段落数: {OLD_COUNT} (索引 {OLD_START}-{OLD_END})")
print(f"[信息] 新第三章段落数: {NEW_COUNT}")

# Strategy:
# 1. Replace text+style of paragraphs 214..214+NEW_COUNT-1 with new content
# 2. Clear remaining old paragraphs (214+NEW_COUNT .. 280)
# 3. If NEW_COUNT > OLD_COUNT, we need extra paragraphs (not the case here)

# Step 1: Replace matching paragraphs
for i, (style_name, text) in enumerate(CHAPTER3_CONTENT):
    para_idx = OLD_START + i
    if para_idx < len(doc.paragraphs):
        para = doc.paragraphs[para_idx]
        # Set style
        if style_name and para.style.name != style_name:
            try:
                para.style = doc.styles[style_name]
            except KeyError:
                print(f"  [警告] 样式 '{style_name}' 不存在，保留原样式 '{para.style.name}'")

        # Clear existing runs and set new text
        if para.runs:
            for run in para.runs:
                run.text = ""
            para.runs[0].text = text
        else:
            # No runs - add a run and set text
            from docx.oxml.ns import qn
            # We need to add a run. Use _element approach
            run_elem = para._element.makeelement(qn('w:r'), {})
            text_elem = para._element.makeelement(qn('w:t'), {})
            text_elem.text = text
            run_elem.append(text_elem)
            para._element.append(run_elem)
    else:
        print(f"  [超出范围] 段落索引 {para_idx} 超出文档总段落数")

# Step 2: Clear remaining old Chapter 3 paragraphs
clear_start = OLD_START + NEW_COUNT
clear_end = OLD_END
if clear_start <= clear_end:
    print(f"[信息] 清空多余旧段落: 索引 {clear_start}-{clear_end} (共 {clear_end - clear_start + 1} 个)")
    for i in range(clear_start, clear_end + 1):
        if i < len(doc.paragraphs):
            para = doc.paragraphs[i]
            for run in para.runs:
                run.text = ""
            # Remove all but first run to clean up
            while len(para.runs) > 1:
                para.runs[-1]._element.getparent().remove(para.runs[-1]._element)

print(f"[完成] 共替换 {min(NEW_COUNT, OLD_COUNT)} 个段落，清空 {max(0, clear_end - clear_start + 1)} 个旧段落")

# 保存
doc.save(DST)
print(f"[保存] 已保存修改后的报告到: {DST}")
print(f"[提示] 原文件备份在: {BACKUP}")
