// GatiPramaan core logic. No Arduino calls, so it is unit-tested on a laptop.
#pragma once
#include <cstdint>
#include <cstddef>
#include <vector>
#include <algorithm>
#include <cmath>
namespace gp {
constexpr uint32_t BLOCK_S = 1800, WASHOUT_S = 300;
constexpr uint8_t APPROACH = 0;   // verify on the bench, see radar.py

inline uint64_t splitmix64(uint64_t x) {
  x += 0x9E3779B97F4A7C15ULL;
  x = (x ^ (x >> 30)) * 0xBF58476D1CE4E5B9ULL;
  x = (x ^ (x >> 27)) * 0x94D049BB133111EBULL;
  return x ^ (x >> 31);
}
inline bool sign_on(uint32_t t, uint64_t seed) {
  uint32_t b = t / BLOCK_S;
  bool first = splitmix64(seed ^ (uint64_t)(b / 2)) & 1;
  return first == (b % 2 == 0);
}
struct Target { int angle, dist, dir, speed, snr; };

class Parser {
  std::vector<uint8_t> b;
 public:
  uint32_t bad = 0;
  // Returns true when a whole valid frame has just been completed.
  bool feed(uint8_t c, std::vector<Target>& out) {
    static const uint8_t H[4] = {0xF4,0xF3,0xF2,0xF1}, T[4] = {0xF8,0xF7,0xF6,0xF5};
    b.push_back(c);
    for (;;) {
      size_t i = 0;
      while (i < b.size()) {                       // resync to header
        size_t k = 0;
        while (k < 4 && i + k < b.size() && b[i + k] == H[k]) k++;
        if (k == 4 || i + k == b.size()) break;
        i++;
      }
      b.erase(b.begin(), b.begin() + i);
      if (b.size() < 6) return false;
      size_t n = b[4] | (b[5] << 8);
      if (n > 52) { bad++; b.erase(b.begin(), b.begin() + 4); continue; }
      if (b.size() < n + 10) return false;
      if (n < 2 || n != 2u + 5u * b[7] || !std::equal(T, T + 4, b.begin() + 6 + n)) {
        bad++; b.erase(b.begin(), b.begin() + 4); continue;
      }
      out.clear();
      for (size_t k = 8; k < 6 + n; k += 5)
        out.push_back({b[k] - 0x80, b[k+1], b[k+2], b[k+3], b[k+4]});
      b.erase(b.begin(), b.begin() + 10 + n);
      return true;
    }
  }
};

struct Event { double t; int speed; };
class Tracker {
  struct Tr { double t, d, v; std::vector<int> s; bool used; };
  std::vector<Tr> tr;
 public:
  int near_m = 15, far_m = 60; size_t min_hits = 4; double gap = 0.8;
  std::vector<Event> update(double t, const std::vector<Target>& in) {
    std::vector<Event> done; std::vector<Tr> keep;
    for (auto& x : tr) {
      if (t - x.t > gap) {
        if (x.s.size() >= min_hits) {
          std::sort(x.s.begin(), x.s.end());
          done.push_back({x.t, x.s[x.s.size() / 2]});
        }
      } else { x.used = false; keep.push_back(x); }
    }
    tr.swap(keep);
    for (auto& g : in) {
      if (g.dir != APPROACH || g.speed < 5) continue;
      int best = -1; double err = 8.0;
      for (size_t i = 0; i < tr.size(); i++) {
        if (tr[i].used) continue;
        double e = std::fabs(tr[i].d - tr[i].v / 3.6 * (t - tr[i].t) - g.dist);
        if (e < err && std::fabs(tr[i].v - g.speed) < 15) { best = (int)i; err = e; }
      }
      if (best < 0) { tr.push_back({t, 0, 0, {}, false}); best = (int)tr.size() - 1; }
      Tr& x = tr[best];
      x.used = true; x.t = t; x.d = g.dist; x.v = g.speed;
      if (g.dist >= near_m && g.dist <= far_m) x.s.push_back(g.speed);
    }
    return done;
  }
};
// What the sign shows: 0 = blank, otherwise the speed of the nearest speeder.
inline int display_speed(const std::vector<Target>& in, int limit, bool on) {
  int d = 1000, s = 0;
  if (!on) return 0;
  for (auto& g : in)
    if (g.dir == APPROACH && g.speed > limit && g.dist < d) { d = g.dist; s = g.speed; }
  return s;
}
}  // namespace gp
