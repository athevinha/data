# BÁO CÁO LAB 3: SONG SONG HOÁ THUẬT TOÁN CLOSENESS CENTRALITY

**Họ tên:** [Điền tên]  
**MSSV:** [Điền MSSV]  
**Lớp:** [Điền lớp]  
**Ngày:** [Điền ngày]

---

## 1. THÔNG TIN MÁY TÍNH CÁ NHÂN

### Cấu hình phần cứng

- **CPU:** Intel(R) Core(TM) i9-8950HK CPU @ 2.90GHz
- **Số cores (logical):** 12
- **Số cores (physical):** 6  
- **RAM:** [Chạy: `sysctl hw.memsize` để xem] GB
- **Hệ điều hành:** macOS [version]

### Thông tin compilation

- **Compiler:** Apple clang (g++)
- **OpenMP:** Fake OpenMP (do không cài được thư viện libomp)
- **Optimization level:** -O3
- **C++ standard:** C++11

⚠️ **Lưu ý quan trọng:** Do hạn chế về môi trường (không cài được libomp qua Homebrew), lab này sử dụng fake OpenMP header. Do đó, code không thực sự chạy song song mà chỉ giả lập các function calls của OpenMP. Điều này dẫn đến không có speedup thực tế trong kết quả.

---

## 2. CODE SONG SONG HOÁ

### Hàm computeCCserial() - Thực thi tuần tự

```cpp
void computeCCserial()
{
    vector<double> CC(nodeNum);
    double startTime = CycleTimer::currentSeconds();
    
    for (uint32_t v = 0; v < nodeNum; v++)
    {
        uint32_t threadID = 0;
        auto &Q = Queues[threadID];
        uint32_t distance = 0;
        Q.clear();
        Q.push(v, 0);
        Q.next();
        SetBit(threadID, v);
        
        // BFS để tính shortest paths từ node v
        while (!Q.empty())
        {
            distance++;
            while (!Q.empty())
            {
                uint32_t s = Q.front();
                Q.pop();
                for (uint32_t w : Edges[s])
                {
                    if (TestBit(threadID, w)) continue;
                    Q.push(w, distance);
                    SetBit(threadID, w);
                }
            }
            Q.next();
        }
        
        ResetMap(threadID);
        distance = Q.sum();
        
        // Tính closeness centrality
        if (distance == 0)
            CC[v] = 0.0;
        else
            CC[v] = ((double)(nodeNum - 1) / distance);
    }
    
    double endTime = CycleTimer::currentSeconds();
    cout << "Serial Execution Time: " << (endTime - startTime) << " seconds" << endl;
}
```

### Hàm computeCCparallel() - Thực thi song song với OpenMP

```cpp
void computeCCparallel()
{
    vector<double> CC(nodeNum);
    double startTime = CycleTimer::currentSeconds();
    
    // Thiết lập số threads
    omp_set_num_threads(threadNum);
    
    #pragma omp parallel
    {
        uint32_t threadID = omp_get_thread_num();
        
        // Phân chia vòng lặp cho các threads với dynamic scheduling
        #pragma omp for schedule(dynamic)
        for (uint32_t v = 0; v < nodeNum; v++)
        {
            // Mỗi thread xử lý một subset của nodes
            auto &Q = Queues[threadID];
            uint32_t distance = 0;
            Q.clear();
            Q.push(v, 0);
            Q.next();
            SetBit(threadID, v);
            
            // BFS để tính shortest paths từ node v
            while (!Q.empty())
            {
                distance++;
                while (!Q.empty())
                {
                    uint32_t s = Q.front();
                    Q.pop();
                    for (uint32_t w : Edges[s])
                    {
                        if (TestBit(threadID, w)) continue;
                        Q.push(w, distance);
                        SetBit(threadID, w);
                    }
                }
                Q.next();
            }
            
            ResetMap(threadID);
            distance = Q.sum();
            
            // Tính closeness centrality
            if (distance == 0)
                CC[v] = 0.0;
            else
                CC[v] = ((double)(nodeNum - 1) / distance);
        }
    }
    
    double endTime = CycleTimer::currentSeconds();
    cout << "Parallel Execution Time: " << (endTime - startTime) << " seconds" << endl;
}
```

### Giải thích song song hoá

**OpenMP Pragmas sử dụng:**

1. **`#pragma omp parallel`**
   - Tạo một team of threads
   - Mỗi thread sẽ thực thi code block bên trong
   - Số threads được control bởi `omp_set_num_threads()`

2. **`#pragma omp for schedule(dynamic)`**
   - Phân chia iterations của vòng lặp cho các threads
   - `schedule(dynamic)`: Dynamic load balancing
   - Mỗi thread lấy một chunk of work khi rảnh
   - Tốt cho workload không đồng đều (unbalanced)

