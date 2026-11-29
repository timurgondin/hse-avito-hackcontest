#include <algorithm>
#include <iostream>
#include <vector>
#include <string>


void out() {
    std::cout << "NO";
    exit(0);
}

void
dop(long long now, std::vector<std::pair<std::vector<long long>, char>> &table, long long counter,
    long long &collector) {
    long long addition = 0;
    if (table[now].second == 'B') {
        addition = 1;
    }
    long long left = table[now].first[1];
    long long right = table[now].first[2];

    if (left == -1 && right == -1) {
        if (collector == -1) {
            collector = counter + addition + 1;
        } else if (collector != counter + addition + 1) {
            out();
        }
    } else if (left == -1) {
        if (collector == -1) {
            collector = counter + addition + 1;
        } else if (collector != counter + addition + 1) {
            out();
        }
        dop(right, table, counter + addition, collector);

    } else if (right == -1) {
        if (collector == -1) {
            collector = counter + addition + 1;
        } else if (collector != counter + addition + 1) {
            out();
        }
        dop(left, table, counter + addition, collector);
    } else {
        dop(left, table, counter + addition, collector);
        dop(right, table, counter + addition, collector);
    }
}

void obhod(long long now, std::vector<std::pair<std::vector<long long>, char>> &table, std::vector<long long> &b) {
    long long key = table[now].first[0];
    long long left = table[now].first[1];
    long long right = table[now].first[2];
    if (left == -1 && right == -1) {
        b.push_back(key);
    } else if (right == -1) {
        obhod(left, table, b);
        b.push_back(key);
    } else if (left == -1) {
        b.push_back(key);
        obhod(right, table, b);
    } else {
        obhod(left, table, b);
        b.push_back(key);
        obhod(right, table, b);
    }
}

void dfs(long long now, std::vector<std::pair<std::vector<long long>, char>> &table) {

    long long left = table[now].first[1];
    long long right = table[now].first[2];
    long long value = table[now].first[0];
    char color = table[now].second;

    if (left == -1 && right == -1) {
    } else if (left == -1) {
        if (color == 'R' && table[right].second == 'R') {
            out();
        }
        dfs(right, table);

    } else if (right == -1) {
        if (color == 'R' && table[left].second == 'R') {
            out();
        }
        dfs(left, table);

    } else {
        if (color == 'R' && (table[left].second == 'R' || table[right].second == 'R')) {
            out();
        }
        dfs(left, table);
        dfs(right, table);
    }
}


int main() {
    long long n, root;
    std::cin >> n;
    if (n == 0) {
        std::cout << "YES";
        exit(0);
    }
    std::cin >> root;
    --root;
    std::vector<std::pair<std::vector<long long>, char>> table(n);
    std::vector<long long> a;


    for (long long i = 0; i < n; ++i) {
        long long number, key, out_left, out_right;
        out_left = -1;
        out_right = -1;
        std::string left, right;
        char color;
        std::cin >> number >> key >> left >> right >> color;
        --number;
        if (left != "null") {
            out_left = std::stoi(left) - 1;
        }
        if (right != "null") {
            out_right = std::stoi(right) - 1;
        }
        a.push_back(key);
        table[number] = {{key, out_left, out_right}, color};
    }

    if (table[root].second != 'B') {
        out();
    }

    if (n == 1) {
        std::cout << "YES";
        exit(0);
    }


    dfs(root, table);


    std::sort(a.begin(), a.end());
    std::vector<long long> b;


    obhod(root, table, b);
    if (b != a || std::adjacent_find(b.begin(), b.end()) != b.end()) {
        out();
    }

    long long collector = -1;
    dop(root, table, 0, collector);

    std::cout << "YES";
    return 0;
}