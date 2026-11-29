#include <algorithm>
#include <iomanip>
#include <iostream>
#include <iterator>
#include <map>
#include <vector>
#include <queue>
#include <set>
#include <string>
#include <unordered_map>
#include <unordered_set>
#include <numeric>

#define INF 1'000'000

using namespace std;
using pii = pair<int, int>;
using ll = long long;
using pll = pair<ll, ll>;
using pdi = pair<double, int>;

bool is_good = true;

class Tree {
public:
    Tree(int num_, int key_, char color_) {
        num = num_;
        key = key_;
        color = color_;
    }

    void set_par(Tree *parent) {
        par = parent;
    }

    void set_left(Tree *l) {
        left = l;
    }

    void set_right(Tree *r) {
        right = r;
    }

    char get_color() {
        return color;
    }

    bool is_search_tree() {
        if (left == nullptr && right == nullptr) {
            return true;
        }
        bool is_left_good = true;
        if (left != nullptr) {
            if (left->key >= key) {
                return false;
            }
            is_left_good = left->is_search_tree();
        }
        bool is_right_good = true;
        if (right != nullptr) {
            if (right->key <= key) {
                return false;
            }
            is_right_good = right->is_search_tree();
        }
        return is_right_good && is_left_good;
    }

    bool is_red_good() {
        bool irg = true;
        if (right != nullptr) {
            irg = right->is_red_good();
        }
        bool ilg = true;
        if (left != nullptr) {
            ilg = left->is_red_good();
        }
        if (color == 'R') {
            if (par->color != 'B') {
                return false;
            }
        }
        return ilg && irg;
    }

    int count_depth() {
        if (right == nullptr && left == nullptr) {
            depth = (color == 'R') ? 1 : 2;
            return depth;
        }
        int rd = 1;
        if (right != nullptr) {
            rd = right->count_depth();
        }
        int ld = 1;
        if (left != nullptr) {
            ld = left->count_depth();
        }
        if (ld != rd) {
            is_good = false;
        }
        depth = rd + (color == 'B');
        return depth;
    }

private:
    int num;
    int key;
    char color;
    Tree *par = nullptr;
    Tree *right = nullptr;
    Tree *left = nullptr;
    int depth;
};

struct node {
    int num;
    int key;
    string left;
    string right;
    char color;
};


int main() {
    std::ios_base::sync_with_stdio(false);
    std::cout.tie(nullptr);
    std::cin.tie(nullptr);

    int n;
    cin >> n;
    if (n == 0) {
        cout << "YES\n";
        return 0;
    }
    int root;
    cin >> root;
    map<int, Tree *> decode;
    vector<node> request;
    for (int i = 0; i < n; ++i) {
        int num, key;
        string left, right;
        char color;
        cin >> num >> key >> left >> right >> color;
        request.push_back({num, key, left, right, color});

        Tree *newTree = new Tree(num, key, color);
        decode[num] = newTree;
    }

    for (auto[num, key, left, right, color]: request) {
        if (left != "null") {
            int l = stoi(left);
            decode[num]->set_left(decode[l]);
            decode[l]->set_par(decode[num]);
        }
        if (right != "null") {
            int r = stoi(right);
            decode[num]->set_right(decode[r]);
            decode[r]->set_par(decode[num]);
        }
    }
    Tree *tree_root = decode[root];

    if (tree_root->get_color() != 'B') {
        cout << "NO\n";
        return 0;
    }
    if (!tree_root->is_search_tree()) {
        cout << "NO\n";
        return 0;
    }
    if (!tree_root->is_red_good()) {
        cout << "NO\n";
        return 0;
    }
    tree_root->count_depth();
    if (!is_good) {
        cout << "NO\n";
        return 0;
    }
    cout << "YES\n";
    return 0;
}