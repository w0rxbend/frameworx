"""The skeleton under the names that the repository's tools look for in every frame: tools/cad_audit and tools/web3d.
It is built in carbon.py."""

from .carbon import PLATES, build, parts

__all__ = ["PLATES", "build", "parts"]