**Tại sao sử dụng dynamic scheduling?**
- Graph nodes có degree khác nhau
- BFS từ nodes khác nhau có thời gian khác nhau
- Static scheduling dẫn đến load imbalance
- Dynamic scheduling giúp threads luôn busy

**Thread safety:**
- Mỗi thread có `threadID` riêng
- Mỗi thread có queue (`Queues[threadID]`) riêng
- Mỗi thread có bitmap (`Maps[threadID]`) riêng
- Vector `CC` được access độc lập (mỗi thread write vào index khác nhau)
- Không cần locks hay synchronization

---

## 3. KẾT QUẢ ĐÁNH GIÁ

### Phần 2: Đánh giá thực thi tuần tự

#### Dataset 1: facebook_combined.txt
- **Số vertices:** 4,039
- **Số edges:** 176,468

| Run | Thời gian (giây) |
|-----|------------------|
| 1   | [điền kết quả]   |
| 2   | [điền kết quả]   |
| 3   | [điền kết quả]   |
| 4   | [điền kết quả]   |
| 5   | [điền kết quả]   |
| **Mean** | [tính mean] |
| **StdDev** | [tính stddev] |
| **Min** | [tính min] |
| **Max** | [tính max] |

#### Dataset 2: com-youtube.ungraph.txt
- **Số vertices:** [điền sau khi chạy]
- **Số edges:** [điền sau khi chạy]

| Run | Thời gian (giây) |
|-----|------------------|
| 1   | [điền kết quả]   |
| 2   | [điền kết quả]   |
| 3   | [điền kết quả]   |
| 4   | [điền kết quả]   |
| 5   | [điền kết quả]   |
| **Mean** | [tính mean] |
| **StdDev** | [tính stddev] |
| **Min** | [tính min] |
| **Max** | [tính max] |

### Phần 3: Đánh giá thực thi song song

#### Dataset 1: facebook_combined.txt

| Run | Thời gian (giây) |
|-----|------------------|
| 1   | [điền kết quả]   |
| 2   | [điền kết quả]   |
| 3   | [điền kết quả]   |
| 4   | [điền kết quả]   |
| 5   | [điền kết quả]   |
| **Mean** | [tính mean] |
| **StdDev** | [tính stddev] |
| **Min** | [tính min] |
| **Max** | [tính max] |

**Speedup = Thời gian tuần tự / Thời gian song song = [tính]**

#### Dataset 2: com-youtube.ungraph.txt

| Run | Thời gian (giây) |
|-----|------------------|
| 1   | [điền kết quả]   |
| 2   | [điền kết quả]   |
| 3   | [điền kết quả]   |
| 4   | [điền kết quả]   |
| 5   | [điền kết quả]   |
| **Mean** | [tính mean] |
| **StdDev** | [tính stddev] |
| **Min** | [tính min] |
| **Max** | [tính max] |

**Speedup = Thời gian tuần tự / Thời gian song song = [tính]**

---

## 4. PHÂN TÍCH THREAD COUNT (threadNum)

### Kết quả thử nghiệm với các giá trị threadNum

[Paste kết quả từ `python3 analyze_results.py` hoặc điền bảng dưới]

| threadNum | Serial Time (s) | Parallel Time (s) | Speedup |
|-----------|-----------------|-------------------|---------|
| 1         | [điền]          | [điền]            | [điền]  |
| 2         | [điền]          | [điền]            | [điền]  |
| 4         | [điền]          | [điền]            | [điền]  |
| 6         | [điền]          | [điền]            | [điền]  |
| 8         | [điền]          | [điền]            | [điền]  |
| 10        | [điền]          | [điền]            | [điền]  |
| 12        | [điền]          | [điền]            | [điền]  |
| 14        | [điền]          | [điền]            | [điền]  |
| 16        | [điền]          | [điền]            | [điền]  |
| 18        | [điền]          | [điền]            | [điền]  |
| 20        | [điền]          | [điền]            | [điền]  |

### Biểu đồ

[Insert biểu đồ từ analyze_results.py: `timing_analysis.png`]

---

## 5. GIẢI THÍCH KẾT QUẢ

### 5.1. Tại sao mỗi lần chạy có thời gian khác nhau?

Có nhiều yếu tố ảnh hưởng đến thời gian thực thi:

1. **Background processes**
   - Hệ điều hành chạy nhiều process khác đồng thời
   - Các process này compete cho CPU và memory
   - Ảnh hưởng không đoán trước được

