#include <iostream>
#include <vector>
#include <cmath>
#include <algorithm>

using namespace std;

const int MAX_N = 1205;
vector<pair<int, int>> towers;
vector<int> graph[MAX_N];
bool visited[MAX_N];
int color[MAX_N];

bool dfs(int v, int c) {
    if (visited[v]) return color[v] == c;
    visited[v] = true;
    color[v] = c;
    for (int u : graph[v]) {
        if (!dfs(u, 1-c)) return false;
    }
    return true;
}

void buildGraph(double power, int n) {
    for (int i = 0; i < n; ++i) graph[i].clear();
    for (int i = 0; i < n; ++i) {
        for (int j = i+1; j < n; ++j) {
            double dist = hypot(towers[i].first - towers[j].first, towers[i].second - towers[j].second);
            if (dist <= 2 * power) {
                graph[i].push_back(j);
                graph[j].push_back(i);
            }
        }
    }
}

int main() {
    int n;
    cin >> n;
    towers.resize(n);
    for (int i = 0; i < n; ++i) cin >> towers[i].first >> towers[i].second;

    double l = 0, r = 1e4 * sqrt(2);
    while (r - l > 1e-6) {
        double mid = (l + r) / 2;
        buildGraph(mid, n);

        fill(visited, visited + n, false);
        bool isBipartite = true;
        for (int i = 0; i < n; ++i) {
            if (!visited[i] && !dfs(i, 0)) {
                isBipartite = false;
                break;
            }
        }

        if (isBipartite) l = mid;
        else r = mid;
    }

    cout.precision(15);
    cout << fixed << l << endl;
    for (int i = 0; i < n; ++i) {
        if (i > 0) cout << " ";
        cout << color[i] + 1;
    }
    cout << endl;

    return 0;
}