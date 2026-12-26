// Reads hex frames "t hex" from stdin, prints events. Also prints the schedule.
#include "../firmware/src/gp_core.hpp"
#include <iostream>
#include <string>
int main(int argc, char** argv) {
  if (argc > 1) { for (uint32_t b = 0; b < 672; b++) std::cout << gp::sign_on(b * 1800 + 7, std::stoull(argv[1])); std::cout << "\n"; return 0; }
  gp::Parser p; gp::Tracker tk; std::vector<gp::Target> g; double t; std::string h;
  while (std::cin >> t >> h)
    for (size_t i = 0; i + 1 < h.size(); i += 2)
      if (p.feed((uint8_t)std::stoi(h.substr(i, 2), nullptr, 16), g))
        for (auto& e : tk.update(t, g)) std::cout << e.speed << "\n";
  for (auto& e : tk.update(1e9, {})) std::cout << e.speed << "\n";
  std::cerr << p.bad << "\n";
}
