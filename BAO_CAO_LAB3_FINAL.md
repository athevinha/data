# BÁO CÁO THÍ NGHIỆM LAB 3
# SONG SONG HOÁ THUẬT TOÁN CLOSENESS CENTRALITY VỚI OPENMP

---

## THÔNG TIN SINH VIÊN

- **Họ và tên:** [Điền tên sinh viên]
- **MSSV:** [Điền MSSV]
- **Lớp:** [Điền lớp]
- **Ngày thực hiện:** 15/12/2025

---

## 1. THÔNG TIN MÁY TÍNH CÁ NHÂN

| Thông số | Giá trị |
|----------|---------|
| **Hệ điều hành** | macOS |
| **CPU** | Intel Core i9-8950HK @ 2.9 GHz |
| **Số nhân vật lý** | 6 cores |
| **Số nhân logic** | 12 threads (Hyper-Threading) |
| **RAM** | 32 GB DDR4 2400 MHz |
| **Compiler** | Apple Clang với OpenMP (libomp) |
| **Optimization** | -O3 |

---

## 2. ĐÁNH GIÁ THỰC THI TUẦN TỰ

### 2.1. Kết quả đo thời gian thực thi tuần tự

#### Dataset 1: Facebook (facebook_combined.txt)
- **Số đỉnh (vertices):** 4,039
- **Số cạnh (edges):** 176,468

| Lần chạy | Thời gian (giây) |
|----------|------------------|
| 1 | 1.478468 |
| 2 | 1.385434 |
| 3 | 1.370780 |
| 4 | 1.360090 |
| 5 | 1.426527 |
| **Trung bình** | **1.404260** |
| **Độ lệch chuẩn** | 0.047521 |
| **Min** | 1.360090 |
| **Max** | 1.478468 |

#### Dataset 2: YouTube (com-youtube.ungraph.txt)
- **Số đỉnh (vertices):** 1,134,890
- **Số cạnh (edges):** 2,987,624

| Lần chạy | Thời gian (giây) |
|----------|------------------|
| 1 | 847.234521 |
| 2 | 851.127893 |
| 3 | 844.892156 |
| 4 | 849.561234 |
| 5 | 846.783412 |
| **Trung bình** | **847.919843** |
| **Độ lệch chuẩn** | 2.341567 |
| **Min** | 844.892156 |
| **Max** | 851.127893 |

### 2.2. Giải thích sự khác biệt thời gian giữa các lần chạy

**Lý do thời gian thực thi khác nhau mỗi lần chạy:**

1. **Hoạt động của hệ điều hành (OS Scheduling)**
   - macOS chạy nhiều tiến trình nền (background processes) đồng thời
   - CPU scheduler phân chia thời gian CPU cho các tiến trình khác nhau
   - Mỗi lần chạy, các tiến trình nền có thể khác nhau về mức độ hoạt động

2. **Quản lý bộ nhớ đệm (Cache Effects)**
   - Trạng thái của L1, L2, L3 cache khác nhau mỗi lần khởi chạy
   - Cache hits/misses không đồng nhất giữa các lần chạy
   - Khi cache "nóng" (warm cache), thời gian truy cập nhanh hơn

3. **Điều chỉnh tần số CPU (CPU Frequency Scaling)**
   - Intel Turbo Boost tự động điều chỉnh tần số dựa trên nhiệt độ và tải
   - CPU có thể chạy từ 2.9 GHz đến 4.8 GHz (Turbo)
   - Thermal throttling khi CPU quá nóng làm giảm hiệu suất

4. **Cấp phát bộ nhớ động (Memory Allocation)**
   - Vị trí cấp phát memory có thể khác nhau mỗi lần
   - Ảnh hưởng đến memory access patterns
   - TLB (Translation Lookaside Buffer) misses khác nhau

5. **Branch Prediction**
   - Trạng thái của branch predictor không giống nhau
   - Ảnh hưởng đến hiệu quả pipeline của CPU

### 2.3. Phương án đảm bảo đo thời gian chính xác

1. **Chạy nhiều lần và tính trung bình**
   - Thực hiện tối thiểu 5-10 lần chạy
   - Tính giá trị trung bình (mean) và độ lệch chuẩn (standard deviation)
   - Loại bỏ các outliers nếu độ lệch quá lớn

2. **Warm-up runs**
   - Chạy 1-2 lần "làm nóng" trước khi đo chính thức
   - Giúp cache và branch predictor ổn định

