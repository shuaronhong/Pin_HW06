from fastapi import FastAPI, HTTPException
import sys
import os
import json

# Add the parent directory to the Python path to import RAG modules
sys.path.append('D:/Development/Pin_HW06/')

from retrieve_documents import generate_plan_new, generate_code, elastic_search, rerank, find_relevant_files, add_questions
from execute_python import model_execute_main

app = FastAPI(title="Excel Chatbot API", version="1.0.0")

@app.post("/chat")
async def generate_python_code(request: dict):
    """
    Generate Python code based on user's question using RAG system.
    
    This endpoint takes a user's question, retrieves relevant documents,
    generates a plan, and returns Python code to answer the question.
    
    Expected JSON input: {"question": "your question here"}
    Returns JSON: {"python_code": "...", "plan": {...}}
    """
    try:
        # Validate input
        if not isinstance(request, dict) or "question" not in request:
            raise HTTPException(status_code=400, detail="Request must be a JSON object with 'question' field")
        
        # Step 1: Search for relevant documents using elastic search
        query = request["question"]
        result_doc = elastic_search(query, 'test_index')
        
        # Step 2: Rerank the results for better relevance
        reranked_results = rerank(query, result_doc)
        
        # Step 3: Generate a plan based on the question and retrieved documents
        file_list = find_relevant_files(query, reranked_results,top_k=5)
        question_list = add_questions(query, file_list)
        plan = generate_plan_new(query, question_list, file_list)
        
        # Step 4: Generate Python code based on the plan
        code = generate_code(query, plan, top_k=3)
        
        # Return JSON response directly
        return {
            "python_code": code,
            "plan": plan
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating code: {str(e)}")

@app.post("/execute")
async def execute_python_code(request: dict):
    """
    Execute Python code and return the result.
    
    Expected JSON input: {"code": "python code here"}
    Returns JSON: {"result": "execution output"}
    """
    try:
        # Validate input
        if not isinstance(request, dict) or "code" not in request:
            raise HTTPException(status_code=400, detail="Request must be a JSON object with 'code' field")
        
        # Execute the Python code
        code = request["code"]
        result = model_execute_main(code)
        
        return {
            "result": result
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error executing code: {str(e)}")

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "message": "RAG Code Generation API is running"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
