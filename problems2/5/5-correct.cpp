#include "bits/stdc++.h"
#include "assert.h"

using namespace std;

#define rep(i, n) for (int i = 0; i < (n); ++i)
#define rep1(i, n) for (int i = 1; i < (n); ++i)
#define rep1n(i, n) for (int i = 1; i <= (n); ++i)
#define repr(i, n) for (int i = (n) - 1; i >= 0; --i)
#define pb push_back
#define eb emplace_back
#define all(a) (a).begin(), (a).end()
#define rall(a) (a).rbegin(), (a).rend()
//#define sz(a) (int)(a.size())
#define each(x, a) for (auto &x : a)
#define ar array
#define vec vector
#define range(i, n) rep(i, n)

using ll = long long;
using ull = unsigned long long;
using ld = long double;
using str = string;
using pi = pair<int, int>;
using pl = pair<ll, ll>;

using vi = vector<int>;
using vl = vector<ll>;
using vpi = vector<pair<int, int>>;
using vvi = vector<vi>;

int Bit(int mask, int b) { return (mask >> b) & 1; }

template <class T>
bool ckmin(T& a, const T& b) {
    if (b < a) {
        a = b;
        return true;
    }
    return false;
}

template <class T>
bool ckmax(T& a, const T& b) {
    if (b > a) {
        a = b;
        return true;
    }
    return false;
}

const int INFi = 1e9 + 10;
const ll INF = 2e18;

int val[1 << 18];
int gen[1 << 18];

int G = 0;

void Set(int i, int x) {
    gen[i] = G;
    val[i] = x;
}

int Get(int i, int d = -1) {
    if (gen[i] != G) return d;
    return val[i];
}

void solve() {
    int n; cin >> n;
    vi a(n);
    rep(i, n) cin >> a[i];

    vi L(n), R(n);
    rep(i, n) {
        L[i] = i - 1;
        while (L[i] != -1 && a[i] > a[L[i]]) L[i] = L[L[i]];
    }
    repr(i, n) {
        R[i] = i + 1;
        while (R[i] != n && a[i] >= a[R[i]]) R[i] = R[R[i]];
    }

    auto check = [&] (int mask) -> bool {
        {
            G++;
            int pref = 0;
            rep(i, n) {
                int new_pref = pref ^ (a[i] & mask);
                if ((a[i] & mask) == mask) {
                    if (Get(mask ^ new_pref) > L[i]) return true;
                    Set(pref, i);
                    if (i - L[i] > R[i] - i) {
                        int val = new_pref ^ mask;
                        for (int j = i + 1; j < R[i]; ++j) {
                            val ^= (a[j] & mask);
                            if (Get(val) > L[i]) return true;
                        }
                    }
                }
                Set(pref, i);
                pref = new_pref;
            }
        }
        {
            G++;
            int pref = 0;
            repr(i, n) {
                int new_pref = pref ^ (a[i] & mask);
                if ((a[i] & mask) == mask) {
                    if (Get(mask ^ new_pref, n) < R[i]) return true;
                    Set(pref, i);
                    if (i - L[i] <= R[i] - i) {
                        int val = new_pref ^ mask;
                        for (int j = i - 1; j > L[i]; --j) {
                            val ^= (a[j] & mask);
                            if (Get(val, n) < R[i]) return true;
                        }
                    }
                }
                Set(pref, i);
                pref = new_pref;
            }
        }
        return false;
    };

    int ans = 0;
    for (int bit = 17; bit >= 0; --bit) {
        if (check(ans | (1 << bit))) {
            ans |= (1 << bit);
        }
    }
    cout << ans << '\n';
}

signed main() {
    ios_base::sync_with_stdio(false);
    cin.tie(0);
    int t = 1;
    cin >> t;
    while (t--) {
        solve();
    }
    return 0;
}
