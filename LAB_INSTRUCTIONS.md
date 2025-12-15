# Lab 3: Closeness Centrality - OpenMP Parallelization

## Thông tin hệ thống

Để lấy thông tin hệ thống của bạn, chạy:
```bash
sysctl -n machdep.cpu.brand_string
sysctl -n hw.ncpu
sysctl -n hw.physicalcpu
sysctl hw.memsize
```

## Cấu trúc Lab

### Phần 2: Đánh giá thực thi tuần tự

Chạy chương trình ở chế độ tuần tự (Serial) với 2 datasets:

**Facebook dataset:**
```bash
./bigGraph facebook_combined.txt 0 SCC 0
```

**YouTube dataset:**
```bash
./bigGraph com-youtube.ungraph.txt 0 SCC 0
```

Chạy mỗi dataset **ít nhất 5 lần** và ghi nhận thời gian.

### Phần 3: Song song hoá thuật toán

Chạy chương trình ở chế độ song song (Parallel) với 2 datasets:

**Facebook dataset:**
```bash
./bigGraph facebook_combined.txt 0 CC 0
```

**YouTube dataset:**
```bash
./bigGraph com-youtube.ungraph.txt 0 CC 0
```

Chạy mỗi dataset **ít nhất 5 lần** và ghi nhận thời gian.

**Tính Speedup:**
```
Speedup = Thời gian tuần tự / Thời gian song song
```

### Phần 4: Kiểm soát quá trình tính toán song song

Kiểm tra với các giá trị threadNum khác nhau (1-20):

```bash
# Ví dụ với 4 threads
./bigGraph facebook_combined.txt 0 SCC 0 4  # Serial
./bigGraph facebook_combined.txt 0 CC 0 4   # Parallel

# Ví dụ với 8 threads
./bigGraph facebook_combined.txt 0 SCC 0 8  # Serial
./bigGraph facebook_combined.txt 0 CC 0 8   # Parallel
```

## Scripts hỗ trợ

### 1. Chạy tất cả experiments (Phần 2 & 3)

```bash
./run_experiments.sh
```

Script này sẽ tự động:
- In thông tin hệ thống
- Chạy serial execution 5 lần cho mỗi dataset
- Chạy parallel execution 5 lần cho mỗi dataset

### 2. Phân tích thread count (Phần 4)

```bash
./run_thread_analysis.sh
```

Script này sẽ:
- Test với threadNum từ 1, 2, 4, 6, 8, 10, 12, 14, 16, 18, 20
- Chạy mỗi cấu hình 5 lần
- Lưu kết quả vào file CSV: `thread_analysis.csv`

### 3. Phân tích và visualize kết quả

```bash
python3 analyze_results.py
```

Script này sẽ:
- Đọc dữ liệu từ `thread_analysis.csv`
- Tính toán thống kê (mean, min, max, stddev)
- Tính speedup
- Tạo biểu đồ so sánh

**Lưu ý:** Cần cài matplotlib trước:
```bash
pip3 install matplotlib
```

## Cấu trúc Code

### Hàm computeCCserial()
- Tính closeness centrality tuần tự
- Đo thời gian bằng CycleTimer
- In kết quả thời gian thực thi

### Hàm computeCCparallel()
- Tính closeness centrality song song với OpenMP
- Sử dụng `#pragma omp parallel` và `#pragma omp for schedule(dynamic)`
- Mỗi thread xử lý một tập hợp các nodes
- Đo thời gian bằng CycleTimer
- In kết quả thời gian thực thi

### Các pragma OpenMP chính:

```cpp
#pragma omp parallel
{
    uint32_t threadID = omp_get_thread_num();
    
    #pragma omp for schedule(dynamic)
    for (uint32_t v = 0; v < nodeNum; v++)
    {
        // Tính closeness centrality cho node v
        // Mỗi thread có queue và map riêng
    }
}
```

## Giải thích kết quả

### Tại sao thời gian chạy khác nhau?

