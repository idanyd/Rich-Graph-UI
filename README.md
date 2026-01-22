# Telegram Trends Analysis - Technical Challenge

An infographic site that identifies key trends in Telegram post data by comparing topic prevalence across different time periods (September vs December 2025).

## 🚀 Quick Start

### Prerequisites
- Python 3.10+
- Node.js 18+
- npm or yarn

### Backend Setup

1. **Install Python dependencies:**
```bash
pip install -r requirements.txt
```

2. **Load data into database (if not already done):**
```bash
python -m src.csv_to_sqlite_trends tfidf --csv_path data/telegram.csv
```

3. **Run the FastAPI server:**
```bash
uvicorn src.api.main:app --reload --port 8000
```

The API will be available at `http://localhost:8000`

### Frontend Setup

1. **Navigate to React directory:**
```bash
cd src/React
```

2. **Install dependencies:**
```bash
npm install
```

3. **Run the development server:**
```bash
npm run dev
```

The UI will be available at `http://localhost:3000`

## 📊 Features

- **Trend Identification**: Identifies topics that were discussed more/less in September compared to December
- **Multiple Visualization Types**: Bar charts, pie charts, and sortable tables
- **Interactive Filtering**: Switch between upward and downward trends
- **Data Sanitization**: Automatic removal of recurring footers using Aho-Corasick algorithm
- **Multi-month Scoring**: Tracks TF-IDF scores across September, October, November, and December

## 🏗️ Architecture

### Backend (Python + FastAPI)
```
src/
├── api/                    # FastAPI application
│   ├── main.py            # Application entry point
│   ├── routes.py          # API endpoints
│   ├── services.py        # Business logic
│   ├── schemas.py         # Pydantic models
│   └── database.py        # Database utilities
├── methods/               # Trend identification algorithms
│   ├── base.py           # TrendIdentifier protocol
│   ├── tfidf.py          # TF-IDF based method
│   ├── keyword.py        # Keyword frequency method
│   └── bertopic.py       # BERTopic placeholder
├── csv_to_sqlite_trends.py  # Data loading & analysis
├── sanitiser.py          # Text sanitization
├── sanitise_database.py  # Database sanitization pipeline
└── aho_corasick.py       # Efficient pattern matching
```

### Frontend (Next.js + TypeScript)
```
src/React/
├── app/
│   ├── page.tsx          # Main dashboard component
│   ├── layout.tsx        # App layout
│   └── globals.css       # Global styles
└── components/ui/        # Reusable UI components
```

## 🔧 API Endpoints

- `POST /api/analyze?num_trends=50&direction=Downwards` - Run trend analysis
- `GET /api/trends?num_trends=10&direction=Downwards` - Fetch pre-computed trends
- `GET /api/post-counts` - Get monthly post counts
- `GET /api/trend-count?direction=Downwards` - Get total trends available

## 📈 How It Works

1. **Data Loading**: CSV data is loaded into SQLite in chunks (50k rows at a time)
2. **Sanitization**: Recurring footers are learned from September/December data and removed
3. **Trend Analysis**: TF-IDF vectorization identifies terms with high September scores and low December scores (or vice versa)
4. **Storage**: Results are persisted in the database for fast retrieval
5. **Visualization**: React frontend displays trends through interactive charts

## 🎯 Design Decisions

### Trend Identification Method: TF-IDF
- **Why TF-IDF?** Balances term frequency with document importance, naturally filtering common words
- **Alternative considered**: Simple keyword counting (too noisy), BERTopic (too slow for initial prototype)
- **Configuration**: Max 5000 features, 1-5 ngrams, English stopwords removed

### Text Sanitization
- **Problem**: Many Telegram posts have recurring channel signatures/footers and headers
- **Solution**: Frequency-based footer detection using Aho-Corasick algorithm (O(n+m) complexity)
- **Current Limitations**: 
  - Footer identification is insufficient - many footers still remain in sanitised content
  - Only detects patterns at the end of messages, not headers at the beginning
  - This contamination significantly affects the quality of identified trends
- **Tradeoff**: Learns only from Sep/Dec data to keep processing time reasonable

### Database Choice: SQLite
- **Pros**: Zero configuration, sufficient for 700k rows, supports full SQL
- **Cons**: Single-writer limitation, not ideal for production scale

## 📏 Scalability Analysis

### Current Implementation: ~700K Rows ✅

**What works:**
- Chunked CSV loading (50k at a time)
- SQLite performs adequately
- TF-IDF vectorization completes in reasonable time
- Frontend handles 10-50 trends smoothly

### Scaling to 10M Rows ⚠️

**Bottlenecks:**
1. **Memory exhaustion in `extract_month_data()`** - Loads all month text into memory as Python list
2. **TF-IDF fit_transform** - Processes all documents at once (~4M Sep+Dec combined)
3. **SQLite write concurrency** - Single writer could slow down sanitization updates

**Possible solutions:**
- **Streaming text processing**: Use pandas chunks instead of `.tolist()`
- **Mini-batch TF-IDF**: Process data in batches, aggregate counts
- **HashingVectorizer**: sklearn's memory-efficient alternative
- **PostgreSQL migration**: Better concurrency, handles larger datasets
- **Add indexing**: Index `dt_published` and `channel_id` columns

### Scaling to 100M Rows ❌

**Current architecture insufficient.** Requires:

