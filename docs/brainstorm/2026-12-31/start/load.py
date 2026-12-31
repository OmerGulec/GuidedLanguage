"""The words of the pack and how common each is, kept in the file named, for match.py."""

import pickle
import sys
from pathlib import Path

from core.candidates import ranking
from core.settings import Settings
from store.pack import read_eligible, read_pack, read_words
from store.paths import PACK

order = ranking(read_pack(PACK), Settings(), read_eligible(PACK))
Path(sys.argv[1]).write_bytes(pickle.dumps((read_words(PACK), None, dict(order.frequency), None)))
