#include <pybind11/pybind11.h>
#include <pybind11/stl.h>
#include "fenwick.cpp"

namespace py = pybind11;

PYBIND11_MODULE(fenwick_cpp, m) {
    py::class_<Fenwick>(m, "Fenwick")
        .def(py::init<std::size_t>())
        .def("add", &Fenwick::add)
        .def("prefix_sum", &Fenwick::prefix_sum)
        .def("size", &Fenwick::size);
}
