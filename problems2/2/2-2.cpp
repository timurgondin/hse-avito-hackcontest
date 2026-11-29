#include <math.h>

#include <algorithm>
#include <iostream>
#include <map>
#include <string>
#include <vector>

std::vector<std::vector<int> > g;
std::vector<int> used;
std::vector<int> prev;
std::map<int, std::pair<int, int> > coords;
std::vector<int> paint;
int n;

double get_dist(std::pair<double, double> x, std::pair<double, double> y,
                double radius) {
  return std::sqrt(std::pow(x.first - y.first, 2) +
                   std::pow(x.second - y.second, 2));
}

bool are_connected(std::pair<double, double> x, std::pair<double, double> y,
                   double radius) {
  return std::sqrt(std::pow(x.first - y.first, 2) +
                   std::pow(x.second - y.second, 2)) <= 2 * radius;
}

bool dfs(int v, int color, double radius) {
  used[v] = color;
  for (int i = 0; i < n; ++i) {
    if (i == v || !are_connected(coords[i], coords[v], radius)) {
      continue;
    }
    if (!used[i]) {
      prev[i] = v;
      if (!dfs(i, 3 - color, radius)) {
        return false;
      }
    } else if (used[i] == color) {
      return false;
    }
  }
  return true;
}

double binsearch() {
  double left = 0;
  double right = 2000;
  double eps = 1e-8;
  while (right - left > eps) {
    double mid = (left + right) / 2;
    int color = 1;
    std::fill(used.begin(), used.end(), 0);
    std::fill(prev.begin(), prev.end(), -1);
    bool flag = true;
    for (int i = 0; i < n; ++i) {
      if (!used[i]) {
        if (!dfs(i, color, mid)) {
          flag = false;
          break;
        }
      }
    }
    if (flag) {
      left = mid;
      paint = used;
    } else {
      right = mid;
    }
  }
  return left;
}

int main() {
  int x, y;
  std::cin >> n;
  used.resize(n, 0);
  prev.resize(n, -1);
  for (int i = 0; i < n; ++i) {
    std::cin >> x >> y;
    coords[i] = {x, y};
  }
  std::cout.precision(16);
  std::cout << binsearch() << "\n";
  for (auto i : paint) {
    std::cout << i << ' ';
  }

  return 0;
}