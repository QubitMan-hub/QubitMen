// Draws the lines of the brain board: every line may push others aside, those are then drawn again.
// in: G X0 Z0 nx nz margin railx clear thin viacost | npads {x z r net} | nnets {width prefer}   out: segments "net
// layer x1 z1 x2 z2 w" and "via net x z"
#include <cstdio>
#include <vector>
#include <cmath>
#include <queue>
#include <deque>
#include <algorithm>
#include <functional>
#include <cstdlib>
using namespace std;
struct Pad {
    double x, z, r;
    int net;
};
struct Seg {
    int ly, a, b;
    double w;
};
double G, X0, Z0, M, RX, C, T, VC;
int nx, nz, np, nn;
vector<Pad> P;
vector<double> W;
vector<int> Pref;
vector<vector<Seg>> S;
vector<vector<int>> V;
int id(int i, int j) { return i * nz + j; }
int main(int c, char** v) {
    unsigned seed = c > 1 ? atoi(v[1]) : 1;
    srand(seed);
    scanf("%lf%lf%lf%d%d%lf%lf%lf%lf%lf", &G, &X0, &Z0, &nx, &nz, &M, &RX, &C, &T, &VC);
    scanf("%d", &np);
    P.resize(np);
    for (auto& p : P) scanf("%lf%lf%lf%d", &p.x, &p.z, &p.r, &p.net);
    scanf("%d", &nn);
    W.resize(nn);
    Pref.resize(nn);
    for (int i = 0; i < nn; i++) scanf("%lf%d", &W[i], &Pref[i]);
    S.resize(nn);
    V.resize(nn);
    int N = nx * nz;
    vector<float> hist(2 * N, 0);
    const double VR = .45;
    auto X = [&](int s) { return X0 + (s / nz) * G; };
    auto Z = [&](int s) { return Z0 + (s % nz) * G; };
    // conflict marks for net n, width w, layer ly: 0 free, 1 crosses another line, 2 forbidden
    auto marks = [&](int n, double w, int ly, vector<char>& m) {
        m.assign(N, 0);
        for (int s = 0; s < N; s++) {
            double x = X(s), z = Z(s);
            if (fabs(x) > RX - w / 2 || x < X0 + M + w / 2 || z < Z0 + M + w / 2 || z > Z0 + (nz - 1) * G - M - w / 2)
                m[s] = 2;
        }
        auto disc = [&](double x, double z, double r, char k) {
            int i0 = max(0, (int)ceil((x - r - X0) / G)), i1 = min(nx - 1, (int)floor((x + r - X0) / G)),
                j0 = max(0, (int)ceil((z - r - Z0) / G)), j1 = min(nz - 1, (int)floor((z + r - Z0) / G));
            for (int i = i0; i <= i1; i++)
                for (int j = j0; j <= j1; j++) {
                    double a = X0 + i * G - x, b = Z0 + j * G - z;
                    if (a * a + b * b < r * r - 1e-9) m[id(i, j)] = max(m[id(i, j)], k);
                }
        };
        for (auto& p : P)
            if (p.net != n) disc(p.x, p.z, p.r + w / 2 + C, 2);
        for (int o = 0; o < nn; o++)
            if (o != n) {
                for (auto& s : S[o])
                    if (s.ly == ly) {
                        disc(X(s.a), Z(s.a), s.w / 2 + w / 2 + C, 1);
                        disc(X(s.b), Z(s.b), s.w / 2 + w / 2 + C, 1);
                    }
                for (int q : V[o]) disc(X(q), Z(q), VR + w / 2 + C, 1);
            }
    };
    deque<int> Q;
    vector<int> ord(nn);
    for (int i = 0; i < nn; i++) ord[i] = i;
    for (int i = 0; i < nn / 2; i++) swap(ord[rand() % nn], ord[rand() % nn]);
    for (int o : ord) Q.push_back(o);
    int it = 0;
    double pen = 6;
    while (!Q.empty() && it < 6000) {
        int n = Q.front();
        Q.pop_front();
        it++;
        S[n].clear();
        V[n].clear();
        pen = 6 + it * .02;
        vector<char> wide[2], slim[2], via[2];
        for (int l = 0; l < 2; l++) {
            marks(n, W[n], l, wide[l]);
            marks(n, T, l, slim[l]);
            marks(n, 2 * VR, l, via[l]);
        }
        vector<char> nearp(N, 0);
        vector<int> mine;
        for (int i = 0; i < np; i++)
            if (P[i].net == n) mine.push_back(i);
        if (W[n] > T)
            for (int s = 0; s < N; s++)
                for (int i : mine)
                    if (hypot(X(s) - P[i].x, Z(s) - P[i].z) < 3.2) nearp[s] = 1;
        vector<int> cell;
        for (int i : mine) cell.push_back(id(lround((P[i].x - X0) / G), lround((P[i].z - Z0) / G)));
        vector<char> done(mine.size(), 0);
        done[0] = 1;
        vector<char> tree(2 * N, 0);
        tree[cell[0]] = tree[N + cell[0]] = 1;
        size_t left = mine.size() - 1;
        while (left) {
            vector<float> D(2 * N, 1e9f);
            vector<int> pr(2 * N, -1);
            typedef pair<float, int> E;
            priority_queue<E, vector<E>, greater<E>> q;
            for (int s = 0; s < 2 * N; s++)
                if (tree[s]) {
                    D[s] = 0;
                    q.push({0, s});
                }
            int hit = -1, who = -1;
            while (!q.empty()) {
                auto [d, s] = q.top();
                q.pop();
                if (d > D[s]) continue;
                int l = s / N, u = s % N;
                for (size_t k = 0; k < mine.size(); k++)
                    if (!done[k] && cell[k] == u) {
                        hit = s;
                        who = k;
                    }
                if (hit >= 0) break;
                int i = u / nz, j = u % nz, pi = -9, pj = -9;
                if (pr[s] >= 0 && pr[s] / N == l) {
                    pi = i - (pr[s] % N) / nz;
                    pj = j - (pr[s] % N) % nz;
                }
                for (int a = -1; a < 2; a++)
                    for (int b = -1; b < 2; b++)
                        if (a || b) {
                            int e = i + a, f = j + b;
                            if (e < 0 || f < 0 || e >= nx || f >= nz) continue;
                            int t = id(e, f);
                            double k = 1;
                            char m = wide[l][t];
                            if (m == 2 || (m == 1 && nearp[t] && slim[l][t] == 0)) {
                                if (!nearp[t] || slim[l][t] == 2) continue;
                                k = 1.6;
                                m = slim[l][t];
                            }
                            if (m == 2) continue;
                            double cst = k * hypot(a, b) * (l == Pref[n] ? 1 : 1.2) + (m == 1 ? pen : 0) +
                                         hist[l * N + t] + (pi != -9 && (pi != a || pj != b) ? .6 : 0);
                            float nd = d + cst;
                            if (nd < D[l * N + t]) {
                                D[l * N + t] = nd;
                                pr[l * N + t] = s;
                                q.push({nd, l * N + t});
                            }
                        }
                if (VC < 900 && via[0][u] < 2 && via[1][u] < 2) {
                    int t = (1 - l) * N + u;
                    float nd = d + VC + (via[0][u] + via[1][u]) * pen;
                    if (nd < D[t]) {
                        D[t] = nd;
                        pr[t] = s;
                        q.push({nd, t});
                    }
                }
            }
            if (hit < 0) {
                fprintf(stderr, "net %d has a leg that cannot be reached\n", n);
                return 2;
            }
            int s = hit;
            tree[hit % N] = tree[N + hit % N] = 1;
            while (pr[s] >= 0) {
                int p = pr[s];
                tree[p] = 1;
                tree[s] = 1;
                if (p / N != s / N)
                    V[n].push_back(s % N);
                else {
                    int l = s / N, a = p % N, b = s % N;
                    double w =
                        (wide[l][a] != 2 && wide[l][b] != 2 && !(nearp[a] && wide[l][a] == 1 && slim[l][a] == 0) &&
                         !(nearp[b] && wide[l][b] == 1 && slim[l][b] == 0))
                            ? W[n]
                            : T;
                    S[n].push_back({l, a, b, w});
                }
                s = p;
            }
            done[who] = 1;
            left--;
        }
        // who is in the way now?
        vector<char> bad(nn, 0);
        for (int l = 0; l < 2; l++)
            for (int o = 0; o < nn; o++)
                if (o != n && !bad[o]) {
                    auto clash = [&](double x, double z, double r) -> bool {
                        for (auto& s : S[n])
                            if (s.ly == l && (hypot(X(s.a) - x, Z(s.a) - z) < r + s.w / 2 + C - 1e-6 ||
                                              hypot(X(s.b) - x, Z(s.b) - z) < r + s.w / 2 + C - 1e-6)) {
                                hist[l * N + s.a] += .4;
                                return true;
                            }
                        for (int q2 : V[n])
                            if (hypot(X(q2) - x, Z(q2) - z) < r + VR + C - 1e-6) return true;
                        return false;
                    };
                    for (auto& s : S[o])
                        if (s.ly == l && (clash(X(s.a), Z(s.a), s.w / 2) || clash(X(s.b), Z(s.b), s.w / 2))) {
                            bad[o] = 1;
                            break;
                        }
                    if (!bad[o])
                        for (int q2 : V[o])
                            if (clash(X(q2), Z(q2), VR)) {
                                bad[o] = 1;
                                break;
                            }
                }
        for (int o = 0; o < nn; o++)
            if (bad[o] && find(Q.begin(), Q.end(), o) == Q.end()) Q.push_back(o);
    }
    double L = 0;
    int nv = 0;
    for (int n = 0; n < nn; n++) {
        for (auto& s : S[n]) {
            printf("%d %d %.4f %.4f %.4f %.4f %.3f\n", n, s.ly, X(s.a), Z(s.a), X(s.b), Z(s.b), s.w);
            L += hypot(X(s.a) - X(s.b), Z(s.a) - Z(s.b));
        }
        for (int q : V[n]) {
            printf("via %d %.4f %.4f\n", n, X(q), Z(q));
            nv++;
        }
    }
    fprintf(stderr, "seed %u: tries %d, open %d, length %.0f, vias %d\n", seed, it, (int)Q.size(), L, nv);
    return Q.empty() ? 0 : 1;
}