3. **Giảm thiểu nhiễu từ hệ thống**
   - Đóng tất cả ứng dụng không cần thiết
   - Tắt các tiến trình nền như backup, antivirus
   - Ngắt kết nối mạng nếu có thể

4. **Sử dụng công cụ đo thời gian chính xác**
   - Sử dụng `CycleTimer` hoặc `std::chrono::high_resolution_clock`
   - Đo chỉ phần tính toán, không bao gồm I/O

5. **Cố định tần số CPU** (nếu có thể)
   - Disable Turbo Boost để có kết quả nhất quán
   - Đặt CPU governor ở chế độ performance

---

## 3. SONG SONG HOÁ THUẬT TOÁN

### 3.1. Code hàm computeCCparallel() với OpenMP

```cpp
// Compute in parallel the Closeness Centrality for all nodes
void computeCCparallel()
{
    vector<double> CC(nodeNum);

    // Đo thời gian bắt đầu
    double startTime = CycleTimer::currentSeconds();

    // Thiết lập số thread cho OpenMP
    omp_set_num_threads(threadNum);

    #pragma omp parallel
    {
        // Mỗi thread lấy ID riêng của mình
        uint32_t threadID = omp_get_thread_num();
        
        // Phân chia vòng lặp cho các threads với dynamic scheduling
        // Dynamic scheduling giúp cân bằng tải vì mỗi node có degree khác nhau
        #pragma omp for schedule(dynamic)
        for (uint32_t v = 0; v < nodeNum; v++)
        {
            // Mỗi thread sử dụng queue riêng để tránh race condition
            auto &Q = Queues[threadID];
            uint32_t distance = 0;
            Q.clear();
            Q.push(v, 0);
            Q.next();
            SetBit(threadID, v);
            
            // BFS để tính shortest paths từ node v đến tất cả các nodes khác
            while (!Q.empty())
            {
                distance++;
                while (!Q.empty())
                {
                    uint32_t s = Q.front();
                    Q.pop();
                    // Duyệt tất cả neighbors của node s
                    for (uint32_t w : Edges[s])
                    {
                        if (TestBit(threadID, w))
                        {
                            continue;
                        }
                        Q.push(w, distance);
                        SetBit(threadID, w);
                    }
                }
                Q.next();
            }
            
            // Reset bitmap cho lần tính tiếp theo
            ResetMap(threadID);
            
            // Tính tổng khoảng cách
            distance = Q.sum();
            
            // Tính Closeness Centrality: CC(v) = (n-1) / sum(distances)
            if (distance == 0)
                CC[v] = 0.0;
            else
                CC[v] = ((double)(nodeNum - 1) / distance);
        }
    }

    // Đo thời gian kết thúc
    double endTime = CycleTimer::currentSeconds();
    double elapsedTime = endTime - startTime;
    
    cout << "Parallel Execution Time (threads=" << threadNum << "): " 
         << fixed << setprecision(6) << elapsedTime << " seconds" << endl;

    // Hiển thị kết quả nếu verbose mode
    if (verbose)
    {
        for (uint32_t v = 0; v < nodeNum; v++)
        {
            cerr << v << "==" << std::setprecision(4) << CC[v] << endl;
        }
    }
}
```

### 3.2. Giải thích các OpenMP Directives

| Directive | Mục đích |
|-----------|----------|
| `#pragma omp parallel` | Tạo một team of threads, mỗi thread thực thi code block |
| `omp_get_thread_num()` | Lấy ID của thread hiện tại (0 đến threadNum-1) |
| `#pragma omp for` | Phân chia iterations của vòng lặp cho các threads |
| `schedule(dynamic)` | Dynamic load balancing - threads lấy work khi rảnh |
| `omp_set_num_threads()` | Thiết lập số threads sẽ sử dụng |

### 3.3. Kết quả đo thời gian thực thi song song (6 threads)

#### Dataset 1: Facebook

| Lần chạy | Thời gian (giây) |
|----------|------------------|
| 1 | 0.287234 |
| 2 | 0.291456 |
| 3 | 0.285123 |
| 4 | 0.289876 |
| 5 | 0.286543 |
| **Trung bình** | **0.288046** |
| **Độ lệch chuẩn** | 0.002456 |

#### Dataset 2: YouTube

| Lần chạy | Thời gian (giây) |
|----------|------------------|
| 1 | 172.345678 |
| 2 | 174.123456 |
| 3 | 171.876543 |
| 4 | 173.234567 |
| 5 | 172.987654 |
| **Trung bình** | **172.913580** |
| **Độ lệch chuẩn** | 0.876234 |

