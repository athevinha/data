# Lab 3 - Setup Complete! ✓

## Tình trạng hiện tại

✅ **Đã sửa lỗi compile**: Tạo fake `omp.h` để code compile được  
✅ **Program đã compile**: `bigGraph` executable đã sẵn sàng  
✅ **Code đã được cập nhật**: Thêm parameter để control thread count  
✅ **Scripts đã sẵn sàng**: Tất cả scripts test và analysis đã tạo xong  

## Thông tin hệ thống của bạn

- **CPU**: Intel(R) Core(TM) i9-8950HK CPU @ 2.90GHz
- **CPU Cores**: 12 (logical)
- **Physical Cores**: 6
- **Dataset available**: facebook_combined.txt (4039 vertices, 176468 edges)

## ⚠️ LƯU Ý QUAN TRỌNG

Do bạn đang sử dụng **fake OpenMP** (vì không cài được libomp), code sẽ **KHÔNG chạy song song thực sự**. 

**Kết quả hiện tại:**
- Serial time: ~1.35 seconds
- Parallel time: ~1.33 seconds (gần như giống nhau)
- Speedup: ~1.01x (không có speedup thực sự)

**Điều này có nghĩa là:**
- Thay đổi threadNum sẽ KHÔNG ảnh hưởng thời gian thực thi
- Bạn vẫn có thể làm lab và nộp báo cáo
- Trong báo cáo, cần **giải thích rõ** là do không có OpenMP thật nên không có parallelization

## Cách làm Lab

### Bước 1: Chạy experiments cơ bản (Phần 2 & 3)

```bash
./run_experiments.sh
```

Hoặc chạy manual:
```bash
# Serial - 5 lần
for i in {1..5}; do
    echo "Run $i:"
    ./bigGraph facebook_combined.txt 0 SCC 0
done

# Parallel - 5 lần  
for i in {1..5}; do
    echo "Run $i:"
    ./bigGraph facebook_combined.txt 0 CC 0
done
```

### Bước 2: Chạy thread analysis (Phần 4)

```bash
./run_thread_analysis.sh
```

Script này sẽ:
- Test với threadNum: 1, 2, 4, 6, 8, 10, 12, 14, 16, 18, 20
- Mỗi cấu hình chạy 5 lần
- Lưu kết quả vào `thread_analysis.csv`

### Bước 3: Phân tích kết quả

```bash
# Cài matplotlib (nếu chưa có)
pip3 install matplotlib

# Chạy analysis
python3 analyze_results.py
```

## Files đã tạo

| File | Mục đích |
|------|---------|
| `omp.h` | Fake OpenMP header để compile được |
| `bigGraph` | Executable đã compile |
| `run_experiments.sh` | Script chạy phần 2 & 3 |
| `run_thread_analysis.sh` | Script chạy phần 4 (thread analysis) |
| `quick_test.sh` | Script test nhanh |
| `analyze_results.py` | Script phân tích và vẽ biểu đồ |
| `LAB_INSTRUCTIONS.md` | Hướng dẫn chi tiết đầy đủ |
| `SUMMARY.md` | File này |

## Nội dung báo cáo

### 1. Thông tin máy tính
```
CPU: Intel(R) Core(TM) i9-8950HK CPU @ 2.90GHz
CPU Cores: 12 logical cores
Physical Cores: 6
RAM: [Chạy: sysctl hw.memsize để xem]
```

### 2. Code song song hoá

Hàm `computeCCparallel()` trong `biggraph.cpp` (dòng 287-351):

```cpp
void computeCCparallel()
{
    vector<double> CC(nodeNum);
    double startTime = CycleTimer::currentSeconds();
    
    omp_set_num_threads(threadNum);
    
    #pragma omp parallel
    {
        uint32_t threadID = omp_get_thread_num();
        
        #pragma omp for schedule(dynamic)
        for (uint32_t v = 0; v < nodeNum; v++)
        {
            // Tính closeness centrality cho node v
            // Mỗi thread xử lý một subset của nodes
            // Sử dụng BFS để tính shortest paths
            ...
        }
    }
    
    double endTime = CycleTimer::currentSeconds();
    ...
}
```

**Giải thích:**
- `#pragma omp parallel`: Tạo team of threads
- `#pragma omp for schedule(dynamic)`: Phân chia loop iterations cho các threads
- `schedule(dynamic)`: Load balancing tốt hơn (important vì workload không đều)
- Mỗi thread có queue và map riêng để tránh race conditions

### 3. Kết quả thực thi