1. **Background processes**: Các tiến trình khác đang chạy trên máy
2. **CPU frequency scaling**: CPU điều chỉnh tần số dựa trên tải
3. **Cache effects**: Trạng thái cache khác nhau mỗi lần chạy
4. **OS scheduling**: Hệ điều hành schedule các thread khác nhau
5. **Memory allocation**: Vị trí memory allocation có thể khác nhau

### Làm sao đo chính xác?

1. Chạy nhiều lần (ít nhất 5-10 lần)
2. Tính mean và standard deviation
3. Loại bỏ outliers (nếu có)
4. Đóng các ứng dụng không cần thiết
5. Sử dụng fixed CPU frequency nếu có thể

### Tại sao Speedup < số cores?

1. **Amdahl's Law**: Có phần code không thể song song hoá
2. **Overhead**: Chi phí tạo và quản lý threads
3. **Synchronization**: Chi phí đồng bộ giữa các threads
4. **Cache contention**: Các threads compete cho cache
5. **Memory bandwidth**: Giới hạn băng thông memory
6. **Load imbalance**: Phân bố công việc không đều giữa threads

### ThreadNum và thời gian thực thi

**LƯU Ý QUAN TRỌNG**: Do bạn đang sử dụng **fake OpenMP** (không có thư viện OpenMP thật), code sẽ **KHÔNG** chạy song song thực sự. Tất cả các pragma OpenMP sẽ bị bỏ qua.

**Kết quả mong đợi với fake OpenMP:**
- Serial và Parallel sẽ có thời gian gần giống nhau
- Thay đổi threadNum sẽ KHÔNG ảnh hưởng đến thời gian
- Speedup sẽ xấp xỉ 1.0 (không có speedup)

**Nếu có OpenMP thật:**
- Tăng threads → giảm thời gian (đến một ngưỡng)
- Sau ngưỡng optimal: thêm threads → thời gian tăng (do overhead)
- Optimal threads thường = số physical cores

## Báo cáo Lab

Báo cáo cần bao gồm:

1. **Thông tin máy tính**
   - CPU model và specs
   - Số cores (physical và logical)
   - RAM

2. **Code song song hoá**
   - Hàm `computeCCparallel()` với OpenMP pragmas
   - Giải thích cách song song hoá

3. **Kết quả đánh giá**
   - Bảng thời gian serial (5+ runs, 2 datasets)
   - Bảng thời gian parallel (5+ runs, 2 datasets)
   - Tính mean, stddev cho mỗi cấu hình
   - Tính speedup

4. **Phân tích threadNum**
   - Bảng/biểu đồ: threadNum vs execution time
   - So sánh serial vs parallel
   - Biểu đồ speedup vs threadNum

5. **Nhận xét và giải thích**
   - Tại sao thời gian chạy khác nhau?
   - ThreadNum có ảnh hưởng không? Tại sao?
   - Có phải càng nhiều threads càng nhanh không?
   - Giải thích dựa trên lý thuyết

## Lưu ý quan trọng

⚠️ **Về OpenMP**: Code hiện tại sử dụng fake OpenMP nên sẽ không có parallelization thật. Để có kết quả thật:

1. **Cài đặt libomp**:
   ```bash
   # Nếu brew hoạt động:
   brew install libomp
   
   # Hoặc download từ: https://mac.r-project.org/openmp/
   ```

2. **Compile với OpenMP thật**:
   ```bash
   g++ -std=c++11 -O3 -g -Xpreprocessor -fopenmp \
       -I/usr/local/opt/libomp/include \
       -L/usr/local/opt/libomp/lib \
       -lomp -lpthread -o bigGraph biggraph.cpp
   ```

3. **Hoặc sử dụng GCC** (nếu cài đặt):
   ```bash
   gcc-13 -std=c++11 -O3 -g -fopenmp -o bigGraph biggraph.cpp -lstdc++
   ```

## Tham khảo

- OpenMP Documentation: https://www.openmp.org/
- Amdahl's Law: https://en.wikipedia.org/wiki/Amdahl%27s_law
- Closeness Centrality: https://en.wikipedia.org/wiki/Closeness_centrality
