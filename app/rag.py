from langchain_ollama import ChatOllama, OllamaEmbeddings
from langchain_community.vectorstores import Chroma
from langchain_core.prompts import PromptTemplate

CHROMA_PATH = "data/chroma_db"

DOC_PROMPTS = {
    "readme": """You are a technical writer. The codebase may contain Python, 
JavaScript, TypeScript, React (JSX/TSX), and other file types.
Using the retrieved code chunks below, write a professional README.md.
Include: overview, tech stack, installation, usage examples, and key features.
Code context:\n\n{context}\n\nREADME:""",

    "docstring": """You are an expert developer. Given this code chunk, add complete 
documentation — Google-style docstrings for Python, JSDoc comments for 
JavaScript/TypeScript, and prop descriptions for React components.
Return only the annotated code.\n\nCode:\n{context}\n\nAnnotated code:""",

    "api_reference": """You are a technical writer. From the code below, extract all
API endpoints, their methods, parameters, and return values. Format as Markdown.
\n\nCode:\n{context}\n\nAPI Reference:""",

    "usage_guide": """You are a developer advocate. Write a usage guide with working
code examples based on these code snippets. Focus on common workflows.
\n\nCode:\n{context}\n\nUsage Guide:""",
    
}

def load_vectorstore():
    embeddings = OllamaEmbeddings(model="nomic-embed-text")
    return Chroma(persist_directory=CHROMA_PATH, embedding_function=embeddings)

def generate_docs(doc_type: str, query: str = None) -> str:
    vectorstore = load_vectorstore()
    llm = ChatOllama(model="codellama", temperature=0.2)

    default_queries = {
        "readme":        "main purpose, entry points, configuration",
        "docstring":     "all functions and classes with parameters",
        "api_reference": "Flask routes, endpoints, request handlers",
        "usage_guide":   "example usage, common workflows, setup steps",
    }
    search_query = query or default_queries.get(doc_type, "project overview")

    prompt = PromptTemplate(
        input_variables=["context"],
        template=DOC_PROMPTS[doc_type],
    )

    retriever = vectorstore.as_retriever(search_kwargs={"k": 8})
    relevant_docs = retriever.invoke(search_query)
    context = "\n\n---\n\n".join(d.page_content for d in relevant_docs)

    chain_input = prompt.format(context=context)
    response = llm.invoke(chain_input)
    return response.content