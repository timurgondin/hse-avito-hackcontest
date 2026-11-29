#include <cmath>
#include <iostream>
#include <utility>
#include <vector>
using namespace std;

double difference(pair<int, int> a, pair<int, int> b) {
  return sqrt((a.first - b.first) * (a.first - b.first) + (a.second - b.second) * (a.second - b.second));
}

int different_color(int c) {
  return c == 1 ? 2 : 1;
}

bool dfs(int v, int color, const vector<vector<int>>& graph, vector<int>& colors) {
  if (colors[v] != 0) {
    if (colors[v] != color) {
      return false;
    }
    return true;
  }

  colors[v] = color;

  for(auto u: graph[v]) {
    if (!dfs(u, different_color(color), graph, colors)) {
      return false;
    }
  }

  return true;
}

vector<int> get_bipart_or_false(vector<pair<int, int>> towers, double dist) {

  bool is_good = true;
  vector<int> colors(towers.size());
  vector<vector<int>> graph(towers.size());
  for(int i = 0; i < towers.size(); i++) {
    for(int j = i + 1; j < towers.size(); j++) {
      if (difference(towers[i], towers[j]) <= dist * 2) {
        graph[i].push_back(j);
        graph[j].push_back(i);
      }
    }
  }

  for(int i = 0; i < towers.size(); i++) {
    if (colors[i] == 0) {
      if (!dfs(i, 1, graph, colors)) {
        is_good = false;
      }
    }
  }

  if (is_good) {
    return colors;
  } else {
    return {};
  }
}

int main() {
  int main;

  int n;
  cin >> n;

  vector<pair<int, int>> towers(n);

  for(int i = 0; i < n; i++) {
    cin >> towers[i].first >> towers[i].second;
  }

  double lb = 0;
  double rb = 10000 + 1;

  while (rb - lb > 10e-12) {

    double mb = (rb + lb) / 2;
    if (get_bipart_or_false(towers, mb).size() != 0) {
      lb = mb;
    } else {
      rb = mb;
    }
  }

  // rb = 0.707;
  cout << fixed;
  cout.precision(9);
  cout << rb << endl;
  for(auto c: get_bipart_or_false(towers, lb)) {
    cout << c << " ";
  }

  cout << endl;
}
