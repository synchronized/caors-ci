// SPDX-License-Identifier: MIT
// Copyright (c) 2026 CAORS contributors

#include <span>

int main() {
    int values[]{1, 2, 3};
    return std::span{values}.size() == 3 ? 0 : 1;
}
