# Home Inspector AI Assistant - Certification Challenge

## 📋 Task Overview
This document outlines the development and evaluation of an AI-powered assistant for home inspectors, designed to provide real-time access to building codes, inspection standards, and compliance information.

---

## 🎯 Task 1: Problem Definition & Audience Analysis

### ✅ Problem Statement
**One-Sentence Description:**
Home inspectors face legal risk because they're expected to follow building codes and inspection standards to the dot, and those codes and changing standards aren't easily accessible.

### 🎯 Target User Problem
Most Home Inspectors commit to a 24-hour turnaround time to inspect a house and provide a detailed report on their inspection to the buyer. While most Inspectors enjoy the inspection work where they apply their expertise, several report that they might be the "most sued" professionals, since a minor error and mismatch with SOP can turn into a major issue.

Inspectors are required to comply with various Standards of Practice (SOPs) such as InterNACHI, ASHI, and state-specific rules like NCHILB in North Carolina. Yet these documents, especially state building codes, are not always publicly accessible or easy to search. This increases liability if the inspector misinterprets or omits something critical.

### 🔍 Key Findings from User Interviews
- **Legal Compliance:** Inspectors are legally bound to codes and SOPs that are difficult to access and time intensive
- **Time Management:** Existing critical time management issues with growing burnout from after-hours report-writing and answering Buyer calls
- **Accessibility:** Building codes and standards are not easily searchable or accessible during inspections

---

## 🚀 Task 2: Solution Proposal

### ✅ Proposed Solution
Our solution is a web-based AI chat assistant that home inspectors can access from their computers when writing reports or researching compliance questions.

Inspectors type their questions in natural language - like "What's the required clearance for electrical panels in NC?" or "Are there any recalls on Federal Pacific breakers?" The system instantly provides comprehensive answers combining official standards with current best practices, complete with source citations.

### 🎨 User Experience
The experience feels like having a senior inspector mentor available during report writing. Instead of searching through multiple PDFs or websites, inspectors get immediate, authoritative answers with clear distinctions between mandatory requirements and recommended practices. The interface shows real-time progress as the AI searches through regulations and web sources, building trust through transparency. For inspectors who often spend hours after inspections researching requirements and writing reports, this means faster report completion and increased confidence in their compliance. Each question receives a thorough, standalone response drawing from both regulatory documents and current web sources, ensuring inspectors always get the most complete and up-to-date information available.

### 🛠️ Technical Stack & Tooling Choices

| Component | Technology | Rationale |
|-----------|------------|-----------|
| **LLM** | GPT-4o-mini (OpenAI) | Fast, cost-efficient performance with strong reasoning |
| **Embedding Model** | text-embedding-3-small (OpenAI) | Optimal balance of performance and cost for semantic search |
| **Orchestration** | LangGraph with multi-agent architecture | Enables intelligent routing between specialized agents |
| **Vector Database** | Qdrant | Fast performance, robust filtering, and open-source flexibility |
| **Monitoring** | Custom SSE streaming + LangSmith | Real-time progress updates and production observability |
| **Evaluation** | RAGAS + Golden Test Set | Validates retrieval quality and grounding accuracy |
| **User Interface** | React web app with responsive chat interface | Browser-based chat optimized for desktop use |
| **Serving & Inference** | Vercel + Railway + OpenAI | Distributed architecture with managed model inference |

### 🤖 Multi-Agent Architecture

**Agent Types:**
1. **Supervisor Agent** - Routes queries to appropriate specialized agents
2. **Research Agent** - Searches vector database for inspection standards and regulations
3. **Web Search Agent** - Queries external sources for current best practices and recalls
4. **Synthesis Agent** - Combines information from multiple sources into comprehensive responses

**Agentic Reasoning Applications:**
- **Intelligent Routing** - Analyzes queries to determine regulatory vs. web search needs
- **Adaptive Search Strategies** - Decides when vector search alone is insufficient
- **Source Prioritization** - Reasons about regulatory requirements vs. best practices
- **Fallback Handling** - Ensures users always receive helpful information

