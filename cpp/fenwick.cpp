/* Core Fenwick (Binary Indexed) Tree implementation in C++ */
#include <vector>
#include <cstddef>
using namespace std;

class Fenwick {
public:
    Fenwick(size_t n): n_(n), tree_(n+1, 0.0) {}

    void add(size_t idx, double delta) {
        while (idx <= n_) {
            tree_[idx] += delta;
            idx += idx & -idx;
        }
    }

    double prefix_sum(size_t idx) {
        double total = 0.0;
        while (idx > 0) {
            total += tree_[idx];
            idx -= idx & -idx;
        }
        return total;
    }

    size_t size() const { 
        return n_; 
    }

private:
    size_t n_;
    vector<double> tree_;
};