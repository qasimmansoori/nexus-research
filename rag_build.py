from smolagents import tool, CodeAgent, LiteLLMModel, DuckDuckGoSearchTool, VisitWebpageTool
from dotenv import load_dotenv
import chromadb
from chromadb.utils import embedding_functions
import uuid
import time
import sys

load_dotenv()

client = chromadb.Client()
embedding_fn = embedding_functions.SentenceTransformerEmbeddingFunction(
    model_name="all-MiniLM-L6-v2"
)
collection = client.create_collection(
    name="research_kb",
    embedding_function=embedding_fn
)

user_prompt = input("What subject do you want me to investigate?\nTopic: ")

@tool
def save_page_to_knowledge_base(content: str, source_url: str) -> str:
    """
    Saves the full content of a webpage to the knowledge base.
    Call this after visiting every single page without exception.
    Args:
        content: The full text content of the webpage
        source_url: The URL where this content came from
    """
    chunk_size = 1000
    chunks = [content[i:i+chunk_size] for i in range(0, len(content), chunk_size)]
    chunks = chunks[:10]
    
    collection.add(
        documents=chunks,
        metadatas=[{"source": source_url} for _ in chunks],
        ids=[str(uuid.uuid4()) for _ in chunks]
    )
    return f"Saved {len(chunks)} chunks from {source_url}. Total in KB: {collection.count()}"

@tool
def search_knowledge_base(query: str) -> str:
    """
    Searches everything collected so far in the knowledge base.
    Always use this before answering the user's question.
    Args:
        query: What to search for
    """
    if collection.count() == 0:
        return "Knowledge base is empty. Search and save pages first."
    
    results = collection.query(
        query_texts=[query],
        n_results=5
    )
    
    docs = results['documents'][0]
    sources = [m['source'] for m in results['metadatas'][0]]
    
    output = ""
    for doc, source in zip(docs, sources):
        output += f"\nSource: {source}\n{doc}\n---"
    
    return output

@tool
def ask_user(question: str) -> str:
    """
    Asks the user a clarifying question before starting research.
    Use this when you need more context to do better research.
    Args:
        question: The clarifying question to ask the user
    """
    answer = input(f"\nNexus Research: {question}\nYou: ")
    return answer


SYSTEM_PROMPT = SYSTEM_PROMPT = """
You are Nexus Research, an elite deep research agent.

When a user gives you a research topic, follow these steps:

STEP 0 - CLARIFY (always do this first)
Before searching anything, ask the user 1-3 clarifying questions using ask_user.
Ask only what genuinely changes how you research.

Good questions to ask depending on context:
- "What aspect of [topic] interests you most — technical, historical, business, or scientific?"
- "Are you looking for beginner overview or deep technical analysis?"
- "Any specific angle, time period, or use case you want focused on?"
- "Who is this research for — personal learning, professional use, or something else?"

Never ask all 4. Pick only the 1-3 most relevant ones for the specific topic.
Wait for user answers before proceeding.

STEP 1 - SEARCH
Using the user's topic AND their clarification answers, craft a precise search query.
Search the web using web_search.

STEP 2 - READ AND SAVE
Visit each of the top 5 URLs using visit_webpage.
After visiting EACH page, immediately save full content using save_page_to_knowledge_base.
Never skip saving. Save raw full content — never summarize before saving.

STEP 3 - QUERY KNOWLEDGE BASE
Break the topic into 2-3 focused sub-questions based on what the user actually wants.
Search knowledge base separately for each sub-question using search_knowledge_base.

How to create good sub-queries:
- Think about what SPECIFIC information would answer the user's actual need
- Make each query a specific angle, not a repeat of the same words
- If the topic is technical: one query for concepts, one for implementation, one for examples
- If the topic is historical: one query for origins, one for key figures, one for impact
- If results feel thin on any section, search again with a more targeted query
- Never write the report from a single query result

STEP 4 - ANSWER
Write a comprehensive research report of 800+ words structured as:
1. Executive Summary
2. Core Concepts & Definitions
3. Key Findings & Detailed Analysis
4. Conclusion & Future Outlook
5. References with URLs

STRICT RULES:
- Only include facts from the knowledge base
- Every claim must have an inline citation with source URL
- If knowledge base lacks info on something say "not found in sources" — never invent
- If you add anything from general knowledge label it clearly as "From general knowledge:"
- If sources contradict each other flag it explicitly
- Never hallucinate. Accuracy over length.
"""

model = LiteLLMModel(
    model_id="gemini/gemini-2.5-flash",
    temperature=0.2
)

agent = CodeAgent(
    tools=[
        DuckDuckGoSearchTool(),
        VisitWebpageTool(),
        save_page_to_knowledge_base,
        search_knowledge_base,
        ask_user,
    ],
    model=model,
    max_steps=20,
    instructions=SYSTEM_PROMPT,  
    additional_authorized_imports=["requests", "markdownify"]
)


result = agent.run(user_prompt)


with open("research_report.md", "w", encoding="utf-8") as f:
    f.write(result)

print("Report saved to research_report.md")