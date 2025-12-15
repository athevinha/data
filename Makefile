# Đường dẫn cho libomp trên macOS
LIBOMP_PATH = /usr/local/opt/libomp

bigGraph: 
	g++ -std=c++11 -O3 -g -Xpreprocessor -fopenmp -I$(LIBOMP_PATH)/include -L$(LIBOMP_PATH)/lib -lomp -lpthread -o bigGraph biggraph.cpp 
clean:
	rm -rf bigGraph
