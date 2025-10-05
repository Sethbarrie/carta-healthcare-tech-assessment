# Design Document

## Forward and Disclosures

Hi I'm Seth, and this is my submission for the Carta healthcare software engineer position. I'm writing down my thoughts, this part will be unedited.

During the process of tackling this coding challenge, I used Cursor for code generation and a few ideas for implementation. The rules state this is allowed but I feel it's important to mention.

I stuck to the 2 hour time limit strictly. There are a few things I wanted to do, which I'll touch on later, but 2 hours hit and the only thing that changed after that point was removing comments and editing this design file.

My approach was straightforward, using the least amount of libs possible, and as performant as I could make it. The only package added was aiohttp for async http streaming. This challenge could have been completed without that, but this submission was made under the assumption these services would be ran in separate locations instead of just locally.

My approach was to stream the CSV files, and use workers to process them. Everything kept in memory.

I read through the problem and my initial impression was to dump all the info into a DB. While I think that's probably best for most use cases, in this instance the coding challenge made more sense to run in memory. However if this was a feature I would inquire heavily about what the use case is for it and determine if a DB makes sense, as there's a ton of benefits with it.

The other portion I wanted to mention was the hardware this is running on. I am using a 7800x3d cpu, so my performance times are all based on that. Real world might be different, and horizontal scaling might do even more than CPU speed but it's one consideration when looking at the performance data below.

## Architecture Decisions

### Async/Threading Approach

**Decision**: Use async I/O for downloads + threading for CSV processing

**Rationale**:
- **Async I/O**: Network downloads are naturally I/O-bound and benefit from async operations
- **Threading**: CSV parsing is CPU-intensive and benefits from parallel processing
- **Best of both worlds**: Leverages async for I/O and threads for CPU work

**Alternative considered**: Pure async approach was rejected because CSV parsing is CPU-bound and would block the event loop.

### Modular Design

**Structure**:
```
src/cli/
├── main.py          # CLI orchestration and async coordination
├── api_client.py    # Async HTTP client for server API
└── csv_processor.py # Thread-safe CSV processing and aggregation
```

## Performance Results

### Timing Data

| Export | Workers | Time | Records | Records/sec |
|--------|---------|------|---------|-------------|
| Demo   | 4       | 0.3s | ~18K    | ~60K/sec    |
| Small  | 1       | 15.4s| ~7M     | ~450K/sec   |
| Small  | 4       | 13.9s| ~7M     | ~500K/sec   |
| Small  | 8       | 12.1s| ~7M     | ~580K/sec   |
| Large  | 1       | 5m36s| ~100M   | ~300K/sec   |
| Large  | 4       | 5m5s | ~100M   | ~330K/sec   |
| Large  | 8       | 5m0s | ~100M   | ~330K/sec   |

### Key Insights

1. **Optimal worker count**: 8 workers provides best performance
2. **Good scaling**: ~10-15% improvement with parallel processing
3. **Consistent Performance**: Records consistently processed ~300k/sec

## Tradeoffs Considered

### Async I/O vs Threading

**Chose**: Hybrid approach (async + threads)

**Tradeoffs**:
- **Pros**: Optimal for mixed I/O and CPU workloads
- **Cons**: More complex than pure async or pure threading
- **Decision**: Complexity worth it for performance gains

### Memory vs Speed

**Chose**: Streaming processing with in-memory aggregation

**Tradeoffs**:
- **Pros**: Constant memory usage, handles large datasets
- **Cons**: Slightly more complex than loading entire files
- **Decision**: Essential for large datasets (100M+ records)

### Error Handling

**Chose**: Fail and continue approach

**Tradeoffs**:
- **Pros**: Don't lose 99% progress for a few bad rows
- **Cons**: May miss some data quality issues
- **Decision**: Better for production data processing

### Testing Strategy

**Chose**: Unit tests + simple integration verification

**Tradeoffs**:
- **Pros**: Fast, reliable, focused on core logic
- **Cons**: Less end-to-end coverage
- **Decision**: Prioritized core functionality testing over complex integration tests


## Out of Time Extensions

Given the 2-hour implementation limit, several enhancements were considered but not implemented to prioritize core functionality:

### Testing Improvements

1. **API Client Tests**: Proper async mocking for HTTP calls to verify URL construction
2. **Integration Tests**: End-to-end workflow testing with mocked responses
3. **Error Handling Tests**: Comprehensive error scenario coverage

### Performance Optimizations

1. **Connection Pooling**: Reuse HTTP connections for better performance
2. **Chunked Processing**: Process CSV in smaller chunks to reduce memory usage
3. **Compression**: Add gzip support for large downloads
4. **Caching**: Cache export metadata to avoid repeated API calls

### Code Quality

1. **Type Hints**: Complete type annotations throughout
2. **Documentation**: Comprehensive docstrings and API documentation
3. **Linting**: Formatting to match larger project
