#include <iostream>
#include <vector>
#include <string>


void out() {
    std::cout << "NO";
    exit(0);
}


void search(long long now,
            std::vector<std::pair<std::vector<long long>, char>> &table) {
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
            collector = counter + addition;
        } else if (collector != counter + addition) {
            out();
        }
    } else if (left == -1) {
        if (collector == -1) {
            collector = counter + addition + 1;
        } else if (collector != counter + addition) {
            out();
        }
        dop(right, table, counter + addition, collector);

    } else if (right == -1) {
        if (collector == -1) {
            collector = counter + addition;
        } else if (collector != counter + addition) {
            out();
        }
        dop(left, table, counter + addition, collector);
    } else {
        dop(left, table, counter + addition, collector);
        dop(right, table, counter + addition, collector);
    }
}

void dfs(long long now, std::vector<std::pair<std::vector<long long>, char>> &table) {

    long long left = table[now].first[1];
    long long right = table[now].first[2];
    long long value = table[now].first[0];
    char color = table[now].second;

    if (left == -1 && right == -1) {
        if (table[now].second == 'R') {
            out();
        }
    } else if (left == -1) {
        if (table[right].first[0] <= value) {
            out();
        }
        if (color == 'R') {
            if (table[right].second == 'R') {
                out();
            }
            dfs(right, table);
        } else {
            dfs(right, table);
        }
    } else if (right == -1) {
        if (table[left].first[0] >= value) {
            out();
        }
        if (color == 'R') {
            if (table[left].second == 'R') {
                out();
            }
            dfs(left, table);
        } else {
            dfs(left, table);
        }
    } else {
        if (table[left].first[0] >= value || table[right].first[0] <= value) {
            out();
        }
        if (color == 'R') {
            if (table[left].second == 'R') {
                out();
            }
            dfs(left, table);
            if (table[right].second == 'R') {
                out();
            }
            dfs(right, table);
        } else {
            dfs(left, table);
            dfs(right, table);
        }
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


    long long collector = -1;
    dop(root, table, 0, collector);

    std::cout << "YES";
    return 0;
}