#include <algorithm>
#include <iostream>
#include <numeric>
#include <vector>
#include <set>
#include <cmath>
#include <iomanip>

struct DFS {
    std::vector<std::vector<int>> &graph;
    std::vector<int> &visited;
    std::vector<int> visited_now;
    bool flag;

    void dfs(int current, int color) {
        visited_now.push_back(current);
        visited[current] = color;
        for (int neighbor: graph[current]) {
            if (visited[neighbor] == 0) {
                dfs(neighbor, 3 - color);
            } else if (visited[neighbor] == color) {
                flag = false;
            }
        }
    }
};

bool correct(std::vector<std::pair<int, int>> &field, long double radius, int n, std::vector<int> &ans) {
    std::vector<std::vector<int>> graph(n, std::vector<int>());
    std::vector<int> visited(n, 0);

    for (int i = 0; i < n; ++i) {
        for (int j = i + 1; j < n; ++j) {
            if (sqrtl(powl((field[i].first - field[j].first), 2) + powl((field[i].second - field[j].second), 2)) / 2 <
                radius) {
                graph[i].push_back(j);
                graph[j].push_back(i);
            }
        }
    }

    DFS component(graph, visited);
    component.flag = true;

    for (int i = 0; i < n; ++i) {
        if (visited[i] == 0) {
            component.dfs(i, 1);
            component.visited_now.clear();
        }
    }

    if (component.flag) {
        ans = visited;
        return true;
    }
    return false;
}


int main() {
    int n = 0;
    std::cin >> n;

    std::vector<std::pair<int, int>> field;
    std::set<long double> distances;
    std::vector<int> ans(n * n, 0);

    for (int i = 0; i < n; ++i) {
        int k, p = 0;
        std::cin >> k;
        std::cin >> p;
        field.emplace_back(k, p);
    }

    for (int i = 0; i < n; ++i) {
        for (int j = i; j < n; ++j) {
            long double k = sqrtl(powl((field[i].first - field[j].first), 2) + powl((field[i].second - field[j].second), 2));
            distances.insert(k);
            distances.insert(k / 2);
        }
    }

    std::vector<long double> distances_v(distances.begin(), distances.end());

    std::sort(distances_v.begin(), distances_v.end());

    int l = 0;
    int r = distances_v.size();

    while (l < r - 1) {
        int m = (l + r) / 2;

        if (correct(field, distances_v[m], n, ans)) {
            l = m;
        } else {
            r = m;
        }
    }

    std::cout << std::fixed << std::setprecision(15) << distances_v[l] << std::endl;
    for (int i = 0; i < n; ++i) {
        std::cout << ans[i] << ' ';
    }

    return 0;
}