---

## 📊 Task 3: Data Strategy

### ✅ Data Sources & External APIs

#### Vector Database Sources (RAG)
Our Qdrant Cloud collection ('inspector-standards') contains three document sets:

1. **InterNACHI Standards of Practice** - International standards defining scope of home inspections, inspector responsibilities, and ethical guidelines
2. **NC Home Inspector Licensure Board (NCHILB) Standards** - North Carolina-specific licensing requirements, state regulations, and enforcement procedures
3. **NC Building Codes 2024** - Current North Carolina residential building codes covering structural, electrical, plumbing, fire safety, fuel gas, energy, and mechanical requirements

**Purpose:** These documents provide the authoritative foundation for answering regulatory compliance questions, inspection procedures, and code requirements.

#### External API
**Tavily Search API** - Real-time web search across the internet

**Purpose:** Captures current information not in our vector database, including recent best practices, product recalls, code updates, and practical field guidance from industry websites

### 📄 Chunking Strategy
**Default Strategy:** RecursiveCharacterTextSplitter with 1000 character chunks and 200 character overlap

**Parameters:**
- Chunk size: 1000 characters
- Overlap: 200 characters
- Separators hierarchy: ["\n\n", "\n", ". ", ".", " ", ""]

**Rationale:** Preserves document structure by splitting at natural boundaries before character limits. The 1000-character chunks maintain sufficient context for complex inspection procedures while enabling accurate semantic search. The 200-character overlap prevents information loss at boundaries - critical for multi-part regulations that span chunks.

### 🔮 Future Data Considerations
Currently in communication with InterNACHI exploring partnership opportunities to ingest 7,500 Inspection Narratives data (future iteration)

---

## 🏗️ Task 4: End-to-End Prototype

### ✅ Deployed Application
**Live Demo:** https://housewhisperer.vercel.app/

---

## 📈 Task 5: Golden Test Data Set & Evaluation

### ✅ RAG Evaluation Summary (Key Metrics)

| Metric | Score | Interpretation |
|--------|-------|----------------|
| **Context Precision** | 0.4039 | Moderate - includes some irrelevant content |
| **Response Relevancy** | 0.6189 | Fairly good - responses generally on-topic |
| **Faithfulness** | 0.5758 | Moderate - some hallucination risk |
| **Context Recall** | 0.4667 | Moderate - retrieves about half of needed context |
| **Overall Score** | 0.5163 | Passable baseline |

**Performance Metrics:**
- **Tokens:** 239,054
- **Latency:** 40.36s

### 🎯 Key Conclusions

#### Balanced but Unremarkable Performance
- Naive RAG offers moderate performance across all core metrics
- Capable of producing coherent, somewhat accurate answers but lacks depth and full factual grounding

#### Limitations in Context Retrieval
- Context Recall (0.4667) and Context Precision (0.4039) show that this approach neither captures all important context nor filters irrelevant content well
- Results in partial answers and noise exposure

#### Moderate Faithfulness with No Reranking
- Faithfulness at 0.5758 indicates the model is still vulnerable to hallucination due to imperfect retrieval
- Expected with Naive RAG using basic top-k dense retrieval with no reranking or compression

#### Latency and Cost Considerations
- With over 239k tokens and ~40s latency, the pipeline is not cheap or fast
- Quality isn't high enough to justify the cost in most production contexts

---

## 🔬 Task 6: Advanced Retrieval Techniques

### ✅ Planned Retrieval Techniques

| Technique | Description | Use Case Rationale |
|-----------|-------------|-------------------|
| **Naive Retrieval** | Retrieves top-k documents based purely on dense embedding similarity | Simple, fast baseline for evaluating semantic search performance |
| **BM25** | Uses traditional keyword-based scoring to rank documents | Matches exact terms and short queries, especially domain-specific keywords |
| **Contextual Compression** | Ranks and filters dense retrieval results to remove irrelevant content | Reduces noise and improves answer faithfulness when documents contain lengthy content |
| **Multi-Query Retrieval** | Expands original query into multiple paraphrased sub-queries | Captures diverse contexts and edge cases where single query might miss relevant information |
| **Ensemble Retrieval** | Combines dense, keyword, and/or reranked results | Balances relevance, diversity, and completeness in regulated domains |

