# Excel Processing and RAG System

This project implements a comprehensive system for processing Excel spreadsheets and providing intelligent query capabilities through Retrieval-Augmented Generation (RAG). The system processes complex Excel files, creates vector embeddings for semantic search, and generates Python code to answer user queries.

## System Overview

The system follows a multi-stage pipeline:

1. **Excel Preprocessing** - Clean and standardize Excel files with complex headers and merged cells
2. **Excel Summarization** - Generate comprehensive descriptions of Excel content using LLM
3. **Vector Indexing** - Store Excel summaries as embeddings in Elasticsearch
4. **Query Processing** - Retrieve relevant Excel files based on user queries with advanced search techniques
5. **Plan Generation** - Analyze retrieved files and create detailed execution plans
6. **Code Generation** - Generate Python code to extract and analyze data from relevant Excel files
7. **Code Execution** - Execute generated code in Jupyter environment and display results

## Architecture Components

### 1. Excel Preprocessing (`preprocessing/`)

#### Excel Structure Processing (`dismantle_excel.py`)
**Purpose**: Preprocess complex Excel spreadsheets with merged cells and multi-level headers.

**Key Functions**:
- `unmerge_and_fill_excel()`: Unmerges cells and fills values across all sheets
- `drop_and_merge_excel()`: Identifies rows to delete and headers to merge using LLM
- `deduplication_header()`: Removes duplicate headers and creates clean column names
- `drop_rows()`: Removes specified rows (typically explanatory text)
- `main_unmerge_file()`: Orchestrates the entire preprocessing pipeline

**Process**:
1. Reads Excel file and identifies merged cells
2. Uses LLM to analyze first 6 rows and determine which rows to delete
3. Unmerges cells and fills values across the merged range
4. Removes identified rows and cleans headers
5. Outputs standardized Excel files ready for analysis

#### Excel Summarization (`summarize_clean.py`)
**Purpose**: Generate comprehensive summaries of Excel files for RAG indexing.

**Key Functions**:
- `summarize_clean()`: Analyzes Excel files and generates structured summaries using GPT-5-nano

**Process**:
1. Reads Excel file with all sheets
2. Extracts column headers, first 5 rows, and last 5 rows from each sheet
3. Uses LLM to generate structured summaries containing:
   - File name
   - Sheet information (name, headers, content summary)
   - Concise descriptions (~200 characters) optimized for retrieval
4. Returns formatted summaries ready for embedding generation

### 2. RAG System (`RAG/`)

#### Configuration (`config.py`)
- Elasticsearch connection settings
- Embedding service URLs
- Reranking service configuration

#### Document Processing (`document_process.py`)
**Purpose**: Process Excel files and store their summaries in Elasticsearch for retrieval.

**Key Functions**:
- `process_excel()`: Processes Excel files and stores summaries in Elasticsearch
- `num_tokens_from_string()`: Calculates token count for text using tiktoken

**Process**:
1. Generates Excel summary using `summarize_clean()`
2. Creates embeddings from summary text
3. Stores summary and embeddings in Elasticsearch with metadata
4. Includes retry logic for Elasticsearch operations
5. Handles multiple Excel files in batch processing

#### Embedding Service (`embedding.py`)
- `local_embedding()`: Generates embeddings using local embedding service
- `openai_embedding()`: OpenAI embedding service (placeholder)

#### Elasticsearch Functions (`es_functions.py`)
**Purpose**: Manage Elasticsearch indices and mappings for Excel data storage.

**Key Functions**:
- `create_elastic_index()`: Creates vector index with 1024-dimensional embeddings
- `delete_elastic_index()`: Removes indices
- `get_elasticsearch_index_mappings()`: Retrieves current index mappings
- `put_elasticsearch_new_properties()`: Adds new properties to existing indices

**Index Structure**:
- `description`: Text field for Excel summaries
- `vector`: Dense vector field (1024 dimensions) with cosine similarity
- `file_path`: Text field for file location
- Configured for cosine similarity search with optimized performance

#### Document Retrieval (`retrieve_documents.py`)
**Purpose**: Advanced document retrieval, query processing, and code generation for Excel analysis.