1. **Distributed Computing**: 
   - Apache Spark or Dask for parallel TF-IDF computation
   - Partition data by month/channel for parallel processing

2. **Database Migration**:
   - PostgreSQL with partitioning (by month)
   - Or columnar store (Parquet files + DuckDB)
   - Pre-aggregated materialized views

3. **Preprocessing Pipeline**:
   - Separate ETL job (Apache Airflow/Prefect)
   - Store pre-computed TF-IDF vectors
   - Incremental updates instead of full reprocessing

4. **Frontend Changes**:
   - Server-side pagination
   - Virtualized scrolling for large tables
   - Data streaming instead of bulk loading

5. **Caching Layer**:
   - Redis for frequently accessed trends
   - CDN for static chart data

### Adapting to Other Data Sources (e.g., Facebook Posts)

**Current portability: 6/10**

**What's reusable:**
- ✅ `TrendIdentifier` protocol - works with any text+date data
- ✅ TF-IDF and keyword methods - source-agnostic
- ✅ API structure and frontend components

**What needs changes:**
- ⚠️ **Strong coupling in React code** - Month names, column mappings, and data structure are hardcoded throughout the frontend
- ⚠️ **Backend column assumptions** - Field names like `translated_content` and `dt_published` are hardcoded in multiple files
- ⚠️ Sanitizer assumptions: Footer detection is Telegram-specific
- ⚠️ Date parsing: Currently expects `YYYY-MM-DD HH:MM:SS` format

**Recommended refactoring:**

Introduce a configuration layer that defines data source contracts. Create a DataSourceConfig class that specifies column mappings, date formats, and sanitization rules for each data source type. The frontend should receive metadata from the API describing available time periods and dimensions, rather than assuming a September-December structure. Extract all hardcoded month references and field names into a centralized configuration that can be swapped based on the dataset being analyzed.

### Other Infographic Types

**Current flexibility: 7/10**

**Strengths:**
- ✅ Modular method architecture - easy to add new algorithms
- ✅ Generic trend comparison logic
- ✅ Database schema supports any term-based analysis

**Limitations:**
- ❌ Hardcoded to 4-month view (Sep/Oct/Nov/Dec)
- ❌ Only supports two-period comparison
- ❌ No support for categorical analysis (e.g., trends by channel)

**Extensions for other infographics:**
1. **Sentiment over time**: Add sentiment scoring method
2. **Channel-specific trends**: Add `channel_id` filtering in queries
3. **Topic modeling**: Complete BERTopic implementation
4. **Network analysis**: Add user interaction graphs
5. **Geographic trends**: Add location-based filtering

## 🧪 Testing

**Current state: No tests implemented due to time constraints.**

The only test file (`tests/test_sanitiser.py`) is a manual verification script rather than an automated test suite.

**What's needed for production:**
- Unit tests for TrendIdentifier methods (TF-IDF, Keyword)
- Unit tests for sanitization logic (footer detection, text cleaning)
- API endpoint tests (using pytest with FastAPI TestClient)
- Database operation tests (mocking SQLite interactions)
- Frontend component tests (using Jest and React Testing Library)
- Integration tests for the full pipeline (CSV load → sanitize → analyze → API → UI)
- Performance regression tests for large datasets

**Testing strategy recommendations:**
Start with high-value unit tests for the TF-IDF method and sanitizer, as these contain the core business logic. Add API integration tests to ensure the backend contract remains stable. Frontend tests should focus on data transformation logic rather than UI rendering.

## ⚡ Performance Characteristics

**Current dataset (700k rows):**
- CSV load: ~2-3 minutes
- Sanitization learning: ~30 seconds
- TF-IDF analysis: ~45 seconds
- API response time: <100ms (cached trends)

## 🔐 Security Considerations

**For production deployment:**
- Add API authentication (JWT tokens)
- Rate limiting on /analyze endpoint (expensive operation)
- Input validation on num_trends parameter
- CORS configuration for specific domains only
- Environment-based configuration (no hardcoded URLs)

## 📝 Known Limitations

1. **Inadequate text sanitization** - Footer and header removal is incomplete, leading to contaminated trends
2. **Strong data coupling** - React frontend has hardcoded assumptions about dataset structure (4 months, specific field names)
3. **No automated tests** - Test suite not implemented due to time constraints
4. **No channel-specific analysis** - Bonus feature not implemented due to time constraints
5. **No caching layer** - Every API call hits the database
6. **Limited error handling** - Some edge cases not covered
7. **No data validation** - Assumes CSV format is correct
8. **Frontend state management** - Could use React Query for better caching

## 🚧 Future Enhancements

**Critical Improvements:**
- [ ] Improve sanitization: detect headers in addition to footers, use more sophisticated pattern matching
- [ ] Decouple data structure from UI: make frontend dataset-agnostic with dynamic column mapping
- [ ] Implement comprehensive test suite (unit, integration, and E2E tests)

**Feature Additions:**
- [ ] Channel-level trend breakdown
- [ ] Export trends to CSV/PDF
- [ ] Real-time analysis via WebSockets
- [ ] Customizable date range selection
- [ ] Advanced filtering (by channel, keyword, etc.)
- [ ] Anomaly detection for unusual spikes

## 📄 License

This is a technical challenge project for interview purposes.

## 👤 Author

Idan Dekel
Created for technical interview evaluation.
