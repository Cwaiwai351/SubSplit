# ============================================================
# 子词嵌入方法完成英语句子分词任务 — 核心实现模块
# 课程设计：自然语言处理
# ============================================================

import os
import re
import zipfile
import tempfile
import requests
from typing import List, Tuple, Dict

# ---------------------- 全局常量 ----------------------
TEXT8_URL = "http://mattmahoney.net/dc/text8.zip"        # text8 语料下载地址
TEXT8_FILENAME = "text8"                                  # 解压后的原始文件名
PREPROCESSED_FILENAME = "text8_preprocessed.txt"          # 预处理后的语料文件名
MODEL_PREFIX_TEMPLATE = "bpe_model_vocab{vocab_size}"     # 模型文件前缀模板
DATA_DIR = "data"                                         # 数据存放目录
MODEL_DIR = "models"                                      # 模型存放目录


# ============================================================
# 第一部分：SubwordTokenizerTrainer — 数据预处理与模型训练
# ============================================================

class SubwordTokenizerTrainer:
    """
    子词分词器训练器

    职责：
    1. 下载 / 加载 text8 英文语料
    2. 执行文本清洗与预处理
    3. 基于 SentencePiece (BPE) 训练多个不同词表大小的子词分词模型
    4. 提供词表分析与可视化辅助方法
    """

    def __init__(self, data_dir: str = DATA_DIR, model_dir: str = MODEL_DIR):
        """
        初始化训练器

        Args:
            data_dir:  语料与预处理文件存放目录
            model_dir: 训练好的 SentencePiece 模型存放目录
        """
        self.data_dir = data_dir
        self.model_dir = model_dir
        os.makedirs(self.data_dir, exist_ok=True)
        os.makedirs(self.model_dir, exist_ok=True)

        self.raw_path = os.path.join(self.data_dir, TEXT8_FILENAME)
        self.preprocessed_path = os.path.join(self.data_dir, PREPROCESSED_FILENAME)

    # ---------- 1.1 语料下载 ----------

    def download_text8(self) -> str:
        """
        下载 text8 语料（若本地已存在则跳过）。

        text8 是英文维基百科的前 10^8 字节，经过去除 XML 标签、
        保留纯文本后的标准评测语料，广泛用于词嵌入和语言模型实验。

        Returns:
            原始语料文件的本地路径
        """
        if os.path.exists(self.raw_path):
            print(f"[OK] 语料已存在: {self.raw_path}")
            return self.raw_path

        zip_path = os.path.join(self.data_dir, "text8.zip")

        # ---- 下载 ----
        print(f"[DL] 正在下载 text8 语料 (约 31 MB，请耐心等待)...")
        resp = requests.get(TEXT8_URL, stream=True, timeout=120)
        resp.raise_for_status()
        total_size = int(resp.headers.get("content-length", 0))
        downloaded = 0
        with open(zip_path, "wb") as f:
            for chunk in resp.iter_content(chunk_size=8192):
                f.write(chunk)
                downloaded += len(chunk)
        print(f"[OK] 下载完成: {downloaded / 1024 / 1024:.1f} MB")

        # ---- 解压 ----
        with zipfile.ZipFile(zip_path, "r") as zf:
            zf.extract(TEXT8_FILENAME, self.data_dir)
        os.remove(zip_path)
        print(f"[OK] 已解压到: {self.raw_path}")
        return self.raw_path

    # ---------- 1.2 文本预处理 ----------

    def preprocess(self,
                   lowercase: bool = True,
                   keep_punctuation: bool = True,
                   min_word_len: int = 1) -> str:
        """
        对原始语料执行标准化预处理。

        处理步骤：
        1. 读取原始文本
        2. 按需转为小写（英文子词建模通常使用全小写以减少词表稀疏度）
        3. 按需保留基础标点（句号、逗号、问号等），或全部剔除
        4. 将连续空白字符压缩为单个空格
        5. 去除无效/非打印字符

        Args:
            lowercase:        是否执行大小写归一化（全部转为小写）
            keep_punctuation: 是否保留基础标点符号
            min_word_len:     最短单词长度（字符数），短于此值的词被过滤

        Returns:
            预处理后文本文件的本地路径
        """
        print(f"\n{'='*50}")
        print(f"[预处理] 开始文本清洗...")
        print(f"  小写归一化: {lowercase}")
        print(f"  保留标点:   {keep_punctuation}")

        # 读取原始语料（text8 为单行文件，需先读入内存）
        with open(self.raw_path, "r", encoding="utf-8") as f:
            raw_text = f.read()
        raw_len = len(raw_text)
        print(f"  原始文本长度: {raw_len:,} 字符")

        # ---- 步骤1: 大小写归一化 ----
        if lowercase:
            text = raw_text.lower()
        else:
            text = raw_text

        # ---- 步骤2: 按需处理标点 ----
        if keep_punctuation:
            # 保留基础标点，但需要将标点与相邻单词用空格隔开，
            # 方便 SentencePiece 把标点当作独立子词学习
            # 移除多余标点（保留 . , ? ! ; : ' " -）
            text = re.sub(r"[^a-z0-9\s.,?!;:'\"\-]", " ", text)
            # 在标点前后加空格，确保它们作为独立 token 出现
            text = re.sub(r"([.,?!;:'\"\-])", r" \1 ", text)
        else:
            # 去除所有非字母数字字符
            text = re.sub(r"[^a-z0-9\s]", " ", text)

        # ---- 步骤3: 压缩空白 ----
        text = re.sub(r"\s+", " ", text).strip()

        # ---- 步骤4: 过滤过短词（可选） ----
        if min_word_len > 1:
            words = text.split()
            words = [w for w in words if len(w) >= min_word_len]
            text = " ".join(words)

        # ---- 步骤5: 切分为多行 (SentencePiece 按行读取，单行过长会跳过) ----
        # 将长文本按 ~200 个单词为一段切分为多行
        words = text.split()
        chunk_size = 200
        lines = []
        for i in range(0, len(words), chunk_size):
            line = " ".join(words[i:i + chunk_size])
            lines.append(line)
        text = "\n".join(lines)

        proc_len = len(text)
        print(f"  预处理后文本长度: {proc_len:,} 字符 (共 {len(lines):,} 行)")
        print(f"  压缩比: {proc_len / raw_len * 100:.1f}%")

        # 保存预处理后语料
        with open(self.preprocessed_path, "w", encoding="utf-8") as f:
            f.write(text)
        print(f"[OK] 预处理语料已保存: {self.preprocessed_path}")

        return self.preprocessed_path

    def show_preprocessing_comparison(self, num_chars: int = 600):
        """
        展示预处理前后的数据对比（打印到控制台）。
        """
        with open(self.raw_path, "r", encoding="utf-8") as f:
            raw_sample = f.read(num_chars)
        with open(self.preprocessed_path, "r", encoding="utf-8") as f:
            proc_sample = f.read(num_chars)

        print(f"\n{'='*50}")
        print(f"[对比] 预处理前后数据样例 (前 {num_chars} 字符):")
        print(f"{'-'*50}")
        print(f"【原始语料】")
        print(raw_sample)
        print(f"{'-'*50}")
        print(f"【预处理后】")
        print(proc_sample)
        print(f"{'-'*50}")

    # ---------- 1.3 SentencePiece BPE 模型训练 ----------

    def train_tokenizer(self,
                        vocab_size: int,
                        model_type: str = "bpe",
                        character_coverage: float = 1.0,
                        max_sentence_length: int = 16384) -> str:
        """
        基于预处理语料训练一个 SentencePiece 子词分词模型。

        关于 BPE (Byte Pair Encoding) 算法：
        —— 从字符级开始，迭代地将最高频的相邻符号对合并为一个新符号，
           直到词表达到预设大小。BPE 天然支持 OOV 词拆分，因为任何未
           登录词都可以被拆分为已知子词（最坏情况下拆到单个字符）。

        Args:
            vocab_size:           目标词表大小（含特殊 token）
            model_type:           分词算法类型 ("bpe" / "unigram" / "char" / "word")
            character_coverage:   字符覆盖率（1.0 = 覆盖训练语料中所有字符）
            max_sentence_length:  最大句子长度（字节）

        Returns:
            训练好的 .model 文件路径
        """
        import sentencepiece as spm
        import sentencepiece._sentencepiece as _sp
        import shutil

        # 解决 Windows 非 ASCII 路径下 SentencePiece C 扩展找不到
        # nmt_nfkc.bin 的问题。将 package_data 复制到纯 ASCII 路径。
        # 优先使用 C:/Temp（纯 ASCII），fallback 为 /tmp
        ascii_tmp = None
        for candidate in ["C:/Temp/spm_pkg_data", "/tmp/spm_pkg_data"]:
            try:
                os.makedirs(candidate, exist_ok=True)
                test_file = os.path.join(candidate, "nmt_nfkc.bin")
                # 检查路径各字符是否都在 ASCII 范围内
                if all(ord(c) < 128 for c in candidate):
                    ascii_tmp = candidate
                    break
            except Exception:
                continue

        if ascii_tmp is None:
            ascii_tmp = os.path.join(tempfile.gettempdir(), "spm_pkg_data")

        local_pkg_data = os.path.join(os.path.dirname(__file__), "package_data")
        if os.path.isdir(local_pkg_data):
            # 每次复制前先清空目标目录（确保文件一致）
            if os.path.isdir(ascii_tmp):
                shutil.rmtree(ascii_tmp, ignore_errors=True)
            shutil.copytree(local_pkg_data, ascii_tmp)
            _sp.SetDataDir(ascii_tmp)
        elif os.path.isdir(ascii_tmp):
            _sp.SetDataDir(ascii_tmp)

        model_prefix = os.path.join(
            self.model_dir,
            MODEL_PREFIX_TEMPLATE.format(vocab_size=vocab_size)
        )

        print(f"\n{'='*50}")
        print(f"[训练] SentencePiece BPE 模型")
        print(f"  词表大小: {vocab_size}")
        print(f"  算法类型: {model_type}")
        print(f"  字符覆盖率: {character_coverage}")
        print(f"  训练语料: {self.preprocessed_path}")

        # ---- SentencePiece 训练参数说明 ----
        # --model_type=bpe:        使用 BPE 算法
        # --input:                 训练语料路径
        # --model_prefix:          模型文件输出前缀
        # --vocab_size:            词表大小
        # --character_coverage:    字符覆盖率（0.9995 ≈ 覆盖 99.95% 字符）
        # --max_sentence_length:   单句最大字节数
        # --split_by_unicode_script: 按 Unicode 脚本边界分割
        # --hard_vocab_limit:      严格限制词表大小（不超出）
        # --pad_id/pad_piece:      补全 token 的 ID 和符号
        # --unk_id/unk_piece:      未登录 token 的 ID 和符号
        # --bos_id/bos_piece:      句首 token
        # --eos_id/eos_piece:      句尾 token

        spm.SentencePieceTrainer.train(
            input=self.preprocessed_path,
            model_prefix=model_prefix,
            vocab_size=vocab_size,
            model_type=model_type,
            character_coverage=character_coverage,
            max_sentence_length=max_sentence_length,
            split_by_unicode_script=True,
            hard_vocab_limit=True,  # 严格不超过 vocab_size
            pad_id=0, pad_piece="<pad>",
            unk_id=1, unk_piece="<unk>",
            bos_id=2, bos_piece="<bos>",
            eos_id=3, eos_piece="<eos>",
        )

        model_path = model_prefix + ".model"
        vocab_path = model_prefix + ".vocab"
        print(f"[OK] 模型已保存: {model_path}")
        print(f"[OK] 词表已保存: {vocab_path}")
        return model_path

    # ---------- 1.4 词表分析 ----------

    def analyze_vocabulary(self, vocab_size: int, top_n: int = 20) -> List[Tuple[str, float]]:
        """
        读取训练好的 SentencePiece 词表，提取高频子词。

        SentencePiece .vocab 文件格式：
            每行为 "token<TAB>score"，按 score 降序排列。
            BPE 中 score ≈ 该子词在合并过程中的频率权重。

        Args:
            vocab_size: 词表大小（用于定位对应模型文件）
            top_n:      返回前 N 个高频子词

        Returns:
            [(子词, 分数), ...] 列表，按 score 降序
        """
        vocab_path = os.path.join(
            self.model_dir,
            MODEL_PREFIX_TEMPLATE.format(vocab_size=vocab_size) + ".vocab"
        )
        tokens = []
        with open(vocab_path, "r", encoding="utf-8") as f:
            for line in f:
                parts = line.strip().split("\t")
                if len(parts) >= 2:
                    token, score = parts[0], float(parts[1])
                    tokens.append((token, score))
                if len(tokens) >= top_n:
                    break

        print(f"\n[词表分析] vocab_size={vocab_size} 前 {top_n} 个高频子词:")
        print(f"{'排名':<5} {'子词':<20} {'分数':>10}")
        print(f"{'-'*40}")
        for i, (token, score) in enumerate(tokens, 1):
            # 将空格符显示为 _ 便于阅读（SentencePiece 用 _ 表示词首空格）
            display = token.replace(" ", "_")
            print(f"{i:<5} {display:<20} {score:>10.4f}")
        return tokens

    # ---------- 1.5 一站式训练 ----------

    # ---------- 1.6 加载 Gutenberg 小说语料 ----------

    def load_gutenberg_corpus(self) -> str:
        """
        加载已下载的 Project Gutenberg 英文经典小说（含自然句法和标点），
        用于弥补 text8 无句子边界的缺陷。

        Returns:
            Gutenberg 语料的纯文本字符串
        """
        gutenberg_path = os.path.join(self.data_dir, "gutenberg_books.txt")
        if not os.path.exists(gutenberg_path):
            print("[WARN] Gutenberg corpus not found, using text8 only")
            return ""
        with open(gutenberg_path, "r", encoding="utf-8") as f:
            text = f.read()
        print(f"[OK] Loaded Gutenberg corpus: {len(text):,} chars")
        return text

    # ---------- 1.7 一站式训练（text8 + Gutenberg 混合）----------

    def run_full_training(self,
                          vocab_sizes: List[int] = None,
                          lowercase: bool = True,
                          keep_punctuation: bool = True) -> Dict[int, str]:
        """
        一站式执行：下载语料 → 混合 text8 + Gutenberg → 预处理 → 训练多个模型。

        Args:
            vocab_sizes: 要训练的词表大小列表（默认 [1000, 5000, 10000]）
            lowercase:   是否大小写归一化
            keep_punctuation: 是否保留标点

        Returns:
            {vocab_size: model_path} 映射字典
        """
        if vocab_sizes is None:
            vocab_sizes = [1000, 5000, 10000]

        # Step 1: 下载 text8
        self.download_text8()

        # Step 2: 加载 Gutenberg 小说语料
        gutenberg_text = self.load_gutenberg_corpus()

        # Step 3: 混合 text8 + Gutenberg，让 BPE 同时学到：
        #   - text8 的广度（维基百科 1 亿词汇多样性）
        #   - Gutenberg 的自然句法（标点、句子边界、常见词高频出现）
        self.preprocess(lowercase=lowercase, keep_punctuation=keep_punctuation)

        if gutenberg_text:
            # 对 Gutenberg 文本做相同预处理
            if lowercase:
                gutenberg_text = gutenberg_text.lower()
            if keep_punctuation:
                gutenberg_text = re.sub(r"[^a-z0-9\s.,?!;:'\"\-]", " ", gutenberg_text)
                gutenberg_text = re.sub(r"([.,?!;:'\"\-])", r" \1 ", gutenberg_text)
            else:
                gutenberg_text = re.sub(r"[^a-z0-9\s]", " ", gutenberg_text)
            gutenberg_text = re.sub(r"\s+", " ", gutenberg_text).strip()
            # 也按行切分
            words = gutenberg_text.split()
            gutenberg_lines = [" ".join(words[i:i+200]) for i in range(0, len(words), 200)]
            gutenberg_text = "\n".join(gutenberg_lines)

            # 合并写入预处理文件（text8 在前，Gutenberg 追加）
            with open(self.preprocessed_path, "a", encoding="utf-8") as f:
                f.write("\n")
                f.write(gutenberg_text)
            print(f"[OK] Mixed text8 + Gutenberg -> {self.preprocessed_path}")

        self.show_preprocessing_comparison()

        # Step 4: 删除旧模型，重新训练
        import glob
        for old_model in glob.glob(os.path.join(self.model_dir, "*.model")):
            os.remove(old_model)
        for old_vocab in glob.glob(os.path.join(self.model_dir, "*.vocab")):
            os.remove(old_vocab)

        model_paths = {}
        for vs in vocab_sizes:
            model_path = self.train_tokenizer(vocab_size=vs)
            model_paths[vs] = model_path
            self.analyze_vocabulary(vs, top_n=20)

        return model_paths


