// Fake OpenMP header for compilation without OpenMP support
// This allows the code to compile but OpenMP directives will be ignored

#ifndef _OMP_H
#define _OMP_H

#ifdef __cplusplus
extern "C" {
#endif

// OpenMP function stubs
inline int omp_get_thread_num() { return 0; }
inline int omp_get_num_threads() { return 1; }
inline int omp_get_max_threads() { return 1; }
inline int omp_get_num_procs() { return 1; }
inline void omp_set_num_threads(int num_threads) { (void)num_threads; }
inline double omp_get_wtime() { 
    struct timespec ts;
    clock_gettime(CLOCK_MONOTONIC, &ts);
    return ts.tv_sec + ts.tv_nsec / 1000000000.0;
}
inline double omp_get_wtick() { return 1.0e-9; }

// Lock functions (no-op implementations)
typedef struct { int lock; } omp_lock_t;
typedef struct { int lock; } omp_nest_lock_t;

inline void omp_init_lock(omp_lock_t *lock) { lock->lock = 0; }
inline void omp_destroy_lock(omp_lock_t *lock) { lock->lock = 0; }
inline void omp_set_lock(omp_lock_t *lock) { lock->lock = 1; }
inline void omp_unset_lock(omp_lock_t *lock) { lock->lock = 0; }
inline int omp_test_lock(omp_lock_t *lock) { return 1; }

inline void omp_init_nest_lock(omp_nest_lock_t *lock) { lock->lock = 0; }
inline void omp_destroy_nest_lock(omp_nest_lock_t *lock) { lock->lock = 0; }
inline void omp_set_nest_lock(omp_nest_lock_t *lock) { lock->lock++; }
inline void omp_unset_nest_lock(omp_nest_lock_t *lock) { lock->lock--; }
inline int omp_test_nest_lock(omp_nest_lock_t *lock) { return ++lock->lock; }

#ifdef __cplusplus
}
#endif

#endif // _OMP_H
