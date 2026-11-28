import sys

# При n=1: в неправильном решении есть цикл
#   for (int i = 1; i <= n; ++i) {
#       if (i == 1) {
#           g.AddV(1, n, 1);
#       } else {
#           g.AddV(i, i - 1, 1);
#       }
#       if (i == n) {
#           g.AddV(n, 1, 1);
#       } else {
#           g.AddV(i, i + 1, 1);
#       }
#   }
# При n=1: i=1 → AddV(1,1,1) и AddV(1,1,1) — ок.
# Но в `slice_max`:
#   for (int i = 0; i < n; ++i) {
#       for (int j = i + 1; j < n; ++j) {
#           ...
#       }
#   }
# При n=1: внутренний цикл не выполняется — ок.
# Но в `cout_slice`:
#   cout_slice(files[route[j] - 1], g.distance_[route[j]] - g.distance_[route[j - 1]] - 1);
#   Если route[j] = route[j-1], то distance разность = 0, и передаётся -1 → `for (int i = 0; (i < end && i < s.size()); ++i)` — end=-1, и `i < end` — ложно, ок.
#   Но в `g.distance_[route[j]] - g.distance_[route[j - 1]] - 1` может быть отрицательным, и `cout_slice` с `end=-1` — ок.

# Ключевая ошибка: в `g.AddV` используется `adjacent_list_[lhs].push_back({rhs, w})`,
# и `adjacent_list_` имеет размер `amount + 1`, где `amount = n`.
# При n=1: `adjacent_list_.resize(2)` — индексы 0 и 1.
# Но в `g.AddV(1, n, 1)` при n