**Search Functions**:
- `elastic_search()`: Hybrid search combining keyword and vector search
- `get_keyword()`: Chinese text segmentation using jieba with stop word filtering
- `hybrid_search_rrf()`: Reciprocal Rank Fusion for combining search results
- `rerank()`: Re-ranks results using external reranking service

**Query Enhancement Functions**:
- `rag_fusion()`: Generates query variations for better retrieval coverage
- `coreference_resolution()`: Resolves pronouns in multi-turn conversations
- `query_decompositon()`: Breaks complex queries into sub-questions

**Analysis and Code Generation Functions**:
- `generate_plan()`: Analyzes retrieved Excel files and creates detailed execution plans
  - Evaluates which Excel files are relevant to user query
  - Identifies specific sheets and columns to use
  - Determines required calculations and analysis methods
  - Returns structured JSON plan with file paths and execution strategies
- `generate_code()`: Generates Python code based on execution plan
  - Creates executable Python code for data extraction and analysis
  - Includes comprehensive error handling and data type conversion
  - Follows coding standards with proper pandas usage
  - Outputs results using print() statements for clear display

**Enhanced Query Processing Functions**:
- `find_relevant_files()`: Intelligently filters retrieved documents to identify truly relevant Excel files
  - Uses GPT-5-nano to analyze user query against retrieved documents
  - Filters out irrelevant files that may have been retrieved by search algorithms
  - Returns only files that can actually answer the user's question
  - Maintains original file_path and description without modification
- `add_questions()`: Enhances user queries by generating additional related questions
  - Analyzes user's original question and relevant Excel files
  - Generates complementary questions that expand on the original intent
  - Ensures questions remain aligned with user's original purpose
  - Provides more comprehensive analysis by covering related aspects
- `generate_plan_new()`: Creates enhanced execution plans using expanded question sets
  - Combines original user question with generated related questions
  - Analyzes Excel files to determine optimal data usage strategies
  - Generates plans that appear focused on the original question
  - Provides detailed execution strategies for data extraction and analysis

### 3. Code Execution (`execute_python.py`)

**Purpose**: Execute Python code generated by LLM in a Jupyter environment.

**Key Functions**:
- `run_code()`: Executes code and captures output
- `model_execute_main()`: Manages kernel lifecycle and execution
- Handles errors and provides detailed output
- Supports streaming output and execution results

### 4. FastAPI Backend (`backend/`)

**Purpose**: Provide REST API endpoints for the RAG system to generate Python code based on user questions.

**Key Components**:
- `main.py`: FastAPI application with `/chat` and `/execute` endpoints
- `test_endpoint.py`: Test script for API endpoints
- `agent_routing.py`: Agent routing and orchestration
- `config.py`: Configuration settings
- `document_process.py`: Document processing utilities
- `embedding.py`: Embedding generation services
- `es_functions.py`: Elasticsearch operations
- `retrieve_documents.py`: Document retrieval and code generation
- `summarize_clean.py`: Excel summarization utilities
- `dismantle_excel.py`: Excel preprocessing pipeline
- `execute_python.py`: Python code execution

**API Endpoints**:
- `POST /chat`: Main endpoint that takes a user question and returns Python code using enhanced workflow
- `POST /execute`: Execute Python code and return results
- `GET /health`: Health check endpoint

**Enhanced Workflow Features**:
- **Intelligent File Filtering**: Uses `find_relevant_files()` to filter out irrelevant documents
- **Query Enhancement**: Uses `add_questions()` to generate complementary questions for comprehensive analysis
- **Enhanced Plan Generation**: Uses `generate_plan_new()` with expanded question sets for better execution strategies
- **Multi-step Processing**: Implements 6-step enhanced workflow for improved accuracy and relevance
- **Integration with existing RAG system**: Seamlessly integrates with document retrieval and reranking
- **Direct JSON input/output handling**: No Pydantic models required
- **Comprehensive error handling**: Robust error handling and validation throughout the pipeline

### 5. React Frontend (`frontend/`)

**Purpose**: Modern web interface for interacting with the Excel Chatbot API.

**Key Components**:
- `App.js`: Main application component with speech recognition
- `components/PlanDisplay.js`: Component for displaying generated plans
- `components/CodeDisplay.js`: Component for displaying Python code with syntax highlighting
- `components/ExecutionResults.js`: Component for displaying execution results
- `App.css`: Main application styles with modern UI design