---

## 📊 Task 7: Performance Assessment

### ✅ Detailed RAG Pipeline Results

| Pipeline | Context Precision | Response Relevancy | Faithfulness | Context Recall | Overall Score | Tokens | Latency |
|----------|------------------|-------------------|--------------|----------------|---------------|--------|---------|
| **Naive** | 0.4039 | 0.6189 | 0.5758 | 0.4667 | 0.5163 | 239,054 | 40.36s |
| **MultiQuery** | 0.4873 | 0.6209 | 0.6281 | 0.4636 | 0.5500 | 318,059 | 51.79s |
| **Contextual Compression** | 0.5909 | 0.6193 | 0.6136 | 0.2909 | 0.5287 | 107,158 | 35.54s |
| **BM25** | 0.0000 | 0.0000 | 0.0000 | 0.1818 | 0.0455 | 254,369 | 31.47s |
| **Ensemble** | 0.1887 | 0.6193 | 0.6177 | 0.5576 | 0.4958 | 307,782 | 41.55s |

### 🏆 Performance Analysis

#### 🥇 Best Overall Performance: MultiQuery
- **Highest overall score (0.5500)**
- Balanced across all metrics: solid context recall, highest faithfulness, and good response relevancy
- **Downside:** Highest token usage and latency → may require optimization for production

#### 🥈 Most Efficient: Contextual Compression
- **Highest Context Precision (0.5909)** → retrieves very relevant context
- **Low Context Recall (0.2909)** → doesn't get much breadth, but what it gets is clean
- **Good Faithfulness (0.6136) and low tokens (107K)** → very efficient pipeline
- **Lowest latency** in the set

#### 🥉 Ensemble: Strong Recall, Weak Precision
- **Best Context Recall (0.5576)** → pulls in the most ground-truth context
- **Very low Context Precision (0.1887)** → includes lots of irrelevant or noisy chunks
- Faithfulness and relevancy are good, but worse than MultiQuery and less efficient than Contextual Compression

#### ❌ BM25: Fails Completely
- All generation metrics are 0
- Retrieval is too weak to provide useful input
- **Avoid BM25 alone**

#### 🤔 Naive: Decent Baseline
- Balanced but average across the board
- Relevancy and faithfulness are acceptable, but not best in class
- Can serve as a fallback strategy

### 🔧 Planned Improvements for Second Half

Based on evaluation of multiple RAG pipelines, we will make the following improvements:

1. **Upgrade Retrieval with MultiQuery or Ensemble**
   - Replace Naive retrieval with MultiQuery for more complete and accurate responses
   - Test Ensemble Retrieval for broader coverage

2. **Add Contextual Compression for Precision and Cost Efficiency**
   - Implement reranker to filter out irrelevant text before generation
   - Reduce hallucinations and lower token usage—critical for field use

3. **Enhance Entity Recall for Technical Accuracy**
   - Incorporate entity-aware retrieval to improve fact-based accuracy
   - Better support for HVAC units, electrical panels, or roofing materials

4. **Optimize for Performance**
   - Tune number of retrieved chunks and their length
   - Keep latency low while maintaining response quality—important for mobile devices on-site

5. **Implement Live Evaluation Monitoring**
   - Integrate automated evaluation using RAGAS
   - Monitor faithfulness and relevancy across real user queries
   - Enable continuous improvement

---

## 📹 Task 8: Documentation

### ✅ Loom Video
**Status:** ✅ Completed

---

*This certification challenge demonstrates the development of an AI-powered assistant for home inspectors, showcasing advanced RAG techniques, comprehensive evaluation, and practical application in a regulated professional domain.* 