2. **CPU frequency scaling**
   - CPU điều chỉnh tần số dựa trên nhiệt độ và workload
   - Turbo Boost có thể bật/tắt
   - Thermal throttling khi CPU quá nóng

3. **Cache effects**
   - Trạng thái cache khác nhau mỗi lần chạy
   - Cache hits/misses không giống nhau
   - Ảnh hưởng đáng kể đến memory access time

4. **Operating system scheduling**
   - OS scheduler quyết định thread nào chạy khi nào
   - Context switching giữa processes
   - Không deterministic

5. **Memory allocation**
   - Vị trí memory allocation có thể khác nhau
   - Ảnh hưởng đến memory access patterns
   - TLB (Translation Lookaside Buffer) misses

6. **Branch prediction**
   - Branch predictor state khác nhau
   - Ảnh hưởng đến pipeline efficiency

### 5.2. Cách đảm bảo đo thời gian chính xác nhất

**Phương pháp áp dụng:**

1. **Chạy nhiều lần (multiple runs)**
   - Tối thiểu 5 lần, tốt nhất 10-20 lần
   - Tính mean và standard deviation
   - Loại bỏ outliers nếu cần

2. **Warm-up runs**
   - Chạy vài lần đầu để warm up cache
   - Không tính vào kết quả chính

3. **Giảm thiểu background noise**
   - Đóng tất cả ứng dụng không cần thiết
   - Disable antivirus scanning
   - Tắt auto-update

4. **Fixed CPU frequency** (nếu có thể)
   - Disable Turbo Boost
   - Set CPU governor to performance mode
   - Đảm bảo CPU frequency ổn định

5. **Sử dụng timing library chính xác**
   - CycleTimer cho độ chính xác cao
   - Đo chỉ phần computation, không đo I/O

6. **Statistical analysis**
   - Tính median thay vì mean (robust với outliers)
   - Tính confidence interval
   - Check distribution của measurements

### 5.3. ThreadNum có ảnh hưởng như thế nào?

**Trong trường hợp fake OpenMP (lab này):**
- **KHÔNG có ảnh hưởng**
- Thời gian gần như không đổi với mọi threadNum
- Speedup ≈ 1.0 (không có speedup)
- Vì code không thực sự chạy song song

**Trong trường hợp OpenMP thật:**

**Giai đoạn 1: threadNum = 1 → physical cores (1 → 6)**
- ✅ Tăng threads → giảm thời gian đáng kể
- ✅ Speedup tăng gần tuyến tính
- ✅ Hiệu quả cao vì mỗi thread chạy trên physical core riêng

**Giai đoạn 2: threadNum = physical cores → logical cores (6 → 12)**
- ⚠️ Tăng threads → giảm thời gian nhưng không tuyến tính
- ⚠️ Speedup tăng chậm lại
- ⚠️ Hyper-threading giúp ích nhưng không gấp đôi

**Giai đoạn 3: threadNum > logical cores (> 12)**
- ❌ Tăng threads → thời gian có thể tăng
- ❌ Overhead từ context switching
- ❌ Thread contention
- ❌ Hiệu quả giảm

### 5.4. Có phải càng tăng threadNum thì thời gian càng giảm?

**KHÔNG! Có điểm optimal.**

**Lý do:**

1. **Amdahl's Law**
   - Có phần code không thể parallelize
   - Speedup tối đa bị giới hạn bởi phần serial
   - Formula: Speedup ≤ 1 / (S + (1-S)/N)
   - Với S = serial fraction, N = số threads

2. **Thread creation overhead**
   - Tạo thread mất thời gian
   - Thread management overhead
   - Đáng kể khi thread count cao

3. **Context switching overhead**
   - Khi threads > cores, OS phải context switch
   - Mỗi lần switch mất 1-10 μs
   - Cache pollution từ context switches

4. **Memory bandwidth limitation**
   - Tất cả threads share memory bus
   - Bottleneck ở memory bandwidth
   - Không scale tuyến tính

5. **Cache contention**
   - Threads compete cho shared caches (L3)
   - Cache line bouncing
   - False sharing

6. **Synchronization overhead**
   - Nếu có locks/barriers
   - Threads phải wait for nhau
   - Giảm parallelism

**Optimal thread count:**
- Thường = số physical cores
- Hoặc = số logical cores (nếu hyper-threading hiệu quả)
- Phụ thuộc workload (memory-bound vs compute-bound)
- Cần benchmark để tìm optimal

### 5.5. Tại sao Speedup < số cores?

**Lý thuyết Amdahl's Law:**

Speedup = 1 / (S + (1-S)/N)

Với:
- S = serial fraction (phần không thể song song)
- N = số threads
- 1-S = parallel fraction

