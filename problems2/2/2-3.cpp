#include <iostream>
#include <vector>
#include <queue>
#include <algorithm>
#include <cmath>
#include <iomanip>

using namespace std;

int f;
long double mid;
int n;
vector<int> ans;
vector<pair<int, int>> gr;
vector<int> used;

long double get_dist(int a, int b){
  return sqrt(pow(gr[a].first - gr[b].first, 2) + pow(gr[a].second - gr[b].second, 2));
}
void dfs(int id, int col) {
  used[id] = col;
  for (int i = 0; i < n; ++i) {
    if (i != id && used[i] == used[id] && get_dist(id, i) < mid) {
      f = 0;
    }
    if (i != id && get_dist(id, i) < mid && used[i] == 0) {
      dfs(i, 3 - col);
    }
  }
}

long double bin_find(long double l, long double r) {
  if (r - l < 0.000000000001) {
    return l;
  }
  mid = (l + r) / 2;
  f = 1;

  used.assign(n, 0);

  for (int k = 0; k < n; ++k) {
    if (used[k] == 0) {
      dfs(k, 1);
    }
  }
  if (f == 1){
    ans = used;
    return bin_find(mid, r);
  }
  else{
    return bin_find(l, mid);
  }

}

int main() {
  cin >> n;

  used.assign(n, 0);

  for (int i = 0; i < n; ++i) {
    int x, y;
    cin >> x >> y;

    gr.push_back(make_pair(x, y));
  }
  cout << setprecision(8);
  cout << bin_find(0, pow(10,5)) / 2 << endl;

  for (int i = 0; i < n; ++i) {
    cout << ans[i] << " ";
  }
}