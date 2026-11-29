#include <algorithm>
#include <iostream>
#include <vector>
#include <ios>
#include <cmath>


std::vector<int> visited_vertex;

struct tower {
  int id;
  double x;
  double y;
};

double dist(tower t1, tower t2) {
  return std::sqrt((t2.x - t1.x) * (t2.x - t1.x) +
                   (t2.y - t1.y) * (t2.y - t1.y));
}

bool bad_dfs(std::vector<std::vector<int>> &vertexes, int vertex, int last) {
  bool flag = false;
  int color = (last == 1) ? -1 : 1;
  visited_vertex[vertex] = color;
  for (int i = 0; i < vertexes[vertex].size(); ++i) {
    int neighbour = vertexes[vertex][i];
    if (visited_vertex[neighbour] == 0) {
      flag = flag || bad_dfs(vertexes, neighbour, color);
    } else {
      if (visited_vertex[neighbour] == color) {
        return true;
      }
    }
  }
  return flag;
}

bool bad_dfs_vector(std::vector<std::vector<int>> &vertexes, int vertex,
                    int last, std::vector<int> &v) {
  bool flag = false;
  int color = (last == 1) ? -1 : 1;
  visited_vertex[vertex] = color;
  for (int i = 0; i < vertexes[vertex].size(); ++i) {
    int neighbour = vertexes[vertex][i];
    if (visited_vertex[neighbour] == 0) {
      flag = flag || bad_dfs(vertexes, neighbour, color);
    } else {
      if (visited_vertex[neighbour] == color) {
        return true;
      }
    }
  }
  return flag;
}

int main() {
  int n;
  std::cin >> n;
  std::vector<tower> towers(n + 1);
  for (int i = 1; i < n + 1; ++i) {
    double x;
    double y;
    std::cin >> x >> y;
    towers[i] = tower{i, x, y};
  }

  double start = 0;
  double end = 20000;
  while (end - start > 1.0 / 1000000000.0) {
    double mid = (start + end) / 2;
    visited_vertex = std::vector<int>(n + 1);
    std::vector<std::vector<int>> vertexes(n + 1);
    for (int i = 1; i < n; ++i) {
      for (int j = i + 1; j < n + 1; ++j) {
        if (dist(towers[i], towers[j]) < 2 * mid) {
          vertexes[i].push_back(j);
          vertexes[j].push_back(i);
        }
      }
    }
    bool bad_flag = false;
    for (int i = 1; i < vertexes.size(); ++i) {
      if (visited_vertex[i] == 0) {
        if (bad_dfs(vertexes, i, 1)) {
          bad_flag = true;
          break;
        }
      }
    }
    if (bad_flag) {
      end = mid;
    } else {
      start = mid;
    }
  }

  double mid = start;
  visited_vertex = std::vector<int>(n + 1);
  std::vector<std::vector<int>> vertexes(n + 1);
  for (int i = 1; i < n; ++i) {
    for (int j = i + 1; j < n + 1; ++j) {
      if (dist(towers[i], towers[j]) < 2 * mid) {
        vertexes[i].push_back(j);
        vertexes[j].push_back(i);
      }
    }
  }
  bool bad_flag = false;
  for (int i = 1; i < vertexes.size(); ++i) {
    if (visited_vertex[i] == 0) {
      if (bad_dfs(vertexes, i, 1)) {
        bad_flag = true;
        break;
      }
    }
  }
  std::cout << std::fixed;
  std::cout.precision(12);

  std::cout << start << "\n";
  for (int i = 1; i < n + 1; ++i) {
    if (visited_vertex[i] == 1) {
      std::cout << "1 ";
    } else {
      std::cout << "2 ";
    }
  }

  return 0;
}