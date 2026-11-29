#include <iostream>
#include <vector>
#include <string>

using namespace std;

typedef struct item *pitem;

struct item {
    int value{};
    size_t number{};
    pitem l{}, r{};
    char color = 'B';

    item() = default;

    explicit item(int key, char color, int number) : value(key), color(color), number(number) {}
};

int dfs(pitem now, vector<bool> &v) {
    v[now->number] = true;

    int ans_left = 0;
    int ans_right = 0;

    if (now->color == 'B') {
        ++ans_left;
        ++ans_right;
    }

    if (now->l && !v[now->l->number]) {
        if (now->l->color == 'B') {
            ++ans_left;
        }
        ans_left += dfs(now->l, v);
    }
    if (now->r && !v[now->r->number]) {
        if (now->r->color == 'B') {
            ++ans_right;
        }
        ans_right += dfs(now->r, v);
    }

    if (ans_left != ans_right) {
        return -1;
    }

    return ans_left;
}

bool inorder(pitem t, vector<bool> &v) {
    if (!t) {
        return true;
    }

    for (auto &&i: v) {
        i = false;
    }

    if (!inorder(t->l, v)) {
        return false;
    }

    for (auto &&i: v) {
        i = false;
    }

    if (t->color == 'R' && t->l && t->l->color == 'R') {
        return false;
    }

    if (t->color == 'R' && t->r && t->r->color == 'R') {
        return false;
    }

    if (dfs(t, v) == -1) {
        return false;
    }

    if (t->l && t->l->value >= t->value) {
        return false;
    }

    if (t->r && t->r->value <= t->value) {
        return false;
    }

    for (auto &&i: v) {
        i = false;
    }

    return inorder(t->r, v);
}

int main() {
    size_t n;
    cin >> n;
    if (!n) {
        cout << "YES";
        return 0;
    }

    size_t root;
    cin >> root;

    vector<pair<string, string>> info(n + 1);
    vector<item> items(n + 1);

    for (size_t i = 1; i < n + 1; ++i) {
        size_t number;
        int key;
        string left, right;
        char color;
        cin >> number >> key >> left >> right >> color;
        info[number] = {left, right};
        items[number].value = key;
        items[number].color = color;
        items[number].number = number;
    }

    for (size_t i = 1; i < n + 1; ++i) {
        string left, right;
        left = info[i].first;
        right = info[i].second;
        if (left != "null") {
            items[i].l = &items[stoi(left)];
        }
        if (right != "null") {
            items[i].r = &items[stoi(right)];
        }
    }

    if (items[root].color == 'R') {
        cout << "NO";
        return 0;
    }

    vector<bool> visited(n + 1);

    if (inorder(&items[root], visited)) {
        cout << "YES";
    } else {
        cout << "NO";
    }
}