# ============================================================
# 第二部分：SentenceEncoder — 句子编码 / 解码 / 评估
# ============================================================

class SentenceEncoder:
    """
    句子编码器

    基于已训练的 SentencePiece 模型，提供：
    1. 句子 → 子词切分 → Token IDs 编码
    2. Token IDs → 解码 → 还原句子
    3. OOV（未登录词）检测与覆盖率分析
    4. 压缩率计算
    5. 困惑度辅助说明
    """

    def __init__(self, model_path: str):
        """
        加载训练好的 SentencePiece 模型。

        Args:
            model_path: .model 文件的完整路径
        """
        import sentencepiece as spm
        self.model_path = model_path
        self.sp = spm.SentencePieceProcessor()
        self.sp.load(model_path)
        self.vocab_size = self.sp.get_piece_size()
        print(f"[加载] 模型: {model_path}  |  词表大小: {self.vocab_size}")

    # ---------- 2.1 编码 ----------

    def encode(self, text: str, out_type: str = "both") -> Dict:
        """
        将输入句子编码为子词序列和 Token ID 序列。

        工作原理：
        —— SentencePiece 的 EncodeAsPieces 将文本切分为子词列表。
           例如 "the unhappiness" → ["▁the", "▁un", "happ", "iness"]
        —— EncodeAsIds 将每个子词映射为词表中对应的整数 ID。

        Args:
            text:     输入英语句子（任意长度）
            out_type: 返回类型 "pieces" / "ids" / "both"

        Returns:
            {
                "text": 原始输入,
                "pieces": ["▁the", "▁un", ...],  # 子词切分结果
                "ids": [15, 234, ...],            # Token ID 序列
                "num_pieces": int,                 # 子词数量
            }
        """
        # 预处理：小写 + 去除多余空格（与训练时保持一致）
        clean_text = text.lower().strip()
        clean_text = re.sub(r"\s+", " ", clean_text)

        pieces = self.sp.encode_as_pieces(clean_text)
        ids = self.sp.encode_as_ids(clean_text)

        result = {
            "text": text,               # 保留原始输入供展示
            "clean_text": clean_text,   # 规范化后的文本
            "pieces": pieces,           # 子词列表
            "ids": ids,                 # Token ID 列表
            "num_pieces": len(pieces),  # 子词序列长度
        }
        return result

    # ---------- 2.2 解码 ----------

    def decode(self, ids: List[int]) -> str:
        """
        从 Token ID 序列解码还原为文本。

        验证：如果编码再解码后的结果与规范化后的原始文本一致，
        说明编码-解码过程是可逆的（闭合性验证）。

        Args:
            ids: Token ID 列表

        Returns:
            解码后的文本字符串
        """
        text = self.sp.decode_ids(ids)
        return text

    def verify_roundtrip(self, text: str) -> bool:
        """
        验证编码-解码的往返一致性。

        Returns:
            True 表示还原成功；False 表示发生信息丢失
        """
        encoded = self.encode(text)
        decoded = self.decode(encoded["ids"])
        match = (decoded == encoded["clean_text"])
        return match

    # ---------- 2.3 OOV 分析 ----------

    def analyze_oov(self, text: str) -> Dict:
        """
        分析句子中是否存在 OOV（未登录词）及其处理效果。

        OOV 判定逻辑：
        —— 如果一个单词被切分成多个子词，说明该单词本身不在词表中，
           需要由子词组合表示。单词被切出的子词数越多，说明其"陌生程度"越高。
        —— 将输入文本按空格切分为"单词"，再逐个编码：
            如果某单词编码后子词数 > 1，则它可视为 OOV 词。

        Args:
            text: 输入英语句子

        Returns:
            {
                "total_words": int,
                "oov_words": int,
                "oov_coverage": float,  # 成功拆分的 OOV 覆盖率
                "details": [(word, pieces, num_pieces), ...]
            }
        """
        clean_text = text.lower().strip()
        clean_text = re.sub(r"\s+", " ", clean_text)
        words = clean_text.split()

        oov_details = []
        for word in words:
            pieces = self.sp.encode_as_pieces(word)
            if len(pieces) > 1:
                oov_details.append((word, pieces, len(pieces)))

        total_words = len(words)
        oov_count = len(oov_details)
        # OOV 覆盖率：所有 OOV 词都被成功拆分（子词数 ≥ 1）即为 100%
        # 更严格地说：只要每个单词都能被拆分为至少一个已知子词，覆盖率就是 100%
        oov_handled = sum(1 for w in words if len(self.sp.encode_as_pieces(w)) >= 1)
        oov_coverage = oov_handled / total_words if total_words > 0 else 0.0

        return {
            "total_words": total_words,
            "oov_words": oov_count,
            "oov_coverage": oov_coverage,
            "details": oov_details,
        }

    # ---------- 2.4 压缩率 ----------

    def compute_compression_rate(self, text: str) -> float:
        """
        计算压缩率：子词序列长度与单词序列长度之比。

        压缩率 = 子词数量 / 单词数量

        —— 压缩率 > 1 表示平均每个单词被拆分为多个子词
        —— 压缩率越接近 1，说明分词越"粗"（子词与单词基本对应）
        —— 词表越大，压缩率通常越低（越接近 1），因为更多完整单词被收录

        Args:
            text: 输入句子

        Returns:
            压缩率（float）
        """
        clean_text = text.lower().strip()
        clean_text = re.sub(r"\s+", " ", clean_text)
        words = clean_text.split()
        num_words = len(words)
        pieces = self.sp.encode_as_pieces(clean_text)
        num_pieces = len(pieces)
        rate = num_pieces / num_words if num_words > 0 else 0.0
        return rate

    # ---------- 2.5 批量分析 ----------

    def batch_analyze(self, sentences: List[str]) -> Dict:
        """
        对一组测试句子进行批量分析。

        Args:
            sentences: 测试句子列表

        Returns:
            包含平均子词长度、平均压缩率、OOV 统计的字典
        """
        results = {
            "total_sentences": len(sentences),
            "avg_pieces": 0.0,
            "avg_words": 0.0,
            "avg_compression_rate": 0.0,
            "total_oov": 0,
            "total_words": 0,
            "sentence_details": [],
        }

        total_pieces = 0
        total_words = 0

        for sent in sentences:
            encoded = self.encode(sent)
            oov = self.analyze_oov(sent)
            cr = self.compute_compression_rate(sent)

            total_pieces += encoded["num_pieces"]
            words_count = len(sent.lower().strip().split())
            total_words += words_count

            results["total_oov"] += oov["oov_words"]
            results["total_words"] += oov["total_words"]
            results["sentence_details"].append({
                "text": sent,
                "pieces": encoded["pieces"],
                "ids": encoded["ids"],
                "num_pieces": encoded["num_pieces"],
                "num_words": words_count,
                "compression_rate": cr,
                "oov_words": oov["oov_words"],
                "oov_details": oov["details"],
            })

        results["avg_pieces"] = total_pieces / len(sentences)
        results["avg_words"] = total_words / len(sentences)
        results["avg_compression_rate"] = total_pieces / total_words if total_words > 0 else 0.0

        return results