**Features**:
- 🎯 **Question Input**: Clean interface for asking questions about Excel data
- 📋 **Plan Display**: Shows the generated plan before code execution
- 🐍 **Code Display**: Syntax-highlighted Python code with execute button
- ▶️ **Code Execution**: Run Python code and see results in real-time
- 📊 **Results Display**: Clear output of code execution results
- 🎨 **Modern UI**: Beautiful, responsive design with gradient backgrounds
- 📱 **Mobile Friendly**: Responsive design that works on all devices
- 🎤 **Speech Input**: Voice recognition support for hands-free interaction
- 🌐 **Multi-language**: Support for English and Chinese speech recognition

**Speech Recognition Features**:
- **Voice Input**: Click microphone button to start voice recording
- **Language Support**: Switch between English (en-US) and Chinese (zh-CN)
- **Real-time Feedback**: Visual indicators for recording status
- **Browser Compatibility**: Uses Web Speech API with fallback support
- **Error Handling**: Graceful handling of speech recognition errors

## Workflow

### Phase 1: Excel Preprocessing
```bash
python preprocessing/dismantle_excel.py
```
1. Processes all Excel files in the `Excel/` folder
2. Removes merged cells and fills values
3. Cleans headers and removes explanatory text
4. Outputs standardized Excel files

### Phase 2: Excel Summarization and Indexing
```python
from preprocessing.summarize_clean import summarize_clean
from RAG.document_process import process_excel

# Generate summaries for each Excel file
summary = summarize_clean('path/to/excel/file.xlsx')

# Process and index in Elasticsearch
process_excel('excel_index', 'path/to/excel/file.xlsx')
```
1. **Generate Excel Summaries**: Use GPT-5-nano to analyze each preprocessed Excel file and generate comprehensive descriptions
2. **Create Embeddings**: Convert Excel summaries to vector embeddings
3. **Index in Elasticsearch**: Store embeddings with metadata in Elasticsearch index

### Phase 3: Enhanced Query Processing and Analysis
```python
from retrieve_documents import elastic_search, rerank, find_relevant_files, add_questions, generate_plan_new, generate_code

# Step 1: Search for relevant documents
results = elastic_search("user query", "excel_index")

# Step 2: Rerank results for better relevance
reranked_results = rerank("user query", results)

# Step 3: Filter to find truly relevant files
file_list = find_relevant_files("user query", reranked_results, top_k=5)

# Step 4: Enhance query with additional related questions
question_list = add_questions("user query", file_list)

# Step 5: Generate enhanced execution plan
plan = generate_plan_new("user query", question_list, file_list)

# Step 6: Generate Python code
code = generate_code("user query", plan)
```
1. **Query Analysis**: Process user query using:
   - Query decomposition for complex questions
   - Coreference resolution for multi-turn conversations
   - RAG fusion for query variations
2. **Retrieval**: Use hybrid search (keyword + vector) to find relevant Excel files
3. **Reranking**: Improve result relevance using external reranking service
4. **File Filtering**: Intelligently filter retrieved documents to identify truly relevant files
5. **Query Enhancement**: Generate additional related questions to provide comprehensive analysis
6. **Plan Generation**: Create enhanced execution strategies using expanded question sets
7. **Code Generation**: Generate Python code for data extraction and analysis

### Phase 4: Code Execution
```python
from execute_python import model_execute_main

# Execute generated code
result = model_execute_main(generated_code)
```
1. **Code Execution**: Execute generated Python code in Jupyter environment
2. **Result Display**: Show both the generated code and execution results

## File Structure

