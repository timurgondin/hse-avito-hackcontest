#include <iostream>
#include <vector>
#include <set>
#include <cmath>
#include <unordered_map>
#include <map>
#include <iomanip>

using namespace std;

struct Node {
    int self_number = 0;
    int key;
    int left_number = 0;
    int right_number = 0;
    char color = -1;
    int pred_number = -1;
};

vector<Node> tree;
int total_black = -1;
bool flag = true;
void Rec(Node root, int black) {
    // если лист, то черный. и что черных вершин одинаково
    if (root.left_number == 0 && root.right_number == 0) {
        if (tree[root.self_number].color != 'B') {
            flag = false;
        }
        if (total_black == -1) {
            total_black = black;
        } else if (total_black != black) {
            flag = false;
        }
        return;
    }
    // Если вершина — красная, то ее родитель — черный.
    if (tree[root.self_number].color == 'R') {
        if (tree[root.pred_number].color != 'B') {
            flag = false;
            return;
        }
    }
    // Это дерево поиска
    bool okleft = false, okright = false;
    if (root.left_number != 0) {
        if (tree[root.left_number].key < tree[root.self_number].key) {
            okleft = true;
        }
    } else {
        okleft = true;
    }
    if (root.right_number != 0) {
        if (tree[root.right_number].key > tree[root.self_number].key) {
            okright = true;
        }
    } else {
        okright = true;
    }

    if (!okleft || !okright) {
        flag = false;
        return;
    }

    // Все простые пути из любой вершины x до листьев
    // содержат одинаковое количество черных вершин
    if (tree[root.self_number].color == 'B') {
        Rec(tree[root.left_number], black + 1);
        Rec(tree[root.right_number], black + 1);
    } else {
        Rec(tree[root.left_number], black);
        Rec(tree[root.right_number], black);
    }
}

int main() {
    int n;
    cin >> n;
    if (n == 0) {
        cout << "NO";
        return 0;
    }
    int root_idx;
    cin >> root_idx;
    tree.resize(n + 1);
    for (int i = 1; i < n + 1; ++i) {
        int number, key;

        cin >> number >> key;
        string sleft, sright;
        int left = 0, right = 0;
        cin >> sleft;
        if (sleft != "null") {
            left = stoi(sleft);
        }
        cin >> sright;
        if (sright != "null") {
            right = stoi(sright);
        }
        char color;
        cin >> color;
        tree[number].self_number = number;
        tree[number].key = key;
        tree[number].left_number = left;
        tree[number].right_number = right;
        tree[number].color = color;

        if (left) {
            tree[left].pred_number = number;
        }
        if (right) {
            tree[right].pred_number = number;
        }
    }

    if (tree[root_idx].color != 'B') {
        cout << "NO";
        return 0;
    }

    Rec(tree[root_idx], 0);
    if (flag) {
        cout << "YES";
        return 0;
    }
    cout << "NO";
    return 0;
}