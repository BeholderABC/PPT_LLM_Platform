import os

os.environ["KMP_DUPLICATE_LIB_OK"] = "TRUE"

from core.input_processor import InputProcessor
from core.outline_generator import OutlineGenerator
from core.output_generator import OutputGenerator
from core.rag_processor import RAGNodeProcessor

from llm.factory import LLMFactory

from rag.embedder import Embedder
from rag.vector_store import VectorStore


# -----------------------------------
# 1. 文档知识库
# -----------------------------------

documents = [

    "机器学习是人工智能的重要分支。",

    "深度学习基于多层神经网络。",

    "Transformer是现代大模型的核心架构。",

    "卷积神经网络适合图像处理。",

    "AI在医疗、教育、制造等垂直行业应用广泛。",

    "大模型和生成式AI的发展方向包括多模态与可解释性技术。"
]

# -----------------------------------
# 2. Embedding + VectorStore
# -----------------------------------

embedder = Embedder()

embeddings = embedder.embed(
    documents
)

vector_store = VectorStore()

vector_store.build(
    embeddings,
    documents
)

# -----------------------------------
# 3. 输入处理
# -----------------------------------

processor = InputProcessor()

input_text = "人工智能发展趋势"

clean_text = processor.process(
    input_text
)

# -----------------------------------
# 4. 大纲生成
# -----------------------------------

llm = LLMFactory.create()

outline_generator = OutlineGenerator(
    llm
)

outline = outline_generator.generate_outline(
    clean_text
)

# -----------------------------------
# 5. RAG Processor
# -----------------------------------

rag_processor = RAGNodeProcessor(

    llm,

    embedder,

    vector_store
)

outline = rag_processor.process_outline(
    outline
)

# -----------------------------------
# 6. Markdown输出
# -----------------------------------

output_generator = OutputGenerator()

markdown = output_generator.generate_markdown(
    outline
)

print(markdown)

output_generator.save_markdown(

    markdown,

    "data/final_output.md"
)

print(
    "已保存到 data/final_output.md"
)