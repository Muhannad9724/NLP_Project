# Phishing & Malicious Email Detection using Seq2Seq Models for Arabic Language

## Project Members:
1. Mohannad Alsaleh - moh20258070@std.psut.edu.jo
2. Abdalmalek Alyasjeen - Abd20248040@std.psut.edu.jo
3. Osama Alqasem - osa20258070@std.psut.edu.jo
4. Ihab Qabbaah - iha20238091@std.psut.edu.jo

**Overview**
This project frames Arabic phishing email detection as a structured text generation task rather than a standard classification problem. Given an Arabic email as input, the model generates a two-line structured explanation

`التصنيف: تصيد احتيالي`
`السبب: رسالة تطلب بيانات حساسة مع إلحاح مصطنع`


This approach makes the model interpretable — instead of predicting a single label, it produces a human-readable explanation that can be reviewed and verified.

Files Structure:
- 
## Models Implemented:
**Seq2Seq Models (10 configurations × 2 embedding strategies = 20 variants)**
| # | Model | Encoder | Decoder | Attention |
|---|-------|---------|---------|-----------|
| 1 | Standard | Bi-LSTM | LSTM | None |
| 2 | Unidirectional | Uni-LSTM | LSTM | None |
| 3 | Bahdanau LSTM | Bi-LSTM | LSTM | Bahdanau |
| 4 | Bahdanau GRU | Bi-GRU | GRU | Bahdanau |
| 5 | Luong Dot LSTM | Bi-LSTM | LSTM | Luong dot |
| 6 | Luong General LSTM | Bi-LSTM | LSTM | Luong general |
| 7 | Luong Concat LSTM | Bi-LSTM | LSTM | Luong concat |
| 8 | Luong Dot GRU | Bi-GRU | GRU | Luong dot |
| 9 | Luong General GRU | Bi-GRU | GRU | Luong general |
| 10 | Luong Concat GRU | Bi-GRU | GRU | Luong concat |


### Additional Baseline

- **Transformer** encoder-decoder with sinusoidal positional encodings

### LLM Baselines
- Claude Sonnet 4.5 — zero-shot and few-shot
- GPT-4o — zero-shot and few-shot

[LLM results](https://drive.google.com/drive/folders/1kfC9k3dltS-4WAkme-JJ1SktTUnQ8PCS?usp=sharing)

### Dataset:

- Original source: Phishing Email Detection Dataset (Kaggle)
- Localized to Arabic using Gemini 2.5 Flash Lite

| Split | Total | Phishing | Safe |
|-------|-------|----------|------|
| Training (70%) | 12,196 | 4,561 | 7,635 |
| Validation (15%) | 2,613 | 977 | 1,636 |
| Test (15%) | 2,614 | 978 | 1,636 |
| Total | 17,423 | 6,516 (37.4%) | 10,907 (62.6%) |

[Datasets_uploaded_on_drive](https://drive.google.com/drive/folders/1BHwEYaRg5tsZ-vaT2sWheulwWEWpZ4PU?usp=sharing)

**Datasets files:**

**0. Original_Dataset** The raw English phishing email dataset downloaded from Kaggle - 18,650 emails labeled as phishing or safe, unprocessed.

**1. cleaned_phishing_email:** The dataset after cleaning — HTML removed, duplicates dropped, URLs/emails/IPs replaced with placeholders. Reduced to 17,524 rows.

**2. translated_cleaned_phishing_email.csv:** The cleaned dataset after Arabic localization using Gemini - each email rewritten in culturally authentic Arabic with phishing tactics preserved.

**3. training_ready_translated_cleaned_phishing_email:** The final dataset ready for model training - structured two-line target (التصنيف/السبب) added, ERROR rows removed, only three columns kept (Translated Text, Reason, Label).

### Key Results:
| Model | Embedding | BLEU | ROUGE-L | BERTScore | Cls-F1 | Cls-Acc |
|-------|-----------|------|---------|-----------|--------|---------|
| luong_general_lstm | Learned | 0.342 | 0.491 | 0.825 | 0.939 | 0.953 |
| luong_concat_gru | Learned | 0.349 | 0.502 | 0.831 | 0.937 | 0.951 |
| bahdanau_gru | Learned | 0.349 | 0.497 | 0.828 | 0.928 | 0.945 |
| luong_dot_lstm | Pretrained | 0.332 | 0.481 | 0.815 | **0.941** | **0.954** |
| luong_concat_gru | Pretrained | 0.376 | 0.533 | 0.847 | 0.915 | 0.933 |
| luong_general_gru | Pretrained | 0.335 | 0.482 | 0.832 | 0.894 | 0.915 |
| Transformer | Pretrained | **0.392** | **0.545** | **0.855** | 0.776 | 0.793 |
| Claude Sonnet 4.5 | Zero-shot | — | — | 0.746 | 0.905 | 0.906 |
| Claude Sonnet 4.5 | Few-shot | — | — | 0.751 | 0.959† | 0.959† |
| GPT-4o | Zero-shot | — | — | 0.738 | 0.885 | 0.884 |
| GPT-4o | Few-shot | — | — | 0.765 | 0.915 | 0.914 |

[All models results](https://drive.google.com/drive/folders/1MOwzZ0JlqKpCVhuBovRCb5CdQ5BN29jq?usp=sharing)

**Key finding:**
- Attention is essential - non-attention models score Classification -F1 = 0.000
- Best classifier (luong_dot_lstm) beats zero-shot Claude by 3.6 points
- Transformer achieves highest BERTScore (0.855), surpassing all models 
- Simplest attention variant (Luong dot) outperforms more complex variant

**Requirements:**

`pip install torch pandas numpy nltk rouge-score jiwer scipy matplotlib seaborn tqdm scikit-learn pyarabic arabic-reshaper python-bidi fasttext bert-score anthropic openai google-generativeai`

**How to Run:**
1. Download FastText Arabic embeddings:
`wget https://dl.fbaipublicfiles.com/fasttext/vectors-crawl/cc.ar.300.bin.gzgunzip cc.ar.300.bin.gz`

2. Prepare dataset:Place training_ready.csv in the Datasets/ folder.
3. Run notebooks in order:
- NLP_Project_V1.ipynb  → Learned embeddings
- NLP_Project_V2.ipynb  → FastText embeddings
- NLP_Project_V3.ipynb  → Transformer
4.  LLM evaluation (optional): Add your API keys and run
- Claude_Eval.ipynb
- GPT4o_Eval.ipynb

**Hardware:**
- CPU: Intel Core i9-14900HX
- GPU: NVIDIA RTX 5070 8GB
- RAM: 32GB DDR5


**Evaluation Metrics:**
- BLEU:n-gram overlap with reference explanations
- ROUGE-L:longest common subsequence overlap
- BERTScore: semantic similarity using multilingual BERT
- Classification F1: phishing detection accuracy
- Classification Accuracy: overall correct classifications
- Bootstrap permutation testing: statistical significance (500 iterations)