```
Pin_HW06/
├── backend/                       # FastAPI backend components
│   ├── main.py                    # FastAPI application with /chat and /execute endpoints
│   ├── test_endpoint.py           # API testing script
│   ├── agent_routing.py           # Agent routing and orchestration
│   ├── config.py                  # Configuration settings
│   ├── document_process.py        # Excel file processing and indexing
│   ├── embedding.py               # Embedding generation services
│   ├── es_functions.py            # Elasticsearch operations and mappings
│   ├── retrieve_documents.py     # Document retrieval and code generation
│   ├── summarize_clean.py         # Excel summarization for RAG
│   ├── dismantle_excel.py         # Excel structure processing pipeline
│   └── execute_python.py          # Code execution in Jupyter
├── frontend/                      # React frontend application
│   ├── public/
│   │   └── index.html             # HTML template
│   ├── src/
│   │   ├── components/
│   │   │   ├── PlanDisplay.js     # Component for displaying generated plans
│   │   │   ├── PlanDisplay.css
│   │   │   ├── CodeDisplay.js     # Component for displaying Python code
│   │   │   ├── CodeDisplay.css
│   │   │   ├── ExecutionResults.js # Component for displaying execution results
│   │   │   └── ExecutionResults.css
│   │   ├── App.js                 # Main application component with speech recognition
│   │   ├── App.css                # Main application styles
│   │   ├── index.js               # Application entry point
│   │   └── index.css              # Global styles
│   ├── package.json               # Dependencies and scripts
│   └── package-lock.json          # Locked dependency versions
├── Excel/                         # Input Excel files
│   ├── cola.xlsx
│   ├── VIP斑布_川娃子包销系列产品表_2025_清仓处理.xlsx
│   ├── 公共预算支出增长统计.xlsx
│   ├── 发电日志.xlsx
│   ├── 复杂表头.xlsx
│   ├── 学生开题答辩组修改意见汇总.xlsx
│   └── output/                    # Processed Excel files
│       ├── cola_clean.xlsx
│       ├── VIP斑布_川娃子包销系列产品表_2025_清仓处理_clean.xlsx
│       ├── 公共预算支出增长统计_clean.xlsx
│       ├── 发电日志_clean.xlsx
│       ├── 复杂表头_clean.xlsx
│       └── 学生开题答辩组修改意见汇总_clean.xlsx
├── requirements.txt               # Python dependencies
└── README.md                      # Project documentation
```

## Dependencies

### Backend Dependencies (Python)
- `pandas`: Excel file processing and data manipulation
- `openpyxl`: Excel file manipulation and structure processing
- `tabulate`: Table formatting for data display
- `elasticsearch`: Vector database operations
- `jupyter_client`: Jupyter kernel management
- `ipykernel`: Jupyter kernel support
- `openai`: GPT model integration for summarization and code generation
- `jieba`: Chinese text segmentation
- `tiktoken`: Token counting for text processing
- `requests`: HTTP requests for external services
- `fastapi`: REST API framework for backend endpoints
- `uvicorn`: ASGI server for FastAPI applications

### Frontend Dependencies (Node.js)
- `react`: UI framework for building the web interface
- `axios`: HTTP client for API calls to the backend
- `react-syntax-highlighter`: Syntax highlighting for Python code display
- `prismjs`: Syntax highlighting themes and language support

### External Services
- **Elasticsearch**: Vector database for storing embeddings (localhost:9200)
- **Embedding Service**: `http://test.2brain.cn:9800/v1/emb`
- **Reranking Service**: `http://test.2brain.cn:2260/rerank`
- **LLM Service**: OpenAI GPT-5-nano for analysis and code generation

## Installation

### Backend Installation
```bash
# Install Python dependencies
pip install -r requirements.txt

# Or install individually
pip install pandas openpyxl tabulate elasticsearch jupyter_client ipykernel openai jieba tiktoken requests fastapi uvicorn

# Start Elasticsearch (ensure it's running on localhost:9200)
# Configure external services (embedding and reranking)
# Set up OpenAI API key environment variable
export OPENAI_API_KEY="your-api-key-here"
```

### Frontend Installation
```bash
# Navigate to frontend directory
cd frontend

# Install Node.js dependencies
npm install

# Or using yarn
yarn install
```

### Full System Setup
1. **Install Backend Dependencies**: Follow backend installation steps
2. **Install Frontend Dependencies**: Follow frontend installation steps
3. **Start Elasticsearch**: Ensure Elasticsearch is running on localhost:9200
4. **Configure Services**: Set up external embedding and reranking services
5. **Set Environment Variables**: Configure OpenAI API key and other settings

## Usage

### 1. Preprocess Excel Files
```python
from preprocessing.dismantle_excel import main_unmerge_file

# Process a single Excel file
output_path = main_unmerge_file('input_file.xlsx', 'output_file.xlsx')
```

