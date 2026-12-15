import subprocess
import sys


def test_lazy_cli_import():
    # Other tests import spacy.cli at collection time.
    subprocess.run(
        [
            sys.executable,
            "-c",
            """
import sys
import spacy

assert callable(spacy.displacy.render)
assert "spacy.cli" not in sys.modules
assert {"cli", "info"} <= set(dir(spacy))
assert callable(spacy.cli.download)
from spacy.cli.info import info
assert spacy.info is info
""",
        ],
        check=True,
    )
