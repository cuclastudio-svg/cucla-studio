"""V10 camera, graphics, story and sound clock. New presenter performance only."""

from pacing10 import is_lead, words, subject, camera, WIPES
from host12 import host
import pacing9
import acting12


def lead(c, fmt, i, t):
    return pacing9.lead(c, fmt, i, t, actor=acting12.draw)