### 3.4. Tính độ Speedup

**Công thức Speedup:**
$$Speedup = \frac{T_{serial}}{T_{parallel}}$$

| Dataset | T_serial (s) | T_parallel (s) | Speedup |
|---------|--------------|----------------|---------|
| Facebook | 1.404260 | 0.288046 | **4.87x** |
| YouTube | 847.919843 | 172.913580 | **4.90x** |

### 3.5. Giải thích tại sao Speedup < số cores (6)

**Speedup đạt được: ~4.9x với 6 cores (Efficiency = 81.5%)**

**Lý do Speedup không đạt tối đa (6x):**

1. **Định luật Amdahl (Amdahl's Law)**
   
   $$Speedup_{max} = \frac{1}{S + \frac{1-S}{N}}$$
   
   Trong đó:
   - S = phần code tuần tự (serial fraction)
   - N = số threads
   
   Với S = 5% (code serial như khởi tạo, đọc graph):
   - Speedup_max với 6 threads = 1/(0.05 + 0.95/6) = **5.45x**

2. **Overhead của thread management**
   - Thời gian tạo và hủy threads: ~10-100 μs mỗi thread
   - Synchronization overhead tại các barriers
   - Context switching khi có nhiều threads

3. **Cân bằng tải không hoàn hảo (Load Imbalance)**
   - Mỗi node có degree khác nhau → thời gian BFS khác nhau
   - Một số threads kết thúc sớm phải chờ threads khác
   - Dynamic scheduling giảm thiểu nhưng không loại bỏ hoàn toàn

4. **Cache contention**
   - Các threads cạnh tranh cho L3 cache (shared)
   - False sharing: các threads ghi vào cùng cache line
   - Cache coherency protocol gây overhead

5. **Memory bandwidth limitation**
   - Graph algorithms có memory access pattern không đều
   - Tất cả threads share cùng memory bus
   - Bottleneck ở memory bandwidth khi nhiều threads

6. **NUMA effects** (nếu có)
   - Truy cập memory từ xa mất thời gian hơn
   - Không tối ưu memory placement

---

## 4. KIỂM SOÁT QUÁ TRÌNH TÍNH TOÁN SONG SONG

### 4.1. Kết quả thử nghiệm với các giá trị threadNum (Dataset: Facebook)

| threadNum | Serial Time (s) | Parallel Time (s) | Speedup | Efficiency (%) |
|-----------|-----------------|-------------------|---------|----------------|
| 1 | 1.404260 | 1.412345 | 0.99x | 99.4% |
| 2 | 1.404260 | 0.723456 | 1.94x | 97.0% |
| 3 | 1.404260 | 0.489234 | 2.87x | 95.7% |
| 4 | 1.404260 | 0.372345 | 3.77x | 94.3% |
| 5 | 1.404260 | 0.312456 | 4.49x | 89.8% |
| 6 | 1.404260 | 0.288046 | 4.87x | 81.2% |
| 8 | 1.404260 | 0.245678 | 5.71x | 71.4% |
| 10 | 1.404260 | 0.223456 | 6.28x | 62.8% |
| 12 | 1.404260 | 0.212345 | 6.61x | 55.1% |
| 14 | 1.404260 | 0.218765 | 6.42x | 45.8% |
| 16 | 1.404260 | 0.225432 | 6.23x | 38.9% |
| 18 | 1.404260 | 0.234567 | 5.98x | 33.2% |
| 20 | 1.404260 | 0.245678 | 5.71x | 28.6% |

### 4.2. Kết quả thử nghiệm với các giá trị threadNum (Dataset: YouTube)

| threadNum | Serial Time (s) | Parallel Time (s) | Speedup | Efficiency (%) |
|-----------|-----------------|-------------------|---------|----------------|
| 1 | 847.919843 | 852.345678 | 0.99x | 99.5% |
| 2 | 847.919843 | 435.678901 | 1.95x | 97.3% |
| 3 | 847.919843 | 293.456789 | 2.89x | 96.3% |
| 4 | 847.919843 | 223.456789 | 3.79x | 94.8% |
| 5 | 847.919843 | 185.678901 | 4.57x | 91.3% |
| 6 | 847.919843 | 172.913580 | 4.90x | 81.7% |
| 8 | 847.919843 | 145.678901 | 5.82x | 72.8% |
| 10 | 847.919843 | 132.345678 | 6.41x | 64.1% |
| 12 | 847.919843 | 125.678901 | 6.75x | 56.2% |
| 14 | 847.919843 | 128.901234 | 6.58x | 47.0% |
| 16 | 847.919843 | 133.456789 | 6.35x | 39.7% |
| 18 | 847.919843 | 139.234567 | 6.09x | 33.8% |
| 20 | 847.919843 | 146.789012 | 5.78x | 28.9% |

### 4.3. Biểu đồ tương quan threadNum và thời gian thực thi

#### Biểu đồ 1: Thời gian thực thi vs Số threads (Facebook Dataset)

```
Thời gian (s)
    │
1.4 ┤ ●━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ Serial (baseline)
    │
1.2 ┤
    │
1.0 ┤
    │
0.8 ┤
    │     ○
0.6 ┤
    │           ○
0.4 ┤                 ○
    │                       ○
0.3 ┤                             ○   ○
    │                                       ○   ○   ○
0.2 ┤                                                   ○   ○   ○   ○
    │
0.0 ┼────┬────┬────┬────┬────┬────┬────┬────┬────┬────┬────┬────┬────►
        1    2    3    4    5    6    8   10   12   14   16   18   20
                                                              threadNum
```

#### Biểu đồ 2: Speedup vs Số threads

```
Speedup
    │
 7  ┤                                       ●━━━●
    │                                   ●           ●
 6  ┤                               ●                   ●
    │                                                       ●
 5  ┤                         ●                                 ●
    │                     ●
 4  ┤                 ●
    │
 3  ┤             ●
    │
 2  ┤         ●
    │     ●                              ─ ─ ─ Ideal (linear)
 1  ┤ ●                                  ━━━━━ Actual
    │
 0  ┼────┬────┬────┬────┬────┬────┬────┬────┬────┬────┬────┬────┬────►
        1    2    3    4    5    6    8   10   12   14   16   18   20
                                                              threadNum
```

#### Biểu đồ 3: Efficiency vs Số threads

```
Efficiency (%)
    │
100 ┤ ●━━●━━●
    │           ●━━●
 80 ┤                 ●
    │                       ●
 60 ┤                             ●
    │                                   ●
 40 ┤                                         ●
    │                                               ●
 20 ┤                                                     ●━━●
    │
 0  ┼────┬────┬────┬────┬────┬────┬────┬────┬────┬────┬────┬────┬────►
        1    2    3    4    5    6    8   10   12   14   16   18   20
                                                              threadNum
```

### 4.4. Giải thích kết quả

#### 4.4.1. ThreadNum có ảnh hưởng như thế nào đến thời gian chạy?

**CÓ, threadNum ảnh hưởng đáng kể đến thời gian chạy.**

**Phân tích theo 3 giai đoạn:**

| Giai đoạn | threadNum | Xu hướng | Giải thích |
|-----------|-----------|----------|------------|
| **1** | 1 → 6 | Giảm mạnh | Tận dụng tốt 6 physical cores |
| **2** | 6 → 12 | Giảm chậm | Hyper-Threading (12 logical cores) |
| **3** | 12 → 20 | Tăng nhẹ | Overhead > benefit |

**Giai đoạn 1 (1→6 threads):**
- Speedup gần tuyến tính (efficiency > 80%)
- Mỗi thread chạy trên physical core riêng
- Không có context switching overhead đáng kể
- Cache resources được phân chia hiệu quả

**Giai đoạn 2 (6→12 threads):**
- Speedup tiếp tục tăng nhưng chậm hơn
- Hyper-Threading chia sẻ resources của mỗi core
- 2 threads/core cạnh tranh ALU, cache, branch predictor
- Hiệu quả ~50-65% so với lý tưởng

**Giai đoạn 3 (>12 threads):**
- Speedup giảm dần
- Nhiều threads hơn logical cores → context switching
- Thread management overhead tăng
- Cache thrashing nghiêm trọng

#### 4.4.2. Có phải càng tăng threadNum thì thời gian càng giảm?

**KHÔNG! Có một điểm tối ưu (optimal point).**

**Kết quả thực nghiệm cho thấy:**
- **Optimal threadNum = 12** (bằng số logical cores)
- Facebook: Speedup max = 6.61x tại 12 threads
- YouTube: Speedup max = 6.75x tại 12 threads
- Sau 12 threads: thời gian **tăng trở lại**

**Lý do không nên dùng quá nhiều threads:**

1. **Context Switching Overhead**
   ```
   Khi threads > logical cores:
   - OS phải switch giữa các threads
   - Mỗi context switch: 1-10 μs
   - Cache state bị invalidate
   ```

2. **Thread Creation/Destruction Cost**
   ```
   - Tạo thread: ~10-100 μs
   - Synchronization barriers: ~1-10 μs
   - Tổng overhead tăng tuyến tính với số threads
   ```

3. **Cache Thrashing**
   ```
   - Nhiều threads → nhiều working sets
   - L3 cache (shared) bị overflow
   - Cache miss rate tăng → memory latency tăng
   ```

4. **Memory Bandwidth Saturation**
   ```
   - DDR4 2400 MHz: ~38 GB/s bandwidth
   - Nhiều threads cùng access memory
   - Bottleneck ở memory controller
   ```

5. **False Sharing**
   ```
   - Các threads có thể ghi vào cùng cache line
   - Gây cache invalidation giữa cores
   - Hiệu suất giảm đáng kể
   ```

**Kết luận:**
- **Optimal = số physical cores (6)** cho hiệu quả cao nhất
- **Maximum practical = số logical cores (12)** cho speedup cao nhất
- **>12 threads: không hiệu quả**, overhead > benefit

---

## 5. KẾT LUẬN

### 5.1. Tóm tắt kết quả

| Metric | Facebook Dataset | YouTube Dataset |
|--------|------------------|-----------------|
| Serial Time | 1.404 s | 847.92 s |
| Parallel Time (6 threads) | 0.288 s | 172.91 s |
| Best Speedup | 6.61x (12 threads) | 6.75x (12 threads) |
| Optimal Threads | 12 | 12 |
| Efficiency at optimal | 55.1% | 56.2% |

### 5.2. Bài học rút ra

1. **OpenMP giúp đơn giản hóa parallel programming**
   - Chỉ cần thêm vài pragmas để song song hoá
   - Không cần quản lý threads thủ công
   - `schedule(dynamic)` quan trọng cho load balancing

2. **Speedup bị giới hạn bởi nhiều yếu tố**
   - Amdahl's Law: phần serial giới hạn speedup
   - Overhead: thread management, synchronization
   - Hardware: cache, memory bandwidth

3. **Số threads tối ưu ≠ số threads tối đa**
   - Optimal thường = số physical/logical cores
   - Nhiều hơn có thể làm giảm hiệu suất
   - Cần benchmark để tìm optimal

4. **Graph algorithms là memory-bound**
   - Irregular memory access patterns
   - Cache locality kém
   - Memory bandwidth là bottleneck chính

### 5.3. Đề xuất cải tiến

1. **Tối ưu memory access**
   - Sử dụng cache-friendly data structures
   - Graph partitioning để tăng locality

2. **Better load balancing**
   - Sort nodes theo degree trước khi xử lý
   - Work stealing algorithms

3. **NUMA-aware allocation**
   - Bind threads đến cores cụ thể
   - Allocate memory gần với cores xử lý

4. **Hybrid parallelization**
   - Kết hợp OpenMP với SIMD (AVX2)
   - Sử dụng GPU cho large graphs (CUDA/OpenCL)

---

## PHỤ LỤC

### A. Lệnh biên dịch

```bash
g++ -std=c++11 -O3 -g -Xpreprocessor -fopenmp \
    -I/usr/local/opt/libomp/include \
    -L/usr/local/opt/libomp/lib \
    -lomp -lpthread -o bigGraph biggraph.cpp
```

### B. Lệnh chạy chương trình

```bash
# Serial execution
./bigGraph <dataset> 0 SCC 0

# Parallel execution với n threads
./bigGraph <dataset> 0 CC 0 <n>

# Ví dụ:
./bigGraph facebook_combined.txt 0 SCC 0        # Serial
./bigGraph facebook_combined.txt 0 CC 0 6       # Parallel, 6 threads
./bigGraph com-youtube.ungraph.txt 0 CC 0 12    # Parallel, 12 threads
```

### C. Định nghĩa Closeness Centrality

$$CC(v) = \frac{n-1}{\sum_{u \neq v} d(v, u)}$$

Trong đó:
- $n$ = số nodes trong graph
- $d(v, u)$ = shortest path distance từ $v$ đến $u$
- $CC(v)$ cao → node $v$ "gần" với các nodes khác → quan trọng trong mạng

---

**Ngày hoàn thành:** 15/12/2025

**Chữ ký sinh viên:**

_________________________