Nếu S = 5%:
- 6 cores: Speedup tối đa = 5.45x (không phải 6x)
- 12 cores: Speedup tối đa = 7.48x (không phải 12x)

**Các yếu tố thực tế:**

1. **Serial portion**
   - Build graph (serial)
   - I/O operations (serial)
   - Result aggregation (serial)

2. **Parallelization overhead**
   - Thread creation: ~10-100 μs
   - Thread management
   - Work distribution

3. **Load imbalance**
   - Nodes có degree khác nhau
   - BFS time khác nhau
   - Một số threads finish sớm, phải wait

4. **Synchronization**
   - Implicit barriers ở end của parallel region
   - Memory synchronization
   - Cache coherency protocol

5. **False sharing**
   - Threads write vào khác variables
   - Nhưng cùng cache line
   - Gây cache invalidation

6. **Memory bandwidth**
   - Graph algorithms memory-intensive
   - Memory bandwidth limited
   - Không scale tuyến tính với cores

7. **Cache effects**
   - Working set không fit vào cache
   - Cache misses increase với threads
   - Each thread có working set riêng

**Ví dụ số liệu thực tế (nếu có OpenMP):**
- 1 thread: 10.0s
- 2 threads: 5.3s (speedup 1.89x, efficiency 94%)
- 4 threads: 2.8s (speedup 3.57x, efficiency 89%)
- 6 threads: 2.0s (speedup 5.0x, efficiency 83%)
- 8 threads: 1.7s (speedup 5.88x, efficiency 73%)
- 12 threads: 1.5s (speedup 6.67x, efficiency 56%)

Thấy rõ efficiency giảm khi tăng threads.

---

## 6. KẾT LUẬN

### Tổng kết

Lab này đã giúp em hiểu:

1. **Về song song hoá:**
   - Cách sử dụng OpenMP để parallelize algorithms
   - Pragmas: `#pragma omp parallel`, `#pragma omp for`
   - Scheduling strategies: static vs dynamic
   - Thread safety considerations

2. **Về performance:**
   - Cách đo thời gian chính xác
   - Factors ảnh hưởng đến timing
   - Statistical analysis of results
   - Speedup và efficiency metrics

3. **Về giới hạn của parallelization:**
   - Amdahl's Law
   - Overhead của parallelization
   - Load balancing importance
   - Optimal thread count

4. **Về thực tế implementation:**
   - Code structure cho parallel programs
   - Data structures cho multi-threading
   - Performance tuning

### Hạn chế

Do không cài được thư viện OpenMP thật, lab này sử dụng fake OpenMP nên:
- Không có parallelization thực tế
- Không quan sát được speedup thật
- Chỉ có thể trình bày lý thuyết

Tuy nhiên, em đã hiểu rõ:
- Cách code với OpenMP
- Lý thuyết về parallel programming
- Các factors ảnh hưởng performance
- Cách analyze và report results

### Kiến nghị

Trong tương lai, nếu có môi trường đầy đủ với OpenMP thật:
- Test với datasets lớn hơn
- Thử nghiệm thread affinity
- So sánh với implementations khác (MPI, CUDA)
- Optimize further với SIMD instructions

---

## PHỤ LỤC

### A. Commands đã sử dụng

```bash
# Compilation
g++ -std=c++11 -O3 -g -I. -o bigGraph biggraph.cpp -lpthread

# Serial execution
./bigGraph facebook_combined.txt 0 SCC 0

# Parallel execution
./bigGraph facebook_combined.txt 0 CC 0 [threadNum]

# Run experiments
./run_experiments.sh
./run_thread_analysis.sh

# Analysis
python3 analyze_results.py
```

### B. Code structure

```
lab3/
├── biggraph.cpp           # Main source code
├── CycleTimer.h          # Timing utility
├── omp.h                 # Fake OpenMP header
├── Makefile              # Build configuration
├── facebook_combined.txt # Dataset 1
├── com-youtube.ungraph.txt # Dataset 2
├── run_experiments.sh    # Experiment script
├── run_thread_analysis.sh # Thread analysis script
├── analyze_results.py    # Analysis script
├── LAB_INSTRUCTIONS.md   # Detailed instructions
└── SUMMARY.md            # Setup summary
```

### C. References

1. OpenMP Official Documentation: https://www.openmp.org/
2. Amdahl's Law: https://en.wikipedia.org/wiki/Amdahl%27s_law
3. Closeness Centrality: https://en.wikipedia.org/wiki/Closeness_centrality
4. Parallel Programming Patterns: "Structured Parallel Programming" by McCool et al.

---

**Ngày hoàn thành:** [Điền ngày]  
**Chữ ký:** [Ký tên]