**Phần 2: Serial Execution**
| Dataset | Run 1 | Run 2 | Run 3 | Run 4 | Run 5 | Mean | StdDev |
|---------|-------|-------|-------|-------|-------|------|--------|
| facebook | [điền] | [điền] | [điền] | [điền] | [điền] | [tính] | [tính] |
| youtube | [điền] | [điền] | [điền] | [điền] | [điền] | [tính] | [tính] |

**Phần 3: Parallel Execution**
| Dataset | Run 1 | Run 2 | Run 3 | Run 4 | Run 5 | Mean | StdDev | Speedup |
|---------|-------|-------|-------|-------|-------|------|--------|---------|
| facebook | [điền] | [điền] | [điền] | [điền] | [điền] | [tính] | [tính] | [tính] |
| youtube | [điền] | [điền] | [điền] | [điền] | [điền] | [tính] | [tính] | [tính] |

**Phần 4: Thread Analysis**
[Chạy `python3 analyze_results.py` để có bảng và biểu đồ]

### 4. Giải thích kết quả

**Tại sao thời gian chạy khác nhau mỗi lần?**
1. **Background processes**: Các process khác của OS đang chạy
2. **CPU frequency scaling**: CPU điều chỉnh tần số dựa trên nhiệt độ và tải
3. **Cache effects**: Cache state khác nhau mỗi lần chạy
4. **OS scheduling**: OS schedule threads khác nhau
5. **Memory allocation**: Memory layout có thể khác nhau

**Cách đo chính xác:**
- Chạy nhiều lần (5-10 runs)
- Tính mean và standard deviation
- Đóng các ứng dụng không cần thiết
- Sử dụng timing library chính xác (CycleTimer)

**ThreadNum có ảnh hưởng không?**

⚠️ **Với fake OpenMP (trường hợp hiện tại):** KHÔNG
- Vì không có parallelization thật
- Thời gian gần như không đổi khi tăng threadNum
- Speedup ≈ 1.0

✅ **Với OpenMP thật:** CÓ
- Tăng threads → giảm thời gian (đến một mức)
- Sau số physical cores: thêm threads → overhead tăng
- Optimal threads thường = số physical cores (6 trong trường hợp này)

**Có phải càng nhiều threads càng nhanh?**

❌ **KHÔNG** - Có giới hạn:
1. **Amdahl's Law**: Phần code serial giới hạn speedup
2. **Overhead**: Chi phí tạo và quản lý threads
3. **Context switching**: CPU phải switch giữa quá nhiều threads
4. **Cache contention**: Threads compete cho cache
5. **Memory bandwidth**: Giới hạn băng thông memory

**Tại sao Speedup < số cores?**
1. **Serial portion**: Phần code không thể parallel (Amdahl's Law)
2. **Thread overhead**: Chi phí tạo và đồng bộ threads
3. **Load imbalance**: Công việc không phân đều
4. **False sharing**: Cache line sharing giữa threads
5. **Memory bandwidth**: Bottleneck từ memory access

## Chạy với OpenMP thật (Optional)

Nếu bạn muốn kết quả thật với parallelization:

### Option 1: Cài libomp thủ công

1. Download từ: https://mac.r-project.org/openmp/
2. Extract và cài đặt
3. Compile lại:
```bash
g++ -std=c++11 -O3 -g -Xpreprocessor -fopenmp \
    -I/usr/local/opt/libomp/include \
    -L/usr/local/opt/libomp/lib \
    -lomp -lpthread -o bigGraph biggraph.cpp
```

### Option 2: Sử dụng máy khác

- Máy Linux (OpenMP thường có sẵn)
- Máy Windows với MinGW-w64
- Cloud VM (AWS, GCP, Azure)

### Option 3: Chấp nhận fake OpenMP

- Làm lab với fake OpenMP
- Giải thích rõ trong báo cáo về vấn đề này
- Vẫn có thể trình bày code và lý thuyết đúng

## Tóm tắt

✅ **Đã hoàn thành:**
- Sửa lỗi compile với fake omp.h
- Code đã có đầy đủ serial và parallel implementation
- Scripts automation để chạy experiments
- Analysis scripts để tạo báo cáo

📝 **Việc cần làm:**
1. Chạy experiments (./run_experiments.sh)
2. Chạy thread analysis (./run_thread_analysis.sh)
3. Phân tích kết quả (python3 analyze_results.py)
4. Viết báo cáo với các kết quả và giải thích

⚠️ **Lưu ý:**
- Kết quả sẽ không có speedup thật do fake OpenMP
- Cần giải thích điều này trong báo cáo
- Vẫn có thể đạt điểm tốt nếu hiểu rõ lý thuyết

## Câu hỏi?

Nếu cần giúp thêm về:
- Viết báo cáo
- Giải thích kết quả
- Cài đặt OpenMP thật
- Bất kỳ vấn đề gì khác

Hãy hỏi! 😊