### 2. Generate Excel Summaries
```python
from preprocessing.summarize_clean import summarize_clean

# Generate summary for Excel file
summary = summarize_clean('path/to/excel/file.xlsx')
print(summary)
```

### 3. Index Excel Files in Elasticsearch
```python
from RAG.document_process import process_excel

# Process and index Excel file
process_excel('excel_index', 'path/to/excel/file.xlsx')
```

### 4. Enhanced Search and Code Generation
```python
from retrieve_documents import elastic_search, rerank, find_relevant_files, add_questions, generate_plan_new, generate_code

# Step 1: Search for relevant documents
results = elastic_search("苹果销量数据", "excel_index")

# Step 2: Rerank results for better relevance
reranked_results = rerank("苹果销量数据", results)

# Step 3: Filter to find truly relevant files
file_list = find_relevant_files("苹果销量数据", reranked_results, top_k=5)

# Step 4: Enhance query with additional related questions
question_list = add_questions("苹果销量数据", file_list)

# Step 5: Generate enhanced execution plan
plan = generate_plan_new("苹果销量数据", question_list, file_list)

# Step 6: Generate Python code
code = generate_code("苹果销量数据", plan)
print(code)
```

### 5. Execute Generated Code
```python
from execute_python import model_execute_main

# Execute Python code in Jupyter
result = model_execute_main(generated_code)
print(result)
```

### 6. Frontend Usage

#### Prerequisites
- Node.js (version 14 or higher)
- npm or yarn package manager
- Backend API running on `http://localhost:8000`

#### Installation
1. Navigate to the frontend directory:
   ```bash
   cd frontend
   ```

2. Install dependencies:
   ```bash
   npm install
   ```

#### Running the Frontend
1. Make sure the backend API is running on `http://localhost:8000`

2. Start the React development server:
   ```bash
   npm start
   ```

3. Open your browser and navigate to `http://localhost:3000`

#### Frontend Features Usage

1. **Ask a Question**: Type your question about Excel data in the input field
2. **Voice Input**: Click the microphone button to start voice recording
   - Select language (English or Chinese) from the dropdown
   - Speak your question clearly
   - The text will be automatically transcribed
3. **View Plan**: The system will generate and display a plan for answering your question
4. **Review Code**: Python code will be displayed with syntax highlighting
5. **Execute Code**: Click the "Run Code" button to execute the Python code
6. **View Results**: See the execution results in the results panel
7. **Ask New Question**: Use the "Ask New Question" button to start over

#### Building for Production
```bash
npm run build
```
This creates an optimized build in the `build/` directory.

### 7. FastAPI Backend Usage

#### Start the API Server
```bash
# Start the FastAPI server
python backend/main.py

# Or using uvicorn directly
uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload
```

#### Enhanced API Endpoints

**POST /chat** - Generate Python code using enhanced 6-step workflow:
```bash
curl -X POST "http://localhost:8000/chat" \
     -H "Content-Type: application/json" \
     -d '{"question": "能帮我找到苹果销量的相关信息吗"}'
```

**Enhanced Workflow Process**:
1. **Document Retrieval**: Uses hybrid search to find relevant Excel files
2. **Result Reranking**: Improves relevance using external reranking service
3. **File Filtering**: Intelligently filters to identify truly relevant files
4. **Query Enhancement**: Generates additional related questions for comprehensive analysis
5. **Plan Generation**: Creates enhanced execution strategies using expanded question sets
6. **Code Generation**: Generates Python code based on the enhanced plan

**Response:**
```json
{
  "python_code": "# Generated Python code here...",
  "plan": {
    "文件列表和方案": [
      {
        "file_path": "path/to/excel/file.xlsx",
        "方案": "Enhanced plan description with comprehensive analysis strategy..."
      }
    ]
  }
}
```

**POST /execute** - Execute Python code and return results:
```bash
curl -X POST "http://localhost:8000/execute" \
     -H "Content-Type: application/json" \
     -d '{"code": "print(\"Hello World\")"}'
```

**Response:**
```json
{
  "result": "Hello World"
}
```

**GET /health** - Health check:
```bash
curl http://localhost:8000/health
```

#### Testing the API
```bash
# Run the test script
python backend/test_endpoint.py
```