# ============================================================
# 第三部分：工具函数 — 困惑度说明
# ============================================================

def explain_perplexity():
    """
    说明如何基于分词结果计算困惑度（Perplexity），用于评估语言模型。

    困惑度是衡量语言模型质量的指标，数值越低表示模型对测试数据的预测越准确。

    计算方法：
        1. 使用训练好的 tokenizer 将测试语料编码为 token ID 序列
        2. 训练一个语言模型（如 LSTM / Transformer）在 token ID 序列上预测下一个 token
        3. 计算测试集上的交叉熵损失 Loss（交叉熵）
        4. Perplexity = exp(Loss)

    公式：
        PPL = exp( - (1/N) * Σ log P(token_i | token_{<i}) )
        其中 N = token 总数, P(token_i | context) 由语言模型给出

    与分词的关系：
        - 词表越大 → 每个子词覆盖的语义越多 → ID 序列越短
          → 模型需要预测的步数更少 → 困惑度可能更低（但词表太大有稀疏性问题）
        - 词表越小 → 序列更长 → 长期依赖更难建模 → 困惑度可能更高
        - 子词分词在最优点（通常是 8k–32k）达到困惑度与计算效率的平衡

    在本项目中，困惑度需要额外训练语言模型来计算，这里提供理论说明。
    """
    explanation = """
    +--------------------------------------------------------------+
    |              困惑度 (Perplexity) 计算说明                    |
    +--------------------------------------------------------------+
    |                                                            |
    |  公式:  PPL = exp(CrossEntropyLoss)                        |
    |        PPL = exp( - (1/N) * Sum_{i=1}^{N} log P(t_i|t_{<i}) )
    |                                                            |
    |  步骤:                                                     |
    |  1. 使用 tokenizer 将语料转为 ID 序列                      |
    |  2. 训练语言模型预测下一个 token                            |
    |  3. 在测试集上计算交叉熵                                    |
    |  4. PPL = exp(loss)                                        |
    |                                                            |
    |  理解: PPL=10  ~ 模型在每个预测位置平均有 10 个等可能选择  |
    |        PPL 越低 -> 模型对语言的预测越准确                   |
    +--------------------------------------------------------------+
    """
    print(explanation)
    return explanation


# ============================================================
# 第四部分：测试用例 — 可直接运行
# ============================================================

if __name__ == "__main__":
    print("subword_tokenizer.py — 核心模块加载成功")
    print("请在 main.py 中运行完整实验流程。")
    explain_perplexity()
