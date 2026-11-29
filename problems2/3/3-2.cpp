#include <iostream>
#include <vector>
#include <set>

struct tree_node {
    int key;
    int count;
    int height;
    std::string color;
    tree_node *left;
    tree_node *right;
    tree_node *parent;

    tree_node() = default;

    tree_node(int value) {
        key = value;
        count = 1;
        height = 0;
        left = nullptr;
        right = nullptr;
        parent = nullptr;
    }
};


tree_node *get_max(tree_node *node) {
    if (node->right == nullptr) {
        return node;
    }
    return get_max(node->right);
}

void path(tree_node *node, tree_node *root, int count, std::set<int> &path_) {
    if (node->color == "B") {
        count++;
    }
    if (node->left == nullptr || node->right == nullptr) {
        path_.insert(count);
    }
    if (node->left != nullptr) {
        path(node->left, root, count, path_);
    }

    if (node->right != nullptr) {
        path(node->right, root, count, path_);
    }
}


void Red_black_tree(tree_node *node, tree_node *root) {
    if (node->left != nullptr) {
        Red_black_tree(node->left, root);
    }
    //left.key<node.key<right.key
    if (node->left != nullptr) {
        if (get_max(node->left)->key >= node->key) {
            std::cout << "NO";
            exit(0);
        }
    }
    if (node->right != nullptr) {
        if (get_max(node->right)->key <= node->key) {
            std::cout << "NO";
            exit(0);
        }
    }
    //корень черный
    if (node == root && node->color != "B") {
        std::cout << "NO";
        exit(0);
    }
    //листья черные
    if (node->left == nullptr && node->right == nullptr && node->color == "R") {
        std::cout << "NO";
        exit(0);
    }
    //родитель красной вершины черный
    if (node->color == "R" && node->parent->color == "R") {
        std::cout << "NO";
        exit(0);
    }

    if (node->right != nullptr) {
        Red_black_tree(node->right, root);
    }
}


int main() {
    int n;
    std::cin >> n;
    if (n == 0) {
        std::cout << "YES";
        return 0;
    }
    int root_number;
    std::cin >> root_number;
    std::vector<tree_node> nodes(n + 1);
    for (int i = 1; i <= n; ++i) {
        int number, key;
        std::string left, right, color;
        std::cin >> number >> key >> left >> right >> color;
        nodes[number].key = key;
        if (left != "null") {
            nodes[number].left = &nodes[std::stoi(left)];
            nodes[std::stoi(left)].parent = &nodes[number];
        }
        if (right != "null") {
            nodes[number].right = &nodes[std::stoi(right)];
            nodes[std::stoi(right)].parent = &nodes[number];
        }
        nodes[number].color = color;
    }
    tree_node root = nodes[root_number];
    Red_black_tree(&root, &root);
    //пути равны
    std::set<int> path_;
    path(&root, &root, 0, path_);
    if (path_.size() > 1) {
        std::cout << "NO";
    } else {
        std::cout << "YES";
    }
    return 0;
}