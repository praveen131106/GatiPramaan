"""Randomised ON/OFF timetable, fixed by a seed before the trial starts.

Time is cut into 30-minute blocks. Blocks are grouped in neighbouring pairs.
In every pair one block is ON and the other is OFF; a hash of (seed, pair)
decides which comes first. The firmware (gp_core.hpp) and the web demo
(core.js) use the same function, so the timetable can be published first and
checked later.
"""
BLOCK_S = 30 * 60
WASHOUT_S = 5 * 60          # ignored at the start of each block
MASK = (1 << 64) - 1


def splitmix64(x):
    x = (x + 0x9E3779B97F4A7C15) & MASK
    x = ((x ^ (x >> 30)) * 0xBF58476D1CE4E5B9) & MASK
    x = ((x ^ (x >> 27)) * 0x94D049BB133111EB) & MASK
    return x ^ (x >> 31)


def sign_on(t_s, seed):
    """True if the display is ON at local time t_s (seconds since trial start)."""
    block = int(t_s) // BLOCK_S
    first_on = splitmix64((seed ^ (block // 2)) & MASK) & 1
    return bool(first_on) == (block % 2 == 0)


def in_washout(t_s):
    return int(t_s) % BLOCK_S < WASHOUT_S