#### API Documentation
Once the server is running, access:
- Interactive API docs: `http://localhost:8000/docs`
- ReDoc documentation: `http://localhost:8000/redoc`

## Key Features

### Excel Processing
- **Complex Header Handling**: Automatically processes multi-level headers and merged cells
- **Intelligent Summarization**: Uses GPT-5-nano to generate comprehensive Excel summaries
- **Content Cleaning**: Removes explanatory text and standardizes format
- **LLM Integration**: Uses AI to identify structural elements and generate summaries

### RAG System
- **Hybrid Search**: Combines keyword and semantic search with Reciprocal Rank Fusion
- **Query Enhancement**: Query decomposition, fusion, and coreference resolution
- **Intelligent File Filtering**: Advanced filtering to identify truly relevant Excel files
- **Query Expansion**: Automatic generation of complementary questions for comprehensive analysis
- **Enhanced Plan Generation**: Multi-question analysis for better execution strategies
- **Chinese Language Support**: Optimized for Chinese text processing with jieba segmentation
- **Relevance Optimization**: Multi-stage reranking and filtering for better results
- **Code Generation**: Automated Python code generation with comprehensive error handling

### Code Execution
- **Jupyter Integration**: Executes code in isolated Jupyter kernels
- **Error Handling**: Comprehensive error reporting and debugging
- **Output Capture**: Captures both printed output and execution results
- **Resource Management**: Proper kernel lifecycle management

### FastAPI Backend
- **REST API**: Clean REST endpoints for external integration
- **JSON Handling**: Direct JSON input/output without Pydantic models
- **Error Handling**: Comprehensive HTTP error responses
- **Health Monitoring**: Built-in health check endpoint
- **Auto Documentation**: Interactive API docs with Swagger UI
- **Scalable**: Built on FastAPI for high performance and scalability

### React Frontend
- **Modern UI**: Beautiful, responsive design with gradient backgrounds
- **Speech Recognition**: Voice input support with Web Speech API
- **Multi-language Support**: English and Chinese speech recognition
- **Real-time Feedback**: Visual indicators for recording status and execution progress
- **Code Syntax Highlighting**: Professional Python code display with syntax highlighting
- **Mobile Responsive**: Works seamlessly on desktop, tablet, and mobile devices
- **Interactive Components**: Modular React components for plans, code, and results
- **Error Handling**: Graceful handling of API errors and speech recognition issues

## Future Enhancements

1. **Enhanced Metadata**: Store Excel-specific metadata (sheet names, column types, data ranges)
2. **Advanced Speech Features**: Voice commands for code execution and navigation
3. **Code Optimization**: Improve generated code efficiency and error handling
4. **Multi-format Support**: Extend to other file formats (CSV, JSON, etc.)
5. **Advanced Analytics**: Integration with statistical analysis libraries
6. **Real-time Processing**: Support for live Excel file monitoring and updates
7. **Offline Mode**: Local processing capabilities for sensitive data
8. **User Authentication**: User accounts and personalized Excel collections
9. **Export Features**: Download generated code and results
10. **Collaboration**: Multi-user support for team Excel analysis

## Configuration

Update `RAG/config.py` to configure:
- Elasticsearch connection details
- Embedding service URLs
- Reranking service endpoints
- Model parameters and timeouts

## Troubleshooting

### Backend Issues
1. **Elasticsearch Connection**: Ensure Elasticsearch is running and accessible
2. **External Services**: Verify embedding and reranking services are available
3. **File Permissions**: Check read/write permissions for Excel files
4. **Memory Usage**: Large Excel files may require increased memory allocation
5. **API Errors**: Check backend logs for detailed error information

### Frontend Issues
1. **Connection Error**: Make sure the backend API is running on `http://localhost:8000`
2. **CORS Issues**: The backend should handle CORS for the frontend domain
3. **Speech Recognition**: Ensure browser supports Web Speech API (Chrome, Edge recommended)
4. **Syntax Highlighting**: If code highlighting doesn't work, check that `prismjs` is properly installed
5. **Build Errors**: Clear node_modules and reinstall dependencies if build fails

### Logging
- **Backend**: The system uses Python logging for debugging. Check logs for detailed error information and processing status.
- **Frontend**: Use browser developer tools console for debugging React components and API calls.
